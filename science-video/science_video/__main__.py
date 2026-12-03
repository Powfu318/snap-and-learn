"""List K–2 lessons, export a draft storyboard, or render full videos."""
import argparse
import asyncio
import json
import shutil
import tempfile
from contextlib import ExitStack
from pathlib import Path

from .assets import THEMES, import_assets, validate_assets
from .lessons import SAMPLES, TOPICS, build_topic, select_codes
from .video import render_science

GRADES = {'K': 'Kindergarten', '1': 'Grade 1', '2': 'Grade 2', 'engineering': 'K-2 Engineering'}
QUALITY = {'540p': (960, 540, 18), '720p': (1280, 720, 24), '1080p': (1920, 1080, 24)}
RESPONSES = {'teaching': 'Teaching', 'correct': 'Correct answer', 'incorrect': 'Incorrect answer'}


async def render_batch(args, codes, asset_root):
    results = []
    for code in codes:
        lesson = build_topic(code, RESPONSES[args.response], args.texture_focus)
        background = args.background or TOPICS[code]['theme']
        character = args.character or background
        try:
            print(f'{code}: {lesson["title"]}', flush=True)
            result = await render_science(
                lesson, background, character, args.voice, *QUALITY[args.quality],
                output_root=args.output / code, asset_root=asset_root,
            )
        except Exception as error:
            print(f'{code} failed: {error}', flush=True)
            results.append({'code': code, 'error': str(error)})
        else:
            results.append({'code': code, **{key: str(path) for key, path in result.items()}})
            print(result['video'], flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'manifest.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    return int(any('error' in result for result in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument('--list', action='store_true')
    selector.add_argument('--lesson', choices=TOPICS)
    selector.add_argument('--grade', choices=GRADES)
    selector.add_argument('--all', action='store_true')
    asset = parser.add_mutually_exclusive_group()
    asset.add_argument('--assets-zip', type=Path, action='append', metavar='ZIP',
                       help='Optional original assets.zip, or repeat this flag for split theme ZIPs.')
    asset.add_argument('--asset-dir', type=Path, help='Directory containing the four theme folders.')
    parser.add_argument('--script-only', action='store_true', help='Export draft JSON and narration without assets or FFmpeg.')
    parser.add_argument('--texture-focus', choices=SAMPLES, default='Sandpaper')
    parser.add_argument('--background', choices=THEMES)
    parser.add_argument('--character', choices=THEMES)
    parser.add_argument('--response', choices=RESPONSES, default='teaching')
    parser.add_argument('--voice', default='en-US-JennyNeural',
                        help='An Edge TTS voice ID, espeak, or silent.')
    parser.add_argument('--quality', choices=QUALITY, default='540p')
    parser.add_argument('--output', type=Path, default=Path('output'))
    args = parser.parse_args()

    if args.list:
        for code, topic in TOPICS.items():
            print(f'{code:<12} {topic["title"]}')
        return 0
    codes = select_codes('All lessons' if args.all else GRADES.get(args.grade, 'One lesson'), args.lesson)
    if args.script_only:
        for code in codes:
            lesson = build_topic(code, RESPONSES[args.response], args.texture_focus)
            folder = args.output / code
            folder.mkdir(parents=True, exist_ok=True)
            (folder / 'draft_storyboard.json').write_text(json.dumps(lesson, indent=2), encoding='utf-8')
            script = '\n\n'.join(f"{scene['heading']}\n{scene['narration']}" for scene in lesson['scenes'])
            (folder / 'science_script.txt').write_text(lesson['title'] + '\n\n' + script + '\n', encoding='utf-8')
            print(folder)
        return 0

    for command in ('ffmpeg', 'ffprobe') + (('espeak',) if args.voice == 'espeak' else ()):
        if not shutil.which(command):
            parser.error(f'Install {command} before rendering video.')
    with ExitStack() as stack:
        try:
            if args.assets_zip:
                asset_root = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='science-assets-')))
                warnings = import_assets({str(path): path.read_bytes() for path in args.assets_zip}, asset_root)
            else:
                asset_root = args.asset_dir or Path(__file__).resolve().parents[2] / 'math-video' / 'assets' / 'math_video'
                warnings = validate_assets(asset_root, strict=bool(args.asset_dir))
        except (OSError, ValueError) as error:
            parser.error(str(error))
        for warning in warnings:
            print(f'Asset note: {warning}', flush=True)
        return asyncio.run(render_batch(args, codes, asset_root))


if __name__ == '__main__':
    raise SystemExit(main())
