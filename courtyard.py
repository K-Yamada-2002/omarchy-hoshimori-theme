#!/usr/bin/python3
"""Kasane / 星守宮. Build the wet courtyard and celestial occlusion map."""
from math import sin, cos, pi, exp
from random import Random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps, ImageFont
from hoshimori import tablet, crest as star_crest
from landscape import W,H,S,ROOT,PALETTES,mix,cloudscape,fog,turbulence,ramp

OUT = ROOT/'sky/courtyard'
C,GROUND = W//2, 799


VERMILION = (162,40,23)
CRIMSON = (185,31,60)


def build(name, *, accents=(VERMILION,CRIMSON), aged=True, out=OUT, canopy_side=1):
    top,mid,light,rock,ink,_,red,gold = [tuple(bytes.fromhex(i)) for i in PALETTES[name].split()]
    canvas = Image.new("RGB",(W*S,H*S))
    matte = Image.new("L",canvas.size,255)
    mask = ImageDraw.Draw(matte)
    pen = ImageDraw.Draw(canvas,"RGBA")
    rng = Random(77)
    u = rng.uniform
    blue,pink,amber = (42,207,240),(255,39,97),(255,145,53)
    dark = (6,10,20)
    wood = mix(red,dark,.49)

    def poly(points,color):
        xy = [(round(x*S),round(y*S)) for x,y in points]
        mask.polygon(xy,0)
        pen.polygon(xy,color)

    def rect(x,y,w,h,c):
        poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c)

    def line(points,c,w=1,glow=0):
        xy = [(round(x*S),round(y*S)) for x,y in points]
        weight = max(1,round(w*S))
        pen.line(xy, mix(dark,c,.22) if glow else c,weight)
        mask.line(xy,0,weight)

    def led(x,y,a,b,c,w=1,k=1):
        line([(x,y),(a,b)],mix(dark,c,.18*k),w)

    def kanji(x,y,text,size,c):
        font = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc",round(size*S))
        for j,char in enumerate(text):
            xy = (round(x*S),round((y+j*size*1.12)*S))
            pen.text(xy,char,c,font,anchor='mm')

    daylight = dict(day=.94,dawn=.49,dusk=.22,night=0)[name]
    top = mix(top, (50,90,115),daylight*.68)
    horizon = mix(light,(35,125,164),.49 if name=="night" else .12)
    for y in range(780*S):
        t = y/(780*S)
        pen.line((0,y,W*S,y),mix(top,horizon,t**1.64))
    cloudscape(canvas,matte,horizon,ink,name=='night')

    # Successive city blocks fade into humid air behind the precinct.
    for z in range(3):
        x = -10
        while x < W:
            w = rng.randrange(22,68)+z*14
            dx = abs(C-x-w/2)/C
            y = 628-350*dx**2-u(36,178)+z*56
            if .31 < dx < .64 and rng.random()<.25:
                y -= 130
            wall = mix(ink,horizon,u(.08,.22)+(2-z)*.18)
            rect(x,y,w,780-y,wall)
            rect(x,y,w*.22,780-y,mix(wall,ink,.37))
            rect(x+4,y-8,w*.45,9,wall)
            neon = rng.choice([blue,blue,pink,amber])
            for i in range(2):
                ax = x+u(6,w-6)
                h = u(9,88)
                line([(ax,y),(ax,y-h)],wall,1.3)
                line([(ax,y-h),(ax,y-h+2)],(141,48,42),1.3)
            if rng.random() < .68:
                led(x+3,y+4,x+3,y+u(58,198),neon,u(1,2.4))
                led(x+3,y+4,x+w-6,y+4,neon,1.2)
            for yy in range(int(y+12),724,7):
                if rng.random() < .11:
                    line([(x+4,yy),(x+w-3,yy)],(*dark,149),3)
                for xx in range(int(x+6),int(x+w-3),6):
                    if rng.random() < .29:
                        tint = rng.choice([neon,(162,213,240),amber])
                        line([(xx,yy),(xx+u(1,4),yy)],mix(wall,tint,u(.04,.41)),u(.5,2))
            x+=w+u(-5,4)
        fog(canvas,590,horizon,241+z,195,1.4)

    # Transmission lines and service masts.
    for side in [-1,1]:
        def X(a):
            return C+side*a
        for j in range(5):
            v = u(57,258)
            line([(X(980-i),v+sin(i*pi/424)*(66+j*3)+.81*i) for i in range(425)],ink,u(1.1,3.4))
        rect(X(546),365,8,385,dark)
        for v in [380,405,413]:
            rect(X(546)-30,v,68,4,dark)
            for i in [-1,0,1]:
                rect(X(546)+i*23,v-7,4,8,dark)

    # Shadowed cedar groves screen the lower storeys.
    for _ in range(128):
        x = u(0,W)
        h = u(87,223)+max(0,abs(x-C)-450)*.37
        c = mix(ink,rock,u(.12,.66))
        rect(x-2,770-h,5,h,c)
        for k in range(43):
            t = k/45
            y = 770-h*(1-t)
            for d in [-1,1]:
                b = d*u(.06,.21)*h*t**.75
                poly([(x,y-18),(x+b*.5,y),(x+b,y+u(4,19)),(x,y+8)],c)
    fog(canvas,650,rock,81,106,1.5)
    canvas.paste(canvas.filter(ImageFilter.GaussianBlur(1.5)))

    def roof(cx,y,r,h,accent):
        # Wide copper eaves, curved tile ribs, timber brackets and drip edge.
        def edge(t):
            return y-r*.104*abs(t)**3.8
        for i in range(-int(r*.84),int(r*.84),11):
            rect(cx+i,edge(i/r)-2,8,23,mix(wood,ink,.48))
            rect(cx+i,edge(i/r)+14,7,3,gold)
        arc = [(cx+r*i/160,edge(i/160)) for i in range(-160,161)]
        poly([(cx-r*.48,y-h),(cx+r*.48,y-h),*reversed(arc)],ink)
        for j in range(137):
            t = (j-68)/68
            start = (cx+t*r*.48,y-h)
            end = (cx+t*r,edge(t))
            line([start,((start[0]+end[0])/2,(start[1]+end[1])/2+8),end],
                 mix(ink,(63,91,106),u(.15,.58)),r/82)
        for dy,width,col,shine in [(9,12,ink,0),(7,4,wood,0),(4,1.7,accent,.92),
                                   (0,4,dark,0),(-3,1.3,(98,131,140),0)]:
            line([(x,v+dy) for x,v in arc],col,width,shine)
        rect(cx-r*.5,y-h-7,r,9,ink)
        led(cx-r*.5,y-h-7,cx+r*.5,y-h-7,accent,1.6)
        for d in [-1,1]:
            rect(cx+d*r*.49-5,y-h-16,10,13,dark)

    def lantern(x,y,r,c):
        c = mix(dark,c,.12)
        rect(x-1,y-31,2,25,dark)
        for j in range(-12,13):
            t = j/12
            w = r*(1-.35*t*t)
            rect(x-w,y+j*r/10,w*2,r*.13,mix(c,(130,65,32),.24*(1-abs(t))))
            led(x-w*.89,y+j*r/10,x+w*.89,y+j*r/10,c,r*.1)
            if j%3==0:
                line([(x-w,y+j*r/10),(x+w,y+j*r/10)],(80,16,18,121),.75)
        for d in [-1,1]:
            rect(x-r*.73,y+d*r*1.22-2,r*1.46,4,dark)
        line([(x,y+r*1.25),(x,y+r*1.88)],wood,2)

    # Covered side galleries.
    for d in [-1,1]:
        a = C+d*700
        rect(a-380,665,760,134,dark)
        roof(a,655,390,79,blue)
        for x in range(a-340,a+358,49):
            rect(x-4,665,9,134,wood)
            lantern(x+22,696,9,pink)
            for k in range(6):
                rect(x+8+k*5,735,2,55,rock)
        led(a-330,792,a+330,792,blue,2)
    # Three bays of the haiden. The honden is behind it, out of view.
    rect(C-299,515,598,227,dark)
    for axis in [-196,0,196]:
        for j in range(-4,5):
            x = C+axis+20*j
            for k in range(9):
                rect(x-9,599+k*13,18,11,mix((19,15,18),(83,48,33),u(.2,.69)))
                for dx in [-5,0,5]:
                    rect(x+dx,599+k*13,1,12,ink)
    def post(x,top,bottom,width):
        rect(x-width/2,top,width,bottom-top,ink)
        for j in range(1,width-1):
            c = mix(wood,(163,72,41),.55*sin(pi*j/width)**2*u(.65,1))
            line([(x-width/2+j,top),(x-width/2+j,bottom)],c,1)
        for v in [top,bottom-13]:
            rect(x-width/2-2,v,width+4,13,dark)
            line([(x-width/2,v+2),(x+width/2,v+2)],gold,1)
        # Stacked bracket arms carrying the projecting eaves.
        for k in range(3):
            r = width*.6+k*6
            rect(x-r,top-k*8,r*2,6,wood)
            for d in [-1,1]:
                rect(x+d*(r-3)-3,top-k*8-4,6,5,mix(gold,wood,.42))
    for offset in (-294,-98,98,294):
        post(C+offset,578,741,20)
    for v in [585,715,739,749]:
        rect(638,v,644,8,wood)
        led(638,v,1282,v,amber,1)
    # Irimoya roof, parallel tile courses and a raised ridge.
    roof(C,550,394,117,(95,128,144))
    for row in range(1,11):
        t = row/11
        span = 189+205*t
        line([(C+span*i/80,433+117*t+14*t*(1-t)-41*t*(i/80)**4)
              for i in range(-80,81)],(5,11,16,137),1.6)
    for d in (-1,1):
        line([(C+d*193,429),(C+d*265,483),(C+d*391,510)],rock,7)
        poly([(C+d*176,434),(C+d*199,409),(C+d*208,434)],dark)
    # Chidori-hafu above the curved eaves of the single-bay kohai.
    crest = [(C+i,425+102*(abs(i)/174)**.78) for i in range(-174,175)]
    poly(crest,ink)
    for i in range(-144,145,8):
        line([(C+i,444+84*(abs(i)/150)**.78),(C+i,537)],wood,3)
    for dy,width,c in [(5,16,dark),(3,6,wood),(0,2,(141,127,100))]:
        line([(x,y+dy) for x,y in crest],c,width)
    rect(C-5,441,10,78,wood)
    rect(C-110,501,220,7,wood)
    rect(C-8,417,16,10,dark)
    for dx in [-211,-155,155,211]:
        lantern(C+dx,606,10,amber)
    # The forward pair of posts flank the central doors.
    for d in (-1,1):
        post(C+d*118,608,747,26)
        lantern(C+d*90,650,15,(203,84,44))
    rect(C-151,583,302,17,wood)
    crest = [(C+i,586-66*exp(-(i/78)**2)+7*cos(i*pi/115)) for i in range(-176,177)]
    poly(crest+[(C+140,593),(C-140,593)],ink)
    for v,w,col in [(4,22,dark),(-2,8,wood),(-8,3,(139,133,108)),(-11,2,rock)]:
        line([(x,y+v) for x,y in crest],col,w)
    for i in range(-126,127,14):
        y = 589-60*exp(-(i/78)**2)+7*cos(i*pi/115)
        line([(C+i,y),(C+i,589)],mix(wood,gold,.18),2)
    # The openwork crest sits on the king post, inside the gable shadow.
    # Draw it before the hall's reflection, mist and depth blur.
    rect(C-13,534,26,57,mix(ink,wood,.24))
    for side in (-1,1):
        line([(C+side*13,537),(C+side*13,589)],mix(wood,rock,.38),1)
    mon = star_crest(daylight, aged, (24*S,22*S))
    mx,my = (C-12)*S,549*S
    canvas.paste((3,4,8),(mx,my+S,mx+24*S,my+23*S),mon.getchannel('A'))
    canvas.paste(mon,(mx,my),mon)
    # Plaited rope and folded shide, with the bell above the offertory box.
    rope = [(C+i,636-29*(i/116)**2) for i in range(-116,117)]
    line(rope,ink,11)
    line(rope,(137,101,63),8)
    for x,y in rope[::6]:
        line([(x-2,y+3),(x+2,y-3)],(56,33,21),2)
    for x,y in rope[29::58]:
        line([(x,y),(x-4,y+9),(x+1,y+10),(x-4,y+19),(x+1,y+20),(x-3,y+28)],(198,192,175),6)
    line([(C,594),(C,613)],gold,2)
    pen.ellipse(((C-11)*S,607*S,(C+11)*S,628*S),fill=(151,96,47),outline=gold,width=3)
    line([(C-10,620),(C+10,620)],ink,2)
    line([(C,625),(C,699)],ink,7)
    for v in range(625,699,4):
        line([(C-3,v),(C+3,v+3)],gold if v%8==1 else wood,4)
    poly([(C,691),(C-7,708),(C+7,708)],gold)
    rect(C-61,710,122,34,ink)
    rect(C-57,714,114,24,wood)
    for i in range(-50,51,10):
        rect(C+i,714,2,24,dark)
    rect(C-65,707,130,6,(105,58,32))
    line([(C-65,707),(C+65,707)],gold,1)
    for d in [-1,1]:
        rect(C+d*52-3,711,6,32,dark)
    poly([(C-7,725),(C,718),(C+7,725),(C,732)],gold)
    for i in range(7):
        x,y = 810-9*i,744+8*i
        rect(x,y,2*(C-x),8,ink)
        led(x,y,2*C-x,y,mix(rock,(130,143,144),.46),2)
        for d in [-1,1]:
            led(C+d*(C-x),y,C+d*(C-x-27),y,blue,2)
    for d in [-1,1]:
        for i in range(10):
            x=C+d*(180+i*17)
            rect(x,684,5,59,wood)
        rect(C+d*260-85,682,170,6,wood)
        led(C+d*175,681,C+d*345,681,amber,1.5)
    # Rain on granite. Reflect both the building and its emissive surfaces.
    rect(0,GROUND,W,H-GROUND,ink)
    reflected = ImageOps.flip(canvas.crop((0,(2*GROUND-H)*S,W*S,GROUND*S)))
    reflected = reflected.filter(ImageFilter.GaussianBlur(3))
    for y in range((H-GROUND)*S):
        shift = round((sin(.11*y)*4+u(-6,6))*(.43+y/600))
        strip = reflected.crop((0,y,W*S,y+1))
        canvas.paste(ImageChops.offset(strip,shift,0).point(
            [round(i*.55) for i in range(256)]*3),(0,GROUND*S+y))
    wet = turbulence((W,H-GROUND),(45,74),235,.8).resize((W*S,(H-GROUND)*S))
    canvas.paste(rock,(0,GROUND*S,W*S,H*S),ramp(wet,lambda i:(i-94)*1.34))
    for y in [800,808,819,833,852,878,914,967,1048]:
        line([(0,y),(W,y)],dark,1+(y-800)/84)
        line([(0,y+2),(W,y+2)],(*horizon,68),1)
    for i in range(-23,24):
        line([(C+i*44,GROUND),(C+i*170,H)],ink,2)
    for d in [-1,1]:
        for i in [0,9,21]:
            a,b = C+d*(222+i),C+d*(761+i*3)
            line([(a,800),(b,H)],dark,6)
            if i==9:
                led(a,800,b,H,blue,2.5)
        for i in range(6):
            x = C+d*(258+i*93)
            y = 806+i*47
            led(x,y,x+d*20,y,pink,3)

    # Stone lanterns in daylight. The inserts are composited after the grade.
    for x0,y,s in [(444,875,.72),(736,1012,1.34)]:
        for d in [-1,1]:
            x = C+d*x0
            for a,b,w in [(0,12,47),(12,9,39),(21,13,28),(34,72,15),(106,13,36),
                          (119,8,43),(127,60,33),(187,8,45)]:
                v = y-(a+b)*s
                rect(x-w*s,v,2*w*s,b*s,dark)
                rect(x-w*s,v,w*.37*s,b*s,mix(rock,dark,.46))
                line([(x-w*s,v),(x+w*s,v)],mix(rock,horizon,.22),s)
            for j in range(-2,3):
                xx = x+j*10*s
                line([(xx,y-181*s),(xx,y-133*s)],mix(rock,dark,.46),8*s)
            for v in [151,166]:
                rect(x-25*s,y-v*s,50*s,2*s,dark)
            poly([(x-60*s,y-191*s),(x-30*s,y-207*s),(x,y-238*s),
                  (x+30*s,y-207*s),(x+60*s,y-191*s)],ink)
            line([(x-56*s,y-193*s),(x+56*s,y-193*s)],rock,1.5*s)
            rect(x-4*s,y-250*s,8*s,21*s,dark)

    # Stone guardians seated on stepped plinths. Local positive x faces the path.
    stone = (37,47,54)
    rim = (83,95,98)
    for d in [-1,1]:
        ax, floor = C+d*196, 834
        def relief(pts, fill):
            poly([(ax-d*x,floor+y) for x,y in pts],fill)
        def stroke(pts, color, width):
            line([(ax-d*x,floor+y) for x,y in pts],color,width)
        def oval(x,y,r,h,col):
            relief([(x+cos(i*pi/10)*r,y+sin(i*pi/10)*h) for i in range(20)],col)
        for y,w,h in [(-9,57,9),(-16,51,7),(-61,43,45),(-68,51,7),(-75,48,7)]:
            rect(ax-w,floor+y,2*w,h,ink)
            rect(ax-w,floor+y,2*w,1.5,rim)
            rect(ax-w+6,floor+y+2,2*w-12,h-3,mix(ink,stone,.36))
        kanji(ax,floor-43,"奉" if d==1 else "献",19,(92,97,97))
        stroke([(-21,-94),(-36,-113),(-40,-136),(-31,-145),(-25,-137)],stone,10)
        stroke([(-23,-97),(-39,-115),(-42,-136),(-31,-146)],rim,1.5)
        oval(-7,-106,26,22,stone)
        oval(-17,-93,20,17,stone)
        oval(-19,-94,13,12,mix(ink,stone,.65))
        stroke([(-28,-101),(-21,-106),(-13,-105),(-7,-100),(-9,-94)],rim,1.6)
        stroke([(-21,-90),(-11,-89),(-5,-82)],ink,2)
        for j in range(4):
            stroke([(5+j*4,-128),(9+j*4,-123),(6+j*4,-118)],rim,1)
        oval(10,-116,19,25,stone)
        for x in [1,17]:
            stroke([(x,-112),(x+2,-95),(x+8,-81)],stone,10)
            stroke([(x+5,-111),(x+6,-96),(x+12,-81)],rim,1.5)
            oval(x+10,-79,10,4,stone)
        oval(-16,-80,17,5,stone)
        oval(11,-139,19,18,stone)
        for k in range(11):
            t = -.52+k*.38
            x,y = 9-16*cos(t),-137-17*sin(t)
            oval(x,y,7,7,mix(stone,rim,.34))
            oval(x+1,y+1,5,5,stone)
            oval(x,y,2,2,ink)
        relief([(6,-149),(2,-165),(16,-154),(23,-157),(31,-144),(40,-142),
                (39,-134),(27,-132),(31,-123),(17,-120),(7,-135)],stone)
        stroke([(10,-150),(21,-155),(30,-144),(40,-142)],rim,2)
        oval(24,-144,3,2,ink)
        oval(38,-142,4,3,dark)
        gap = 7 if d==1 else 1
        stroke([(23,-134),(36,-134+gap)],ink,gap)
        stroke([(24,-130),(36,-131+gap)],rim,2)
        stroke([(29,-121),(23,-114),(23,-105)],rim,1.5)
        for i in range(3):
            stroke([(24+i*4,-81),(25+i*4,-77)],rim,1)
        stroke([(-14,-118),(-26,-113),(-31,-106)],rim,1.8)

    # Atmospheric separation between the distant hall and the foreground gate.
    fog(canvas,714,mix(horizon,rock,.56),253,140,1.15)
    fog(canvas,804,mix(horizon,rock,.46),905,69,.94)
    canvas.paste(canvas.filter(ImageFilter.GaussianBlur(1.25)))
    timber = Random(183)
    black = (3,5,10)
    lacquer = mix((73,18,15),(116,40,21),daylight)
    bronze = (110,77,48)
    # Myojin torii. Clear span 562 px, from ground to underside of nuki 562 px.
    foot_axis, radius, lean = 326, 45, 30
    head_axis = foot_axis - lean
    for d in [-1,1]:
        foot = C+d*foot_axis
        # Broken reflections on wet granite, widening towards the viewer.
        for yy in range(914,H):
            f = (yy-914)/(H-914)
            x = foot+d*f*12+timber.gauss(0,1+3*f)
            line([(x-49,yy),(x+49,yy)],(*black,round((1-f*.6)*timber.randrange(106,223))),1)
        for j in range(-radius*S,radius*S):
            t = j/(radius*S)
            z = (1-t*t)**.5
            brightness = (.05+.33*z+.54*max(0,-t*d))*timber.uniform(.70,1)
            base = mix(black,lacquer,brightness)
            base = mix(base,(190,60,26),.3*max(0,-d*t)**16)
            base = mix(base,horizon,.38*max(0,t*d)**29)
            x = C+d*head_axis+j/S
            line([(x,253),(x+lean*d,911)],base,.55)
            for _ in range(9):
                y = timber.uniform(265,889)
                q = x+d*lean*(y-253)/658
                length = timber.uniform(6,46)
                line([(q,y),(q+d*lean*length/658,y+length)],(*black,timber.randint(28,102)),.6)
        for v,h,w in [(245,36,106),(362,13,98),(754,129,96),(876,27,111)]:
            x = C+d*(head_axis+lean*(v-253)/658)
            rect(x-w/2,v,w,h,black)
            for j in range(6):
                rect(x+d*(w*.25+j*3),v,3,h,mix(black,rock,j/10))
            for dy in [1,h-5]:
                line([(x-w/2,v+dy),(x+w/2,v+dy)],bronze,1)
            for a in range(-2,3):
                rect(x+a*17-1,v+6,2,2,bronze)
        for v,w in [(902,125),(912,153)]:
            rect(foot-w/2,v,w,11,black)
            line([(foot-w/2,v),(foot+w/2,v)],rock,2)
    # Paired wedges on top of the crosspiece, on both sides of each post.
    for d in [-1,1]:
        axis = C+d*(head_axis+3)
        for sign in [-1,1]:
            a,b = axis+sign*45,axis+sign*73
            poly([(a,325),(b,325),(b,310),(a,317)],lacquer)
            line([(a,317),(b,310)],bronze,1.4)
    rect(C-472,325,944,36,black)
    rect(C-472,325,944,25,mix(black,lacquer,.72))
    for d in [-1,1]:
        rect(C+461*d-11,325,22,36,black)
        rect(C+448*d-1,325,2,36,bronze)
    for width,v,h,bend,c in [(531,214,46,49,lacquer),(556,192,33,55,black)]:
        arc = [(C+i,v-bend*(i/width)**4) for i in range(-width,width+1)]
        poly(arc+[(x-(x-C)*.028,y+h) for x,y in reversed(arc)],c)
        for j in range(1,h):
            tint = mix(c,black,timber.uniform(.12,.64))
            line([(x-(x-C)*.028*j/h,y+j) for x,y in arc],tint,1)
        line(arc,mix(horizon,rock,.54),2)
    # Seat the tablet between the upper timber and the lower edge of the
    # nuki. Both the lacquer and the gold share the gate's daylight veil.
    rect(C-28,236,56,119,black)
    plaque = tablet(daylight, aged, (66*S,128*S))
    px,py = (C-33)*S,229*S
    alpha = plaque.getchannel('A')
    canvas.paste(black,(px,py+2*S,px+66*S,py+130*S),alpha)
    canvas.paste(plaque,(px,py),alpha)
    matte.paste(0,(px,py,px+66*S,py+128*S),alpha)
    # Foliage at the edge of the camera.
    if canopy_side:
        from canopy import canopy
        canopy(canopy_side, ink, rock, poly, line)
    else:
        leaves = Random(174)
        for d in [-1,1]:
            for j in range(68):
                x=C+d*leaves.uniform(650,1020)
                y=leaves.uniform(-131,160)-.0013*(960-abs(x-C))**2
                for k in range(160):
                    xx,yy = leaves.gauss(x,28),leaves.gauss(y,14)
                    w=leaves.uniform(1,7)
                    col=mix(ink,(138,18,49),leaves.random()**3*.62)
                    poly([(xx-w,yy),(xx,yy-w*.78),(xx+w,yy+1),(xx,yy+w*.55)],col)
        # Leaves carried down onto the wet paving stones.
        for _ in range(320):
            xx,yy = leaves.uniform(0,W),leaves.uniform(805,H)
            w = leaves.uniform(1.1,5.3)
            if abs(xx-C)<230 or abs(abs(xx-C)-790)<90:
                continue
            col = mix(ink,(188,46,42),leaves.random()**2*.7)
            poly([(xx-w,yy),(xx,yy-w*.41),(xx+w,yy-.8),(xx,yy+w*.35)],col)
    # Diffuse daylight scattering in damp air and across the wet paving.
    if daylight:
        haze = Image.new("L",(W, H))
        profile = ImageDraw.Draw(haze)
        for y in range(H):
            lift = 16+55*exp(-((y-430)/268)**2)+22*exp(-((y-830)/125)**2)
            profile.line((0,y,W,y),round(daylight*lift))
        canvas.paste(mix(mid,light,.56),(0,0,W*S,H*S),haze.resize(canvas.size))
    # Low-key blue-black grade. Preserve a little scattered light in the sky.
    image = canvas.resize((W,H),Image.Resampling.LANCZOS)
    luma = image.convert("L")
    cold = ImageOps.colorize(luma, (2,4,8), (126,167,193))
    image = Image.blend(cold,image,.29)
    image = image.point([round(i*(.79+.12*daylight)) for i in range(256)]*3)
    # Grazing spill on the lacquer, strongest at the inside silhouette.
    edge = ImageDraw.Draw(image, "RGBA")
    for side in [-1,1]:
        for j in range(36):
            x = C+side*(head_axis-radius+j)
            alpha = round((57*exp(-j/4.5)+26*exp(-j/21))*(1-daylight*.55))
            edge.line((x+side*6,377,x+side*23,753),(171,43,16,alpha))
        edge.line((C+side*277,755,C+side*277,874),(124,43,15,96))
    for side in [-1,1]:
        edge.line([(C+side*i,259-49*(i/515)**4) for i in range(35,516)],(132,56,31,108),1)
    # One low lamp behind the paper screens. Simulate a soft pool of light
    # on the paper, cut by the framing and the door's wooden lattice.
    lantern = Image.new("RGB",(W,H))
    screen = ImageDraw.Draw(lantern)
    flecks = Random(483)
    for x in range(-82,83):
        for y in range(614,735):
            dx,dy = (x-14)/45,(y-688)/40
            radial = exp(-(dx*dx+dy*dy))
            t = .16 + .82*radial
            if abs(x)>40:
                t *= .24 if abs(x)<48 else .42
            if abs(x)<3 or (abs(x)-3)%10<2 or (y-614)%19<2:
                t *= .15
            if y >= 707 or (abs(x)<7 and y>=690):
                t *= .06
            if (abs(x)<20 and y<645) or abs(x)<4:
                t *= .18
            t *= flecks.uniform(.88,1.05)
            screen.point((C+x,y),(int(252*t),int(128*t**1.4),int(43*t**2)))
    # The light grazes a few steps and catches isolated puddles between slabs.
    for i in range(7):
        y = 744+i*8
        for x in range(-120,120):
            v = exp(-((x-7)/72)**2)*(.27-i*.03)*flecks.uniform(.6,1)
            screen.point((C+x,y),(round(236*v),round(108*v),round(42*v)))
    for _ in range(1100):
        x,y = flecks.gauss(16,57),flecks.gauss(912,41)
        if y < 815 or int(y) in (833,852,878,914,967):
            continue
        t = flecks.uniform(.016,.24)*exp(-(x/91)**2)
        screen.line((C+x,y,C+x+flecks.uniform(2,20),y),
                    (round(197*t),round(83*t),round(25*t)))
    for r,gain in [(52,.65),(18,.37),(4,.18)]:
        blur = lantern.filter(ImageFilter.GaussianBlur(r))
        image = ImageChops.screen(image,blur.point([int(i*gain) for i in range(256)]*3))
    image = ImageChops.screen(image,lantern)
    # Discrete inlays. Render after the grade, with their own low
    # luminance ceiling so that the warm lamp remains the focal point.
    inlay = Image.new("RGB",(W,H))
    etch = ImageDraw.Draw(inlay)
    # Reduce contrast as the eyes adapt to daylight. Keep the more distant
    # pair dimmer so that the inner lamps do not compete with the haiden.
    gate, lamps = accents
    power = 1 - .48*daylight

    def light_color(hue, strength):
        return tuple(round(c*power*strength/126) for c in hue)

    puddles = Random(300)
    def scatter(x, base, hue, strength, spread):
        for _ in range(96):
            depth = puddles.expovariate(1/32)
            y = round(base+depth+4)
            if y >= H or y in (914,967,1048):
                continue
            px = x + puddles.gauss(0,spread*(.6+depth/110))
            width = puddles.uniform(1,9)
            k = strength*puddles.uniform(.12,1)*exp(-depth/75)
            etch.line((px-width/2,y,px+width/2,y),light_color(hue,k))

    for d in (-1,1):
        x = C+d*foot_axis
        def trace(pts,col=67):
            etch.line([(x+d*a,y) for a,y in pts],light_color(gate,col),1)
        # Short stepped traces following the bronze foot sleeve.
        for i in [-1,1]:
            trace([(i*43,769),(i*28,769),(i*18,779),(i*9,779)])
            trace([(i*40,775),(i*33,775),(i*24,784),(i*24,801)])
            trace([(i*24,801),(i*24,804)],126)
            trace([(i*42,861),(i*32,861),(i*23,852),(i*14,852)])
        trace([(0,795),(10,806),(0,817),(-10,806),(0,795)],126)
        trace([(-3,806),(0,803),(3,806),(0,809),(-3,806)],126)
        trace([(-12,867),(11,867)],126)
        scatter(x,923,gate,16,15)
        # Segmented circular light behind the stone lantern grille.
        for offset,base,s in [(444,875,.72),(736,1012,1.34)]:
            lx,ly = C+d*offset, round(base-157*s)
            lamp = tuple(c*(.76 if s<1 else .96) for c in lamps)
            # Grazing light over the underside of the stone cap and plinth.
            def facet(points, color):
                etch.line([(lx+round(s*a),ly+round(s*b)) for a,b in points],light_color(lamp,color),1)
            facet([(-55,-35),(-30,-38),(0,-45),(30,-38),(55,-35)],49)
            facet([(-45,-34),(45,-34)],42)
            for sign in [-1,1]:
                facet([(sign*29,-29),(sign*29,28)],41)
                facet([(sign*24,-25),(sign*24,24)],27)
                facet([(sign*52,-37),(sign*30,-49),(0,-79)],22)
                facet([(sign*13,51),(sign*13,120)],17)
            facet([(-39,31),(39,31)],61)
            facet([(-34,39),(34,39)],30)
            for radius,start,end in [(18,8,147),(18,182,333),(14,42,218),(14,253,355)]:
                r = round(radius*s)
                etch.arc((lx-r,ly-r,lx+r,ly+r),start,end,light_color(lamp,126),1)
            # The same eight rays as the gable crest, pierced into the grille.
            for j in range(8):
                a = j*pi/4
                radius = 8 if j%2==0 else 5.5
                facet([(2*cos(a),2*sin(a)),(radius*cos(a),radius*sin(a))],126)
            for dx in (-11,11):
                bar = round(dx*s)
                etch.rectangle((lx+bar-1,ly-round(24*s),lx+bar+1,ly+round(24*s)),(1,5,7))
                facet([(dx,-23),(dx,-13)],32)
                facet([(dx,13),(dx,23)],32)
            for j in range(4):
                px = lx+d*round((13+j*4)*s)
                etch.line((px,ly+round(28*s),px,ly+round(30*s)),light_color(lamp,67))
            scatter(lx,base,lamp,36,11*s)
        # Small indicator lights on the collar at the nuki.
        x = C+d*301
        trace([(-32,368),(-19,368)],126)
        for i in range(3):
            trace([(-13+i*5,368),(-12+i*5,368)],126)
    for r,gain in [(4,1.2),(13,1.7)]:
        glint = inlay.filter(ImageFilter.GaussianBlur(r))
        image = ImageChops.screen(image,glint.point([min(255,int(i*gain)) for i in range(256)]*3))
    image = ImageChops.screen(image,inlay)
    vignette = ramp(Image.radial_gradient("L"),lambda i:96*(i/255)**2.3)
    image.paste((3,4,12),(0,0,W,H),vignette.resize((W,H)))
    grain = Image.frombytes("L",(W,H),Random(42).randbytes(W*H))
    grain = ramp(grain,lambda i:128+(i-127)*.036)
    image = ImageChops.add(image,grain.convert("RGB"),offset=-128)
    image.save(out/f"shrine-{name}.jpg",quality=96,subsampling=0)
    if name=='night':
        matte.crop((0,0,W*S,710*S)).save(out/'sky-mask.png')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name in PALETTES:
        build(name)
