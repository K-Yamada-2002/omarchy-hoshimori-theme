"""Composite a calculated sky over the registered Kasane plates."""
import json
from math import asin, atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from ephemeris import smooth
from attendant import draw_attendant, draw_cat
from precinct import garden, atmosphere, meteors, summer_clouds

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PLATES = ROOT / "lake"
WIDTH, HEIGHT = 1920, 1080
SIZE = WIDTH, HEIGHT
SCALE = 2  # supersample the sky only
SW, SH = WIDTH * SCALE, 710 * SCALE


def backdrop(sky, plates=PLATES):
    def load(name):
        with Image.open(next(plates.glob(f"*-{name}.jpg"))) as plate:
            return plate.convert("RGB")

    early, late, fraction = sky.blend()
    if fraction == 0:
        return load(early)
    if fraction == 1:
        return load(late)
    return Image.blend(load(early), load(late), fraction)


def sky_mask(directory=DATA):
    with Image.open(directory / "sky-mask.png") as image:
        return image.filter(ImageFilter.GaussianBlur(0.85))


def point(sky, pos):
    x, y = sky.project(pos)
    return round(SW * x), round(HEIGHT * SCALE * y)


def catalog(name):
    return json.loads((DATA / name).read_text())["features"]


def star_chart(layer, sky, strength):
    pen = ImageDraw.Draw(layer)
    # Rank 1 and 2 form a legible chart without filling the sky with lines.
    for group in catalog("constellations.lines.json"):
        rank = int(group["properties"]["rank"])
        if rank > 2:
            continue
        for line in group["geometry"]["coordinates"]:
            prev = None
            for coords in line:
                pos = sky.star(*coords)
                xy = point(sky, pos)
                if pos.alt > 0 and prev and hypot(xy[0]-prev[0], xy[1]-prev[1]) < SW * 0.23:
                    alpha = (63 if rank == 1 else 30) * strength * smooth(0, 10, pos.alt)
                    pen.line((prev, xy), (173, 196, 202, round(alpha)), SCALE)
                prev = xy if pos.alt > 0 else None

    for star in catalog("stars.6.json"):
        pos = sky.star(*star["geometry"]["coordinates"])
        if pos.alt <= 0:
            continue
        x, y = point(sky, pos)
        if not (0 <= x < SW and 0 <= y < SH):
            continue
        magnitude = star["properties"]["mag"]
        bv = float(star["properties"]["bv"] or 0.35)
        rgb = (255, 214, 169) if bv > 0.9 else (209, 239, 255) if bv < 0.3 else (249, 248, 245)
        brightness = min(1, (6.5 - magnitude) / 5.5)
        alpha = round((58 + 166 * brightness) * strength * smooth(0, 8, pos.alt))
        radius = (0.32 + 1.32 * brightness**2.3) * SCALE
        pen.circle((x, y), radius, (*rgb, alpha))


def glow(layer, xy, radius, color, amount):
    """Radial light falloff, clipped with the rest of the sky."""
    radius = round(radius)
    gradient = Image.radial_gradient("L").point(
        [round(255 * amount * max(0, 1-i/255)**3) for i in range(256)]
    )
    disc = Image.new("RGBA", (2 * radius, 2 * radius), color)
    disc.putalpha(gradient.resize(disc.size, Image.Resampling.BILINEAR))
    layer.alpha_composite(disc, (xy[0] - radius, xy[1] - radius))


def sun(layer, haze, sky):
    if sky.sun.alt < 0:
        return
    xy = point(sky, sky.sun)
    r = 34 * SCALE
    amount = smooth(0, 1.5, sky.sun.alt)
    glow(haze, xy, 10*r, (255, 195, 111), 0.18 * amount)
    glow(haze, xy, 4*r, (255, 233, 193), 0.18 * amount)
    ImageDraw.Draw(layer).circle(xy, r, (244, 228, 198, round(255 * amount)))


def moon(layer, haze, sky):
    if sky.moon.alt <= 0 or sky.sun.alt >= 2 or sky.phase < 0.002:
        return
    x, y = point(sky, sky.moon)
    r = 28 * SCALE
    amount = smooth(0, 2, sky.moon.alt) * (1 - smooth(-7, 2, sky.sun.alt))
    glow(haze, (x, y), 7*r, (126, 207, 255), amount * (0.07 + 0.14 * sky.phase))
    glow(haze, (x, y), 3*r, (194, 234, 255), amount * (0.06 + 0.16 * sky.phase))
    # Orthographic near side. The dot product with sunlight gives a curved
    # terminator with the illuminated limb oriented toward the local Sun.
    with Image.open(DATA / "lroc_color_2k.jpg") as atlas:
        terrain = atlas.convert("L")
    pixels = terrain.load()
    lx, ly, lz = sky.light()
    disk = Image.new("RGBA", (2*r+1, 2*r+1))
    out = disk.load()
    for j in range(-r, r+1):
        for i in range(-r, r+1):
            u, v = i/r, j/r
            if u*u + v*v > 1:
                continue
            z = sqrt(max(0, 1 - u*u - v*v))
            direct = lx*u + ly*v + lz*z
            lon = int((0.5 + atan2(u, z)/(2*pi)) * (terrain.width-1))
            lat = int((0.5 + asin(v)/pi) * (terrain.height-1))
            albedo = pixels[lon, lat] / 175
            lit = albedo * (0.68 + 0.32 * max(0, direct)**0.35) * smooth(-0.015, 0.015, direct)
            rgb = (int(18+215*lit), int(31+197*lit), int(43+176*lit))
            out[i+r, j+r] = (*rgb, round(amount * 255))
    layer.alpha_composite(disk, (x-r, y-r))


def reflection(frame, sky):
    """Light the existing wave crests in the direction of the visible disc."""
    if sky.sun.alt > 0:
        pos, tint = sky.sun, (255, 239, 175)
        amount = smooth(0, 1.5, pos.alt) * 0.71
    elif sky.moon.alt > 0 and sky.phase >= 0.002:
        pos, tint = sky.moon, (172, 228, 255)
        amount = smooth(0, 2, pos.alt) * smooth(-2, -9, sky.sun.alt) * sqrt(sky.phase)
    else:
        return
    x, y = sky.project(pos)
    amount *= smooth(0.08, 0.23, min(x, 1-x))
    # The gate and its own bright reflections interrupt the path on water.
    offset = abs(x - 1280 / WIDTH)
    amount *= smooth(0.014, 0.046, abs(offset - 128 / WIDTH))
    if offset < 0.115:
        amount *= smooth(0.49, 0.41, y)
    amount *= smooth(0.23, 0.32, x) * smooth(0.86, 0.77, x)
    if amount < 0.01:
        return
    water = frame.crop((0, 838, WIDTH, HEIGHT))
    luma = water.convert("L")
    crests = ImageChops.subtract(luma, luma.filter(ImageFilter.GaussianBlur(2)))
    crests = crests.point([round(min(255, 12 + v * 12) * amount) for v in range(256)])
    column = Image.new("L", (WIDTH, 1))
    column.putdata([round(255 / (1 + ((i - x * WIDTH) / 29)**2)) for i in range(WIDTH)])
    sheen = ImageChops.multiply(crests, column.resize(water.size))
    lit = ImageChops.screen(water, ImageOps.colorize(sheen, "black", tint))
    # Fade toward the shore so the streaks dissolve into the mist.
    fade = Image.linear_gradient("L").point([round(255*smooth(0,54,i)) for i in range(256)])
    surface = fade.resize(water.size)
    # Keep highlights off the two rocky banks and the base of the torii.
    shore = ImageDraw.Draw(surface)
    shore.polygon([(0,0),(160,0),(615,242),(0,242)],0)
    shore.polygon([(1920,0),(1920,242),(1530,242),(1810,0)],0)
    for post in (1152,1408):
        shore.rectangle((post-17,0,post+17,20),0)
    frame.paste(lit, (0, 838), surface.filter(ImageFilter.GaussianBlur(3)))


def render(sky, scene="lake", *, attendant=True, weather="seasonal", state=(), empty_scene=None):
    if scene not in ("lake", "courtyard"):
        raise ValueError("Set scene to 'lake' or 'courtyard'.")
    courtyard = scene == "courtyard"
    frame = backdrop(sky, ROOT / "courtyard" if courtyard else PLATES)
    if courtyard:
        garden(frame,sky,weather,state)
    else:
        reflection(frame, sky)
    layer = Image.new("RGBA", (SW, SH))
    darkness = 1 - smooth(-13, -3, sky.sun.alt)
    if darkness > 0:
        star_chart(layer, sky, darkness)
    if courtyard:
        summer_clouds(layer,sky,SCALE,weather)
        meteors(ImageDraw.Draw(layer),sky,SCALE)
    haze = Image.new("RGBA", layer.size)
    sun(layer, haze, sky)
    moon(layer, haze, sky)
    mask = sky_mask(ROOT / "courtyard" if courtyard else DATA)
    if courtyard:
        # Soft light through the haze behind the gate.
        mask = mask.point(lambda value: round(value * {"rain":.09,"fog":.08,"snow":.13,"cloud":.24,"clear":.84}.get(weather,.69)))
    if haze.getbbox():
        # A soft penumbra for bloom, but hard occlusion for celestial bodies.
        small = mask.resize((SW // 16, SH // 16))
        small.paste(0, (0, small.height - 2, small.width, small.height))
        soft = small.filter(ImageFilter.GaussianBlur(5))
        fade = Image.linear_gradient("L").point([round(255 * smooth(255, 226, i)) for i in range(256)])
        soft = ImageChops.multiply(soft, fade.resize(soft.size)).resize(layer.size)
        haze.putalpha(ImageChops.multiply(haze.getchannel("A"), soft))
        haze = haze.resize((WIDTH, SH // SCALE), Image.Resampling.BILINEAR)
        frame.paste(haze, (0, 0), haze)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    overlay = layer.resize((WIDTH, SH // SCALE), Image.Resampling.LANCZOS)
    frame.paste(overlay, (0, 0), overlay)
    if courtyard:
        if empty_scene is not None:
            empty_scene.paste(frame)
            atmosphere(empty_scene,sky,weather,state)
        draw_cat(frame,sky,weather)
        if attendant:
            draw_attendant(frame,sky,weather)
        atmosphere(frame,sky,weather,state)
    return frame
