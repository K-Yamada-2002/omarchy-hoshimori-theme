"""Seasonal garden, festival furnishings and light on the wet approach."""
from math import cos, pi
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from ritual import season, festival
from ephemeris import smooth


def garden(frame, sky, weather, state):
    rng=Random(710)
    u=rng.uniform
    day=smooth(-10,18,sky.sun.alt)
    month=season(sky)
    winter=month=='winter'
    snow=weather=='snow' or winter and weather=='seasonal'
    tint={'winter':(156,180,205),'spring':(239,164,175),'summer':(78,143,108),'autumn':(205,61,29)}[month]
    pen=ImageDraw.Draw(frame,'RGBA')
    # Broken clusters along the silhouette of the overhanging canopy.
    for side,centres in [(1,[(34,67),(115,52),(178,61),(304,29),(411,21),(98,157),(39,203),(195,125)]),
                         (-1,[(45,42),(95,18),(135,15)])]:
        for x,y in centres:
            for _ in range(14):
                ax,ay=rng.gauss(x,32),rng.gauss(y,15)
                for _ in range(18):
                    a,b=rng.gauss(ax,12),rng.gauss(ay,6)
                    if side==1:
                        a=1920-a
                    r=u(1,4)
                    col=(*tint,int(u(9,58)*(.53+.6*day)))
                    pen.polygon([(a-r,b),(a,b-r*.65),(a+r,b+1),(a,b+r*.5)],col)
    if snow:
        for radius,base,bend in [(556,191,55),(531,213,49)]:
            for i in range(-radius,radius):
                y=base-bend*(i/radius)**4
                pen.line((960+i,y-rng.uniform(0,3),960+i,y+1),(166,192,208,round(35+day*49)))
        # Follow both slopes of each stone cap and leave the finial visible.
        for offset,base,scale in [(736,1012,1.34),(444,875,.72)]:
            for side in (-1,1):
                x=960+side*offset
                for i in range(-round(60*scale),round(60*scale)+1):
                    d=abs(i)/scale
                    height=250 if d<=4 else 238-min(d,30)*31/30-max(0,d-30)*16/30
                    v=base-height*scale
                    pen.line((x+i,v-u(.4,2.5)*scale,x+i,v+1),(178,198,211,round(31+day*31)))
        for _ in range(2300):
            x=u(0,1920)
            y=u(840,1080)
            if abs(x-960)>y-240 or (abs(abs(x-960)-326)<62 and y>925):
                pen.line((x,y,x+u(2,17),y),(161,183,199,rng.randrange(4,26)))
    if month in ('spring','autumn'):
        for _ in range(245):
            x,y=rng.gauss(1540,268),u(850,1080)
            if abs(x-1286)<52 or abs(x-1696)<75:
                continue
            pen.ellipse((x,y,x+u(2,7),y+u(1,2)),(*tint,rng.randrange(13,72)))
    bench(frame,day)
    holiday(frame,festival(sky.when.date()),day)
    # The cable and lamp glints occupy small fixed regions of the base plate.
    for sign in [-1,1]:
        def gain(offset,y,w,h,scale):
            x=960+sign*offset
            box=(x-w,y-h,x+w,y+h)
            patch=frame.crop(box)
            red,green,blue=patch.split()
            delta=ImageChops.subtract(red,green).point(lambda n: min(255,n*abs(scale)))
            red=(ImageChops.add if scale>0 else ImageChops.subtract)(red,delta)
            frame.paste(Image.merge('RGB',(red,green,blue)),box)
        if 'low' in state:
            gain(736,802,51,56,-.65)
            gain(444,762,27,27,-.65)
        if 'busy' in state or 'charging' in state:
            strength=.45 if 'busy' in state else .22+.2*cos(sky.when.minute*pi/6)
            gain(326,818,46,60,strength)
        if 'offline' in state:
            for i in range(3):
                x=960+sign*(288+i*5)
                pen.rectangle((x-2,367,x+2,369),(6,8,12))
    if 'offline' not in state:
        # Tiny advertising strips on the two distant towers.
        for x,y in [(272,349),(1645,387),(1568,420),(314,414)]:
            for j in range(6):
                pen.line((x,y+6*j,x+2,y+6*j+3),(155,51,57,53),2)


def bench(frame, day):
    """Project the deck, joinery and cushion on the same ground as the paving."""
    origin = (1370, 770)
    scale = 4
    patch = Image.new("RGBA", (288*scale, 102*scale))
    pen = ImageDraw.Draw(patch)
    # The pavement grid has half-pitches 44 at y=799 and 170 at y=1080.
    horizon = 799 - 44*281/(170-44)

    def point(u, depth, up):
        k = 1/(1+.098*depth)
        x = 960 + (1459 + 160*u - 960)*k
        y = horizon + (846 - up - horizon)*k
        return (round((x-origin[0])*scale), round((y-origin[1])*scale))

    def surface(corners, color):
        pen.polygon([point(*p) for p in corners], color)

    def top(l, r, front, back, up, color):
        surface([(l,front,up),(r,front,up),(r,back,up),(l,back,up)], color)

    def timber(l, r, front, back, bottom, up):
        surface([(l,front,bottom),(l,back,bottom),(l,back,up),(l,front,up)], '#231b20')
        surface([(l,front,bottom),(r,front,bottom),(r,front,up),(l,front,up)], '#150f16')
        top(l,r,front,back,up,'#322124')

    top(-.03,1.07,-.13,1.04,0,(3,4,9,157))
    patch = patch.filter(ImageFilter.GaussianBlur(3*scale))
    pen = ImageDraw.Draw(patch)
    for z in (.81,.06):
        for u in (.055,.88):
            top(u-.02,u+.1,z-.04,z+.16,0,(3,4,8,195))
            timber(u,u+.067,z,z+.102,0,25)
    timber(.05,.935,.08,.14,15,23)
    timber(0,1,0,1,22,30)
    for n in range(4):
        top(0,1,n/4+.022,(n+1)/4,30,('#3a2928','#322226')[n%2])
    top(0,1,0,.045,30,'#66413a')
    # A shallow, compressible pad with a rolled edge and a narrow welt.
    for z, inset, color in [(30,-.015,'#130e14'),(31,0,'#331423'),
                             (33,0,'#633041'),(33.8,.002,'#441627'),
                             (35,.01,'#632232'),(36,.024,'#561c2d')]:
        l,r = .13+inset,.87-inset
        f,b = .10+inset,.9-inset
        surface([(l+.04,f,z),(r-.04,f,z),(r,f+.09,z),(r,b-.08,z),
                 (r-.04,b,z),(l+.04,b,z),(l,b-.08,z),(l,f+.09,z)], color)
    top(.19,.81,.19,.23,36.2,'#7b3840')
    patch = patch.resize((288,102),Image.Resampling.LANCZOS)
    rgb = grade(patch,day,.73+.16*day,.17)
    frame.paste(rgb,origin,patch.getchannel('A'))


def grade(sprite, day, gain, haze):
    # Match the blue-black grade of the wood and damp air under the eaves.
    rgb = sprite.convert('RGB')
    cool = ImageOps.colorize(rgb.convert('L'), (4,7,13), (154,181,210))
    rgb = Image.blend(rgb,cool,.49).point(lambda i: round(i*gain))
    air = tuple(round(c+day*v) for c,v in zip((15,22,36),(31,40,43)))
    return Image.blend(rgb, Image.new('RGB',sprite.size,air),haze)


def moon_offering(frame,art,day):
    """Stand under the eaves, on the landing left of the offertory box."""
    x,y=873,707
    pen=ImageDraw.Draw(frame,'RGBA')
    pen.ellipse((x-28,737,x+29,744),(3,4,8,125))
    for a in (x-19,x+16):
        pen.rectangle((a,y+4,a+4,741),(31,22,21))
        pen.line((a+4,y+5,a+4,740),(64,42,31))
    pen.rectangle((x-17,y+10,x+17,y+12),(46,31,23))
    pen.polygon([(x-26,y),(x-21,y-4),(x+24,y-4),(x+27,y)],(66,42,30))
    pen.rectangle((x-26,y,x+27,y+4),(47,29,22))
    pen.line((x-26,y,x+27,y),(105,72,45))
    sprite=ImageOps.mirror(art).resize((46,51),Image.Resampling.LANCZOS)
    item=grade(sprite,day,.47,.19).filter(ImageFilter.GaussianBlur(.52))
    frame.paste(item,(x-23,y-51),sprite.getchannel('A').filter(ImageFilter.GaussianBlur(.49)))


def holiday(frame,event,day):
    if not event:
        return
    boxes = {'newyear':(96,2,544,624),'stars':(674,1,1206,622),
             'moon':(42,636,600,1251),'eve':(739,627,1131,1253)}
    with Image.open(Path(__file__).parent/'courtyard/festival.png') as atlas:
        art = atlas.crop(boxes[event])
    if event=='moon':
        moon_offering(frame,art,day)
        return
    if event=='eve':
        # Suspend from the eave line, keeping sightlines to foreground lanterns open.
        glow = Image.new('RGB', (1920,160))
        brush = ImageDraw.Draw(glow)
        pen = ImageDraw.Draw(frame)
        for side in (-1,1):
            for offset in (586,651,817,884):
                x = 960+side*offset
                y = round(660-20*((offset-700)/310)**2)
                pen.line((x,y,x,y+14),(20,16,21))
                lamp = art.resize((21,34),Image.Resampling.LANCZOS)
                color = grade(lamp,day,.57,.12).filter(ImageFilter.GaussianBlur(.52))
                frame.paste(color,(x-10,y+12),lamp.getchannel('A'))
                brush.ellipse((x-9,y-581,x+9,y-559),(67,24,9))
        glow = glow.filter(ImageFilter.GaussianBlur(13))
        frame.paste(ImageChops.screen(frame.crop((0,600,1920,760)),glow),(0,600))
        return

    def put(x,y,h):
        w=round(h*art.width/art.height)
        sprite=art.resize((w,h),Image.Resampling.LANCZOS)
        if x>960:
            sprite=ImageOps.mirror(sprite)
        item=grade(sprite,day,.38+.13*day,.14).filter(ImageFilter.GaussianBlur(.42))
        mask=sprite.getchannel('A').filter(ImageFilter.GaussianBlur(.38))
        left=x-w//2
        # Offset contact shadows for the asymmetric bamboo planter.
        base = x-round(.22*w) if event=='stars' else x
        radius=round(w*{'newyear':.25,'stars':.16}[event])
        shadow=Image.new('L',(2*w,36))
        pen=ImageDraw.Draw(shadow)
        for r,a in [(1.55,92),(1,210)]:
            pen.ellipse((w-radius*r,18-6*r,w+radius*r,18+3*r),a)
        frame.paste((3,5,10),(base-w,y-18,base+w,y+18),shadow.filter(ImageFilter.GaussianBlur(2)))
        item.putalpha(mask)
        # A broken reflection catches light only on the wet faces of the stones.
        wet=ImageOps.flip(item).convert('RGBa').filter(ImageFilter.GaussianBlur(1.9)).convert('RGBA')
        rng=Random(x)
        for j in range(min(h,1080-y)):
            if y+j in (914,915,967,968,1048,1049):
                continue
            row=wet.crop((0,j,w,j+1))
            opacity=rng.uniform(.045,.38)*(1-j/h)**1.65
            frame.paste(row,(left+round(rng.gauss(0,1+j*.055)),y+j),
                        row.getchannel('A').point(lambda v:v*opacity))
        frame.paste(item,(left,y-h+round(h*.016)),mask)

    if event=='newyear':
        for x in (458,1462):
            put(x,934,122)
    elif event=='stars':
        put(388,903,181)


def atmosphere(frame,sky,weather,state):
    rng=Random(sky.when.toordinal()*720+sky.when.hour*30+sky.when.minute//2)
    month=season(sky)
    if weather in ('rain','fog','cloud','snow'):
        haze=Image.linear_gradient('L').point(lambda n: max(0,1-abs(n-118)/132)*{'rain':59,'fog':151,'cloud':43,'snow':61}[weather])
        frame.paste((48,60,73) if sky.sun.alt>0 else (23,31,46),(0,0,*frame.size),haze.resize(frame.size))
    pen=ImageDraw.Draw(frame,'RGBA')
    if weather=='rain':
        for _ in range(1250):
            x,y=rng.randrange(1920),rng.randrange(1080)
            length=rng.randrange(5,25)
            pen.line((x,y,x-3,y+length),(148,179,207,rng.randrange(5,31)))
        for _ in range(85):
            x,y=rng.randrange(1920),rng.randrange(850,1080)
            if min(abs(x-i) for i in (224,516,634,804,1086,1126,1286,1404,1508,1696))<57:
                continue
            r=rng.randrange(4,22)
            pen.arc((x-r,y-2,x+r,y+2),26,282,(149,174,208,rng.randrange(9,45)))
    elif weather=='snow' or weather=='seasonal' and month=='winter':
        for _ in range(500 if weather=='snow' else 135):
            x,y=rng.randrange(1920),rng.randrange(1080)
            if weather=='seasonal' and y<320:
                continue
            r=rng.choice((.4,.6,1,1.4))
            pen.ellipse((x-r,y-r,x+r,y+r),(194,212,226,rng.randrange(15,91)))
    elif month=='summer' and sky.sun.alt<0 and weather!='fog':
        for _ in range(24):
            x,y=rng.randrange(1920),rng.randrange(652,933)
            if abs(x-960)>315:
                for r,alpha in [(8,7),(4,21),(1,159)]:
                    pen.ellipse((x-r,y-r,x+r,y+r),(206,217,114,alpha))
    if 'idle' in state and sky.sun.alt<-12:
        frame.paste((0,1,6),(0,0,*frame.size),Image.new("L",frame.size,66))


def summer_clouds(layer,sky,scale,weather):
    if season(sky)!='summer' or sky.sun.alt<8 or weather!='seasonal':
        return
    # Scaled down inside the sky layer, so branches occlude the cloud banks.
    mask=Image.new('L',(480,178))
    cloud=ImageDraw.Draw(mask)
    rng=Random(108)
    for cx,cy in [(61,74),(85,85),(387,75),(414,54)]:
        for _ in range(42):
            x,y=rng.gauss(cx,16),rng.gauss(cy,7)
            r=rng.randrange(4,14)
            cloud.ellipse((x-r,y-r,x+r,y+r),42)
    mask=mask.filter(ImageFilter.GaussianBlur(2)).resize(layer.size)
    layer.paste((163,184,195,255),(0,0,*layer.size))
    layer.putalpha(mask)


def meteors(layer,sky,scale):
    when=sky.when
    if when.month==7 and when.day==7 and sky.sun.alt<0:
        dust=Random(77)
        for _ in range(4000):
            x=dust.uniform(0,1920)
            y=dust.gauss(410-.28*x,51)
            layer.point((x*scale,y*scale),(183,203,245,dust.randrange(8,100)))
    if when.month in (8,12) and 11<=when.day<=15 and sky.sun.alt<-10 and when.minute//2 in (6,21):
        x=scale*(580+when.hour*47%730)
        for i in range(95*scale):
            layer.point((x+i,scale*22+i*.5),(199,224,255,round(245*(i/(95*scale))**2)))
