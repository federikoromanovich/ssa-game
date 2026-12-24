// Artwork for in-world panels and outlines for the channel letters.
// All coordinates for the print layouts are in points from the lower left.
import Foundation
import CoreGraphics
import CoreText
import ImageIO

let dest = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let fontURL = URL(fileURLWithPath: "game/ui/pause/fonts/Montserrat.ttf")
let source = CGFont(CGDataProvider(url: fontURL as CFURL)!)!
let srgb = CGColorSpace(name: CGColorSpace.sRGB)!
let atlas = CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(
    URL(fileURLWithPath:"art/foodcourt/dishes.png") as CFURL, nil)!, 0,nil)!
let green = 0x073e34, red = 0xd84028, lemon = 0xffc539, orange = 0xff6a28
let warm = 0xfff2d9, cream = 0xfffaeb, charcoal = 0x27221f, wine = 0x8e3231

func color(_ n: Int) -> CGColor {
    let v = [16,8,0].map { CGFloat((n >> $0) & 255) / 255.0 }
    return CGColor(colorSpace: srgb,components: v+[1])!
}
func font(_ weight: CGFloat) -> CTFont {
    let face = CTFontCreateWithGraphicsFont(source,256,nil,nil)
    let d = CTFontDescriptorCreateCopyWithVariation(CTFontCopyFontDescriptor(face),NSNumber(value:0x77676874),weight)
    return CTFontCreateCopyWithAttributes(face,256,nil,d)
}

func letteringOutlines() throws {
    let f = font(855)
    var contours: [[[Double]]] = []
    var x: CGFloat = 0
    for ch in "ВКУСНО — И ТОЧКА".utf16 {
        var c = ch, glyph: CGGlyph = 0, advance = CGSize.zero
        precondition(CTFontGetGlyphsForCharacters(f,&c,&glyph,1))
        CTFontGetAdvancesForGlyphs(f,.horizontal,&glyph,&advance,1)
        if let path = CTFontCreatePathForGlyph(f,glyph,nil) {
            var line: [[Double]] = []
            var last = CGPoint.zero
            func append(_ p: CGPoint) {
                last = p
                line.append([Double(x+p.x),Double(p.y)])
            }
            path.applyWithBlock { ptr in
                let el = ptr.pointee, p = el.points
                switch el.type {
                case .moveToPoint: line = []; append(p[0])
                case .addLineToPoint: append(p[0])
                case .addQuadCurveToPoint:
                    let a = last
                    for i in 1...8 {
                        let t = CGFloat(i)/8, u = 1-t
                        let px = a.x*u*u + p[0].x*(2*u*t) + p[1].x*t*t
                        let py = a.y*u*u + p[0].y*(2*u*t) + p[1].y*t*t
                        append(CGPoint(x:px,y:py))
                    }
                case .addCurveToPoint:
                    let a = last
                    for i in 1...12 {
                        let t = CGFloat(i)/12, u = 1-t
                        let px = a.x*u*u*u + p[0].x*(3*u*u*t) + p[1].x*(3*u*t*t) + p[2].x*t*t*t
                        let py = a.y*u*u*u + p[0].y*(3*u*u*t) + p[1].y*(3*u*t*t) + p[2].y*t*t*t
                        append(CGPoint(x:px,y:py))
                    }
                case .closeSubpath: contours.append(line)
                @unknown default: fatalError("Font contour")
                }
            }
        }
        x += advance.width+5
    }
    try JSONSerialization.data(withJSONObject:contours).write(to:dest.appendingPathComponent("type.json"))
}
try letteringOutlines()

var ctx: CGContext!
func canvas(_ name: String, _ w: Int, _ h: Int, _ background: Int, draw: ()->Void) {
    ctx = CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,
        space:srgb,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
    rect(background,0,0,CGFloat(w),CGFloat(h))
    ctx.interpolationQuality = .high
    draw()
    let file = dest.appendingPathComponent(name+".png")
    let output = CGImageDestinationCreateWithURL(file as CFURL,"public.png" as CFString,1,nil)!
    CGImageDestinationAddImage(output,ctx.makeImage()!,nil)
    precondition(CGImageDestinationFinalize(output))
}
func rect(_ c:Int, _ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ radius:CGFloat=0) {
    ctx.setFillColor(color(c))
    ctx.addPath(CGPath(roundedRect:CGRect(x:x,y:y,width:w,height:h),cornerWidth:radius,cornerHeight:radius,transform:nil))
    ctx.fillPath()
}
func dot(_ c:Int, _ x:CGFloat,_ y:CGFloat,_ r:CGFloat) {
    ctx.setFillColor(color(c))
    ctx.fillEllipse(in:CGRect(x:x-r,y:y-r,width:2*r,height:2*r))
}
func logo(_ x:CGFloat,_ y:CGFloat,_ scale:CGFloat) {
    ctx.saveGState()
    ctx.translateBy(x:x,y:y)
    ctx.scaleBy(x:scale,y:scale)
    dot(0xfa2437,16,16,16)
    for dx:CGFloat in [47,73] {
        ctx.saveGState()
        ctx.translateBy(x:dx,y:0)
        ctx.rotate(by:.pi/7)
        rect(orange,-10,0,20,60,8)
        ctx.restoreGState()
    }
    ctx.restoreGState()
}
func text(_ s: String,_ c:Int,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ weight:CGFloat=800) {
    let label = NSAttributedString(string:s, attributes:[
        NSAttributedString.Key(kCTFontAttributeName as String):font(weight),
        NSAttributedString.Key(kCTForegroundColorAttributeName as String):color(c)])
    let row = CTLineCreateWithAttributedString(label)
    let box = CTLineGetBoundsWithOptions(row,.useGlyphPathBounds)
    ctx.saveGState()
    ctx.translateBy(x:x,y:y)
    ctx.scaleBy(x:w/box.width,y:h/box.height)
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x:-box.minX,y:-box.minY)
    CTLineDraw(row,ctx)
    ctx.restoreGState()
}
func food(_ n:Int,_ x:CGFloat,_ y:CGFloat,_ side:CGFloat) {
    ctx.saveGState()
    ctx.clip(to:CGRect(x:x,y:y,width:side,height:side))
    let sheetHeight = CGFloat(atlas.height)
    let split: CGFloat = 600
    let row = n<2 ? sheetHeight-split : 0
    let height = n<2 ? split : sheetHeight-split
    ctx.draw(atlas,in:CGRect(x:x-CGFloat(n%2)*side,y:y-side*row/height,width:2*side,height:side*sheetHeight/height))
    ctx.restoreGState()
}
let titles = ["Двойной","Картофель","Мороженое","Айс-латте"]
let briefs = ["Чизбургер","Фри","С клубникой","Карамель"]
let prices = ["259 ₽","109 ₽","149 ₽","159 ₽"]
func promo(_ id:Int,_ product:Int,_ bg:Int,_ accent:Int) {
    canvas("menu"+String(id),1536,864,bg) {
        dot(accent,1325,415,551)
        food(product,728,39,786)
        logo(73,721,1.35)
        text("ВКУСНО — И ТОЧКА",cream,214,731,442,44)
        text(titles[product],cream,72,473,693,125,880)
        let subtitle:CGFloat = [633,249,695,551][product]
        text(briefs[product],lemon,72,309,subtitle,112)
        rect(cream,71,77,405,151,72)
        text(prices[product],bg,132,110,282,81,880)
    }
}
promo(0,0,green,0x126255)
promo(1,1,0xab291c,0xf16a26)
promo(3,2,wine,0xc94742)
promo(4,3,0x15453c,0x218366)

canvas("menu2",1536,864,warm) {
    text("Большое комбо",green,75,643,1386,151,900)
    food(1,235,142,453)
    food(3,857,149,461)
    food(0,444,40,595)
    dot(red,1284,219,167)
    text("399 ₽",cream,1155,184,256,77,870)
    logo(65,49,1.38)
}
canvas("kiosk",900,1600,warm) {
    rect(green,0,1440,900,160)
    logo(44,1477,1.57)
    text("ВКУСНО — И ТОЧКА",cream,217,1494,599,56)
    dot(lemon,562,966,404)
    food(1,331,767,567)
    food(0,27,546,688)
    text("Добро пожаловать!",green,71,421,758,77)
    rect(green,52,153,796,171,78)
    text("Начать заказ",cream,187,209,524,61)
    text("РУС     /     ENG",green,299,49,302,35,670)
}
canvas("order",900,1600,cream) {
    rect(green,0,1440,900,160)
    logo(44,1477,1.57)
    text("Меню",cream,217,1494,208,64)
    text("В зале",cream,654,1502,174,42,650)
    for j in 0...3 {
        let x = CGFloat(j%2)*426+34, y = CGFloat(1-j/2)*546+330
        rect(warm,x,y,400,518,35)
        food(j,x+38,y+175,321)
        text(["Чизбургер","Картофель","Мороженое","Айс-латте"][j],green,x+31,y+117,289,47,780)
        text(prices[j],green,x+31,y+33,171,44,800)
        dot(red,x+340,y+57,40)
        text("+",cream,x+320,y+37,40,40)
    }
    rect(green,39,103,822,167,84)
    text("Мой заказ",cream,108,159,370,54)
    text("368 ₽",cream,597,159,185,54)
}
for (i,label) in ["ВЫДАЧА","КАССА","КОФЕ","ВЫХОД","ПРИЯТНОГО АППЕТИТА!"].enumerated() {
    canvas("label"+String(i),1024,256,green) {
        let w = min(914,CGFloat(label.count)*118)
        text(label,cream,(1024-w)*0.5,i==4 ? 87:59,w,i==4 ? 80:138,790)
    }
}
canvas("queue",1280,720,0x151d1d) {
    rect(green,655,0,625,720)
    text("Готовится",cream,61,578,484,76)
    text("Готово",lemon,788,579,376,79)
    for (j,id) in ["151", "152", "153", "154", "155", "156"].enumerated() {
        text(id,cream,65+CGFloat(j%2)*281,393-CGFloat(j/2)*129,188,77,650)
    }
    for (j,id) in ["145", "146", "148"].enumerated() {
        text(id,cream,865,389-CGFloat(j)*134,209,86)
    }
}
canvas("poster",1024,1536,0xc43821) {
    dot(orange,535,238,648)
    logo(100,1353,1.68)
    text("ВКУСНО — И ТОЧКА",cream,296,1375,609,57)
    text("Двойной",cream,80,1078,869,158,900)
    text("чизбургер",lemon,79,896,864,163,880)
    food(0,71,10,867)
}
for (name,product,bg,accent,word,subtitle) in [
    ("summer",2,wine,0xc94742,"Мороженое","с клубникой"),
    ("coffee",3,green,0x227258,"Айс-латте","Карамель")] {
    canvas(name,1024,1536,bg) {
        dot(accent,535,238,648)
        logo(100,1353,1.68)
        text("ВКУСНО — И ТОЧКА",cream,296,1375,609,57)
        text(word,cream,80,1078,869,158,900)
        text(subtitle,lemon,79,896,864,163,880)
        food(product,71,10,867)
    }
}
