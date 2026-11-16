import argparse
import asyncio
import json
from pathlib import Path

from .assets import THEMES
from .lessons import EXAMPLES, arithmetic, plan_math, plan_toby
from .storyboard import parse_problem
from .video import render


def main():
    parser = argparse.ArgumentParser(description='Render a Snap and Learn math lesson.')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--problem')
    source.add_argument('--example', choices=['toby', *EXAMPLES])
    source.add_argument('--storyboard', type=Path)
    parser.add_argument('--answer', default='')
    parser.add_argument('--theme', choices=THEMES, default='dog_stadium')
    parser.add_argument('--character', choices=['auto', *THEMES], default='auto')
    parser.add_argument('--voice', default='en-US-JennyNeural')
    parser.add_argument('--no-speech', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('output/lesson.mp4'))
    args = parser.parse_args()

    if args.storyboard:
        if args.answer:
            parser.error('Use the answer in the uploaded storyboard.')
        plan = json.loads(args.storyboard.read_text(encoding='utf-8'))
    elif args.example == 'toby':
        plan = plan_toby(args.answer)
    elif args.example:
        if args.answer:
            parser.error('Answer checking is available for Toby and two-digit addition or subtraction.')
        if args.example in ('addition', 'subtraction'):
            plan = plan_math({'addition':'12+7','subtraction':'15-6'}[args.example], theme=args.theme)
        else:
            plan = EXAMPLES[args.example]()
    else:
        try:
            parse_problem(args.problem)
        except ValueError:
            if args.answer:
                parser.error('Answer checking requires two-digit addition or subtraction.')
            plan = arithmetic(args.problem)
        else:
            plan = plan_math(args.problem, args.answer, args.theme)

    output = asyncio.run(render(plan, args.output, theme=args.theme, character=args.character,
                                voice='silent' if args.no_speech else args.voice))
    print(output)


if __name__ == '__main__':
    main()
