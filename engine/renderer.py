"""Clean, proportional 2D character and parallax background renderer."""
import math
from PIL import Image, ImageDraw, ImageFont

def _font(size, bold=True):
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "Arial.ttf",
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, max(12, int(size)))
        except OSError:
            pass
    return ImageFont.load_default()

def _mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(a[i] * (1-t) + b[i] * t) for i in range(3))

def _line(draw, points, fill, width):
    draw.line(points, fill=fill, width=max(2, int(width)), joint="curve")
    r = max(1, int(width)//2)
    for x, y in (points[0], points[-1]):
        draw.ellipse((x-r, y-r, x+r, y+r), fill=fill)

def _caption(draw, text, w, h):
    if not text:
        return
    f = _font(w * .034)
    max_width = int(w * .84)
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=f, stroke_width=1)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    lines = lines[:2]
    line_h = int(h * .043)
    y = int(h * .91) - line_h * (len(lines)-1)
    for line in lines:
        box = draw.textbbox((0, 0), line, font=f, stroke_width=2)
        tw = box[2] - box[0]
        x = (w-tw)//2
        pad_x, pad_y = int(w*.025), int(h*.009)
        draw.rounded_rectangle((x-pad_x, y-pad_y, x+tw+pad_x, y+line_h-pad_y),
                               radius=int(h*.012), fill=(12,18,30,150))
        draw.text((x, y), line, font=f, fill=(255,255,255),
                  stroke_width=max(2, int(w*.002)), stroke_fill=(25,30,42))
        y += line_h

def _background(im, t, scene):
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    sky = scene.get("sky", (118, 177, 225))
    ground = scene.get("ground", (94, 151, 102))
    # Smooth vertical sky gradient.
    for y in range(0, int(h*.64), 4):
        q = y / (h*.64)
        c = _mix(sky, (244, 205, 169), q*.62)
        d.rectangle((0, y, w, y+4), fill=c+(255,))
    # Sun and drifting clouds.
    sun_x, sun_y, sun_r = int(w*.78), int(h*.18), int(w*.064)
    d.ellipse((sun_x-sun_r, sun_y-sun_r, sun_x+sun_r, sun_y+sun_r),
              fill=(255, 230, 177, 255))
    for j in range(3):
        x = int(((j*.42 + t*.012) % 1.35 - .15) * w)
        y = int(h*(.13 + .055*(j%2)))
        r = int(w*.035)
        for dx, dy, scale in [(-1,0,1), (0,-.25,1.2), (1,0,.9)]:
            rr = int(r*scale)
            d.ellipse((x+dx*r-rr, y+dy*r-rr, x+dx*r+rr, y+dy*r+rr),
                      fill=(255,255,255,95))
    # Distant layered hills.
    horizon = int(h*.61)
    d.ellipse((-int(w*.28), int(h*.39), int(w*.63), int(h*.76)),
              fill=(117, 157, 151, 255))
    d.ellipse((int(w*.28), int(h*.37), int(w*1.3), int(h*.76)),
              fill=(84, 135, 126, 255))
    d.rectangle((0, horizon, w, h), fill=ground+(255,))
    # Road narrows toward the horizon.
    road_top, road_bottom = int(h*.62), h
    road_shift = int(math.sin(t*.12)*w*.012)
    d.polygon([(int(w*.43)+road_shift, road_top),
               (int(w*.57)+road_shift, road_top),
               (int(w*.94), road_bottom),
               (int(w*.06), road_bottom)], fill=(190, 171, 143, 255))
    d.line((int(w*.5)+road_shift, road_top, int(w*.5), h),
           fill=(231, 215, 187, 150), width=max(2, int(w*.004)))
    # Repeating trees create clear parallax motion.
    spacing = int(w*.27)
    offset = int((t*w*.055) % spacing)
    for i in range(-2, 7):
        x = i*spacing - offset
        base = int(h*.69)
        trunk_w, trunk_h = int(w*.018), int(h*.075)
        d.rectangle((x-trunk_w//2, base-trunk_h, x+trunk_w//2, base),
                    fill=(91, 66, 51, 255))
        for ox, oy, r in [(-.035,-.13,.052),(0,-.18,.067),(.04,-.13,.052)]:
            rr = int(w*r)
            cx, cy = x+int(w*ox), base+int(h*oy)
            d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr), fill=(47,111,78,255))
    # A village house appears in the opening scene.
    if scene.get("place") in ("village", "fields"):
        hx, hy = int(w*.12), int(h*.57)
        hw, hh = int(w*.18), int(h*.13)
        d.rectangle((hx,hy-hh,hx+hw,hy), fill=(231,205,166,255))
        d.polygon([(hx-int(w*.02),hy-hh),(hx+hw//2,hy-hh-int(h*.075)),
                   (hx+hw+int(w*.02),hy-hh)], fill=(119,66,59,255))
        d.rectangle((hx+int(hw*.42),hy-int(hh*.56),hx+int(hw*.62),hy),
                    fill=(104,74,60,255))

def _character(draw, t, w, h, character):
    # Character proportions are anchored to a single hip/torso skeleton.
    cx, floor = int(w*.50), int(h*.835)
    phase = t * math.tau * 1.35
    stride = math.sin(phase)
    bob = abs(math.sin(phase*2)) * h*.004
    skin = (247, 194, 158, 255)
    outline = (57, 43, 49, 255)
    hair = (31, 27, 38, 255)
    jacket = (43, 67, 111, 255)
    pants = (39, 45, 64, 255)
    shoe = (35, 32, 42, 255)
    # Skeleton landmarks: head bottom meets neck; neck meets jacket.
    head_r = int(w*.071)
    head_cy = int(h*.505 - bob)
    head_bottom = head_cy + head_r
    shoulder_y = int(h*.585 - bob)
    hip_y = int(h*.785 - bob)
    neck_w = int(w*.038)
    draw.rectangle((cx-neck_w//2, head_bottom-int(h*.003),
                    cx+neck_w//2, shoulder_y+int(h*.018)), fill=skin)
    # Legs are drawn behind the jacket, with knees and ankles following the walk.
    leg_w = max(9, int(w*.026))
    hip_x = cx
    for side in (-1, 1):
        swing = stride * side
        hip = (hip_x + side*int(w*.035), hip_y-int(h*.005))
        knee = (int(cx+side*w*.045+swing*w*.035), int(h*.86))
        ankle = (int(cx+side*w*.065+swing*w*.070), int(h*.925))
        _line(draw, [hip, knee, ankle], pants, leg_w)
        # Shoes point in the direction of travel.
        sx, sy = ankle[0]+int(w*.012), ankle[1]+int(h*.004)
        draw.rounded_rectangle((sx-int(w*.035), sy-int(h*.012),
                                sx+int(w*.035), sy+int(h*.012)),
                               radius=int(w*.012), fill=shoe)
    # Torso overlaps the top of the legs, preventing floating joints.
    torso_left, torso_right = int(cx-w*.078), int(cx+w*.078)
    draw.rounded_rectangle((torso_left, shoulder_y, torso_right, hip_y+int(h*.025)),
                           radius=int(w*.032), fill=jacket,
                           outline=(26,43,75,255), width=max(2,int(w*.003)))
    # Jacket details.
    draw.line((cx, shoulder_y+int(h*.018), cx, hip_y), fill=(174,190,211,220),
              width=max(2,int(w*.003)))
    draw.ellipse((cx-int(w*.008), int(h*.665), cx+int(w*.008), int(h*.681)),
                 fill=(230,207,157,255))
    # Arms swing opposite the legs and attach directly at shoulders.
    arm_w = max(8, int(w*.022))
    for side in (-1, 1):
        arm_phase = math.sin(phase + (math.pi if side == 1 else 0))
        shoulder = (cx+side*int(w*.064), shoulder_y+int(h*.025))
        elbow = (int(cx+side*w*.105), int(h*.68+arm_phase*h*.022))
        hand = (int(cx+side*w*.112), int(h*.755-arm_phase*h*.028))
        _line(draw, [shoulder, elbow], jacket, arm_w)
        _line(draw, [elbow, hand], skin, max(7,arm_w-2))
        draw.ellipse((hand[0]-arm_w//2,hand[1]-arm_w//2,
                      hand[0]+arm_w//2,hand[1]+arm_w//2), fill=skin)
    # Head and ears.
    for side in (-1,1):
        ex = cx+side*int(head_r*.88)
        ey = head_cy+int(head_r*.12)
        draw.ellipse((ex-int(w*.014),ey-int(w*.018),ex+int(w*.014),ey+int(w*.018)),
                     fill=skin, outline=outline, width=max(1,int(w*.0015)))
    draw.ellipse((cx-head_r,head_cy-head_r,cx+head_r,head_cy+head_r),
                 fill=skin, outline=outline, width=max(2,int(w*.002)))
    # Hair cap and soft fringe.
    draw.pieslice((cx-head_r-int(w*.006),head_cy-head_r-int(h*.012),
                   cx+head_r+int(w*.006),head_cy+int(head_r*.45)),
                  180,360,fill=hair)
    draw.polygon([(cx-head_r,head_cy-int(head_r*.25)),
                  (cx-int(head_r*.72),head_cy-head_r-int(h*.018)),
                  (cx-int(head_r*.28),head_cy-int(head_r*.48)),
                  (cx+int(head_r*.08),head_cy-int(head_r*.78)),
                  (cx+int(head_r*.48),head_cy-int(head_r*.40)),
                  (cx+head_r,head_cy-int(head_r*.18)),
                  (cx+int(head_r*.72),head_cy+int(head_r*.10)),
                  (cx+int(head_r*.25),head_cy-int(head_r*.04)),
                  (cx-int(head_r*.18),head_cy+int(head_r*.08)),
                  (cx-int(head_r*.62),head_cy+int(head_r*.02))], fill=hair)
    # Eyes, highlights, brows and smile.
    eye_y = head_cy+int(head_r*.12)
    for side in (-1,1):
        ex = cx+side*int(head_r*.36)
        draw.ellipse((ex-int(w*.009),eye_y-int(h*.009),ex+int(w*.009),eye_y+int(h*.018)),
                     fill=(35,42,57,255))
        draw.ellipse((ex-int(w*.003),eye_y-int(h*.006),ex+int(w*.002),eye_y+int(h*.001)),
                     fill=(255,255,255,255))
        draw.line((ex-int(w*.014),eye_y-int(h*.018),ex+int(w*.010),eye_y-int(h*.020)),
                  fill=outline,width=max(2,int(w*.002)))
    draw.arc((cx-int(w*.018),head_cy+int(h*.025),
              cx+int(w*.018),head_cy+int(h*.052)),5,170,
             fill=(145,73,77,255),width=max(2,int(w*.002)))

def draw_frame(t, width, height, scene, character):
    if width < 240 or height < 426:
        raise ValueError("Frame must be at least 240x426 pixels.")
    im = Image.new("RGBA", (width, height), (20, 28, 40, 255))
    _background(im, t, scene)
    draw = ImageDraw.Draw(im, "RGBA")
    _character(draw, t, width, height, character or {})
    # Gentle lower vignette for subtitle contrast.
    overlay = Image.new("RGBA", (width, height), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for y in range(int(height*.84), height, 4):
        alpha = int(125*(max(0.0, (y-height*.84))/(height*.16))**1.2)
        od.rectangle((0,y,width,y+4), fill=(7,12,24,alpha))
    im = Image.alpha_composite(im, overlay)
    _caption(ImageDraw.Draw(im, "RGBA"), scene.get("caption",""), width, height)
    return im.convert("RGB")
