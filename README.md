# Anime Video Factory

A starter Python project for vertical 2D anime-inspired videos. It draws a character with an alternating leg walk cycle, swinging arms, moving scenery, four scene changes and subtitles.

## Target format
- 9:16 vertical video, 1080 x 1920
- 30 FPS
- 60-second starter story
- MP4 / H.264

## Run in GitHub Codespaces
1. Open this repository.
2. Select Code, then Codespaces, then Create codespace on main.
3. In the terminal run: pip install -r requirements.txt
4. Make a quick preview: python main.py --duration 5 --width 540 --height 960 --output output/preview.mp4
5. Render the full short: python main.py

The finished file is saved as output/anime_short.mp4.

## Customize
Edit engine/story.py to change the title, character details, scene timings, captions and colors. The first version uses procedural drawings so the animation can be tested without external image assets.

## Roadmap
This first foundation includes a real walk cycle, arm swing, scrolling scenery, scene changes and subtitles. Generated character artwork, voice-over, music, sound effects, lip-sync and automatic publishing are not included yet and can be added in later stages.
