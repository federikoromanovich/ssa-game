"""The non-playable surroundings. Building and lamp silhouettes face the water."""
from math import sin, cos, tau, pi
from random import Random

from boardwalk import lantern


def skyline(g):
    g.material("Dusk", "#ffffff", 1, texture="skyline",light=.82)
    g.material("Current", "#285396", .19, .23)
    g.group("River")
    g.face("Current",(-78.79,-.85,0),(150.42,0,0),(0,0,-300))
    g.group("Skyline")
    p,n,uv,f = g.batch("Dusk")
    for patch in range(4):
        for j in range(49):
            u = j/48
            a = (patch+u-.5)*pi/2-.42
            x,z = sin(a)*112,-cos(a)*112
            for y,v in ((-.95,.976),(63,0)):
                p.append((x,y,z))
                n.append((-sin(a),0,cos(a)))
                uv.append((u*.86,v))
            if j:
                k = len(p)-4
                f.extend(((k,k+2,k+3),(k,k+3,k+1)))

    # Close the cylinder with the same zenith colour, even when looking up.
    g.face("Dusk",(0,62.98,0),(226,0,0),(0,0,226),uv=(0,0,1,0))


def wall(g):
    g.material("Soil","#525746",.9,texture="stone")
    g.material("Facade","#928485",.95,texture="stone")
    g.material("FloorLight","#ffa252",light=.71)
    g.material("Library","#ffd38e",light=.68)
    g.material("Pane","#424960",light=.07)
    g.group("Ground")
    g.box("Soil",(25,-.11,0),(42,1.58,200))
    g.box("Slate",(3.802,.25,0),(.68,.898,148))
    g.box("Iron",(3.47,.125,0),(.08,.14,90))
    for j in range(60):
        g.group("ParkWalk%d" % (j//10))
        z=-29.5+j
        for row in range(2):
            g.box("Granite" if (j+row)%3 else "Slate",(3.61,.245+row*.256,z+row*.5),
                  (.39,.25,.996),.011)
        g.box("Coping",(3.694,.68,z),(.584,.124,.995),.016)
        if j%5==1:
            g.box("Dark",(3.413,.237,z),(.024,.135,.39),.006)
            for k in range(-4,5):
                g.box("Bronze",(3.40,.237,z+k*.04),(.013,.132,.011))
        if j%5==0:
            g.box("Slate",(3.685,.47,z-.5),(.55,.875,.486),.026)
            g.box("Coping",(3.685,.896,z-.5),(.56,.095,.55),.016)
            g.rod("Bronze",(3.398,.513,z-.5),(3.412,.513,z-.5),.122,12)
            g.rod("Copper",(3.391,.513,z-.5),(3.4,.513,z-.5),.089,8)
            g.rod("Iron",(3.38,.513,z-.5),(3.392,.513,z-.5),.067,4)
        for k in range(5):
            g.rod("Iron",(3.93,.74,z-.4+k*.2),(3.93,1.24,z-.4+k*.2),.012,6)
            g.rod("Rim",(3.93,1.09,z-.4+k*.2),(3.93,1.122,z-.4+k*.2),.024,6)
    g.group("Railing")
    for h in (.827,1.216,1.25):
        g.rod("Rim" if h>1.23 else "Iron",(3.93,h,-30),(3.93,h,30),.022,8)
    for z in range(-20,21,10):
        g.group("Boulevard%d" % (z+20))
        x=3.78
        for mat,y,h,r in [("Iron",.94,.26,.159),("Copper",1.20,.04,.166),
                          ("Iron",1.24,.15,.126),("Brass",1.39,.025,.113),
                          ("Iron",1.415,1.45,.066),("Copper",2.50,.071,.089),
                          ("Bronze",2.833,.16,.105)]:
            g.rod(mat,(x,y,z),(x,y+h,z),r,12)
        lantern(g,x,2.95,z,1.95)
        for s in (-1,1):
            g.tube("Iron",[(x,2.54+.017*t+.11*sin(t*pi/8),z+s*(.185-.15*cos(t*pi/8)))
                           for t in range(17)],.021,8)
            g.rod("Brass",(x,2.72,z+s*.18),(x,2.757,z+s*.18),.044,10)
    # A sequence of recessed amber position lights set in the park wall.
    g.group("Guides")
    for z in range(-25,26,5):
        g.box("Iron",(3.39,.375,z),(.033,.15,.247),.011)
        g.box("FloorLight",(3.36,.389,z),(.033,.071,.163))
        for dz in (-.06,0,.06):
            g.box("Bronze",(3.341,.389,z+dz),(.008,.075,.011))


def houses(g):
    rng = Random(540)
    g.group("Houses")
    for i in range(-6,7):
        x,z=rng.uniform(18.5,23),9*i
        stories=rng.randrange(2,5)
        height=3.1*stories+1.4
        g.box(rng.choice(["Facade","Granite","Slate"]),(x+3.5,height*.5,z),(7,height,8.94))
        g.box("Slate",(x+3.5,height+.75,z),(6.64,1.75,8.84))
        g.box("Dark",(x+3.5,height+1.69,z),(6.74,.23,8.95))
        g.box("Granite",(x+1.7,height+1.82,z+.8),(.65,1.45,.87))
        for h in range(stories):
            y=1.28+3.1*h
            g.box("Coping",(x-.04,y+3.03,z),(.42,.17,9))
            for w in range(-3,4,2):
                g.box("Slate",(x-.104,y+1.28,z+w),(.17,1.916,1.18))
                mat=rng.choices(["Pane","Library","FloorLight"],[6,1,1])[0]
                for dz in (-.245,.245):
                    g.face(mat,(x-.194,y+1.27,z+w+dz),(0,0,.43),(0,1.65,0))
                g.box("Iron",(x-.219,y+1.598,z+w),(.061,.053,1.0))
                g.box("Granite",(x-.125,y+.29,z+w),(.49,.144,1.35))


def shore(g):
    skyline(g)
    wall(g)
    houses(g)


def terraces(g):
    """Short stepped landings visually mark the two ends of the level."""
    from grove import GOLD, GREEN, RED, _poplar
    rng = Random(299)
    for sign in (-1,1):
        g.group("StairsNorth" if sign<0 else "StairsSouth")
        # A continuing embankment, then the raised garden beyond the view gates.
        g.box("Granite",(0,-.44,sign*41),(7.23,1.44,12))
        for j in range(10):
            g.box("Coping",(0,.28+.154*j,sign*(38+j*.43)),(7.23,.154,.435),.014)
        g.box("Slate",(0,.27,sign*40),(7.23,.12,4.35))
        g.box("Granite",(1.03,-.05,sign*61.08),(9.46,3.54,38.01))
        g.box("Slate",(-3.5,.345,sign*48),(.47,2.52,12))
        for j in range(11):
            distance = 25.72 + j*1.52
            z = distance*sign
            height = .30+max(0,distance-37.6)*.353
            for x in (-3.345,3.345):
                g.box("Granite",(x,height+.327,z),(.39,.735,.4),.024)
                g.box("Coping",(x,height+.704,z),(.465,.095,.46),.012)
                if j%3==0:
                    lantern(g,x,height+.75,z,.93)
                if j<10:
                    target = .30+max(0,distance+1.52-37.6)*.353
                    for y in (.22,.55):
                        g.rod("Rim",(x,height+y,z),(x,target+y,z+sign*1.52),.029,8)
                for k in range(1,6):
                    a = k/6
                    y = height+max(0,distance+1.52*a-37.6)*.353-max(0,distance-37.6)*.353
                    g.rod("Iron",(x,y,sign*(distance+a*1.52)),(x,y+.56,sign*(distance+a*1.52)),.016,6)
        g.box("Slate",(0,2.25,sign*44), (7.5,1.2,.56))
        g.box("Coping",(0,2.88,sign*44),(7.64,.15,.68),.018)
        for i in range(-4,5):
            _poplar(g,rng,i*1.12,sign*(47+rng.random()*4),rng.uniform(.77,1.22),
                    rng.choice([GOLD, GREEN, RED]))
        # Decorative low stone border and inlaid stripe over the stair nosings.
        for j in range(3):
            g.box("Bronze",(0,.104+j*.10,sign*(25.043+j*.48)),(6.76,.008,.021))
        for j in range(10):
            g.box("Slate",(0,.2985,sign*(26.54+j*1.06)),(6.77,.004,.025))
