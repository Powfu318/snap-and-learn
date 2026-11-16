import asyncio
import json
import subprocess
import tempfile
from pathlib import Path
from .assets import THEMES, VOICES
from .audio import create_audio, duration_of
from .renderer import Renderer
from .storyboard import normalize, validate_storyboard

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



def prepare_scenes(plan):
    if plan.get('schema_version') == '1.0':
        validate_storyboard(plan)
        return [dict(scene, speech=scene['narration'],
                     compact=scene.get('compact_narration', scene['narration']))
                for scene in plan['scenes']]
    scenes = normalize(plan)
    weights = [scene['duration'] or 4 for scene in scenes]
    return [
        dict(kind='result' if index == len(scenes)-1 else 'lesson',
             heading=scene['title'], equation=scene['equation'],
             caption=scene['caption'] or scene['narration'],
             narration=scene['narration'] or scene['caption'] or scene['equation'] or scene['title'],
             speech=scene['narration'] or scene['caption'] or scene['equation'] or scene['title'],
             illustrations=scene['objects'], objects=[], actions=[{'type':'reveal'}],
             pose='pointing', duration=30*weight/sum(weights))
        for index, (scene, weight) in enumerate(zip(scenes, weights))
    ]


async def render(plan, output, *, theme='dog_stadium', character='auto',
                 voice='silent', fps=18, size=(960, 540)):
    output = Path(output).resolve()
    if output.suffix.lower() != '.mp4':
        raise ValueError('Output must be an MP4 path.')
    output.parent.mkdir(parents=True, exist_ok=True)
    scenes = prepare_scenes(plan)
    if voice != 'silent':
        voice = VOICES.get(voice, (voice, 'en'))[0]
    renderer = Renderer(theme, theme if character == 'auto' else character, *size)
    with tempfile.TemporaryDirectory(prefix='math-video-', dir=output.parent) as folder:
        job = Path(folder)
        audio, report = await create_audio(scenes, voice, job)
        temporary = job / 'video.mp4'
        await asyncio.to_thread(encode_video, renderer, plan.get('a', 0),
                                plan.get('b', 0), scenes, audio, temporary, fps, job)
        temporary.replace(output)
    elapsed = 0
    for scene in scenes:
        scene['start_seconds'] = round(elapsed, 3)
        elapsed += scene['duration']
        scene['end_seconds'] = round(elapsed, 3)
        scene['narration'] = scene['speech']
        if 'illustrations' in scene:
            scene['objects'] = scene.pop('illustrations')
            scene['title'] = scene['heading']
    output.with_suffix('.storyboard.json').write_text(
        json.dumps({**plan, 'scenes': scenes, 'audio_report': report}, indent=2),
        encoding='utf-8')
    return output
