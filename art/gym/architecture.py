"""Architectural shell, millwork and fittings for the 8 m x 10 m training hall."""
from math import sin, cos, tau
from random import Random

BAYS = [-3.6, -1.2, 1.2, 3.6]


def palette(g):
    g.material("Court", "#ffffff", 1, texture="court")
    g.material("Limewash", "#ffe4ae", .88, texture="paint")
    g.material("Pearl", "#ffe9ca", .82, texture="paint")
    g.material("Plaster", "#fff4df", .8, texture="paint")
    g.material("Cream", "#fff3d3", .44, texture="wood")
    g.material("Sash", "#fff9e8", .42, texture="paint")
    g.material("Cove", "#e7d4ae", .54, texture="paint")
    g.material("Shadow", "#363142", .62)
    g.material("Pine", "#d39960", .38, texture="wood")
    g.material("Ochre", "#e99b2b", .44, texture="wood")
    g.material("Honey", "#f7b639", .44, texture="wood")
    g.material("Maple", "#ffbe43", .43, texture="wood")
    g.material("Azure", "#2168ad", .37, texture="wood")
    g.material("Marine", "#164780", .39, texture="paint")
    g.material("Teal", "#2588a3", .42, texture="wood")
    g.material("Lagoon", "#29677d", .39, texture="wood")
    g.material("Glaze", "#416278", .21, .22)
    g.material("Glass", "#82a2a4", .24, .28)
    g.material("Brass", "#e5aa4c", .26, .6)
    g.material("Lamp", "#ffefd3", .4, light=1.35)
    g.material("Board", "#ffffff", .48, texture="scoreboard")
    g.material("RedLED", "#ff4023", .5, light=1)
    g.material("AmberLED", "#ffb01c", .5, light=1)
    g.material("Exit", "#ffffff", .48, texture="signs", light=.4)
    g.material("Enamel", "#ffffff", .48, texture="signs")
    g.material("SportsPrint", "#ffffff", .74, texture="prints")
    g.material("Outside", "#ffffff", 1, texture="campus", light=1)
    g.material("Canvas", "#2875a5", .69, texture="rubber")
    g.material("Tape", "#e9c27a", .53, texture="rubber")
    g.material("Scarlet", "#c94b34", .48, texture="paint")
    g.material("Ink", "#192a42", .4, .14)


def shell(g):
    g.group("Parquet")
    g.face("Court", (0,0,0), (8,0,0), (0,0,-10), .052, (0,0,1,1))
    g.group("Masonry")
    g.face("Limewash", (4,2.775,0), (0,0,10), (0,5.55,0), .095)
    g.face("Pearl", (0,2.775,5), (-8,0,0), (0,5.55,0), .095)
    g.face("Pearl", (0,2.155,-5), (8,0,0), (0,4.31,0), .087)
    g.face("Plaster", (0,5.34,-5), (8,0,0), (0,.42,0), .1)
    g.face("Plaster", (0,5.55,0), (8,0,0), (0,0,10), .14)
    g.face("Plaster", (0,5.68,0), (8.5,0,0), (0,0,-10.28))
    # White side-wall piers separate the four tall window reveals.
    g.box("Limewash", (-4.13,.81,0), (.26,1.62,10))
    g.box("Plaster", (-4.13,5.245,0), (.26,.61,10))
    for z in (-4.8,-2.4,0,2.4,4.8):
        g.box("Limewash", (-4.09,3.28,z), (.34,3.32,.40), .009, .15)
    for z in (-4.84,-1.24,1.24,4.84):
        g.box("Limewash", (3.932,3.24,z), (.154,3.58,.27), .012, .15)
        g.box("Plaster", (3.916,4.94,z), (.198,.15,.365), .01)
    for side in (-1,1):
        g.box("Pine", (0,.058,4.98*side), (8,.116,.04), .006)
        g.box("Cove", (0,5.215,4.925*side), (8,.18,.15), .012)
        g.box("Plaster", (3.86*side,5.175,0), (.285,.34,10), .012,.21)
        g.box("Cove", (3.83*side,5.015,0), (.355,.047,10), .007)

    g.group("Roof")
    for x in range(-7,8):
        g.box("Plaster", (x*.485,5.46,0), (.095,.18,10), .009, .35)
    for z in (-4.8,-2.4,0,2.4,4.8):
        g.box("Plaster", (0,5.268,z), (7.8,.56,.235), .014, .18)
        g.box("Plaster", (0,5.006,z), (7.74,.092,.294), .009, .27)
        for s in (-1,1):
            g.box("Cove", (0,5.33,z+.116*s), (7.65,.075,.05), .004)
    # A perspective backdrop outside the openings is independent of the wall.
    g.group("Campus")
    for z, width, left, right in [(0,24.6,.001,.999), (19.8,15,.0005,.001), (-19.8,15,.999,.9995)]:
        g.face("Outside", (-6.2,4.01,z), (0,0,-width), (0,8.2,0), uv=(left,.001,right,.999))
        g.face("Outside", (-6.2,12.11,z), (0,0,-width), (0,8,0), uv=(left,.0005,right,.001))


def windows(g):
    g.group("Daylight")
    for z in BAYS:
        for i in range(4):
            zz = z+(i-1.5)*.64
            g.box("Sash", (-4.108,3.28,zz), (.138,3.32,.064), .004, .3)
            g.box("Cream", (-4.035,3.28,zz), (.02,3.32,.027), .003)
        for y in [1.672,2.78,3.89,4.89]:
            g.box("Sash", (-4.108,y,z), (.134,.082,2), .004, .22)
            g.box("Cream", (-4.034,y,z), (.017,.035,1.98), .002)
        g.box("Cove", (-4.02,1.599,z), (.405,.086,2.07), .014)
        g.box("Sash", (-4.016,1.646,z), (.43,.035,2.10), .006)
        for i in (-1,1):
            g.box("Zinc", (-4.021,2.085,z+.328*i), (.028,.122,.036), .005)
            g.rod("Zinc", (-4,2.105,z+.33*i), (-3.945,2.105,z+.33*i), .01)
            g.rod("Zinc", (-3.945,2.105,z+.33*i), (-3.945,2.013,z+.33*i), .012)

    g.group("Panelling")
    rng = Random(31)
    for s in (-1,1):
        g.box("Marine", (s*3.925,.146,0), (.15,.292,10), .008,.21)
        g.box("Azure", (s*3.91,.261,0), (.185,.056,10), .006)
        g.box("Pine", (s*3.947,.918,0), (.106,1.25,10))
        for i in range(64):
            z = (i-31.5)*10/64
            g.box(rng.choice(["Honey","Honey","Maple","Ochre"]),(s*3.868,.906,z),
                  (.065,1.226,10/64-.002), .005,.19)
            for y in (.368,1.454):
                g.rod("Brass", (s*3.836,y,z), (s*3.833,y,z), .005, 6)
        g.box("Pine", (3.901*s,1.53,0), (.196,.068,10), .009)
        g.box("Honey", (3.896*s,1.568,0), (.206,.019,10), .004)
        g.box("Ink", (3.845*s,.027,0), (.02,.054,10), .004)

    # Recessed convector grilles and a perforated top rail below each window.
    g.group("Heat")
    for z in BAYS:
        g.box("Cove", (-3.83,.953,z), (.048,.68,1.575), .01)
        g.box("Shadow", (-3.802,.953,z), (.012,.594,1.495))
        for j in range(12):
            g.box("Cream", (-3.78,.687+j*.048,z), (.048,.025,1.49), .003)
        for dz in (-.72,-.36,0,.36,.72):
            g.box("Cove", (-3.76,.953,z+dz), (.021,.59,.026), .002)


def lights(g):
    g.group("Lighting")
    for z in BAYS:
        for s in (-1,1):
            x = s*1.89
            for k in (-1,1):
                g.rod("Rig", (x+.53*k,5.5,z),(x+.53*k,5.152,z),.01,8)
            g.box("Rig", (x,5.167,z), (1.43,.045,.30), .007)
            g.box("Cove", (x,5.114,z), (1.48,.085,.348), .012)
            g.box("Lamp", (x,5.066,z), (1.405,.018,.293), .005)
            for i in range(-5,6):
                g.box("Sash", (x+i*.12,5.05,z), (.01,.02,.303))
            g.box("Cove", (x,5.048,z), (1.43,.016,.018))
            # Surface-mounted floodlights with sprung guards.
            x = s*3.69
            g.rod("Rig", (s*3.92,4.85,z), (x,4.85,z), .028)
            g.box("Ink", (x,4.798,z), (.17,.207,.335), .024)
            g.box("Zinc", (x-.087*s,4.798,z), (.01,.17,.3), .003)
            g.box("Lamp", (x-.094*s,4.798,z), (.012,.15,.279), .002)
            for i in range(-2,3):
                g.rod("Rig", (x-.104*s,4.715,z+i*.06), (x-.104*s,4.88,z+i*.06), .004, 6)


def sign(g, x, y, z, width, row, facing):
    h = width/4
    g.box("Zinc", (x,y,z), (width+.017,h+.017,.023), .006)
    g.face("Enamel" if row else "Exit", (x,y,z+facing*.012), (width*facing,0,0), (0,h,0),
           uv=(.001,.25*row+.001,.999,.25*(row+1)-.001))


def doors(g):
    g.group("Doors")
    for x,s,paint in [(-2.18,1,"Teal"), (2.18,1,"Lagoon"), (0,-1,"Ochre")]:
        def p(dx,y,d):
            return (x+s*dx,y,s*(d-5))
        g.box("Shadow", p(0,1.076,.024), (1.66,2.152,.05))
        g.box("Pine", p(0,2.163,.075), (1.833,.12,.155), .009)
        g.box("Cream", p(0,2.198,.148), (1.87,.031,.034), .004)
        g.box("Zinc", p(0,.01,.111), (1.61,.02,.22), .004)
        for hand in (-1,1):
            g.box("Pine", p(hand*.854,1.079,.075), (.12,2.158,.155), .008)
            g.box("Cream", p(hand*.885,1.075,.149), (.025,2.15,.034), .005)
            g.box(paint, p(hand*.395,1.061,.074), (.775,2.09,.076), .006, .085)
            g.box("Zinc", p(hand*.395,.142,.118), (.721,.195,.015), .004)
            for dx in (.059,.731):
                for y in (.072,.217):
                    g.rod("Rig", p(hand*dx,y,.12),p(hand*dx,y,.128),.006,8)
            # Narrow wired glass and profiled beading.
            g.box("Cream", p(hand*.418,1.591,.12), (.48,.738,.036), .009,.14)
            g.box("Glaze", p(hand*.418,1.591,.139), (.423,.684,.007))
            for j in (-1,0,1):
                g.box("Glass", p(hand*.418+j*.123,1.591,.145), (.004,.682,.004))
                g.box("Glass", p(hand*.418,1.591+j*.171,.145), (.42,.004,.004))
            for y in (.27,1.04,1.88):
                g.rod("Brass", p(hand*.789,y,.131), p(hand*.789,y+.135,.131), .013)
            g.box("Rig", p(hand*.09,1,.122), (.058,.228,.027), .008)
            for y in (.92,1.077):
                g.rod("Zinc", p(hand*.09,y,.127), p(hand*.09,y,.198), .012)
            g.rod("Brass", p(hand*.09,.906,.198),p(hand*.09,1.092,.198), .016)
        if s == 1:
            sign(g,x,2.435,-4.96,.97,1 if x<0 else 2,s)
        else:
            sign(g,x,2.45,4.96,.79,0,s)
            sign(g,-2.36,2.15,4.956,1.5,3,s)


def gallery(g):
    # Shallow glazed upper gallery along the rear wall.
    g.group("Gallery")
    g.box("Pine", (0,4.315,-5.24), (8,.086,.78), .012)
    g.box("Plaster", (0,4.272,-4.953), (8,.099,.18), .008)
    g.box("Glaze", (0,4.737,-5.23), (8,.814,.06))
    for j in range(10):
        x = (j-4.5)*.8
        g.box("Glass" if j>=7 else "Glaze", (x,4.738,-5.177), (.776,.81,.068))
    for i in range(-5,6):
        g.box("Cream", (i*.797,4.741,-5.047), (.045,.825,.21), .003)
    for y in (4.382,4.962,5.115):
        g.box("Cream", (0,y,-5.024), (8,.049,.177), .004)
    # Cups above the exit catch a narrow rim of window light.
    for i, h in enumerate((.272,.34,.435,.321,.248)):
        x = -2.13+(i-2)*.302
        g.box("Ink", (x,4.4,-4.958), (.135,.067,.123), .005)
        g.box("Brass", (x,4.405,-4.891), (.087,.024,.01))
        alloy = "Zinc" if i%2 else "Brass"
        y = 4.397+h
        g.rod(alloy, (x,4.427,-4.958), (x,y-.071,-4.958),.018)
        g.rod(alloy, (x,4.432,-4.958), (x,4.456,-4.958),.054)
        g.ball(alloy, (x,y-.077,-4.958), .073, 16, 8)
        g.rod(alloy, (x,y-.078,-4.958), (x,y,-4.958),.073, 16)
        g.rod(alloy, (x,y-.011,-4.958), (x,y+.004,-4.958),.081, 16)
        for side in (-1,1):
            g.tube(alloy, [(x+side*a,y+b,-4.958) for a,b in
                           ((.055,-.032),(.098,-.018),(.119,-.033),(.111,-.07),(.045,-.146))], .009)


def bench(g, x, z, size):
    g.group("WestSeats" if x<0 else "EastSeats")
    for i in (-1,0,1):
        g.box("Azure", (x+i*.121,.428,z), (.115,.054,size), .009,.137)
    for dz in (-size*.4,0,size*.4):
        g.box("Marine", (x,.376,z+dz), (.388,.055,.092), .006)
        g.box("Marine", (x,.052,z+dz), (.383,.043,.063), .007)
        for j in (-1,1):
            xx = x+j*.131
            g.box("Marine", (xx,.207,z+dz), (.048,.299,.061), .006)
            g.rod("Indigo", (xx,.116,z+dz), (x,.357,z+dz), .013)
            g.box("Tread", (xx,.023,z+dz), (.077,.046,.078), .006)
        for j in (-1,0,1):
            a = (x+j*.121,.457,z+dz)
            g.rod("Zinc", (a[0],.453,a[2]), a, .009, 10)
    g.box("Marine", (x,.318,z), (.055,.065,size-.22), .006,.18)


def details(g):
    g.group("Prints")
    for j in range(3):
        z = -3.015+(j-1)*1.055
        g.box("Pine", (3.968,3.04,z), (.072,1.003,1.003), .008)
        g.box("Cream", (3.93,3.04,z), (.014,.954,.954))
        g.face("SportsPrint", (3.921,3.04,z), (0,0,.91), (0,.91,0),
               uv=(j/3+.001,.002,(j+1)/3-.001,.998))

    g.group("Timekeeper")
    x, y = 2.19,3.405
    g.rod("Ink", (x,y,-5),(x,y,-4.877),.387,64)
    g.rod("Zinc", (x,y,-4.879),(x,y,-4.868),.354,64)
    g.rod("Porcelain", (x,y,-4.869),(x,y,-4.861),.344,64)
    for i in range(60):
        a = i*tau/60
        def at(r):
            return (x+r*sin(a),y+r*cos(a),-4.857)
        g.rod("Ink", at(.254 if i%5==0 else .293), at(.317), .011 if i%5==0 else .004, 6)
    for angle,r,w,mat in [(10.16/12,.189,.016,"Ink"),(10/60,.274,.012,"Ink"),(.562,.295,.005,"Rim")]:
        g.rod(mat,(x,y,-4.839),(x+r*sin(angle*tau),y+r*cos(angle*tau),-4.839),w)
    g.rod("Rim",(x,y,-4.86),(x,y,-4.802),.024)
    # Conduit, grilles and a manual wall alarm.
    for z in (-4.976,4.976):
        s = 1 if z<0 else -1
        g.rod("Cove", (-4,4.049,z),(4,4.049,z),.014)
        for i in range(-5,6):
            g.rod("Rig", (i*.708,4.049,z),(i*.708+.023,4.049,z),.021)
        g.rod("Cove", (-3.377,4.049,z),(-3.377,1.54,z),.014)
        g.box("Scarlet",(-3.377,1.482,z+s*.037),(.145,.159,.112),.012)
        g.box("Porcelain", (-3.377,1.482,z+s*.095),(.116,.088,.012))
        g.box("Rim", (-3.377,1.481,z+s*.105),(.065,.033,.016))
        g.box("Cove",(-2.17,3.388,z+s*.02),(1.05,.41,.068),.012)
        g.box("Shadow",(-2.17,3.388,z+s*.056),(.954,.32,.018))
        for i in range(-3,4):
            g.box("Sash", (-2.17,3.388+i*.044,z+s*.077),(.956,.022,.045),.003)

    g.group("LandingMats")
    for i in range(4):
        x, y = 2.49-.014*i,.103+i*.196
        g.box("Canvas", (x,y,4.454), (1.95,.194,1.02), .039, .135)
        for side in (-1,1):
            g.box("Azure", (x,y+side*.065,3.943), (1.88,.013,.012), .004)
            xx = x+side*.54
            g.tube("Tape", [(xx-.11,y,3.95),(xx-.087,y-.012,3.916),
                            (xx+.087,y-.012,3.916),(xx+.11,y,3.95)],.014,8)
            for d in (-1,1):
                g.box("Tape", (xx+.113*d,y,3.94), (.034,.052,.009),.003)
                g.rod("Brass", (xx+.113*d,y,3.935), (xx+.113*d,y,3.932), .006,8)


def side_hoop(g):
    # Reuse the north bracket with a 90 degree rotation around the vertical.
    g.group("HoopEast")
    for material,(points,normals,uv,faces) in g.groups["HoopNorth"].items():
        g.groups[g.name][material] = (
            [(-z-1,y,x) for x,y,z in points], [(-z,y,x) for x,y,z in normals], uv, faces)


def scoreboard(g):
    g.group("Scoreboard")
    z, y = 3.04, 3.22
    g.rod("Rig", (3.976,y+.26,z), (3.976,5.02,z), .014)
    g.box("Ink", (3.874,y,z), (.252,1.128,2.17), .029, .23)
    g.box("Zinc", (3.748,y,z), (.025,1.094,2.12), .009)
    g.face("Board", (3.734,y,z), (0,0,2.048), (0,1.024,0), uv=(0,0,1,1))
    for i in (-1,1):
        for j in (-1,1):
            g.rod("Rig", (3.752,y+.528*i,z+1.04*j), (3.728,y+.528*i,z+1.04*j), .009, 8)

    def digit(cx, cy, w, h, color, one=False):
        cx, cy = z+(cx-1024)*.001, y+(cy-512)*.001
        t = w*.182
        for i in (-1,0,1):
            active = i and not one
            g.box(color if active else "Shadow", (3.727,cy+h*.5*i,cx), (.009,t,w-t*.66), .003)
        for i in (-1,1):
            for j in (-1,1):
                active = j>0 or not one
                g.box(color if active else "Shadow", (3.727,cy+i*h*.25,cx+j*w*.5),
                      (.009,h*.5-t*.84,t), .003)

    for x in (185,411,1637,1863):
        digit(x,532,.155,.346,"RedLED")
    for x in (721,902,1146,1327):
        digit(x,663,.124,.297,"AmberLED",x==721)
    for sign in (-1,1):
        g.rod("AmberLED", (3.727,y+.151+sign*.058,z), (3.715,y+.151+sign*.058,z),.018,12)
    digit(1024,141,.089,.16,"RedLED",True)


def build(g):
    palette(g)
    shell(g)
    windows(g)
    lights(g)
    doors(g)
    gallery(g)
    details(g)
    side_hoop(g)
    scoreboard(g)
    for side in (-1,1):
        bench(g,side*3.48,0,2.7)
    for z in (-3.12,3.12):
        bench(g,-3.48,z,2.56)
    bench(g,3.48,2.66,2.22)

