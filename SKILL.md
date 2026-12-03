---
name: launch-motion
description: Turn verified product copy and approved screen captures into a short launch-video storyboard with captions, motion timing, and reproducible local rendering. Use for software launch explainers and social cutdowns; do not invent product behavior, metrics, customer quotes, or use unlicensed media.
---

# LaunchMotion

Start with the actual product story. A title animation is not a product demo unless the viewer can see a real working state.

## Workflow

1. Confirm the product name, current features, approved screenshots/video, target aspect ratio, length, captions, and intended platform. Separate verified claims from draft copy.
2. Write a small JSON shot list using an example manifest. Keep each scene to one claim and one supporting visual.
3. Run `scripts/launch_motion.py validate <manifest>`. Review spelling, timing, brand colors, safe margins, and caption length.
4. Render a low-resolution proof first, inspect the output, then render the final version. The bundled renderer creates text-led motion cards only; it does not import or fabricate screen recordings.
5. Add real screen capture, voice, music, or product assets only when the user owns or may use them. Preserve a silent/captioned path.
6. Watch the rendered video from start to finish and report codec, size, duration, and what was not tested.

## Limits

- Do not state that rendering succeeded without opening the output file or checking its media metadata.
- Do not present the text-card renderer as a complete video editor.
- See [references/shot-list.md](references/shot-list.md) for storyboard and media-rights checks.
