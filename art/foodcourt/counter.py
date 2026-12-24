"""Kitchen, service island and menu boards. One world unit equals one metre."""
from math import cos, sin, tau, pi
from random import Random

from mesh import unit


def _palette(g):
    # Roughness and metalness are independent of the shared tileable colour maps.
    for name, tint, rough, metallic, tex in (
        ("Gunmetal", "#4c4845", .35, .50, "metal"),
        ("Stainless", "#c5c6cb", .32, .61, "metal"),
        ("Edge", "#edf3f7", .22, .45, "metal"),
        ("Trim", "#c78a49", .30, .58, "metal"),
        ("Quartz", "#fff4df", .31, .03, "stone"),
        ("Dark", "#383235", .35, .12, "stone"),
        ("Oak", "#ce833e", .46, .06, "wood"),
        ("Cedar", "#a5582f", .46, .06, "wood"),
        ("Ceramic", "#4d332c", .25, .06, "tile"),
        ("Glaze", "#604038", .24, .07, "tile"),
        ("Glass", "#d4edf3", .09, .04, None),
        ("Black", "#201d24", .47, .06, None),
        ("Paper", "#fff6e4", .65, .0, None),
        ("Kraft", "#dea869", .79, .0, None),
        ("Pink", "#ff96ac", .38, .0, None),
        ("Cherry", "#b92438", .24, .0, None),
        ("Cocoa", "#65342b", .36, .0, None),
        ("Coffee", "#412c25", .45, .0, None),
        ("Green", "#146051", .37, .1, None),
        ("Red", "#e72726", .40, .0, None),
        ("Fire", "#ff5425", .43, .0, None),
        ("Gold", "#ffb938", .50, .0, None),
        ("Vanilla", "#ffe4a0", .48, .0, None),
        ("Bun", "#e99133", .64, .0, None),
        ("Lettuce", "#95bc30", .62, .0, None),
    ):
        g.material("Kitchen"+name, tint, rough, metallic, texture=tex)
    for name, tint, strength in (
        ("Warm", "#ffce81", .86),
        ("Panel", "#15283c", .44),
        ("Mint", "#78ffbe", .88),
        ("Amber", "#ff882e", .82),
        ("Print", "#bfd9e7", .42),
    ):
        g.material("Kitchen"+name, tint, .32, light=strength)


def _lathe(g, mat, x, y, z, profile, sides=18):
    """Revolve an ordered bottom-to-top silhouette around the vertical axis."""
    p,n,uv,f = g.batch(mat)
    for j,(h,r) in enumerate(profile):
        u,v = profile[max(j-1,0)], profile[min(len(profile)-1,j+1)]
        base = len(p)
        for i in range(sides):
            a = tau*i/sides
            p.append((x+cos(a)*r,y+h,z+sin(a)*r))
            n.append(unit(((v[0]-u[0])*cos(a),u[1]-v[1],(v[0]-u[0])*sin(a))))
            uv.append((i/sides,h))
            if j:
                a,b = base+i,base+(i+1)%sides
                f.extend(((a-sides,a,b),(a-sides,b,b-sides)))
    for row in (0,len(profile)-1):
        start = base + (row-len(profile)+1)*sides
        cap = len(p)
        p.extend(p[start:start+sides])
        n.extend([(0,1 if row else -1,0)]*sides)
        uv.extend((a-x,c-z) for a,_,c in p[start:start+sides])
        for i in range(1,sides-1):
            f.append((cap,cap+i+1,cap+i) if row else (cap,cap+i,cap+i+1))


def _logo(g,x,y,z,size):
    """Raised circular dot and two diagonal orange bars."""
    g.rod("KitchenRed",(x-size*.34,y-.16*size,z-.003),(x-size*.34,y-.16*size,z+.001),.16*size,16)
    for dx in (-.11,.20):
        g.face("KitchenFire",(x+(dx+.098)*size,y,z+.001),
               (.173*size,-.077*size,0),(.265*size,.59*size,0))


def _cup(g,x,y,z,mat="KitchenPaper",straw=True):
    _lathe(g,mat,x,y,z,((0,.033),(.006,.035),(.138,.047),(.141,.047)),16)
    g.rod("KitchenPaper",(x,y+.136,z),(x,y+.144,z),.05,16)
    g.rod("KitchenPaper",(x,y+.143,z),(x,y+.15,z),.045,16)
    if straw:
        g.rod("KitchenRed",(x,y+.147,z),(x+.012,y+.233,z),.0035,8)
    if mat=="KitchenPaper":
        _logo(g,x,y+.066,z+.044,.041)
    else:
        g.rod("KitchenPaper",(x,y+.015,z),(x,y+.021,z),.037,16)


def _casework(g):
    g.group("KitchenBar")
    g.box("KitchenBlack",(-1.5,.459,-3.645),(10.79,.918,.759),step=.24)
    g.box("KitchenGunmetal",(-1.5,.066,-3.263),(10.79,.119,.022))
    g.box("KitchenTrim",(-1.5,.13,-3.259),(10.79,.009,.012))
    # Ribbed oak islands interrupt the broad dark-stone panels at the pickup.
    for j in range(12):
        x=-6.45+.90*j
        if j in (0,3,4,7,8,11):
            for i in range(10):
                g.box("KitchenOak" if (j+i)%3 else "KitchenCedar",
                      (x-.405+i*.09,.532,-3.256),(.08,.762,.049),.005)
        else:
            g.box("KitchenDark",(x,.532,-3.256),(.893,.762,.049),.008,step=.24)
    g.box("KitchenGunmetal",(-1.5,.931,-3.625),(10.786,.052,.796),.007)
    g.box("KitchenWarm",(-1.5,.951,-3.224),(10.77,.009,.009))
    g.box("KitchenQuartz",(-1.5,.991,-3.625),(10.798,.078,.85),.009,step=.139)
    for x in (-5.1,-2.4,.30,2.1):
        g.box("KitchenStainless",(x,1.03,-3.625),(.002,.0008,.816))
    # Inlaid enamel plaque and copper border at the centre of the register.
    g.box("KitchenTrim",(-3.15,.539,-3.228),(.644,.494,.014),.006)
    g.box("KitchenGreen",(-3.15,.539,-3.219),(.625,.475,.015),.005)
    _logo(g,-3.15,.539,-3.21,.42)


def _monitors(g):
    g.group("KitchenBoards")
    for j,x in enumerate((-5.58,-3.54,-1.50,.54,2.58)):
        mat = "KitchenMenu"+str(j)
        g.material(mat,"#ffffff",.32,texture="menu"+str(j),light=.8)
        g.box("KitchenBlack",(x,2.49,-4.923),(1.988,1.139,.084),.009)
        g.face(mat,(x,2.49,-4.88),(1.94,0,0),(0,1.092,0),uv=(0,0,1,1))
        g.box("KitchenGunmetal",(x,1.935,-4.88),(.103,.009,.004))
        g.box("KitchenMint",(x+.927,1.936,-4.88),(.009,.004,.003))
        for s in (-.6,.6):
            g.box("KitchenGunmetal",(x+s,3.115,-4.928),(.05,.13,.043))
        g.box("KitchenWarm",(x,1.919,-4.912),(1.855,.005,.051))


def _readout(g,x,y,z,digits,color,scale):
    bars={"0":"abcefg","1":"cf","2":"acdeg","3":"acdfg","4":"bcdf",
          "5":"abdfg","6":"abdefg","7":"acf","8":"abcdefg","9":"abcdfg"}
    coords=((0,1),(-.5,.5),(.5,.5),(0,0),(-.5,-.5),(.5,-.5),(0,-1))
    for k,digit in enumerate(digits):
        centre=x+(k-(len(digits)-1)*.5)*scale*1.52
        for b in bars[digit]:
            dx,dy=coords[ord(b)-ord("a")]
            w,h=(.85,.137) if dx==0 else (.137,.82)
            g.face(color,(centre+dx*scale,y+dy*scale,z),(w*scale,0,0),(0,h*scale,0))


def _register(g):
    g.group("KitchenRegister")
    x=-2.69
    # Double-sided cashier screen with a separate customer-facing readout.
    g.box("KitchenBlack",(x,1.047,-3.795),(.307,.034,.23),.009)
    g.box("KitchenStainless",(x,1.18,-3.80),(.067,.277,.064),.011)
    g.box("KitchenBlack",(x,1.339,-3.817),(.431,.281,.055),.011)
    g.box("KitchenGunmetal",(x,1.322,-3.78),(.279,.177,.054),.007)
    for i in range(15):
        g.box("KitchenBlack",(x+.015*(i-7),1.282,-3.751),(.008,.053,.005))
    g.box("KitchenBlack",(x,1.367,-3.734),(.249,.105,.043),.008)
    g.box("KitchenPanel",(x,1.367,-3.71),(.228,.086,.009))
    _readout(g,x,1.367,-3.704,"0", "KitchenMint",.023)
    g.tube("KitchenBlack",[(x+.084,1.247,-3.766),(x+.10,1.147,-3.765),
                           (x+.074,1.077,-3.827),(x+.062,1.033,-3.93)],.006,6)
    # Receipt printer, tear edge and printed strip.
    x=-3.624
    g.box("KitchenBlack",(x,1.095,-3.791),(.17,.13,.176),.013)
    g.box("KitchenGunmetal",(x,1.157,-3.791),(.167,.055,.171),.014)
    g.box("KitchenBlack",(x,1.184,-3.746),(.118,.005,.018))
    g.face("KitchenPaper",(x,1.218,-3.735),(.084,0,0),(0,.068,.025))
    for i in range(7):
        g.face("KitchenCoffee",(x,1.196+i*.007,-3.742+i*.00257),
               (.052-.005*(i%3),0,0),(0,.0015,.00055))
    g.box("KitchenMint",(x+.045,1.094,-3.701),(.008,.005,.006))
    # Reader with a sloping keypad, chip slot, NFC rings and green LED.
    x=-3.086
    g.rod("KitchenBlack",(x,1.03,-3.359),(x,1.12,-3.359),.027,12)
    g.box("KitchenBlack",(x,1.042,-3.359),(.134,.024,.149),.008)
    for sign in (-1,1):
        g.box("KitchenGunmetal",(x+sign*.057,1.125,-3.359),(.014,.064,.186),.006)
    g.box("KitchenBlack",(x,1.122,-3.359),(.111,.048,.207),.007)
    g.box("KitchenPanel",(x,1.155,-3.408),(.098,.021,.082),.004)
    _readout(g,x,1.137,-3.254,"0","KitchenMint",.007)
    for r in (.014,.022,.03):
        g.tube("KitchenPrint",[(x-.009+r*cos(i*.18-.72),1.167,-3.41+r*sin(i*.18-.72))
                                for i in range(9)],.00125,5)
    for i in range(4):
        for j in range(4):
            mat="KitchenGunmetal" if j<3 else ("KitchenRed","KitchenGold","KitchenGreen","KitchenGreen")[i]
            g.box(mat,(x+(j-1.5)*.022,1.149,-3.341+i*.021),(.019,.007,.015))
    g.box("KitchenStainless",(x,1.111,-3.255),(.073,.004,.004))
    g.box("KitchenMint",(x+.037,1.168,-3.442),(.007,.005,.005))


def _tray(g,x,z):
    g.box("KitchenGreen",(x,1.04,z),(.409,.019,.296),.006)
    for side in (-1,1):
        g.box("KitchenGreen",(x+side*.202,1.057,z),(.009,.024,.296),.003)
        g.box("KitchenGreen",(x,1.057,z+side*.146),(.408,.024,.009),.003)
    g.box("KitchenPaper",(x,1.051,z),(.38,.003,.273))


def _burger(g,x,y,z):
    _lathe(g,"KitchenBun",x,y,z,((.0,.047),(.005,.056),(.015,.058),(.023,.055)))
    for i in range(12):
        a=tau*i/12
        g.face("KitchenLettuce",(x+.05*cos(a),y+.025,z+.05*sin(a)),
               (.044*cos(a),.012*(i%2),.044*sin(a)),(.04*sin(a),.011,-.04*cos(a)))
    g.rod("KitchenCoffee",(x,y+.024,z),(x,y+.043,z),.058,18)
    g.box("KitchenGold",(x,y+.043,z),(.107,.004,.109))
    g.rod("KitchenRed",(x,y+.045,z),(x,y+.054,z),.052,18)
    _lathe(g,"KitchenBun",x,y,z,((.054,.057),(.063,.06),(.075,.054),(.086,.035),(.088,.018)))
    for j in range(11):
        a = j*2.39
        d=.014+.01*(j%3)
        g.rod("KitchenVanilla",(x+d*cos(a),y+.087-.001*(j%3),z+d*sin(a)),
              (x+d*cos(a)+.002,y+.087-.001*(j%3),z+d*sin(a)+.002),.0014,5)


def _pickup(g):
    g.group("KitchenPickup")
    rng=Random(72)
    # Rail-mounted collection numbers behind the staged takeaway orders.
    for x in (-5.89,-4.63):
        g.rod("KitchenGunmetal",(x,1.03,-3.971),(x,1.79,-3.971),.02,10)
    g.box("KitchenBlack",(-5.26,1.762,-3.97),(1.448,.23,.053),.012)
    for i,number in enumerate(("146","148","151","152")):
        x=-5.78+i*.345
        g.box("KitchenPanel",(x,1.762,-3.94),(.331,.198,.011))
        _readout(g,x,1.77,-3.933,number,"KitchenMint" if i<2 else "KitchenAmber",.047)
    for i,x in enumerate((-6.18,-5.52,-4.77)):
        z=-3.484-.125*(i%2)
        _tray(g,x,z)
        _cup(g,x+.13,1.052,z-.05)
        if i==0:
            g.box("KitchenKraft",(x-.054,1.199,z),(.217,.294,.136),.007)
            _logo(g,x-.054,1.169,z+.07,.122)
            for k in range(3):
                g.box("KitchenKraft",(x-.054,1.339+k*.011,z+.011*k),(.215,.018,.02),.003)
            g.box("KitchenPaper",(x-.031,1.327,z+.032),(.061,.056,.003))
            continue
        _burger(g,x-.089,1.053,z+.042)
        g.box("KitchenRed",(x+.031,1.095,z-.032),(.077,.086,.064),.006)
        for k in range(14):
            a,b=rng.uniform(-.031,.031),rng.uniform(-.024,.024)
            g.rod("KitchenGold" if k%4 else "KitchenVanilla",
                  (x+.031+a,1.127,z-.032+b),
                  (x+.031+a*1.54,rng.uniform(1.158,1.205),z-.032+b*1.31),.0053,4)
        g.box("KitchenVanilla",(x+.092,1.065,z+.065),(.065,.024,.037),.005)
        g.box("KitchenRed",(x+.092,1.078,z+.065),(.064,.005,.039))
    for k in range(9):
        g.box("KitchenGreen",(-4.11,1.042+.013*k,-3.646),(.388,.011,.274),.004)
    for k in range(5):
        g.box("KitchenPaper",(-4.11,1.156+.005*k,-3.646),(.176+.002*k,.005,.118))


def _donut(g,x,y,z,glaze,rng):
    # The glaze is a shallow half-torus, with a different drip on each ring.
    sides=18
    g.tube("KitchenBun",[(x+.038*cos(i*tau/sides),y+.018,z+.038*sin(i*tau/sides))
                         for i in range(sides)],.018,8,True)
    p,n,uv,f=g.batch(glaze)
    for k in range(sides+1):
        a=k*tau/sides
        b=len(p)
        for j in range(6):
            t=pi*.2*j-.16 +(.05-.16*cos(7*a) if j==0 else .09)
            r=.038+.0192*cos(t)
            p.append((x+r*cos(a),y+.018+.0192*sin(t),z+r*sin(a)))
            n.append((cos(t)*cos(a),sin(t),cos(t)*sin(a)))
            uv.append((k/sides,j/5))
            if k and j:
                i=b+j
                f.extend(((i-7,i-6,i),(i-7,i,i-1)))
    for k in range(10):
        a=k*tau/10+rng.uniform(-.29,.29)
        dx,dz=.038*cos(a),.038*sin(a)
        mat=rng.choice(("KitchenPink","KitchenVanilla","KitchenPaper","KitchenCherry"))
        g.rod(mat,(x+dx-.003,y+.037,z+dz-.002),(x+dx+.003,y+.037,z+dz+.002),.0014,4)


def _cake(g,x,y,z,pink):
    for k in range(3):
        g.box("KitchenCocoa" if pink else "KitchenBun",(x,y+.012+k*.025,z),
              (.103,.019,.106),.003)
        g.box("KitchenPink" if pink else "KitchenVanilla",(x,y+.024+k*.025,z),
              (.105,.008,.107),.003)
    _lathe(g,"KitchenPaper",x,y,z,((.078,.022),(.085,.021),(.094,.012)),9)
    g.ball("KitchenCherry",(x,y+.101,z),.012,8,5)


def _muffin(g,x,y,z):
    _lathe(g,"KitchenKraft",x,y,z,((0,.036),(.056,.05)),12)
    _lathe(g,"KitchenCocoa",x,y,z,((.049,.049),(.061,.053),(.075,.049),(.089,.021)),12)
    for i in range(9):
        a=i*tau/9
        g.ball("KitchenCoffee",(x+.035*cos(a),y+.082,z+.035*sin(a)),.006,5,4)


def _pastry(g):
    g.group("KitchenBakery")
    mid=-1.35
    rng=Random(127)
    g.box("KitchenGunmetal",(mid,1.076,-3.595),(1.524,.092,.565),.015)
    g.box("KitchenTrim",(mid,1.119,-3.595),(1.535,.017,.577),.005)
    g.box("KitchenBlack",(mid,1.648,-3.595),(1.528,.033,.572),.009)
    g.box("KitchenWarm",(mid,1.628,-3.397),(1.487,.006,.043))
    for sign in (-1,1):
        x=mid+sign*.748
        for z in (-3.859,-3.331):
            g.box("KitchenTrim",(x,1.38,z),(.024,.516,.024),.003)
            g.box("KitchenGunmetal",(x,1.16,z),(.036,.065,.037),.005)
        g.face("KitchenGlass",(x,1.379,-3.595),(0,0,-.52*sign),(0,.509,0))
    g.face("KitchenGlass",(mid,1.379,-3.331),(1.48,0,0),(0,.509,0))
    for level in range(3):
        y=1.131+.167*level
        g.box("KitchenBlack",(mid,y,-3.595),(1.488,.018,.517),.004)
        g.box("KitchenEdge",(mid,y,-3.330),(1.497,.019,.013))
        g.box("KitchenWarm",(mid,y-.012,-3.381),(1.44,.006,.024))
        for column in range(4):
            x=mid+(column-1.5)*.352
            g.box("KitchenPaper",(x,y+.018,-3.595),(.337,.018,.413),.007)
            g.box("KitchenGreen",(x,y+.016,-3.337),(.14,.051,.011))
            _readout(g,x,y+.015,-3.329,str(89+10*level+10*column),"KitchenPaper",.013)
            for i in (-1,1):
                for j in (-1,1):
                    xx,zz=x+.076*i,-3.57+.087*j
                    if level==2:
                        _donut(g,xx,y+.028,zz,("KitchenPink","KitchenCocoa",
                                                  "KitchenVanilla","KitchenCherry")[column],rng)
                    elif level==1:
                        _cake(g,xx,y+.028,zz,column%2==0)
                    else:
                        _muffin(g,xx,y+.028,zz)


def _dispenser(g,x,z):
    # Six separate nozzles, colour-coded push plates and a grated drip tray.
    g.box("KitchenGunmetal",(x,1.356,z-.13),(.906,.65,.16),.017)
    g.box("KitchenBlack",(x,1.498,z),(.896,.163,.42),.016)
    g.box("KitchenStainless",(x,1.651,z),(.916,.185,.425),.014)
    g.box("KitchenBlack",(x,1.657,z+.208),(.892,.145,.022),.005)
    g.box("KitchenStainless",(x,1.068,z+.015),(.906,.074,.454),.007)
    for i in range(32):
        g.box("KitchenBlack",(x-.413+.0265*i,1.105,z+.106),(.011,.005,.235))
    for i,mat in enumerate(("KitchenRed","KitchenGreen","KitchenGold","KitchenBlack",
                            "KitchenFire","KitchenCherry")):
        a=x-.365+.146*i
        g.box(mat,(a,1.655,z+.221),(.138,.13,.013),.004)
        g.rod("KitchenPaper",(a,1.663,z+.228),(a,1.663,z+.231),.033,16)
        g.rod(mat,(a,1.663,z+.231),(a,1.663,z+.232),.026,16)
        g.box("KitchenStainless",(a,1.503,z+.207),(.111,.145,.015),.005)
        g.box("KitchenGunmetal",(a,1.496,z+.217),(.089,.112,.006))
        _lathe(g,"KitchenBlack",a,1.367,z+.141,((.0,.019),(.017,.020),(.052,.031)),10)
        g.box("KitchenEdge",(a,1.299,z+.078),(.028,.249,.018),.005)
        g.box("KitchenBlack",(a,1.207,z+.08),(.043,.061,.021),.004)
    _cup(g,x-.365,1.108,z+.139,"KitchenGreen",False)


def _coffee(g,x,z):
    g.box("KitchenStainless",(x,1.065,z),(.658,.07,.558),.01)
    g.box("KitchenBlack",(x,1.28,z-.177),(.634,.409,.178),.015)
    for side in (-1,1):
        g.box("KitchenGreen",(x+side*.31,1.308,z-.024),(.046,.481,.473),.017)
    g.box("KitchenStainless",(x,1.479,z),(.666,.209,.536),.014)
    g.box("KitchenBlack",(x,1.481,z+.27),(.642,.14,.012),.005)
    g.box("KitchenTrim",(x,1.402,z+.269),(.64,.015,.013))
    for i in range(20):
        g.box("KitchenGunmetal",(x-.25+.026*i,1.101,z+.108),(.009,.005,.252))
    for side in (-1,1):
        a=x+.128*side
        g.rod("KitchenStainless",(a,1.318,z+.151),(a,1.389,z+.151),.055,12)
        g.rod("KitchenGunmetal",(a,1.311,z+.151),(a,1.330,z+.151),.051,12)
        g.rod("KitchenBlack",(a,1.326,z+.192),(a+side*.07,1.309,z+.368),.014,8)
        g.rod("KitchenBlack",(a,1.287,z+.15),(a,1.312,z+.15),.009,8)
        g.rod("KitchenEdge",(x+side*.247,1.481,z+.276),(x+side*.247,1.481,z+.298),.038,12)
        for i in range(4):
            b=a-.063+.038*i
            g.box("KitchenGunmetal",(b,1.478,z+.282),(.029,.032,.011),.004)
            g.box("KitchenMint" if i==3 else "KitchenPaper",(b,1.481,z+.29),(.014,.007,.006))
        g.tube("KitchenStainless",[(x+side*.254,1.389,z+.166),(x+side*.254,1.303,z+.151),
                                    (x+side*.203,1.202,z+.15)],.009,7)
        g.rod("KitchenBlack",(x+side*.177,1.581,z-.034),(x+side*.177,1.618,z-.034),.088,16)
        _lathe(g,"KitchenCoffee",x+side*.177,1.609,z-.034,
               ((0,.074),(.066,.099),(.141,.1)),16)
        g.rod("KitchenBlack",(x+side*.177,1.75,z-.034),(x+side*.177,1.763,z-.034),.104,16)
    g.rod("KitchenPaper",(x,1.48,z+.276),(x,1.48,z+.285),.048,16)
    g.rod("KitchenRed",(x,1.48,z+.287),(x+.023,1.502,z+.287),.003,5)
    _cup(g,x-.128,1.105,z+.153,"KitchenPaper",False)


def _drinks(g):
    g.group("KitchenDrinks")
    _coffee(g,.07,-3.731)
    _dispenser(g,2.638,-3.706)
    for i in range(4):
        x=1.614+.124*i
        z=-3.738
        g.rod("KitchenStainless",(x,1.03,z),(x,1.255,z),.061,16)
        h=1.237+.014*i
        _lathe(g,"KitchenPaper",x,h-.04,z,((0,.032),(.169,.047)),16)
        for j in range(10):
            base=h+.014*j
            g.rod("KitchenPaper",(x,base,z),(x,base+.005,z),.049,14)
            if j<9:
                g.rod("KitchenGreen",(x,base+.005,z),(x,base+.014,z),.046,14)
    for j in range(3):
        x=.642+.182*j
        z=-3.74
        mat=("KitchenCoffee","KitchenCherry","KitchenGold")[j]
        _lathe(g,mat,x,1.03,z,((0,.06),(.215,.06),(.253,.021)),12)
        g.rod("KitchenPaper",(x,1.08,z),(x,1.19,z),.061,12)
        g.rod("KitchenBlack",(x,1.282,z),(x,1.32,z),.023,12)
        g.rod("KitchenStainless",(x,1.31,z),(x,1.382,z),.01,8)
        g.tube("KitchenBlack",[(x-.025,1.381,z),(x+.043,1.381,z),(x+.065,1.36,z)],.011,8)
    for x in (-6.62,-2.27,1.303,3.575):
        g.box("KitchenGunmetal",(x,1.139,-3.493),(.205,.218,.153),.016)
        g.box("KitchenEdge",(x,1.147,-3.418),(.186,.181,.019),.008)
        g.box("KitchenBlack",(x,1.153,-3.408),(.134,.084,.013),.006)
        g.face("KitchenPaper",(x,1.157,-3.399),(.114,0,0),(0,.067,0))
        g.face("KitchenPaper",(x,1.126,-3.381),(.114,0,0),(0,.053,-.037))
    for i in range(12):
        y=1.032+i*.007
        g.rod("KitchenPaper",(3.239,y,-3.581),(3.239,y+.005,-3.581),.049,12)
        g.rod("KitchenGunmetal",(3.239,y+.005,-3.581),(3.239,y+.007,-3.581),.045,12)


def _back(g):
    g.group("KitchenPass")
    g.box("KitchenDark",(-1.5,1.585,-6.956),(10.794,3.17,.046))
    for j in range(16):
        for i in range(32):
            x=-6.9+(i+.5)*.3375
            y=.099+j*.198
            g.box("KitchenCeramic" if (13*j+i)%5 else "KitchenGlaze",
                  (x,y,-6.92),(.332,.192,.03),.003)
    # Continuous serving bench with steel access doors, handles and splashback.
    g.box("KitchenBlack",(-1.5,.424,-6.515),(10.721,.847,.691))
    g.box("KitchenStainless",(-1.5,.881,-6.51),(10.764,.068,.736),.008)
    g.box("KitchenStainless",(-1.5,1.02,-6.86),(10.71,.265,.056))
    for i in range(18):
        x=-6.558+i*.595
        g.box("KitchenGunmetal",(x,.479,-6.16),(.584,.714,.043),.006)
        g.tube("KitchenEdge",[(x-.13,.789,-6.15),(x-.13,.789,-6.097),
                               (x+.13,.789,-6.097),(x+.13,.789,-6.15)],.009,6)
    # Extraction hoods. Narrow baffles catch the silver highlights.
    for x in (-5.58,-1.50,2.58):
        g.box("KitchenStainless",(x,2.492,-6.285),(1.964,.547,1.062),.025)
        g.box("KitchenBlack",(x,2.494,-5.751),(1.763,.295,.018))
        for i in range(28):
            g.box("KitchenGunmetal",(x+.062*(i-13.5),2.5,-5.727),(.043,.281,.037))
        g.box("KitchenWarm",(x,2.207,-5.913),(1.822,.028,.058))
        g.box("KitchenGunmetal",(x,2.975,-6.49),(.696,.407,.686))
    # Twin warming racks with stackable food boxes.
    for x in (-5.51,-1.27):
        for dx in (-.768,.768):
            g.box("KitchenStainless",(x+dx,1.437,-6.519),(.051,1.05,.674),.011)
        for level in range(4):
            y=.939+level*.323
            g.box("KitchenStainless",(x,y,-6.52),(1.512,.061,.699),.008)
            if level>0:
                g.box("KitchenAmber",(x,y-.032,-6.239),(1.473,.007,.084))
            if level==3:
                continue
            for i in range(6):
                a=x-.609+.244*i
                for box in range(1+(2*i+level)%3):
                    h=y+.047+box*.067
                    g.box("KitchenKraft",(a,h+.014,-6.324),(.186,.054,.21),.006)
                    g.box(("KitchenGreen","KitchenRed","KitchenGold")[(level+i)%3],
                          (a,h+.042,-6.324),(.193,.016,.218),.005)
    for x in (-3.504,.249,3.22):
        g.box("KitchenGunmetal",(x,1.451,-6.493),(1.04,1.072,.692),.016)
        for j in (0,1):
            y=1.211+j*.481
            g.box("KitchenBlack",(x-.069,y,-6.129),(.821,.457,.053),.014)
            g.box("KitchenPanel",(x-.069,y,-6.102),(.733,.296,.009))
            g.box("KitchenEdge",(x-.069,y+.188,-6.073),(.754,.037,.058),.006)
            g.box("KitchenMint",(x+.424,y+.133,-6.144),(.112,.04,.019))
            for k in (0,1):
                g.rod("KitchenBlack",(x+.422,y+.041-.134*k,-6.152),
                      (x+.422,y+.041-.134*k,-6.102),.056,10)
    # Fries station and warming bulbs.
    g.box("KitchenStainless",(1.723,1.042,-6.465),(1.649,.255,.602),.007)
    for i in range(4):
        x=1.12+.398*i
        g.box("KitchenCoffee",(x,1.166,-6.445),(.352,.023,.47))
        g.box("KitchenEdge",(x,1.264,-6.354),(.03,.204,.031))
        g.box("KitchenBlack",(x,1.351,-6.15),(.043,.054,.407),.009)
        g.rod("KitchenStainless",(x,2.19,-6.387),(x,1.806,-6.387),.012,8)
        _lathe(g,"KitchenStainless",x,1.708,-6.387,((0,.128),(.094,.057),(.128,.051)),14)
        g.rod("KitchenAmber",(x,1.691,-6.387),(x,1.71,-6.387),.101,12)


def counter(g):
    _palette(g)
    _casework(g)
    _monitors(g)
    _register(g)
    _pickup(g)
    _pastry(g)
    _drinks(g)
    _back(g)
