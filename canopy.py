"""Wind-shaped branches and fallen leaves, in screen coordinates."""
from math import cos, sin
from random import Random
from landscape import W,H,mix


def canopy(side, ink, rock, poly, line):
    rng = Random(912)
    u = rng.uniform
    bark = mix(ink,(30,13,14),.34)
    def leaf(x,y,r,a,c):
        dx,dy=r*cos(a),r*sin(a)
        poly([(x-dx,y-dy),(x-dy*.45-dx*.2,y+dx*.45-dy*.2),
              (x+dx,y+dy),(x+dy*.4,y-dx*.4)],c)

    def crown(mirror, paths):
        def X(x):
            return x if mirror < 0 else W-x
        def branch(path):
            for (x,y,r),(a,b,t) in zip(path,path[1:]):
                length = max(1,((x-a)**2+(y-b)**2)**.5)
                nx,ny = (y-b)/length,(a-x)/length
                poly([(X(i+nx*j),k+ny*j) for i,k,j in
                      [(x,y,r),(a,b,t),(a,b,-t),(x,y,-r)]],bark)
                if r>3:
                    line([(X(x),y+r*.65),(X(a),b+t*.65)],mix(bark,rock,.28),1)
        tips=[]
        for path in paths:
            path = [(x,y-max(0,x-198)*.22,r) for x,y,r in path]
            branch(path)
            for x,y,r in path[1:]:
                for _ in range(3 if r<8 else 2):
                    a = u(-1.35,1.3)
                    length = u(24,74)
                    ax,ay = x+length*cos(a),y+length*sin(a)
                    branch([(x,y,min(3,r)),((x+ax)/2,(y+ay)/2+u(-8,8),1),(ax,ay,.4)])
                    for j in range(3):
                        bx,by=ax+u(-14,32),ay+u(-24,20)
                        line([(X(ax),ay),(X(bx),by)],bark,.8)
                        tips.append((X(bx),by))
        for x,y in tips:
            tone=mix(bark,(136,24,40),u(.025,.44))
            for _ in range(54):
                xx,yy=rng.gauss(x,13),rng.gauss(y,9)
                r=u(2,7)
                leaf(xx,yy,r,u(-1.1,1.1),mix(ink,tone,u(.08,1.1)))
    crown(side,[
        [(-28,188,24),(40,140,16),(108,120,12),(182,64,9),(249,48,6),(320,9,4),(389,-15,1)],
        [(90,126,11),(128,72,6),(143,4,4),(175,-27,2)],
        [(175,69,7),(216,85,4),(284,72,2),(325,77,1)],
        [(40,141,8),(90,165,5),(168,152,3),(215,168,1)],
        [(-19,278,12),(36,237,7),(56,186,4),(108,180,1)],
        [(-22,60,20),(72,54,12),(122,8,7),(244,-20,5),(365,8,3),(442,58,1)],
        [(320,7,4),(395,45,2),(461,60,1)],
    ])
    crown(-side,[
        [(-22,108,11),(31,61,6),(86,46,3),(134,7,1)],
        [(-16,8,9),(43,14,4),(98,-16,2)],
    ])

    # A few windrows at the edges, leaving the middle of the approach clear.
    for _ in range(400):
        y=u(806,H)
        x = rng.gauss(275+(y-930)*.65,118) if rng.random()<.68 else u(0,W)
        if side>0:
            x=W-x
        if abs(x-W/2)<224 or abs(abs(x-W/2)-736)<84 or abs(abs(x-W/2)-326)<75:
            continue
        r=u(1.3,4.6)*(1+(y-920)/380)
        c=mix(ink,(191,48,39),rng.random()**2*.75)
        poly([(x-r,y),(x,y-r*.45),(x+r,y+.7),(x,y+r*.36)],c)
