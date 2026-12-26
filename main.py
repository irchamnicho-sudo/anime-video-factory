"""Generate a vertical anime short as an MP4 file."""
import argparse
from pathlib import Path
import imageio.v2 as imageio
import numpy as np
from engine.renderer import draw_frame
from engine.story import STORY

def scene_at(seconds):
    for scene in STORY["scenes"]:
        if scene["start"] <= seconds < scene["end"]: return scene
    return STORY["scenes"][-1]

def main():
    p=argparse.ArgumentParser(description="Anime Video Factory")
    p.add_argument("--duration",type=float,default=60)
    p.add_argument("--fps",type=int,default=30)
    p.add_argument("--width",type=int,default=1080)
    p.add_argument("--height",type=int,default=1920)
    p.add_argument("--output",default="output/anime_short.mp4")
    a=p.parse_args()
    if a.duration<=0 or a.fps<=0: p.error("duration and fps must be positive")
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    total=int(a.duration*a.fps); character=STORY.get("character",{})
    print(f"Rendering {STORY['title']} at {a.width}x{a.height}, {a.fps} FPS")
    with imageio.get_writer(str(out),fps=a.fps,codec="libx264",quality=8,macro_block_size=16,ffmpeg_params=["-pix_fmt","yuv420p","-movflags","+faststart"]) as writer:
        for n in range(total):
            sec=n/a.fps; frame=draw_frame(sec,a.width,a.height,scene_at(sec%60),character)
            writer.append_data(np.asarray(frame))
            if n%a.fps==0: print(f"Progress: {n}/{total} frames ({100*n/total:.1f}%)")
    print(f"Finished: {out.resolve()}")

if __name__=="__main__": main()
