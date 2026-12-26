"""Illustrated anime-style 2D renderer with a consistent character model.

The character is built from layered, proportioned vector-like shapes. The same
landmarks and palette are reused on every frame to preserve visual continuity.
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (42, 34, 48, 255)
SKIN = (255, 211, 184, 255)
SKIN_SHADE = (226, 151, 133, 255)
HAIR = (35, 29, 45, 255)
HAIR_LIGHT = (64, 52, 76, 255)
COAT = (54, 75, 119, 255)
COAT_LIGHT = (83, 111, 158, 255)
COAT_DARK = (31, 49, 83, 255)
PANTS = (48, 54, 77, 255)
SHOES = (35, 34, 47, 255)

def _font(size, bold=True):
    names = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "Arial.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, max(12, int(size)))
        except OSError:
            continue
    return ImageFont.load_default()

def _mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(a[i] * (1-t) + b[i] * t) for i in range(3))

def _curve(draw, points, fill, width=3, steps=24):
    # Smooth cubic Bezier stroke.
    pts = []
    for i in range(steps+1):
        t = i/steps
        u = 1-t
        if len(points) == 3:
            p0, p1, p2 = points
            x = u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0]
            y = u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1]
        else:
            p0, p1, p2, p3 = points
            x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
            y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
        pts.append((int(x), int(y)))
    draw.line(pts, fill=fill, width=max(1,int(width)), joint="curve")

def _gradient(im, top, bottom, stop=.68):
    d = ImageDraw.Draw(im, "RGBA")
    w,h = im.size
    end = int(h*stop)
    for y in range(0,end,3):
        c = _mix(top,bottom,y/max(1,end))
        d.rectangle((0,y,w,y+3),fill=c+(255,))

def _tree(d,x,y,s):
    # Rounded layered foliage with a visible trunk and highlights.
    d.rectangle((x-s*.055,y-s*.08,x+s*.055,y+s*.48),fill=(104,72,55,255))
    for ox,oy,r,c in [
        (-.28,.02,.34,(49,104,78,255)),(.18,-.12,.40,(39,91,70,255)),
        (-.02,-.36,.42,(57,121,87,255)),(.32,.10,.29,(67,132,91,255))
    ]:
        xx,yy=x+ox*s,y+oy*s
        rr=r*s
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=c)
    d.arc((x-s*.34,y-s*.69,x+s*.25,y-s*.06),195,285,
          fill=(117,166,111,180),width=max(2,int(s*.025)))

def _background(im,t,scene):
    w,h=im.size
    d=ImageDraw.Draw(im,"RGBA")
    sky=scene.get("sky",(125,184,226))
    _gradient(im,sky,(244,205,174),.64)
    d=ImageDraw.Draw(im,"RGBA")
    # Soft sun glow and sun disc.
    sx,sy=int(w*.79),int(h*.17); sr=int(w*.052)
    d.ellipse((sx-sr*1.65,sy-sr*1.65,sx+sr*1.65,sy+sr*1.65),fill=(255,236,196,42))
    d.ellipse((sx-sr,sy-sr,sx+sr,sy+sr),fill=(255,231,183,255))
    # Thin, softly layered clouds.
    for i in range(3):
        x=int(((i*.47+t*.004)%1.4-.18)*w); y=int(h*(.16+i*.065)); r=int(w*.026)
        for dx,dy,scale in [(-1,0,1),(0,-.25,1.15),(1,0,.9)]:
            rr=int(r*scale)
            d.ellipse((x+dx*r-rr,y+dy*r-rr,x+dx*r+rr,y+dy*r+rr),fill=(255,255,255,150))
    # Distant blue hills and layered fields.
    d.polygon([(0,h*.58),(w*.16,h*.48),(w*.34,h*.55),(w*.53,h*.45),
               (w*.73,h*.54),(w,h*.46),(w,h*.72),(0,h*.72)],
              fill=(117,157,159,255))
    d.polygon([(0,h*.64),(w*.24,h*.55),(w*.48,h*.63),(w*.72,h*.53),
               (w,h*.61),(w,h*.78),(0,h*.78)],fill=(88,139,120,255))
    ground=scene.get("ground",(100,151,103))
    d.rectangle((0,int(h*.64),w,h),fill=ground+(255,))
    # Curving dirt road with a soft edge.
    d.polygon([(w*.44,h*.63),(w*.56,h*.63),(w*.94,h),(w*.06,h)],
              fill=(190,169,143,255))
    d.polygon([(w*.46,h*.64),(w*.54,h*.64),(w*.79,h),(w*.21,h)],
              fill=(203,184,157,255))
    # Field rows add depth rather than empty flat ground.
    for k in range(5):
        yy=int(h*(.69+k*.065))
        d.line((int(w*.02),yy,int(w*.39),yy+int(h*.018)),fill=(68,125,83,85),width=max(2,int(w*.003)))
        d.line((int(w*.61),yy+int(h*.018),int(w*.98),yy),fill=(68,125,83,85),width=max(2,int(w*.003)))
    # Trees at varied depth and scale.
    for i in range(7):
        x=int((i*.19-.06)*w - (t*w*.012)%int(w*.19))
        y=int(h*(.65+(i%2)*.035))
        _tree(d,x,y,int(w*(.075+(i%3)*.014)))
    # Small village house, placed to one side of the character.
    if scene.get("place") in ("village","fields"):
        x,y=int(w*.105),int(h*.64); hw,hh=int(w*.19),int(h*.13)
        d.ellipse((x-int(w*.025),y-int(h*.012),x+hw+int(w*.025),y+int(h*.018)),fill=(45,76,58,70))
        d.rectangle((x,y-hh,x+hw,y),fill=(236,211,177,255),outline=(121,91,75,255),width=max(2,int(w*.003)))
        d.polygon([(x-int(w*.025),y-hh),(x+hw*.5,y-hh-int(h*.09)),
                   (x+hw+int(w*.025),y-hh)],fill=(119,69,62,255))
        d.rectangle((x+hw*.42,y-hh*.55,x+hw*.61,y),fill=(102,72,60,255))
        d.rectangle((x+hw*.12,y-hh*.72,x+hw*.31,y-hh*.43),fill=(135,185,196,255))

def _character(draw,t,w,h,character):
    # Stable character proportions: head 22%, torso 25%, legs 42% of figure.
    cx=w*.50
    bob=math.sin(t*math.tau*1.35)*h*.0025
    sway=math.sin(t*math.tau*1.35)*w*.006
    head_cy=h*.405-bob
    head_w=w*.166
    head_h=h*.142
    left,right=cx-head_w/2,cx+head_w/2
    top,bottom=head_cy-head_h/2,head_cy+head_h/2
    shoulder=h*.505-bob
    waist=h*.675-bob
    hip=h*.704-bob
    foot=h*.884
    # Ground shadow.
    draw.ellipse((cx-w*.17,h*.875,cx+w*.17,h*.895),fill=(37,58,47,70))
    # Legs behind coat, shaped with tapered silhouettes.
    for side in (-1,1):
        sx=cx+side*w*.043
        knee_x=sx+side*w*.018+math.sin(t*math.tau*1.35+side)*w*.012
        ankle_x=cx+side*w*.052+math.sin(t*math.tau*1.35+side)*w*.018
        draw.polygon([(sx-w*.035,hip),(sx+w*.035,hip),
                      (knee_x+w*.031,h*.795),(ankle_x+w*.026,foot),
                      (ankle_x-w*.026,foot),(knee_x-w*.031,h*.795)],
                     fill=PANTS,outline=INK)
        # Trouser crease.
        draw.line((sx+side*w*.012,h*.73,knee_x+side*w*.01,h*.82),
                  fill=(104,111,133,170),width=max(2,int(w*.003)))
        # Shoes with rounded toe and sole.
        shoe_x=ankle_x+side*w*.012
        draw.rounded_rectangle((shoe_x-w*.043,foot-h*.006,shoe_x+w*.043,foot+h*.018),
                               radius=int(w*.018),fill=SHOES,outline=INK,width=max(2,int(w*.002)))
        draw.line((shoe_x-w*.03,foot+h*.012,shoe_x+w*.035,foot+h*.012),
                  fill=(147,132,129,255),width=max(2,int(w*.002)))
    # Neck tucked behind collar.
    nw=w*.052
    draw.rounded_rectangle((cx-nw/2,bottom-h*.006,cx+nw/2,shoulder+h*.018),
                           radius=int(w*.018),fill=SKIN)
    draw.ellipse((cx-w*.027,shoulder-h*.008,cx+w*.027,shoulder+h*.035),
                 fill=SKIN_SHADE)
    # Arms behind torso; shoulder, elbow and wrist stay connected.
    arm_swing=math.sin(t*math.tau*1.35)
    for side in (-1,1):
        sh=(cx+side*w*.092,shoulder+h*.025)
        el=(cx+side*w*.135, h*.605+arm_swing*side*h*.012)
        wr=(cx+side*w*.143, h*.704-arm_swing*side*h*.014)
        # Jacket sleeve as a tapered polygon.
        draw.polygon([(sh[0]-w*.027,sh[1]-h*.008),(sh[0]+w*.027,sh[1]-h*.008),
                      (el[0]+side*w*.021,el[1]),(el[0]-side*w*.019,el[1]+h*.004)],
                     fill=COAT,outline=INK)
        draw.ellipse((el[0]-w*.021,el[1]-w*.021,el[0]+w*.021,el[1]+w*.021),
                     fill=COAT,outline=INK,width=max(2,int(w*.002)))
        draw.polygon([(el[0]-w*.016,el[1]),(el[0]+w*.018,el[1]),
                      (wr[0]+w*.014,wr[1]),(wr[0]-w*.014,wr[1])],
                     fill=SKIN,outline=SKIN_SHADE)
        draw.ellipse((wr[0]-w*.014,wr[1]-w*.015,wr[0]+w*.014,wr[1]+w*.015),fill=SKIN)
    # Coat silhouette: shoulders, fitted waist, hem; no rectangular torso.
    coat=[(cx-w*.085,shoulder),(cx-w*.12,shoulder+h*.025),
          (cx-w*.105,waist),(cx-w*.088,hip),(cx+w*.088,hip),
          (cx+w*.105,waist),(cx+w*.12,shoulder+h*.025),(cx+w*.085,shoulder)]
    draw.polygon(coat,fill=COAT,outline=INK)
    # Side panels and shaded folds.
    draw.polygon([(cx-w*.085,shoulder+h*.025),(cx-w*.045,shoulder+h*.04),
                  (cx-w*.055,hip),(cx-w*.088,hip)],fill=COAT_DARK)
    draw.polygon([(cx+w*.085,shoulder+h*.025),(cx+w*.045,shoulder+h*.04),
                  (cx+w*.055,hip),(cx+w*.088,hip)],fill=COAT_LIGHT)
    draw.line((cx,shoulder+h*.04,cx,hip-h*.012),fill=(174,190,214,255),width=max(2,int(w*.003)))
    # Collar and zipper.
    draw.polygon([(cx-w*.075,shoulder),(cx-w*.025,shoulder+h*.045),
                  (cx,shoulder+h*.018),(cx+w*.025,shoulder+h*.045),
                  (cx+w*.075,shoulder),(cx,shoulder+h*.075)],
                 fill=(75,99,143,255),outline=COAT_DARK)
    draw.line((cx,shoulder+h*.055,cx,hip-h*.02),fill=(202,211,224,230),width=max(2,int(w*.0025)))
    draw.ellipse((cx-w*.008,shoulder+h*.25,cx+w*.008,shoulder+h*.25+w*.016),
                 fill=(235,205,147,255))
    # Head ears and face.
    for side in (-1,1):
        ex=cx+side*head_w*.47
        ey=head_cy+h*.008
        draw.ellipse((ex-w*.014,ey-h*.018,ex+w*.014,ey+h*.018),
                     fill=SKIN,outline=INK,width=max(2,int(w*.0018)))
    draw.ellipse((left,top,right,bottom),fill=SKIN,outline=INK,width=max(3,int(w*.003)))
    # Cheek blush.
    for side in (-1,1):
        ex=cx+side*head_w*.30
        draw.ellipse((ex-w*.017,head_cy+h*.024,ex+w*.017,head_cy+h*.039),
                     fill=(242,151,151,95))
    # Eyes are larger, layered and aligned.
    eye_y=head_cy+h*.012
    blink=abs(math.sin(t*math.tau*.22))>.992
    for side in (-1,1):
        ex=cx+side*head_w*.225
        ew=w*.023
        if blink:
            _curve(draw,[(ex-ew,eye_y),(ex-ew*.4,eye_y+h*.002),(ex+ew,eye_y)],INK,max(3,int(w*.003)))
        else:
            draw.ellipse((ex-ew,eye_y-h*.023,ex+ew,eye_y+h*.027),fill=(255,255,255,255),outline=INK,width=max(2,int(w*.002)))
            draw.ellipse((ex-ew*.68,eye_y-h*.012,ex+ew*.68,eye_y+h*.023),fill=(57,76,105,255))
            draw.ellipse((ex-ew*.4,eye_y-h*.005,ex+ew*.4,eye_y+h*.023),fill=(24,34,54,255))
            draw.ellipse((ex-ew*.28,eye_y-h*.015,ex-ew*.02,eye_y-h*.003),fill=(255,255,255,255))
        _curve(draw,[(ex-ew*1.15,eye_y-h*.027),(ex,eye_y-h*.038),(ex+ew*1.1,eye_y-h*.025)],INK,max(3,int(w*.003)))
    # Nose and subtle smile.
    draw.ellipse((cx-w*.004,head_cy+h*.035,cx+w*.002,head_cy+h*.041),fill=SKIN_SHADE)
    _curve(draw,[(cx-w*.014,head_cy+h*.057),(cx,head_cy+h*.066),(cx+w*.014,head_cy+h*.057),(cx+w*.018,head_cy+h*.053)],
           (155,76,88,255),max(2,int(w*.002)))
    # Hair cap and layered pointed fringe.
    draw.pieslice((left-w*.012,top-h*.025,right+w*.012,head_cy+h*.045),180,360,fill=HAIR)
    fringe=[(left-w*.008,head_cy-h*.005),(left+head_w*.08,top+h*.02),
            (cx-head_w*.12,top-h*.035),(cx+head_w*.02,top+h*.015),
            (cx+head_w*.27,top-h*.018),(right+w*.012,head_cy+h*.005),
            (cx+head_w*.33,head_cy+h*.012),(cx+head_w*.13,head_cy+h*.003),
            (cx-head_w*.04,head_cy+h*.018),(cx-head_w*.22,head_cy+h*.004)]
    draw.polygon(fringe,fill=HAIR)
    _curve(draw,[(cx-head_w*.28,top+h*.015),(cx-head_w*.08,top-h*.015),
                 (cx+head_w*.12,top-h*.018),(cx+head_w*.30,top+h*.01)],
           HAIR_LIGHT,max(3,int(w*.004)))
    # Side locks frame the jaw.
    draw.polygon([(left+w*.005,head_cy-h*.025),(left-w*.012,head_cy+h*.055),
                  (left+head_w*.12,head_cy+h*.04),(left+head_w*.18,head_cy-h*.01)],fill=HAIR)
    draw.polygon([(right-w*.005,head_cy-h*.025),(right+w*.012,head_cy+h*.055),
                  (right-head_w*.12,head_cy+h*.04),(right-head_w*.18,head_cy-h*.01)],fill=HAIR)

def _caption(draw,text,w,h):
    if not text:
        return
    f=_font(w*.031)
    maxw=int(w*.84)
    words=text.split(); lines=[]; cur=""
    for word in words:
        trial=(cur+" "+word).strip()
        if draw.textbbox((0,0),trial,font=f,stroke_width=1)[2]<=maxw:
            cur=trial
        else:
            if cur: lines.append(cur)
            cur=word
    if cur: lines.append(cur)
    lines=lines[:2]
    lineh=int(h*.041); y=int(h*.925)-lineh*(len(lines)-1)
    for line in lines:
        box=draw.textbbox((0,0),line,font=f,stroke_width=2)
        tw=box[2]-box[0]; x=(w-tw)//2
        px,py=int(w*.025),int(h*.009)
        draw.rounded_rectangle((x-px,y-py,x+tw+px,y+lineh-py),
                               radius=int(h*.012),fill=(17,23,37,205))
        draw.text((x,y),line,font=f,fill=(255,255,255,255),
                  stroke_width=max(2,int(w*.0015)),stroke_fill=(28,33,46,255))
        y+=lineh

def draw_frame(t,width,height,scene,character):
    if width<240 or height<426:
        raise ValueError("Frame must be at least 240x426 pixels.")
    im=Image.new("RGBA",(width,height),(20,28,40,255))
    _background(im,t,scene)
    d=ImageDraw.Draw(im,"RGBA")
    _character(d,t,width,height,character or {})
    # Atmospheric foreground shade, kept subtle.
    overlay=Image.new("RGBA",(width,height),(0,0,0,0))
    od=ImageDraw.Draw(overlay)
    for y in range(int(height*.82),height,4):
        q=max(0.0,(y-height*.82)/(height*.18))
        od.rectangle((0,y,width,y+4),fill=(12,18,30,int(65*q*q)))
    im=Image.alpha_composite(im,overlay)
    _caption(ImageDraw.Draw(im,"RGBA"),scene.get("caption",""),width,height)
    return im.convert("RGB")
