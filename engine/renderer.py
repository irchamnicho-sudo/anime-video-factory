"""Clean cel-shaded 2D anime renderer with antialiased vector artwork.

This is an original procedural illustration engine, not an AI image generator.
The same model coordinates are used for every frame to keep the character stable.
"""
import math
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor for smooth anime-style outlines
INK = (35, 31, 45, 255)
SKIN = (255, 218, 194, 255)
SKIN_SHADOW = (225, 155, 137, 255)
HAIR = (35, 29, 43, 255)
HAIR_HI = (74, 61, 83, 255)
JACKET = (55, 83, 132, 255)
JACKET_LIGHT = (91, 124, 177, 255)
JACKET_DARK = (34, 52, 91, 255)
PANTS = (48, 57, 82, 255)
WHITE = (255, 255, 255, 255)

def _font(size, bold=True):
    paths = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "Arial.ttf")
    for path in paths:
        try:
            return ImageFont.truetype(path, max(12, int(size)))
        except OSError:
            pass
    return ImageFont.load_default()

def _mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(a[i] * (1-t) + b[i] * t) for i in range(3))

def _bezier(draw, points, fill, width=3):
    pts = []
    for i in range(49):
        t = i / 48
        u = 1-t
        if len(points) == 3:
            p0,p1,p2=points
            x=u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0]
            y=u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]
        else:
            p0,p1,p2,p3=points
            x=u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0]
            y=u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]
        pts.append((int(x),int(y)))
    draw.line(pts, fill=fill, width=max(1,int(width)), joint="curve")

def _poly(draw, pts, fill, outline=INK, width=3):
    draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts+[pts[0]], fill=outline, width=max(1,int(width)), joint="curve")

def _background(im, t, scene):
    w,h=im.size
    d=ImageDraw.Draw(im,"RGBA")
    sky=scene.get("sky",(126,184,226))
    horizon=int(h*.62)
    for y in range(0,horizon,4):
        c=_mix(sky,(255,211,181),y/max(1,horizon))
        d.rectangle((0,y,w,y+4),fill=c+(255,))
    # Sun halo and disc.
    sx,sy=int(w*.79),int(h*.18); r=int(w*.047)
    for k in range(5,0,-1):
        rr=int(r*(1+k*.25))
        d.ellipse((sx-rr,sy-rr,sx+rr,sy+rr),fill=(255,235,191,14))
    d.ellipse((sx-r,sy-r,sx+r,sy+r),fill=(255,235,193,255))
    # Soft clouds with curved, overlapping lobes.
    for i in range(3):
        x=int(((i*.46+t*.003)%1.35-.16)*w); y=int(h*(.16+i*.065))
        col=(255,255,255,190)
        for dx,dy,rr in [(-.025,0,.027),(0,-.012,.033),(.03,0,.026)]:
            rad=int(w*rr)
            d.ellipse((x+int(w*dx)-rad,y+int(h*dy)-rad*.62,
                       x+int(w*dx)+rad,y+int(h*dy)+rad*.62),fill=col)
    # Distant mountains with softened silhouettes.
    d.polygon([(0,h*.58),(w*.13,h*.47),(w*.27,h*.56),(w*.43,h*.43),
               (w*.58,h*.55),(w*.77,h*.45),(w,h*.55),(w,h*.73),(0,h*.73)],
              fill=(126,163,174,255))
    d.polygon([(0,h*.64),(w*.22,h*.55),(w*.39,h*.62),(w*.62,h*.52),
               (w*.82,h*.61),(w,h*.54),(w,h*.78),(0,h*.78)],
              fill=(89,143,124,255))
    ground=scene.get("ground",(105,157,105))
    d.rectangle((0,horizon,w,h),fill=ground+(255,))
    # Curved road converging to the village horizon.
    d.polygon([(w*.455,h*.62),(w*.545,h*.62),(w*.91,h),(w*.09,h)],
              fill=(180,157,132,255))
    d.polygon([(w*.474,h*.625),(w*.526,h*.625),(w*.76,h),(w*.24,h)],
              fill=(205,184,157,255))
    # Crop rows and grasses.
    for i in range(8):
        yy=int(h*(.68+i*.047))
        d.line((0,yy,w*.39,yy+int(h*.014)),fill=(57,117,77,95),width=max(2,int(w*.002)))
        d.line((w*.61,yy+int(h*.014),w,yy),fill=(57,117,77,95),width=max(2,int(w*.002)))
    # Tree clusters at varied scales.
    for i in range(8):
        x=int((i*.155-.04)*w-(t*w*.008)%int(w*.155))
        base=int(h*(.66+(i%2)*.025)); size=int(w*(.055+(i%3)*.012))
        d.rectangle((x-size*.045,base-size*.02,x+size*.045,base+size*.43),fill=(111,76,57,255))
        for ox,oy,rr,col in [
            (-.22,-.20,.34,(43,104,76,255)),(.12,-.34,.42,(53,125,87,255)),
            (.35,-.12,.31,(67,137,91,255)),(-.02,-.48,.31,(71,143,99,255))]:
            cx=x+ox*size; cy=base+oy*size; rad=rr*size
            d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill=col)
    # Village house on left, with perspective details.
    if scene.get("place") in ("village","fields"):
        x,y=int(w*.075),int(h*.645); hw,hh=int(w*.19),int(h*.125)
        d.ellipse((x-w*.018,y-h*.005,x+hw+w*.025,y+h*.02),fill=(35,65,49,75))
        d.rectangle((x,y-hh,x+hw,y),fill=(241,219,186,255),outline=(105,79,69,255),width=max(2,int(w*.0025)))
        d.polygon([(x-w*.02,y-hh),(x+hw*.5,y-hh-h*.075),(x+hw+w*.02,y-hh)],
                  fill=(130,76,68,255),outline=(83,59,58,255))
        d.rectangle((x+hw*.43,y-hh*.54,x+hw*.59,y),fill=(105,72,61,255))
        d.rectangle((x+hw*.12,y-hh*.68,x+hw*.30,y-hh*.40),fill=(132,188,202,255))
        d.line((x+hw*.21,y-hh*.68,x+hw*.21,y-hh*.40),fill=(244,236,211,255),width=max(2,int(w*.002)))

def _character(d,t,w,h,character):
    # Youthful anime silhouette: compact head, narrow shoulders, relaxed limbs.
    cx=w*.50
    phase=t*math.tau*1.15
    bob=math.sin(phase)*h*.002
    swing=math.sin(phase)
    head_cy=h*.365-bob
    hw=w*.158; hh=h*.132
    left,right=cx-hw/2,cx+hw/2
    top,bottom=head_cy-hh/2,head_cy+hh/2
    shoulder=h*.485-bob
    waist=h*.635-bob
    hip=h*.665-bob
    ground=h*.895
    # Ground contact shadow.
    d.ellipse((cx-w*.145,ground-h*.006,cx+w*.145,ground+h*.008),fill=(36,53,46,65))
    # Legs behind jacket with tapered, softly jointed forms.
    for side in (-1,1):
        sx=cx+side*w*.038
        knee=(sx+side*w*.008+swing*side*w*.004,h*.775)
        ankle=(cx+side*w*.045+swing*side*w*.009,h*.865)
        _poly(d,[(sx-w*.031,hip),(sx+w*.031,hip),
                 (knee[0]+w*.026,knee[1]),(ankle[0]+w*.024,ankle[1]),
                 (ankle[0]-w*.024,ankle[1]),(knee[0]-w*.026,knee[1])],
              PANTS,INK,w*.0025)
        _bezier(d,[(sx+side*w*.008,h*.70),(knee[0]+side*w*.012,h*.75),
                   (ankle[0]+side*w*.008,h*.84)],(115,126,150,180),w*.002)
        shoe_x=ankle[0]+side*w*.012
        d.rounded_rectangle((shoe_x-w*.038,ankle[1],shoe_x+w*.038,ground),
                            radius=int(w*.015),fill=(40,39,51,255),outline=INK,width=max(2,int(w*.002)))
        d.line((shoe_x-w*.026,ground-h*.006,shoe_x+w*.03,ground-h*.006),
               fill=(183,166,157,255),width=max(2,int(w*.002)))
    # Neck behind collar, short and centered.
    d.rounded_rectangle((cx-w*.022,bottom-h*.002,cx+w*.022,shoulder+h*.028),
                        radius=int(w*.012),fill=SKIN)
    # Arms attached at shoulder, bent slightly and naturally tapered.
    for side in (-1,1):
        sx=cx+side*w*.086
        elbow=(cx+side*w*.115,h*.585+side*swing*h*.006)
        wrist=(cx+side*w*.119,h*.685-side*swing*h*.008)
        _bezier(d,[(sx,shoulder+h*.025),(elbow[0],elbow[1]-h*.03),
                   (wrist[0],wrist[1])],JACKET_DARK,w*.047)
        _bezier(d,[(sx,shoulder+h*.025),(elbow[0],elbow[1]-h*.03),
                   (wrist[0],wrist[1])],INK,w*.050)
        _bezier(d,[(sx,shoulder+h*.025),(elbow[0],elbow[1]-h*.03),
                   (wrist[0],wrist[1])],JACKET,w*.043)
        d.ellipse((wrist[0]-w*.014,wrist[1]-h*.014,wrist[0]+w*.014,wrist[1]+h*.014),
                  fill=SKIN,outline=SKIN_SHADOW,width=max(2,int(w*.0018)))
        d.rounded_rectangle((wrist[0]-w*.014,wrist[1]-h*.003,
                             wrist[0]+w*.014,wrist[1]+h*.025),
                            radius=int(w*.009),fill=SKIN)
    # Jacket silhouette built from curved contours rather than a box.
    jacket=[(cx-w*.078,shoulder),(cx-w*.108,shoulder+h*.025),
            (cx-w*.093,waist),(cx-w*.078,hip),(cx+w*.078,hip),
            (cx+w*.093,waist),(cx+w*.108,shoulder+h*.025),(cx+w*.078,shoulder)]
    _poly(d,jacket,JACKET,INK,w*.003)
    _bezier(d,[(cx-w*.078,shoulder+h*.04),(cx-w*.09,waist),
               (cx-w*.067,hip-h*.008)],JACKET_LIGHT,w*.008)
    _bezier(d,[(cx+w*.078,shoulder+h*.04),(cx+w*.09,waist),
               (cx+w*.067,hip-h*.008)],JACKET_DARK,w*.008)
    # Collar and inner shirt.
    _poly(d,[(cx-w*.052,shoulder),(cx-w*.018,shoulder+h*.055),
              (cx,shoulder+h*.034),(cx+w*.018,shoulder+h*.055),
              (cx+w*.052,shoulder),(cx,shoulder+h*.085)],
          (226,225,218,255),INK,w*.002)
    d.polygon([(cx-w*.018,shoulder+h*.055),(cx,shoulder+h*.034),
               (cx+w*.018,shoulder+h*.055),(cx,shoulder+h*.105)],
              fill=(242,238,226,255))
    d.line((cx,shoulder+h*.09,cx,hip-h*.018),fill=(206,214,229,255),width=max(2,int(w*.0025)))
    # Face oval and ears.
    for side in (-1,1):
        ex=cx+side*hw*.475; ey=head_cy+h*.006
        d.ellipse((ex-w*.011,ey-h*.016,ex+w*.011,ey+h*.016),
                  fill=SKIN,outline=INK,width=max(2,int(w*.0016)))
    d.ellipse((left,top,right,bottom),fill=SKIN,outline=INK,width=max(3,int(w*.0028)))
    # Soft face shading under jaw.
    d.arc((left+w*.018,top+h*.035,right-w*.018,bottom+h*.004),
          8,172,fill=SKIN_SHADOW,width=max(2,int(w*.002)))
    # Eyes: clear open anime eyes with iris, pupil, highlights and brows.
    eye_y=head_cy+h*.009
    blink=abs(math.sin(t*math.tau*.19))>.998
    for side in (-1,1):
        ex=cx+side*hw*.235; ew=w*.020
        _bezier(d,[(ex-ew*1.25,eye_y-h*.024),(ex,eye_y-h*.041),
                   (ex+ew*1.25,eye_y-h*.024)],INK,w*.0035)
        if blink:
            _bezier(d,[(ex-ew,eye_y),(ex,eye_y+h*.004),(ex+ew,eye_y)],INK,w*.003)
        else:
            d.ellipse((ex-ew,eye_y-h*.019,ex+ew,eye_y+h*.022),
                      fill=WHITE,outline=INK,width=max(2,int(w*.002)))
            d.ellipse((ex-ew*.62,eye_y-h*.010,ex+ew*.62,eye_y+h*.020),
                      fill=(86,119,151,255))
            d.ellipse((ex-ew*.36,eye_y-h*.002,ex+ew*.36,eye_y+h*.020),
                      fill=(30,43,62,255))
            d.ellipse((ex-ew*.31,eye_y-h*.014,ex-ew*.03,eye_y-h*.003),fill=WHITE)
            d.ellipse((ex+ew*.13,eye_y+h*.008,ex+ew*.27,eye_y+h*.015),fill=WHITE)
    # Nose and subtle mouth.
    d.ellipse((cx-w*.002,head_cy+h*.034,cx+w*.003,head_cy+h*.039),fill=SKIN_SHADOW)
    _bezier(d,[(cx-w*.012,head_cy+h*.056),(cx,head_cy+h*.066),
               (cx+w*.012,head_cy+h*.056)],(157,82,91,255),w*.002)
    # Hair cap, layered fringe, and side locks frame the face.
    d.pieslice((left-w*.012,top-h*.035,right+w*.012,head_cy+h*.025),
               180,360,fill=HAIR,outline=INK,width=max(2,int(w*.002)))
    fringe=[
      (left-w*.008,head_cy-h*.005),(left+hw*.06,top+h*.005),
      (cx-hw*.20,top-h*.026),(cx-hw*.03,top+h*.018),
      (cx+hw*.12,top-h*.032),(cx+hw*.24,top+h*.012),
      (right+w*.01,head_cy+h*.002),(cx+hw*.30,head_cy+h*.008),
      (cx+hw*.18,head_cy+h*.018),(cx+hw*.02,head_cy+h*.006),
      (cx-hw*.10,head_cy+h*.022),(cx-hw*.22,head_cy+h*.005)]
    _poly(d,fringe,HAIR,None)
    _bezier(d,[(cx-hw*.28,top+h*.012),(cx-hw*.07,top-h*.018),
               (cx+hw*.15,top-h*.014),(cx+hw*.29,top+h*.008)],
            HAIR_HI,w*.0035)
    _poly(d,[(left+w*.005,head_cy-h*.025),(left-w*.012,head_cy+h*.055),
             (left+hw*.13,head_cy+h*.042),(left+hw*.18,head_cy-h*.01)],
          HAIR,None)
    _poly(d,[(right-w*.005,head_cy-h*.025),(right+w*.012,head_cy+h*.055),
             (right-hw*.13,head_cy+h*.042),(right-hw*.18,head_cy-h*.01)],
          HAIR,None)
    # Hair highlight strands.
    _bezier(d,[(cx-hw*.25,top+h*.018),(cx-hw*.10,top-h*.005),
               (cx+hw*.05,top-h*.012)],(111,92,119,210),w*.002)

def _caption(draw,text,w,h):
    if not text:
        return
    f=_font(w*.029)
    maxw=int(w*.82)
    lines=[]; current=""
    for word in text.split():
        trial=(current+" "+word).strip()
        if draw.textbbox((0,0),trial,font=f,stroke_width=1)[2] <= maxw:
            current=trial
        else:
            if current: lines.append(current)
            current=word
    if current: lines.append(current)
    lines=lines[:2]
    line_h=int(h*.039); y=int(h*.92)-line_h*(len(lines)-1)
    for line in lines:
        box=draw.textbbox((0,0),line,font=f,stroke_width=1)
        tw=box[2]-box[0]; x=(w-tw)//2
        px,py=int(w*.024),int(h*.009)
        draw.rounded_rectangle((x-px,y-py,x+tw+px,y+line_h-py),
                               radius=int(h*.012),fill=(24,29,43,220))
        draw.text((x,y),line,font=f,fill=WHITE,
                  stroke_width=max(1,int(w*.001)),stroke_fill=(24,29,43,255))
        y+=line_h

def draw_frame(t,width,height,scene,character):
    if width<240 or height<426:
        raise ValueError("Frame must be at least 240x426 pixels.")
    W,H=width*S,height*S
    im=Image.new("RGBA",(W,H),(20,28,40,255))
    _background(im,t,scene)
    _character(ImageDraw.Draw(im,"RGBA"),t,W,H,character or {})
    # Warm foreground vignette.
    overlay=Image.new("RGBA",(W,H),(0,0,0,0))
    od=ImageDraw.Draw(overlay)
    for y in range(int(H*.84),H,8):
        q=(y-H*.84)/(H*.16)
        od.rectangle((0,y,W,y+8),fill=(23,25,39,int(38*q*q)))
    im=Image.alpha_composite(im,overlay)
    _caption(ImageDraw.Draw(im,"RGBA"),scene.get("caption",""),W,H)
    return im.convert("RGB").resize((width,height),Image.Resampling.LANCZOS)
