"""Original pressure-stroke lettering and metalwork for the shrine."""
from math import cos, sin, pi
from random import Random
from PIL import Image, ImageDraw, ImageChops

# Each sample gives x, y and brush width, on a 100-unit square.
HOSHI = [
    [(22,8,1),(29,13,10),(31,37,9),(30,43,3)],
    [(28,13,4),(65,7,6),(72,9,11),(68,32,11),(65,39,4)],
    [(31,24,2),(53,19,7),(59,21,1)],
    [(31,37,5),(65,32,7)],
    [(31,44,3),(30,49,11),(20,64,6),(9,72,1)],
    [(26,58,3),(69,51,7),(78,51,9),(83,53,1)],
    [(44,39,1),(51,44,12),(49,84,9)],
    [(24,72,1),(31,73,7),(64,67,8),(72,69,1)],
    [(4,88,1),(14,91,9),(58,85,6),(84,84,10),(96,88,2)]
]
ROOF = [
    [(43,3,1),(53,9,12),(53,17,4)],
    [(16,18,2),(15,29,10),(9,37,10),(7,38,1)],
    [(17,25,4),(79,18,6),(88,22,13),(75,34,1)]
]
MAMORI = ROOF + [
    [(6,51,1),(15,54,9),(75,45,6),(87,45,10),(95,49,1)],
    [(54,30,1),(63,35,12),(64,84,10),(61,90,12),(43,78,1)],
    [(23,62,1),(36,69,11),(38,75,5)]
]
MIYA = ROOF + [
    [(27,35,1),(33,39,10),(36,56,7)],
    [(32,38,4),(63,33,6),(69,36,10),(63,51,9)],
    [(36,54,5),(65,49,7)],
    [(48,55,9),(39,67,1)],
    [(21,67,1),(27,72,11),(30,94,8)],
    [(27,71,4),(70,64,6),(77,67,12),(71,87,11)],
    [(30,91,6),(69,86,8),(77,89,1)]
]


def tablet(daylight, aged=False, size_px=(66,128)):
    s = 10
    size = (72*s, 142*s)
    panel = Image.new('RGBA', size)
    p = ImageDraw.Draw(panel)
    # Clipped corners, recessed face and nested bronze mouldings.
    def rim(m, cut, color):
        a,b,c,d = m, m+cut, 72-m, 142-m
        xy = [(a,b),(b,a),(c-cut,a),(c,b),(c,d-cut),(c-cut,d),(b,d),(a,d-cut)]
        p.polygon([(round(x*s),round(y*s)) for x,y in xy],color)
    for m,cut,col in [
        (0,8,'#04060b'),(1,8,'#352925'),(1.8,8,'#110f12'),
        (4,7,'#695039'),(5.1,7,'#231817'),(7,6,'#080b11'),
        (9,5,'#463427'),(9.6,5,'#0e0d11')
    ]:
        rim(m,cut,col)
    for x in (9,63):
        for y in (10,132):
            p.regular_polygon(((x*s,y*s),3.8*s),4,45,'#7e603d')
            p.circle((x*s,y*s),1.6*s,'#281e19')
            p.circle((x*s,(y-.4)*s),.85*s,'#b8935c')
    ink = Image.new('L',size)
    brush = ImageDraw.Draw(ink)
    for glyph,top in zip((HOSHI,MAMORI,MIYA),(14,54,93)):
        for stroke in glyph:
            for (x,y,w),(a,b,v) in zip(stroke,stroke[1:]):
                for j in range(161):
                    t = j/160
                    cx = (18+.36*(x+t*(a-x)))*s
                    cy = (top+.36*(y+t*(b-y)))*s
                    r = .18*(w+t*(v-w))*s
                    brush.ellipse((cx-r,cy-r*.87,cx+r,cy+r*.87),255)
    # Warm edges catch the light. Break up the gilding at sub-pixel scale.
    foil = Image.new('RGBA',size)
    f = ImageDraw.Draw(foil)
    rng = Random(23)
    for y in range(size[1]):
        k = .77+.27*daylight+.14*sin(y/64)+rng.uniform(-.09,.09)
        f.line((0,y,size[0],y),tuple(round(k*i) for i in (180,143,91)))
    panel.paste((2,3,6,255),(0,0,*size),ImageChops.offset(ink,5,12))
    panel.paste(foil,(0,0),ink)
    lip = ImageChops.subtract(ink,ImageChops.offset(ink,3,5))
    panel.paste((218,184,122,255),(0,0,*size),lip)
    if aged:
        panel = patina(panel,daylight,41)
    return panel.resize(size_px,Image.Resampling.LANCZOS)


def crest(daylight=0, aged=False, size_px=(24,22)):
    """An eight-point star surrounding an open diamond."""
    img = Image.new('RGBA',(400,400))
    p = ImageDraw.Draw(img)
    # Openwork bronze lets the timber beneath show between the rays.
    p.circle((200,200),188,outline='#876443',width=18)
    for i in range(8):
        a = i*pi/4
        def point(r,u=0):
            return 200+r*cos(a)-u*sin(a),200+r*sin(a)+u*cos(a)
        tip = point(152 if i%2==0 else 107)
        p.polygon([point(32),point(55,-20),tip], '#b18a54')
        p.polygon([point(32),point(55,20),tip], '#765532')
    if aged:
        img = patina(img,daylight,9)
    return img.resize(size_px,Image.Resampling.LANCZOS)


def patina(metal, daylight, seed):
    """Pitted leaf, vertical rain marks and the shadow of the timber above."""
    rng = Random(seed)
    w,h = metal.size
    def mottling(x,y):
        return Image.frombytes("L",(x,y),rng.randbytes(x*y)).resize(
            (w,h),Image.Resampling.BICUBIC)
    pits = Image.blend(mottling(w//23,h//23),mottling(w//7,h//7),.42)
    rain = mottling(w//12,5)
    loss = Image.blend(pits,rain,.21).point(lambda v: max(0,min(243,(v-144)*4)))
    oxidized = Image.new("RGB",(w,h),(38,32,29))
    # Lacquer stays dark where the gilt has worn away.
    face = metal.convert("RGB")
    worn = Image.composite(ImageChops.darker(face,oxidized),face,loss)
    shade = Image.new("L",(1,h))
    shade.putdata([round((.54+.25*daylight)*255*(.62+.38*min(1,y/(h*.31))))
                   for y in range(h)])
    ambient = Image.new("RGB",(w,h),(6,9,15))
    finish = Image.composite(worn,ambient,shade.resize((w,h)))
    # A little reflected amber on the raised metal, strongest at night.
    # Leave the deep lacquer untouched. The scene grade cools this later.
    red,green,blue = finish.split()
    warm = 1 - .68*daylight
    red = red.point(lambda v: min(255,v+max(0,v-16)*(.42+.64*warm)))
    green = green.point(lambda v: min(255,v+max(0,v-14)*.26*warm))
    blue = blue.point(lambda v: v-max(0,v-15)*.58)
    finish = Image.merge("RGB",(red,green,blue))
    finish.putalpha(metal.getchannel("A"))
    return finish
