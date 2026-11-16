"""Speech synthesis and 30-second scene timing."""

import asyncio
import math

from .process import run


def duration_of(path):
    return float(run(['ffprobe','-v','error','-show_entries','format=duration',
                      '-of','default=noprint_wrappers=1:nokey=1',path]).strip())


async def synthesize(text,voice,target):
    if voice == 'espeak':
        wav = target.with_suffix('.wav')
        await asyncio.to_thread(run, ['espeak', '-v', 'en-us', '-s', '150', '-w', wav, text])
        await asyncio.to_thread(run, ['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, target])
        return
    import edge_tts

    last=None
    for attempt in range(3):
        try:
            await asyncio.wait_for(
                edge_tts.Communicate(text,voice=voice,rate='+0%').save(str(target)),
                timeout=90
            )
            if not target.exists() or target.stat().st_size<500:
                raise RuntimeError('The narration file is empty.')
            return
        except Exception as exc:
            last=exc
            await asyncio.sleep(1+attempt)
    raise RuntimeError('Online narration failed. Check the Colab connection, retry later, or select another voice.') from last


def allocate_scene_timing(raw_durations, weights, total_ms=30000, max_tempo=1.35):
    if len(raw_durations) != len(weights) or not raw_durations:
        raise ValueError('Narration durations and scene weights must match.')
    if any(not math.isfinite(x) or x <= 0 for x in raw_durations):
        raise ValueError('Invalid narration duration.')
    padding_ms = 600
    budget = (total_ms - padding_ms * len(weights) - len(weights)) / 1000
    if budget <= 0:
        raise ValueError('Insufficient video time for narration.')
    tempo = max(1.0, sum(raw_durations) / budget)
    if tempo > max_tempo:
        raise ValueError('The complete narration is too long for 30 seconds at a comfortable speed.')
    durations = [math.ceil(raw / tempo * 1000) + padding_ms for raw in raw_durations]
    spare = total_ms - sum(durations)
    if spare < 0:
        raise ValueError('Unable to allocate narration timing.')
    weight_sum = sum(weights)
    if weight_sum <= 0 or any(w < 0 for w in weights):
        raise ValueError('Invalid scene weights.')
    extra = [int(spare * w / weight_sum) for w in weights]
    for i in range(spare - sum(extra)):
        extra[i % len(extra)] += 1
    return tempo, [(d + e) / 1000 for d, e in zip(durations, extra)]


async def create_audio(scenes, voice, job):
    if voice == 'silent':
        output = job / 'silent.wav'
        run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
             'anullsrc=r=48000:cl=mono', '-t', '30', output])
        return output, []
    mp3s, raw_durations = [], []
    weights = [scene['duration'] for scene in scenes]
    for i, scene in enumerate(scenes):
        print(f'Narration {i+1}/{len(scenes)}: generating audio...', flush=True)
        mp3 = job / f'speech_{i}.mp3'
        await synthesize(scene['speech'], voice, mp3)
        mp3s.append(mp3)
        raw_durations.append(await asyncio.to_thread(duration_of, mp3))
        print(f'  Received {raw_durations[-1]:.2f} seconds of audio.', flush=True)

    # Shorten scripts only if the total narration is too long, not merely
    # because one scene exceeds its original provisional time slot.
    try:
        allocate_scene_timing(raw_durations, weights, max_tempo=1.20)
    except ValueError:
        for i, scene in enumerate(scenes):
            if scene['speech'] != scene['compact']:
                print(f'Shortening narration for scene {i+1}...', flush=True)
                scene['speech'] = scene['compact']
                await synthesize(scene['speech'], voice, mp3s[i])
                raw_durations[i] = await asyncio.to_thread(duration_of, mp3s[i])

    tempo, durations = allocate_scene_timing(raw_durations, weights)
    print(f'Timing ready: {sum(durations):.2f}s total, narration speed {tempo:.2f}x.', flush=True)
    wavs, reports = [], []
    for i, (scene, mp3, raw, slot) in enumerate(zip(scenes, mp3s, raw_durations, durations)):
        scene['duration'] = slot
        spoken = job / f'spoken_{i}.wav'
        await asyncio.to_thread(run, [
            'ffmpeg', '-y', '-loglevel', 'error', '-i', mp3,
            '-af', f'atempo={tempo:.8f}', '-ar', '48000', '-ac', '1', spoken
        ])
        spoken_duration = await asyncio.to_thread(duration_of, spoken)
        if spoken_duration + .27 > slot:
            raise RuntimeError('Audio timing validation failed; stopped to avoid clipping speech.')
        wav = job / f'segment_{i}.wav'
        await asyncio.to_thread(run, [
            'ffmpeg', '-y', '-loglevel', 'error', '-i', spoken,
            '-af', 'adelay=120,apad', '-t', f'{slot:.3f}',
            '-ar', '48000', '-ac', '1', wav
        ])
        wavs.append(wav)
        reports.append(dict(scene=scene['kind'], text=scene['speech'],
                            raw_seconds=raw, tempo=tempo,
                            spoken_seconds=spoken_duration, slot_seconds=slot))
    manifest = job / 'audio_list.txt'
    manifest.write_text(''.join(f"file '{p.as_posix()}'\n" for p in wavs))
    audio = job / 'narration.wav'
    await asyncio.to_thread(run, [
        'ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
        '-i', manifest, '-c:a', 'pcm_s16le', audio
    ])
    if abs(await asyncio.to_thread(duration_of, audio) - 30) > .03:
        raise RuntimeError('Total narration duration validation failed.')
    return audio, reports
