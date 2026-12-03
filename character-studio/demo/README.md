# Character Studio demonstrations

These are development demonstrations, not recordings of children or a child study. The assets are curated explicitly for the capstone code submission.

## Recorded workflow

- [Narrated MP4](Character_Drawing_AI_Demo_42s.mp4): 42.00 seconds, 1920 × 1080, H.264, 30 fps, local Kokoro narration.
- [Silent MP4](Character_Drawing_AI_Demo_42s_Silent.mp4): same visual demonstration, no audio track.
- [Poster comparison](workflow-poster.jpg), [selected buddy in lesson flow](lesson-handoff.jpg), [narration transcript](workflow-transcript.txt), [presentation read-along](presentation-read-along.txt), and [editing provenance](workflow_provenance.json).

The workflow shows drawing a demo robot, describing important features, running the local model, comparing versions, choosing a cartoon, and saving it for a lesson. It was assembled from actual local UI captures and generated artwork. Drawing and processing time are condensed; captions are edited in. It predates the later rough-sketch routing selector and does not prove unfamiliar-child-drawing accuracy. Saving into the lesson flow is shown; completed lesson playback is not shown in this 42-second recording.

An [earlier completed lesson with an AI buddy](lesson-with-ai-buddy.mp4) is included separately. Its artwork moves intact; it is not automatically rigged into independently animated limbs.

## Latest rough-sketch result

![Actual saved rough sketch and the generated proposal.](latest-rough-sketch/before_after.png)

| File | Meaning |
| --- | --- |
| `latest-rough-sketch/original_drawing.png` | Unchanged saved drawing from the development session. Not described as a verified real child's drawing or simulated fixture. |
| `latest-rough-sketch/cartoon.png` | Actual accepted output of the current local HTTP job service, 600 × 800 RGBA. |
| `latest-rough-sketch/before_after.png` | Fitted display comparison of that original and output. |
| `latest-rough-sketch/Square_Hero.character.zip` | Portable package of the exact accepted PNG; import it into the studio's character collection. |
| `latest-rough-sketch/service_evidence.json` | Completed job, input hash, options, model pins, geometric checks, and measured local time. No job bearer token is included. |

The prompt requested a friendly red-and-blue superhero with a square head, smile, and outstretched arms. Automatic routing selected develop mode. Warm MPS generation took **13.58 seconds**, or **14.06 seconds** including service polling, on the tested Mac. The initial model load and other devices can take longer.

The source and package hashes were checked when packaging. This example confirms local service integration and a visibly changed proposal. It is not a general quality score, identity guarantee, or measured educational benefit. The child/grown-up must inspect the result before selecting it.
