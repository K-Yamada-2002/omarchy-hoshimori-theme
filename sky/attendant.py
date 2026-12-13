"""Light and place a single attendant after blending the courtyard plates."""
from pathlib import Path
from random import Random
from ritual import activity, festival

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

ASSETS = Path(__file__).resolve().parent / "courtyard"


def placement(sky):
    """Phase, foot position and figure height in 1920 x 1080 scene coordinates."""
    if sky.sun.alt < -6:
        return "night", 1086, 1007, 305
    if sky.sun.alt >= 15:
        return "day", 804, 968, 226
    if sky.rising:
        return "dawn", 1126, 942, 201
    return "dusk", 1508, 980, 265


def light(figure, sun, pose):
    # The white sleeves pick up the same cool ambient light as the stone.
    # Darken the hem near the paving; keep some warmth along the hall side.
    size = figure.size
    alpha = figure.getchannel("A")
    cloth = figure.convert("RGB")
    cool = ImageOps.colorize(cloth.convert("L"), (4, 7, 12), (165, 192, 216))
    cloth = Image.blend(cloth, cool, .29)
    cloth = cloth.point([round(i * (k + .19 * sun))
                         for k in (.42, .42, .47) for i in range(256)])
    floor = Image.linear_gradient("L").point(lambda v: 72 * (v / 255) ** 2)
    cloth.paste((9, 6, 12), (0, 0, *size), floor.resize(size))
    cloth = Image.blend(cloth, Image.new("RGB", size, (38, 52, 66)), .07 + .21 * sun)
    rim = ImageChops.subtract(alpha, ImageChops.offset(alpha, 1, 1))
    rim = rim.filter(ImageFilter.GaussianBlur(.65)).point(lambda v: v * (.23 - .12 * sun))
    cloth.paste((180, 92, 53), (0, 0, *size), rim)

    # Relative to the original artwork, before mirroring for the left side.
    points = ((.408, .134), (.419, .115)) if pose=="sweep" else ((.38, .117), (.408, .112))
    if pose not in ("sweep","gaze"):
        cloth.putalpha(alpha)
        return cloth
    diode = Image.new("RGB", size)
    ImageDraw.Draw(diode).line([(round(u*size[0]), round(v*size[1])) for u, v in points],
                               (round(149 - 35*sun), 10, 22))
    cloth = ImageChops.screen(cloth, ImageChops.screen(diode, diode.filter(ImageFilter.GaussianBlur(1.6))))
    grain = Image.frombytes("L", size, Random(83).randbytes(size[0]*size[1]))
    grain = grain.point(lambda i: 128 + (i - 127)*.032)
    cloth = ImageChops.add(cloth, grain.convert("RGB"), offset=-128)
    cloth.putalpha(alpha)
    return cloth


# Atlas coordinates, relative height and foot anchor.
POSES = {
    "bow": ((105,3,355,417), .91,.41),
    "pet": ((430,85,815,410), .58,.54),
    "umbrella": ((920,0,1185,415), 1.07,.37),
    "lamp": ((75,421,385,835), .94,.49),
    "winter": ((475,416,775,835), 1,.43),
    "ear": ((932,420,1209,835), 1,.34),
    "spring": ((36,887,416,1241), .59,.50),
    "summer": ((448,847,824,1245), .62,.42),
}


def arrangement(sky, weather="seasonal"):
    phase, x, y, h = placement(sky)
    pose = activity(sky, phase, weather)
    # Keep a clear gap between the wide sleeves and the right kadomatsu,
    # and between the open umbrella and the sheltered cat.
    if phase == "dusk" and (festival(sky.when.date()) == "newyear" or weather in ("rain", "snow")):
        x = 814
    if pose in ("pet","summer"):
        x,y,h = 1515,809,166
    if pose in POSES:
        h = round(h*POSES[pose][1])
    return pose,x,y,h


def draw_attendant(frame, sky, weather="seasonal"):
    pose,x,y,h = arrangement(sky,weather)
    if pose == "rest":
        return
    sweeping = pose == "sweep"
    seated = pose in ("pet","summer")
    early, late, blend = sky.blend()
    levels = {"night": 0, "day": 1, "dawn": .54, "dusk": .34}
    sun = levels[early]*(1-blend) + levels[late]*blend
    if pose in POSES:
        box, _, anchor = POSES[pose]
        with Image.open(ASSETS/"rituals.png") as sheet:
            sprite = sheet.crop(box)
    else:
        anchor = .49 if sweeping else .372
        with Image.open(ASSETS/f"miko-{pose}.png") as source:
            sprite = source.copy()
    w = round(h*sprite.width/sprite.height)
    figure = light(sprite.resize((w, h), Image.Resampling.LANCZOS), sun, pose)
    if pose == "lamp":
        # Paper lantern light falls on the near sleeve and the fingers.
        glow = Image.new("RGB",figure.size)
        cx,cy = round(.13*w),round(.43*h)
        r = round(h*.083)
        ImageDraw.Draw(glow).ellipse((cx-r,cy-r,cx+r,cy+r),(159,66,14))
        lit = ImageChops.screen(figure.convert("RGB"),glow.filter(ImageFilter.GaussianBlur(r*.82)))
        lit.putalpha(figure.getchannel("A"))
        figure = lit
    if x < 960:
        figure = ImageOps.mirror(figure)
        anchor = 1 - anchor
    left = x - round(w*anchor)
    # Local soft shadow plus contact shadows under both sandals and broom.
    shadow = Image.new("L", (2*w, 48))
    ink = ImageDraw.Draw(shadow)
    ink.ellipse((w*.64, 18 if seated else 12, w*1.42, 29 if seated else 37), 104)
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    ink = ImageDraw.Draw(shadow)
    contacts = ((.36, .983, .07), (.62, .97, .06), (.16, .99, .13)) if sweeping else (
        (.33, .99, .09), (.44, .978, .055))
    if pose in POSES:
        contacts = ((POSES[pose][2], .986, .28 if pose in ("summer","spring","pet") else .14),)
    for u, v, width in contacts:
        cx = w + left - x + w*(1-u if x < 960 else u)
        cy = 24 - h*(1-v)
        ink.ellipse((cx-w*width, cy-2, cx+w*width, cy+3), 210)
    frame.paste((2, 3, 8), (x-w, y-24, x+w, y+24), shadow.filter(ImageFilter.GaussianBlur(1.6)))

    # Distort the reflected silhouette, leaving the seams between slabs dark.
    if seated:
        frame.paste(figure, (left,y-h), figure)
        return
    wet = ImageOps.flip(figure).convert("RGBa").filter(ImageFilter.GaussianBlur(1.65)).convert("RGBA")
    rng = Random(708)
    start = y - round(h*.024)
    for j in range(min(h, frame.height-start)):
        if start+j in (914, 967, 1048, 1049):
            continue
        row = wet.crop((0, j, w, j+1))
        opacity = rng.uniform(.07, .46)*(1-j/h)**1.5
        shift = round(rng.gauss(0, 1+j*.05))
        frame.paste(row, (left+shift, start+j), row.getchannel("A").point(lambda v: v*opacity))
    frame.paste(figure, (left, y-h), figure)

def draw_cat(frame, sky, weather):
    phase, x, y, h = placement(sky)
    pose = activity(sky,phase,weather)
    if pose == "pet":
        return
    asleep = pose == "rest" or (phase == "day" and sky.when.day % 2 == 0)
    sheltered = weather in ("rain","snow") or pose == "rest"
    if sheltered:
        x,y,h = 1521,807,27 if asleep else 43
    elif asleep:
        x,y,h = 860,785,23
    elif phase == "dusk":
        x,y,h = 1074,901,53
    else:
        x += 102 if x < 960 else -107
        h = round(h*.255)
    with Image.open(ASSETS/"cats.png") as sheet:
        box = (905,325,1685,834) if asleep else (110,0,649,844)
        sprite = sheet.crop(box)
    w = round(h*sprite.width/sprite.height)
    cat = sprite.resize((w,h),Image.Resampling.LANCZOS)
    if not sheltered and x < arrangement(sky,weather)[1]:
        cat = ImageOps.mirror(cat)
    rgb = cat.convert("RGB").point(lambda i: round(i*(.67 if phase=="day" else .55)))
    shadow = Image.new("L",(w,12))
    ImageDraw.Draw(shadow).ellipse((2,1,w-2,9),200)
    frame.paste((3,5,9),(x-w//2,y-6,x-w//2+w,y+6),shadow.filter(ImageFilter.GaussianBlur(2)))
    if y>850:
        wet = ImageOps.flip(cat.getchannel("A")).filter(ImageFilter.GaussianBlur(2.5))
        frame.paste((6,6,14),(x-w//2,y,x-w//2+w,y+h),wet.point(lambda v:v*.44))
    frame.paste(rgb,(x-w//2,y-h),cat.getchannel("A"))
