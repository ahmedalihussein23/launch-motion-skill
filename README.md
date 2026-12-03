# LaunchMotion

Create a short, repeatable, text-led launch video from a verified shot-list JSON file. The Python CLI renders actual MP4 frames using Pillow and FFmpeg; the live preview is a separate canvas storyboard and can record WebM in browsers that support MediaRecorder.

## Install

```bash
npx skills add ahmedalihussein23/launch-motion-skill
python3 -m pip install -r requirements.txt
```

Install FFmpeg using your operating system's package manager. Confirm that `ffmpeg` is on `PATH`.

## Render

```bash
python3 scripts/launch_motion.py validate examples/vertical-launch.json
python3 scripts/launch_motion.py render examples/vertical-launch.json --output /tmp/launch-preview.mp4 --quality proof
```

The renderer currently builds text-led cards only. It does not import a screen recording, voice, music, or product images. A manifest is limited to 30 scenes, 30 seconds, and 1,800 frames to bound proof-render work. Use `--quality final` after inspecting a proof render.

## Three use cases

- `vertical-launch.json`: vertical social story.
- `square-social.json`: square project update.
- `landscape-overview.json`: landscape product overview.

Each sample is placeholder copy and must be replaced with verified claims. The browser demo also switches among three sample storyboards and offers an optional WebM recording.

## Compatibility

| Target | Status |
|---|---|
| Agent Skills format | Metadata validated locally |
| skills CLI | Public install awaits batch release |
| Codex / Claude Code / Cursor / Copilot / Gemini CLI | Portable skill instructions; individual runtime tests not run |
| Local rendering | Pillow + FFmpeg integration test generates and ffprobe-inspects an MP4 |
| Browser preview | Canvas JavaScript syntax validated; MediaRecorder behavior not yet tested across browsers |

## Competitive position

HyperFrames publicly renders HTML compositions to video with browser seeking and FFmpeg encoding, and supports multiple animation adapters. Remotion uses React-based video compositions. LaunchMotion is much smaller: a standard-library-driven JSON shot list rendered as deterministic text cards for a fast product-story proof. It does not replace either editor or include their animation systems. No matched render-quality benchmark has been run.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Tests validate all three manifests, input boundaries, browser-demo script syntax, and an actual short MP4 render with metadata inspection when FFmpeg/ffprobe are installed.

## Limits, rights, and license

Use only user-owned or licensed footage, screenshots, music, and logos. MP4 output is H.264/YUV420p and text-led; this version does not mix audio or render captured app footage. MIT licensed; Pillow is a runtime dependency and FFmpeg is an external executable.
