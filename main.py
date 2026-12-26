"""Render a validated vertical anime short to an exact-size H.264 MP4."""
import argparse
from pathlib import Path
import imageio.v2 as imageio
import numpy as np
from engine.renderer import draw_frame
from engine.story import STORY

def validate_story(story, duration):
    scenes = story.get("scenes", [])
    if not scenes:
        raise ValueError("Story must contain at least one scene.")
    expected = 0.0
    for index, scene in enumerate(scenes):
        start, end = float(scene["start"]), float(scene["end"])
        if abs(start - expected) > 1e-6:
            raise ValueError(f"Scene {index+1} must start at {expected:g}s; got {start:g}s.")
        if end <= start:
            raise ValueError(f"Scene {index+1} has an invalid end time.")
        expected = end
    if abs(expected-duration) > 1e-6:
        raise ValueError(f"Scenes must cover exactly {duration:g}s; currently cover {expected:g}s.")

def scene_at(seconds, scenes):
    for scene in scenes:
        if scene["start"] <= seconds < scene["end"]:
            return scene
    return scenes[-1]

def main():
    p = argparse.ArgumentParser(description="Anime Video Factory")
    p.add_argument("--duration", type=float, default=60)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--output", default="output/anime_short.mp4")
    a = p.parse_args()
    if a.duration <= 0 or a.fps <= 0:
        p.error("duration and fps must be positive")
    if a.width < 240 or a.height < 426 or a.width % 2 or a.height % 2:
        p.error("width and height must be even numbers and at least 240x426")
    try:
        validate_story(STORY, a.duration)
    except (KeyError, TypeError, ValueError) as exc:
        p.error(str(exc))
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    total = round(a.duration*a.fps)
    scenes = STORY["scenes"]
    character = STORY.get("character", {})
    print(f"Rendering {STORY['title']} at {a.width}x{a.height}, {a.fps} FPS")
    # macro_block_size=2 preserves the requested even dimensions (no silent 1088px padding).
    with imageio.get_writer(str(out), fps=a.fps, codec="libx264", quality=8,
                            macro_block_size=2,
                            ffmpeg_params=["-pix_fmt","yuv420p","-movflags","+faststart"]) as writer:
        for n in range(total):
            seconds = n/a.fps
            frame = draw_frame(seconds, a.width, a.height,
                               scene_at(seconds, scenes), character)
            writer.append_data(np.asarray(frame, dtype=np.uint8))
            if n % max(1,a.fps*5) == 0:
                print(f"Progress: {n}/{total} frames ({100*n/total:.1f}%)")
    print(f"Finished: {out.resolve()}")

if __name__ == "__main__":
    main()
