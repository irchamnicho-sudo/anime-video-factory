"""Procedural 2D anime-inspired renderer with an actual walk cycle."""
import math
from PIL import Image, ImageDraw, ImageFont

def font(size):
    for name in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "Arial.ttf"):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default()

def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

def limb(draw,a,b,width,color):
    draw.line((a,b),fill=color,width=width)
    r=width//2
    for x,y in (a,b): draw.ellipse((x-r,y-r,x+r,y+r),fill=color)

def draw_frame(t,width,height,scene,character):
    w,h=width,height; sky=scene.get("sky",(110,170,225)); ground=scene.get("ground",(90,145,95))
    im=Image.new("RGB",(w,h),sky); d=ImageDraw.Draw(im)
    for y in range(h):
        f=y/max(1,h-1); d.line((0,y,w,y),fill=mix(sky,(247,205,166),min(1,f*.75)))
    sx=int(w*(.76-.05*math.sin(t*.08))); sy=int(h*.19); sr=int(w*.075)
    d.ellipse((sx-sr,sy-sr,sx+sr,sy+sr),fill=(255,229,169))
    d.ellipse((-w*.25,h*.42,w*.62,h*.70),fill=(117,157,154))
    d.ellipse((w*.32,h*.39,w*1.25,h*.72),fill=(89,137,128))
    horizon=int(h*.62); d.rectangle((0,horizon,w,h),fill=ground)
    scroll=int((t*w*.10)%(w*.65)); top=int(h*.63)
    d.polygon([(w*.37,top),(w*.63,top),(w*1.08,h),(-w*.08,h)],fill=(177,157,127))
    for i in range(-1,5):
        x=(i*int(w*.34)-scroll)%(int(w*1.5))-int(w*.2); base=int(h*.64)
        d.rectangle((x-int(w*.012),base-int(h*.10),x+int(w*.012),base),fill=(92,77,60))
        d.ellipse((x-int(w*.075),base-int(h*.22),x+int(w*.075),base-int(h*.06)),fill=(54,111,83))
    cx=int(w*.50); floor=int(h*.82); phase=t*2*math.pi*1.65
    stride=math.sin(phase); bounce=abs(math.sin(phase))*h*.009
    hip=int(floor-h*.20-bounce); shoulder=int(floor-h*.36-bounce); head=int(floor-h*.49-bounce)
    skin=(246,194,157); jacket=(36,61,103); hair=(29,27,35); lw=max(7,int(w*.025)); leg=h*.17
    for side in (-1,1):
        swing=stride*side; knee=(int(cx+side*w*.035+swing*w*.045),int(hip+leg*.52))
        ankle=(int(cx+side*w*.055+swing*w*.095),int(floor-h*.015))
        limb(d,(cx+side*int(w*.025),hip),knee,lw,(39,43,57)); limb(d,knee,ankle,lw,(39,43,57))
        d.ellipse((ankle[0]-w*.045,ankle[1]-h*.012,ankle[0]+w*.045,ankle[1]+h*.012),fill=(42,39,48))
    d.rounded_rectangle((cx-w*.075,shoulder,cx+w*.075,hip+int(h*.025)),radius=int(w*.035),fill=jacket)
    d.rectangle((cx-w*.022,shoulder-int(h*.035),cx+w*.022,shoulder+int(h*.015)),fill=skin)
    for side in (-1,1):
        arm=math.sin(phase+(math.pi if side==1 else 0))
        elbow=(int(cx+side*w*.105),int(shoulder+h*.075+arm*h*.018))
        hand=(int(cx+side*w*.12),int(shoulder+h*.15-arm*h*.035))
        limb(d,(cx+side*int(w*.06),shoulder+int(h*.025)),elbow,max(6,lw-2),jacket)
        limb(d,elbow,hand,max(6,lw-3),skin)
    r=int(w*.075)
    d.ellipse((cx-r,head-r,cx+r,head+r),fill=skin,outline=(73,52,49),width=max(2,w//400))
    d.pieslice((cx-r-int(w*.012),head-r-int(h*.015),cx+r+int(w*.012),head+r),180,360,fill=hair)
    d.polygon([(cx-r,head-r//3),(cx-r//2,head-r-int(h*.035)),(cx,head-r//2),(cx+r//2,head-r-int(h*.025)),(cx+r,head-r//3),(cx+r//2,head),(cx,head-r//3),(cx-r//2,head)],fill=hair)
    ey=head+int(h*.012)
    for ex in (-1,1):
        xx=cx+ex*int(w*.027); d.ellipse((xx-w*.008,ey-w*.006,xx+w*.008,ey+w*.014),fill=(35,42,57))
        d.ellipse((xx-w*.003,ey-w*.004,xx+w*.002,ey+w*.002),fill=(255,255,255))
    d.arc((cx-w*.018,head+h*.025,cx+w*.018,head+h*.055),5,170,fill=(130,69,68),width=max(2,w//500))
    overlay=Image.new("RGBA",(w,h),(0,0,0,0)); od=ImageDraw.Draw(overlay)
    for yy in range(int(h*.78),h):
        alpha=int(150*(yy-h*.78)/(h*.22)); od.line((0,yy,w,yy),fill=(7,12,25,alpha))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB"); d=ImageDraw.Draw(im)
    caption=scene.get("caption","")
    if caption:
        f=font(max(18,int(w*.035))); box=d.textbbox((0,0),caption,font=f,stroke_width=1); tw=box[2]-box[0]
        d.text(((w-tw)//2,int(h*.91)),caption,font=f,fill="white",stroke_width=2,stroke_fill=(20,25,38))
    return im
