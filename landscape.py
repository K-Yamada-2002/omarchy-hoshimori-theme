#!/usr/bin/python3
"""Build four aligned ink landscapes and an occlusion matte. No image inputs."""
from math import sin, cos, pi, exp
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent
W, H, S = 1920, 1080, 2
SEA = 774
# zenith, haze, light, middle distance, ink, near water, lacquer, brass
PALETTES = {
    "night": "050913 101f30 455c70 14212f 04070d 07101c 4a211d bd8c63",
    "dawn": "101b2c 42516a bd9683 293343 080e15 111c28 65332c b08362",
    "day": "102130 435e6d b0b5ac 22353f 060e14 0c1a23 70342a b58561",
    "dusk": "0b1020 443746 bc7550 302936 090a11 160f1c 662922 bd8866",
}


def mix(a, b, t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def turbulence(size, grid, seed, falloff=.66):
    """Octaves of filtered value noise. Elongated cells give wind shear."""
    rng = Random(seed)
    x, y = grid
    total = 0
    weight = 1
    result = Image.new("L", size)
    while x <= 2*size[0] and y <= 2*size[1]:
        raw = Image.frombytes("L", (x,y), rng.randbytes(x*y))
        noise = raw.resize(size,Image.Resampling.BICUBIC)
        total += weight
        result = Image.blend(result, noise, weight/total)
        x,y,weight = 2*x,2*y,weight*falloff
    return result


def ramp(field, f):
    return field.point([max(0,min(255,round(f(i)))) for i in range(256)])


def cloudscape(canvas, matte, light, ink, night):
    size = W, SEA
    field = turbulence(size,(5,6),836)
    detail = turbulence(size,(15,28),154)
    clouds = Image.blend(field,detail,.32)
    cover = ramp(clouds,lambda i:(i-109)*5.7)
    # Top-lit mist and shadows along the lower edge of the cloud deck.
    relief = ImageChops.subtract(clouds,clouds.filter(ImageFilter.GaussianBlur(16)),offset=128)
    shade = ramp(relief,lambda i:100+(i-128)*4)
    bank = ImageOps.colorize(shade,ink,light)
    altitude = Image.linear_gradient("L").resize(size)
    transmission = ramp(altitude,lambda i: (70 if night else 154)*(.25+.75*sin(i*pi/255)))
    density = ImageChops.multiply(cover,transmission)
    canvas.paste(bank.resize((W*S,SEA*S)),(0,0),density.resize((W*S,SEA*S)))
    # The sky mask also attenuates stars behind the densest clouds.
    matte.paste(ramp(cover,lambda i:255-i*.41).resize((W*S,SEA*S)),(0,0))


def fog(canvas, y, light, seed, width, alpha):
    size = W, width*2
    mist = turbulence(size,(8,5),seed,.6)
    density = ramp(mist,lambda i:(i-80)*alpha)
    profile = ramp(Image.linear_gradient("L"),lambda i:255*sin(pi*i/255)**2)
    density = ImageChops.multiply(density,profile.resize(size))
    canvas.paste(light,(0,(y-width)*S,W*S,(y+width)*S),
                 density.resize((W*S,2*width*S)))


def halo(img,x,y,r,color,strength):
    brush = ramp(Image.radial_gradient("L"),lambda i:strength*(1-i/255)**3)
    rect = ((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S)
    img.paste(color,rect,brush.resize((2*r*S,2*r*S)))


def draw_scene(name):
    rand = Random(421)
    u = rand.uniform
    top, mid, light, rock, ink, lake, red, brass = (
        tuple(bytes.fromhex(c)) for c in PALETTES[name].split())
    canvas = Image.new("RGB", (W*S, H*S))
    draw = ImageDraw.Draw(canvas, "RGBA")
    matte = Image.new("L", canvas.size, 255)
    mask = ImageDraw.Draw(matte)

    def poly(points, color, solid=True):
        xy = [(round(x*S),round(y*S)) for x,y in points]
        draw.polygon(xy, color)
        if solid:
            mask.polygon(xy, 0)

    def line(points, color, width=1):
        draw.line([(round(x*S),round(y*S)) for x,y in points], color,
                  max(1,round(width*S)), joint="curve")

    def box(x,y,w,h,c):
        poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c)

    def gradient(start, end, a, b):
        for i in range(start*S,end*S):
            draw.line((0,i,W*S,i),mix(a,b,(i/S-start)/(end-start)))

    gradient(0,435,top,mid)
    gradient(435,710,mid,light)
    gradient(710,SEA,light,mid)
    night = name == "night"
    cloudscape(canvas,matte,light,ink,night)
    terrain = Random(416)
    striations = turbulence((W+320,310),(39,4),935,.79)

    def cedar(x,y,h,c):
        width = h*u(.085,.2)
        line([(x,y),(x,y-h)],c,h*.023)
        for j in range(1,14):
            t = j/15
            v = y-h*(1-t)
            for sign in [-1,1]:
                r = width*sign*t**.74*u(.54,1.25)
                poly([(x,v-h*.13),(x+r*.61,v),(x+r,v+h*.045),
                      (x+r*.44,v+h*.031),(x,v+h*.082)],c)

    def ridge(knots, amplitude, color, trees=0):
        points = []
        def split(x,y,z,k,a):
            if z-x <= 1:
                points.append((x,y))
                return
            midx = (x+z)//2
            midy = (y+k)/2+u(-a,a)
            split(x,y,midx,midy,a*.63)
            split(midx,midy,z,k,a*.63)
        for (x,y),(z,k) in zip(knots,knots[1:]):
            split(x,y,z,k,amplitude)
        poly(points+[(W,SEA),(0,SEA)],color)
        # Slant the rock grain along the slope. Relief fades into valley fog.
        face = Image.new("L",(W,310))
        ImageDraw.Draw(face).polygon([(x,y-465) for x,y in points]+[(W,310),(0,310)],255)
        slope = terrain.uniform(-.82,.82)
        folds = striations.transform(face.size,Image.Transform.AFFINE,
                                     (1,slope,160-150*slope,0,1,0),fillcolor=128)
        folds = ImageChops.multiply(face,ramp(folds,lambda i: (i-85)*1.18))
        canvas.paste(mix(color,ink,.55),(0,465*S,W*S,775*S),folds.resize((W*S,310*S)))
        if trees:
            for x,y in points[::3]:
                if y < SEA:
                    cedar(x,y+3,trees*u(.29,1),color)
        for y in range(round(min(v for x,v in points)), SEA):
            t = max(0,1-(SEA-y)/106)
            line([(0,y),(W,y)],(*light,round(53*t*t)),1.1)

    ridge([(0,560),(210,590),(502,496),(730,587),(950,646),(1160,583),
           (1410,615),(1660,565),(1920,471)],24,mix(light,rock,.38))
    fog(canvas,621,light,14,79,1.42)
    ridge([(0,533),(356,604),(574,579),(690,625),(845,651),(1120,684),
           (1370,631),(1605,621),(1920,542)],26,mix(light,rock,.6))
    fog(canvas,654,light,77,58,1.55)
    ridge([(0,590),(250,635),(540,688),(860,732),(1130,707),(1540,658),
           (1790,566),(1920,525)],18,mix(light,rock,.84),9)
    fog(canvas,702,light,767,62,1.52)
    ridge([(0,579),(205,620),(464,715),(720,759),(1080,790),(1410,742),
           (1705,675),(1920,610)],18,rock,18)
    # A distant settlement, with faint paired beacons above the mist.
    for x in range(640,1620,3):
        h = rand.expovariate(.08)
        c = mix(light,rock,u(.44,.72))
        box(x,SEA-h,rand.randrange(2,10),h,c)
        if rand.random()<.14:
            line([(x,SEA-h+1),(x+1,SEA-h+1)],brass,1.2)
        for i in range(int(h/3)):
            if terrain.random() < .34:
                dot = mix((255,185,116),(139,202,232),terrain.random())
                line([(x,SEA-3*i),(x+1,SEA-3*i)],(*dot,terrain.randint(40,165)),.75)
    for x,h in [(811,52),(858,82),(865,47),(1458,62)]:
        line([(x,SEA),(x,SEA-h)],rock,.8)
        line([(x,SEA-h),(x+1,SEA-h)],brass,1.6)

    def pagoda(x,y):
        c = mix(ink,rock,.37)
        line([(x,y),(x,y-166)],c,2)
        for i in range(8):
            line([(x-3,y-159+i*3),(x+3,y-159+i*3)],c)
        for i in range(5):
            v,w = y-23-i*22,55-i*4
            box(x-w*.49,v,w*.98,24,c)
            for dx in [-.32,-.19,0,.19,.32]:
                box(x+w*dx,v+5,1.7,5,mix(c,brass,u(.16,.78)))
            for d in [-1,1]:
                poly([(x,v-25),(x+d*w*.37,v-12),(x+d*w*.75,v-5),
                      (x+d*w,v-8),(x+d*w*.83,v),(x,v+4)],c)
    pagoda(485,750)
    ridge([(0,664),(157,692),(390,729),(501,739),(625,785),(1490,801),
           (1710,736),(1920,680)],9,mix(ink,rock,.36),40)

    fog(canvas,750,light,717,47,.82)
    gradient(SEA,H,mix(mid,light,.18),lake)
    # Reflect the shore. Sampling one horizontal strip per row preserves
    # the silhouettes but breaks the reflection along the ripples.
    def mirror(x1,x2,base,opacity,stretch,gate=None):
        for y in range(base*S,H*S):
            t = (y/S-base)/(H-base)
            source = round(base*S-(y-base*S)*stretch)
            shift = round(S*(sin(y*.22)*3+u(-11,11))*(.15+t))
            region = (x1*S,y,x2*S,y+1)
            sample = (x1*S+shift,source,x2*S+shift,source+1)
            reflected = canvas.crop(sample)
            if gate:
                reflected = Image.composite(reflected,canvas.crop(region),gate.crop(sample))
            canvas.paste(Image.blend(canvas.crop(region),reflected,
                                     opacity*(1-.75*t)*u(.65,1)),region)
    mirror(0,W,SEA,.81,.78)
    ripples = turbulence((W,H-SEA),(56,154),818)
    canvas.paste(ink,(0,SEA*S,W*S,H*S),ramp(ripples,lambda i:(i-122)*1.2).resize((W*S,(H-SEA)*S)))
    for i in range(6500):
        x,y = u(0,W),u(SEA,H)
        line([(x,y),(x+u(1,34),y)],(*(light if i%2 else ink),rand.randrange(4,34)),u(.4,1.4))

    # Reflected pinpoints along the far shore.
    for _ in range(125):
        x = terrain.randrange(617,1570)
        tint = terrain.choice([(207,150,98),(134,184,206),(221,176,133)])
        peak = terrain.randrange(121,240) if name != "day" else terrain.randrange(43,114)
        line([(x,SEA-3),(x+1,SEA-3)],(*tint,peak),1.1)
        for j in range(26):
            dy = terrain.expovariate(.04)
            a = x+terrain.gauss(0,.8+dy*.035)
            line([(a,SEA+dy),(a+terrain.uniform(1,4),SEA+dy)],(*tint,int(peak*.48*exp(-dy/40))),.65)
    fog(canvas,778,mid,11,27,.6)
    # Lacquered torii, shoe collars, slightly splayed posts and braided rope.
    # Separate the gate from the distant shore with a small depth blur.
    canvas.paste(canvas.filter(ImageFilter.GaussianBlur(.8)))
    before = canvas.copy()
    cx,base = 1280,858
    shadow = mix(red,ink,.65)
    for d in [-1,1]:
        x = cx+d*115
        # Project a round timber. A narrow grazing highlight, lacquer wear
        # and cast shadows under the crossbars break up the flat silhouette.
        for i in range(-16*S,16*S):
            f = (i+.5)/(16*S)
            z = (1-f*f)**.5
            diffuse = max(0,.48*z-.81*f)
            specular = max(0,.78*z-.626*f)**38
            base_color = mix(ink,red,.15+.78*diffuse)
            base_color = mix(base_color,brass,.23*specular)
            grain = terrain.uniform(.85,1.08)
            for j in range(516,858,3):
                v = x+i/S+(j-516)*13*d/342
                shade = min(1,.14+(j-516)/33,.18+abs(j-571)/43)
                highlight = exp(-((j-622)/35)**2)*max(0,d*f)**1.3
                c = mix(ink,base_color,grain*shade*terrain.uniform(.89,1.08))
                c = mix(c,(245,118,40),highlight*(.56 if night else .33))
                line([(v,j),(v+13*d*3/342,j+3)],c,.5)
        for v,h,w in [(513,21,39),(566,12,37),(792,66,34)]:
            q = x+13*d*(v-516)/342
            box(q-w/2,v,w,h,ink)
            line([(q-w/2,v+3),(q+w/2,v+3)],brass,.8)
            for delta in [-.38,-.26,.26,.38]:
                line([(q+w*delta,v+4),(q+w*delta,v+h-1)],(*rock,110),.8)
            if h > 25:
                for k in range(3):
                    line([(q-15,v+8+k*15),(q+15,v+8+k*15)],(*brass,55),.6)
        for dy in [0,7]:
            line([(x-17,538+dy),(x+17,538+dy)],shadow,2)
    box(cx-183,555,366,16,shadow)
    box(cx-183,554,366,11,red)
    for d in [-1,1]:
        box(cx+d*180-4,554,8,17,ink)
    for w,y,h,curve,c in [(207,500,20,20,red),(222,488,16,24,ink),(223,486,2,25,brass)]:
        edge = [(cx+i,y-curve*(i/w)**4) for i in range(-w,w+1)]
        poly(edge+[(x-(x-cx)*.044,v+h) for x,v in reversed(edge)],c)
    for j in range(12):
        line([(cx-177,554+j),(cx+177,554+j)],(*ink,terrain.randrange(30,139)),1)
        line([(cx+i,504+j-20*(i/207)**4) for i in range(-201,202,3)],(*ink,150-11*j),1)
    for i in range(340):
        q = terrain.uniform(-190,180)
        y = terrain.uniform(506,518)
        line([(cx+t,y-20*(t/207)**4) for t in (q,q+terrain.uniform(2,19))],
             (*terrain.choice([ink,brass]),terrain.randrange(25,75)),.5)
    box(cx-16,506,32,59,ink)
    for d in [-1,1]:
        line([(cx+d*12,512),(cx+d*12,557)],brass,.75)
    poly([(cx,521),(cx+6,532),(cx,543),(cx-6,532)],brass)
    rope = [(cx+i,610-25*(i/118)**2) for i in range(-118,119)]
    line(rope,ink,6)
    line(rope,mix(ink,brass,.66),4)
    for x,y in rope[::5]:
        line([(x-1,y+2),(x+1,y-2)],shadow,1.4)
    for x,y in rope[22::48]:
        line([(x,y),(x-3,y+9),(x+2,y+9),(x-2,y+18),(x+2,y+18),(x-1,y+26)],mix(light,(245,233,209),.5),4)
    for d in [-1,1]:
        x = cx+d*157
        line([(x,568),(x,609)],ink,1.4)
        box(x-8,608,16,31,ink)
        box(x-6,611,12,24,mix(brass,(255,204,128),.74))
        for i in [-3,3]:
            line([(x+i,610),(x+i,635)],shadow,.8)
        poly([(x-14,609),(x,600),(x+14,609)],ink)
        line([(x,639),(x,650)],red,2)
        for v in [611,635]:
            line([(x-9,v),(x+9,v)],brass,.6)
        for radius,alpha in [(59,50),(29,92),(10,150)]:
            halo(canvas,x,622,radius,(255,151,55),round(alpha*(1 if night else .68)))
        for j in range(160):
            dy = terrain.uniform(4,211)
            a = x+terrain.gauss(0,2+dy*.065)
            line([(a,base+dy),(a+terrain.uniform(2,10),base+dy)],
                 (252,157,67,round(terrain.uniform(13,155)*exp(-dy/142))),.7)
    gate = ImageChops.difference(before,canvas).convert("L").point(lambda v: 255 if v else 0)
    mirror(1010,1550,base,.95,1.08,gate)
    for x in [1152,1408]:
        for w in [33,70,119]:
            draw.ellipse(((x-w)*S,(base-w*.06)*S,(x+w)*S,(base+w*.06)*S),
                         outline=(*light,87),width=1)
    return canvas, matte, ink, rock, light, rand


def build(name,index):
    image, matte, ink, rock, light, rng = draw_scene(name)
    pen = ImageDraw.Draw(image,"RGBA")
    mask = ImageDraw.Draw(matte)
    u = rng.uniform

    def shape(points,c):
        p = [(round(x*S),round(y*S)) for x,y in points]
        pen.polygon(p,c)
        mask.polygon(p,0)

    bark = Random(715)
    def bough(path, width):
        for (x,y),(a,b) in zip(path,path[1:]):
            length = max(1,((x-a)**2+(y-b)**2)**.5)
            dx,dy = width*(y-b)/length,width*(a-x)/length
            shape([(x-dx,y-dy),(x+dx,y+dy),(a+dx*.68,b+dy*.68),
                   (a-dx*.68,b-dy*.68)],ink)
            pen.ellipse(((x-width)*S,(y-width)*S,(x+width)*S,(y+width)*S),fill=ink)
            if width > 3:
                # Splintered, tapering strips of bark, irregular even at the silhouette.
                for k in range(int(width*4)):
                    f = bark.uniform(-1.09,1.09)
                    tint = mix(ink,rock,bark.uniform(0,.28) if abs(f)<1 else 0)
                    pts = []
                    for j in range(11):
                        t = j/10
                        v = f*(1-.32*t)+bark.uniform(-.07,.07)
                        pts.append(((x+(a-x)*t+v*dx)*S,(y+(b-y)*t+v*dy)*S))
                    pen.line(pts,tint,max(1,round(width*.135)))
                    mask.line(pts,0,max(1,round(width*.135)))
            width *= .68

    def pine(x,y,w):
        # Fine tufts taper along individually kinked branches.
        for i in range(39):
            a = u(-1,1)
            px,py = x+w*a,y+w*(.24*a*a+u(-.19,.19))
            bough([(x,y+w*.29),(px,py+8),(px+3,py)],1.5)
            c = mix(ink,rock,u(0,.35))
            for j in range(55):
                angle = u(-pi,0)
                r = u(.08,.39)*w
                q = (px+cos(angle)*r,py+sin(angle)*r*.65)
                shape([(px-2,py+4),q,(px+3,py+4)],c)
                if j % 4 == 0:
                    length = bark.uniform(2,12)
                    pen.line([(q[0]*S,q[1]*S),((q[0]+cos(angle)*length)*S,
                              (q[1]+sin(angle)*length)*S)],(*c,179),1)
    bough([(-42,937),(65,817),(112,705),(99,624),(143,548),(147,458),(181,420)],42)
    for path,width,w in [
        ([(112,706),(222,630),(300,636),(334,603)],15,58),
        ([(220,631),(253,605),(241,577)],6,63),
        ([(104,634),(24,569),(-10,496)],18,96),
        ([(135,557),(217,534),(274,504),(350,502)],10,50),
        ([(142,516),(65,470),(43,426)],13,77),
        ([(145,467),(206,457),(254,426)],10,62),
        ([(147,451),(132,411),(166,370)],8,75),
        ([(68,821),(163,757),(234,749),(271,718)],11,56),
    ]:
        bough(path,width)
        pine(*path[-1],w)
        pine(*path[-2],w*.68)
    for d in [1,-1]:
        for j in range(95):
            t = u(0,1)
            x = t*(520 if d==1 else 322)
            y = (856 if d==1 else 936)+x*.38+u(-16,54)
            w = u(15,109)
            x = x if d==1 else W-x
            shape([(x-w,y+w*.5),(x-w*.49,y),(x+w*.32,y-w*.12),(x+w,y+w*.56),
                   (x+w,H),(x-w,H)],ink)
            shape([(x-w*.49,y),(x+w*.32,y-w*.12),(x+w*.5,y+w*.04),
                   (x+w*.16,y-w*.04)],mix(ink,rock,u(.12,.48)))

    image = image.resize((W,H),Image.Resampling.LANCZOS)
    # Falloff toward the edges draws attention to the distant shore.
    vignette = ramp(Image.radial_gradient("L"),lambda i:118*(i/255)**2.5)
    image.paste((2,5,10),(0,0,W,H),vignette.resize((W,H)))
    grain = Image.frombytes("L",(W,H),Random(42).randbytes(W*H))
    grain = grain.point([round(128+(i-127)*.026) for i in range(256)])
    image = ImageChops.add(image,Image.merge("RGB",(grain,)*3),offset=-128)
    image.save(ROOT/f"sky/lake/{index}-{name}.jpg", quality=96, subsampling=0)
    if index==1:
        matte.crop((0,0,W*S,710*S)).save(ROOT/"sky/data/sky-mask.png")


if __name__ == "__main__":
    for index,name in enumerate(PALETTES,1):
        build(name,index)
