# Anime Video Factory

A starter Python project for vertical 2D anime-inspired videos. It draws a character with an alternating leg walk cycle, swinging arms, moving scenery, four scene changes and subtitles.

## Target format
- 9:16 vertical video, 1080 x 1920
- 30 FPS
- 60-second starter story
- MP4 / H.264

## Make a video without installing an app
The repository includes a GitHub Actions renderer. On every code update it automatically renders a 5-second preview and stores it as a downloadable artifact.

To render a video manually from an iPhone or iPad:
1. Open the **Actions** tab in this repository.
2. Select **Render Anime Video**.
3. Tap **Run workflow**.
4. Choose **preview** to make a quick test, or **full** to render the 60-second 1080 x 1920 video.
5. Open the completed workflow run, scroll to **Artifacts**, and download the MP4.

## Run in GitHub Codespaces
1. Open this repository.
2. Select Code, then Codespaces, then Create codespace on main.
3. In the terminal run: `pip install -r requirements.txt`
4. Preview: `python main.py --duration 5 --fps 24 --width 540 --height 960 --output output/preview.mp4`
5. Full video: `python main.py`

## Customize
Edit `engine/story.py` to change the title, character details, scene timings, captions and colors. The first version uses procedural drawings so the animation can be tested without external image assets.

## Current capabilities and next upgrades
The first foundation includes a real alternating walk cycle, arm swing, body bounce, scrolling scenery, scene changes and subtitles. Generated character artwork, voice-over, music, sound effects, lip-sync, a visual story editor and automatic publishing are not included yet.
