# Anime Video Factory

A procedural 2D anime-style vertical video renderer.

## Output
- Exact 1080 x 1920 portrait resolution (no silent width padding)
- 30 FPS, 60 seconds, H.264 MP4
- Connected head/neck/torso anatomy, consistent limb joints and animated walk cycle
- Parallax scenery, village house, layered hills, clouds, trees and scene captions
- Captions wrap to two lines and remain inside safe margins

## Render from iPhone or iPad
Open **Actions** → **Render Anime Video** → **Run workflow**. Choose **preview** for a 60-second lower-resolution check or **full** for the 1080 x 1920 master. Download the artifact from the completed run.

Every code update runs unit tests before rendering. If a test fails, the render is stopped.

## Customize
Edit `engine/story.py` to change the story, scenes, captions and palette. The renderer is procedural: it does not yet use hand-drawn anime assets, voice-over, music, sound effects, lip-sync or automatic YouTube publishing.
