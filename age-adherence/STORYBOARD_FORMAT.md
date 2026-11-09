# Storyboard format v1.0 (hand-off to the video lane)

The explain service returns this as `video_storyboard` (POST /explain with `video=true`).
Full examples: [examples/toby_storyboard.json](examples/toby_storyboard.json) (hand-checked) and [examples/toby_live_storyboard.json](examples/toby_live_storyboard.json) (made live by the Cloud Run service from a phone photo, Nov 9; passes every check).

```json
{
  "format_version": "1.0",
  "concept": "Find two numbers that make 10, then add the last number",
  "answer": "14",
  "scenes": [
    {
      "id": 4,
      "narration": "2 plus 8 equals 10. Now we have a group of 10 dimes.",
      "visual": {
        "objects": [
          {"id": "ten", "kind": "dime", "count": 10, "layout": "ten_frame"},
          {"id": "jacket", "kind": "dime", "count": 4}
        ],
        "equation": "2 + 8 = 10",
        "goal": 10,
        "actions": [
          {"type": "move_together", "targets": ["start", "table"], "into": "ten"},
          {"type": "show_equation"}
        ]
      }
    }
  ],
  "check_question": {"text": "10 plus 4 equals what?", "answer": "14"}
}
```

## Fields

| Field | Meaning for the video code |
|---|---|
| `scenes[].narration` | What the voice says (TTS input). One scene ≈ one shot, about 4–8 seconds. |
| `visual.objects[]` | Everything on screen in this scene. Draw exactly `count` copies of `kind`. |
| `objects[].id` | Stable across scenes: the same id is the same group, so it can stay in place or animate. |
| `objects[].layout` | Optional: `row`, `ten_frame`, `five_group`, `scattered`. Default: row. |
| `objects[].label` | Optional short caption under the group (e.g. "jacket"). |
| `visual.equation` | Text written on screen, or `null`. `?` marks a blank for the child. |
| `visual.goal` | Optional target number of the scene (e.g. 10 in "make 10"). |
| `visual.actions[]` | In order: `appear`, `count` (count objects one by one), `circle`, `highlight`, `move_together` (`targets` merge `into` a new id), `show_equation`, `question`. |
| `check_question` | The "your turn" question at the end, with its answer. |

## Guarantees (checked by `src/storyboard.py` before hand-off)

1. Every count is a whole number from 0 to 20.
2. Every equation on screen is true.
3. Every number the narration says is on screen in that scene (a count, in the equation, or the goal).
4. Every action points at an object that exists.

If a check still fails after one automatic fix, the problems are listed in `video_storyboard_problems`; the video code should not render a storyboard with problems.
