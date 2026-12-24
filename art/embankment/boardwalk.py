"""Promenade fittings. The origin of each 2 m seat matches Bounds in Godot."""
from math import cos, sin, tau
from random import Random

from mesh import add, mul, sub, unit, cross

SEATS = [(2.76,14),(-2.76,-1.25),(2.76,-15)]
RAIL = -3.49


def palette(g):
    g.material("Iron", "#394155", .37, .68)
    g.material("Rim", "#827361", .32, .67)
    g.material("Copper", "#cc8744", .36, .55)
    g.material("Brass", "#ffc465", .25, .48, light=.054)
    g.material("Bronze", "#795641", .41, .5)
    g.material("Glass", "#ffae49", .27, light=1)
    g.material("Core", "#ffdd89", .25, light=1)
    g.material("Deck", "#ffffff", 1, texture="wood")
    g.material("Oak", "#ffc880", 1, texture="wood")
    g.material("Edge", "#884521", .4)
    g.material("Granite", "#a9a9b5", .67, texture="stone")
    g.material("Coping", "#d9c6ac", .53, texture="stone")
    g.material("Slate", "#5a6374", .67, texture="stone")
    g.material("Dark", "#151d29", .64)
    g.material("Leaf", "#d88625", .61)
    g.material("Flame", "#b54323", .54)
    g.material("Honey", "#f7b746", .51)


def wood_tangents(normals):
    # Horizontal boards have +X across their width. Upright ones use +/- Y.
    return [(1.,0.,0.,-1.) if n[1]>.99 else (0., n[0],0.,-1.) for n in normals]


def decks(g):
    g.group("Deck")
    g.face("Deck",(0,0,0),(6.8,0,0),(0,0,-50),step=.155,uv=(0,0,1.7,12.5))
    g.group("Foundation")
    g.box("Dark",(0,-.415,0),(6.8,.824,50))
    g.box("Slate",(0,-.7,0),(7.32,1.36,180))
    for sign in (-1,1):
        g.box("Granite",(0,-.15,sign*57.5),(7,.294,65),.02)
        for i in range(3):
            g.box("Coping",(0,.05+.1*i,sign*(25.24+i*.48)),(6.82,.1,.48),.013)
        g.box("Granite",(0,.14,sign*31),(6.82,.3,9.12))
    for i in range(40):
        z = -24.375 + i*1.25
        g.box("Granite",(-3.535,-.063,z),(.27,.16,1.246),.012)
        for x in (-3.365,3.365):
            g.box("Bronze",(x,.002,z),(.042,.006,1.248))
            for dz in (-.49,.49):
                g.rod("Rim",(x,.004,z+dz),(x,.008,z+dz),.009,8)
    # A handful of curled five-lobed leaves blown up against the edges.
    g.group("Autumn")
    rnd = Random(87)
    for i in range(280):
        x = rnd.choice([-1,1])*(3.28-rnd.random()**3*3.1)
        z = rnd.uniform(-24.9,24.9)
        s, a = rnd.uniform(.028,.068),rnd.uniform(0,tau)
        pts,norm,uv,faces = g.batch(rnd.choice(["Honey","Leaf","Flame"]))
        b = len(pts)
        pts.append((x,.004,z))
        norm.append((0,1,0))
        uv.append((0,0))
        outline = (.42,1,.57,.88,.4,.72,.24,.31,.31,.24,.72,.4,.88,.57,1)
        for k,r in enumerate(outline):
            t = a+tau*k/len(outline)
            pts.append((x+s*r*cos(t), .005+.014*r*r, z+s*r*sin(t)))
            norm.append((0,1,0))
            uv.append((0,0))
            faces.append((b,b+1+(k+1)%len(outline),b+1+k))


def bench(g,i,x,z):
    g.group("Bench%02d" % i)
    sign = -1 if x>0 else 1
    def p(d,h,w):
        return (x+sign*d,h,z+w)
    for j in range(5):
        d = .255-j*.105
        g.box("Edge",p(d,.437,0),(.098,.044,2),.006)
        g.face("Oak",p(d,.46,0),(.089,0,0),(0,0,-1.986),step=.16,
               uv=(.1/24,j*.187,.9/24,j*.187+.5))
    for j in range(4):
        h = .549+j*.103
        d = -.203-.026*j
        g.box("Edge",p(d,h,0),(.043,.093,2),.007)
        for face in (-1,1):
            g.face("Oak",p(d+face*.022,h,0),(0,.08*sign*face,0),(0,0,1.986),
                   step=.16,uv=(.08/24,j*.24,.92/24,j*.24+.5))
        for w in (-.797,.797):
            g.rod("Copper",p(d+.02,h,w),p(d+.028,h,w),.012,10)
    for w in (-.797,.797):
        g.box("Iron",p(.005,.388,w),(.6,.054,.072),.007)
        for side in (-1,1):
            d = side*.205
            g.box("Iron",p(d,.025,w),(.156,.05,.114),.009)
            g.box("Copper",p(d,.053,w),(.106,.011,.084),.004)
            g.tube("Iron",[p(side*k,y,w) for k,y in
                   [(.205,.04),(.187,.12),(.153,.25),(.155,.33),(.21,.39)]],.039,12)
            g.rod("Rim",p(d-.048,.05,w),p(d-.048,.061,w),.015,6)
            g.rod("Rim",p(d+.048,.05,w),p(d+.048,.061,w),.015,6)
        g.tube("Iron",[p(-.22,.375,w),p(-.24,.51,w),p(-.30,.72,w),p(-.317,.888,w)],.032,12)
        g.rod("Brass",p(-.317,.88,w),p(-.317,.899,w),.035,12)
        g.tube("Iron",[p(.21,.38,w),p(.21,.49,w),p(.266,.568,w),p(.276,.62,w),
                       p(.243,.661,w),p(.184,.685,w),p(-.245,.685,w)],.024,12)
        g.box("Edge",p(.005,.706,w),(.42,.033,.065),.012)
        g.tube("Copper",[p(.17+.07*cos(t*.27),.577+.068*sin(t*.27),w)
                         for t in range(22)],.012,8)
        for side in (-1,1):
            g.tube("Iron",[p(side*(.079+.074*cos(t*tau/20)),.264+.091*sin(t*tau/20),w)
                           for t in range(20)],.014,7,True)
        g.rod("Brass",p(0,.264,w-.034),p(0,.264,w+.034),.026,10)
    g.rod("Iron",p(0,.264,-.80),p(0,.264,.80),.022,10)
    # Enamel inset with a brass lozenge on the back rail.
    g.box("Brass",p(-.178,.549,0),(.007,.061,.163),.003)
    g.box("Iron",p(-.173,.549,0),(.006,.052,.154))
    for k in (-1,0,1):
        g.rod("Brass",p(-.170,.549,k*.045),p(-.164,.549,k*.045),.013,4)


def lantern(g,x,y,z,s=1.0):
    def p(h,r=0,a=0):
        return (x+r*s*cos(a), y+h*s, z+r*s*sin(a))
    def ring(mat,h,r,height):
        g.rod(mat,p(h),p(h+height),s*r,16)
    ring("Iron",0,.125,.052)
    ring("Copper",.046,.139,.018)
    ring("Glass",.064,.108,.269)
    ring("Core",.097,.111,.202)
    for k in range(6):
        a = k*tau/6
        g.rod("Bronze",p(.063,.112,a),p(.34,.138,a),s*.008,6)
        g.rod("Brass",p(.336,.122,a),p(.401,.052,a),s*.006,5)
    ring("Copper",.32,.132,.02)
    ring("Iron",.34,.154,.024)
    ring("Bronze",.364,.118,.023)
    ring("Copper",.387,.083,.012)
    ring("Iron",.399,.047,.03)
    g.ball("Brass",p(.445),.029*s,10,6)


def bollard(g,z,lamp):
    x=RAIL
    def ring(mat,y,r,h):
        g.rod(mat,(x,y,z),(x,y+h,z),r,16)
    g.box("Iron",(x,.054,z),(.255,.074,.297),.012)
    ring("Iron",.073,.122,.11)
    ring("Bronze",.17,.125,.02)
    ring("Iron",.19,.084,.524)
    for k in range(8):
        a=tau*k/8
        xp,zp = x+.084*cos(a),z+.084*sin(a)
        g.rod("Rim",(xp,.217,zp),(xp,.64,zp),.007,5)
    ring("Copper",.635,.096,.018)
    ring("Iron",.653,.108,.131)
    ring("Brass",.784,.114,.019)
    ring("Iron",.803,.122,.046)
    for dz in (-.112,.112):
        g.rod("Bronze",(x-.04,.703,z+dz),(x+.04,.703,z+dz),.033,8)
    if lamp:
        lantern(g,x,.848,z)
    else:
        g.ball("Iron",(x,.836,z),.096,12,6)
        ring("Copper",.924,.029,.026)


def chain(g,z):
    # Oval links alternate between vertical and horizontal planes.
    def c(t):
        return (RAIL,.712-.84*t*(1-t),z+.131+t*2.238)
    for k in range(30):
        t = k/29
        tangent = unit(sub(c(t+.01),c(t-.01)))
        b = (1,0,0) if k%2 else cross(tangent,(1,0,0))
        points = [add(c(t),add(mul(tangent,.054*cos(tau*j/10)),
                               mul(b,.028*sin(tau*j/10)))) for j in range(10)]
        g.tube("Rim",points,.011,6,True)


def assemble(g):
    palette(g)
    decks(g)
    for i,(x,z) in enumerate(SEATS):
        bench(g,i+1,x,z)
    for j in range(21):
        z = -25+2.5*j
        g.group("Quayside%02d" % (j//4))
        bollard(g,z,j%2==0)
        if j<20:
            chain(g,z)
