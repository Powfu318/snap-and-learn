"""Render MP4, timed storyboard JSON, and narration text."""

import asyncio
import json
import subprocess
import uuid
from copy import deepcopy
from pathlib import Path

from .audio import create_audio, duration_of
from .renderer import CatalogRenderer


def encode_video(renderer,a,b,scenes,audio,output,fps,job):
    command=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{renderer.width}x{renderer.height}','-r',str(fps),'-i','-',
             '-i',str(audio),'-map','0:v:0','-map','1:a:0',
             '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
             '-c:a','aac','-b:a','160k','-movflags','+faststart',str(output)]
    log=job/'ffmpeg.log'
    with log.open('wb') as log_file:
        proc=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=log_file)
        try:
            frame_start=0
            elapsed=0.0
            last_progress = -1
            for scene in scenes:
                frame_end=round((elapsed+scene['duration'])*fps)
                count=frame_end-frame_start
                for idx in range(count):
                    progress=idx/max(1,count-1)
                    frame=renderer.frame(a,b,scene,progress,(frame_start+idx)/fps)
                    proc.stdin.write(frame.tobytes())
                    percent = int((frame_start+idx+1)*100/(30*fps))
                    if percent//5 > last_progress:
                        last_progress = percent//5
                        print(f'Rendering: {min(percent,100)}% ({frame_start+idx+1}/{30*fps} frames)', flush=True)
                elapsed+=scene['duration']
                frame_start=frame_end
            proc.stdin.close()
            code=proc.wait()
            if code:
                raise RuntimeError(log.read_text(errors='replace')[-2500:])
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            if not proc.stdin.closed:
                proc.stdin.close()
            raise
    actual=duration_of(output)
    if not output.exists() or output.stat().st_size<1000 or abs(actual-30)>.15:
        raise RuntimeError(f'Video validation failed; measured duration: {actual:.3f} seconds.')
    return actual


async def render_science(lesson, background, character, voice, width, height, fps,
                         *, output_root, asset_root):
    lesson = deepcopy(lesson)
    folder = Path(output_root) / uuid.uuid4().hex[:10]
    folder.mkdir(parents=True)
    paths = dict(video=folder/'science_lesson.mp4', script=folder/'science_script.txt',
                 storyboard=folder/'science_storyboard.json')
    scenes = lesson['scenes']
    print('1/3 Preparing narration', flush=True)
    audio_path, report = await create_audio(scenes, voice, folder)
    print('2/3 Rendering and encoding', flush=True)
    renderer = CatalogRenderer(background, character, width, height, asset_root=asset_root)
    await asyncio.to_thread(encode_video, renderer, 0, 0, scenes, audio_path,
                            paths['video'], fps, folder)
    elapsed = 0
    for scene in scenes:
        scene['narration'] = scene.pop('speech')
        scene.pop('compact')
        scene['start_seconds'] = round(elapsed,3)
        elapsed += scene['duration']
        scene['end_seconds'] = round(elapsed,3)
    lesson.update(background=background, character=character, voice=voice,
                  narration_enabled=voice!='silent', audio_report=report)
    paths['storyboard'].write_text(json.dumps(lesson, indent=2), encoding='utf-8')
    script = '\n\n'.join(f"{s['start_seconds']:05.2f}–{s['end_seconds']:05.2f}s  {s['heading']}\n{s['narration']}" for s in scenes)
    paths['script'].write_text(lesson['title']+'\n\n'+script+'\n', encoding='utf-8')
    print('3/3 Finished. MP4, script, and storyboard are ready.', flush=True)
    return paths
