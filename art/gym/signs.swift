// Run from the project root. Places scoreboard.png alongside signs.png.
import Foundation
import CoreGraphics
import CoreText
import ImageIO

guard CommandLine.arguments.count == 2 else { fatalError("Expected a PNG destination") }
let fontURL = URL(fileURLWithPath: "game/ui/pause/fonts/Montserrat.ttf")
let source = CGFont(CGDataProvider(url: fontURL as CFURL)!)!
let srgb = CGColorSpace(name: CGColorSpace.sRGB)!
let ctx = CGContext(data: nil, width: 2048, height: 2048, bitsPerComponent: 8,
                    bytesPerRow: 0, space: srgb, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!

func ink(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat) -> CGColor {
    CGColor(colorSpace: srgb, components: [r / 255, g / 255, b / 255, 1])!
}

let enamel = ink(18, 54, 91)
let green = ink(7, 81, 64)
let ivory = ink(255, 248, 224)
let ochre = ink(251, 184, 67)
typealias Point = (CGFloat, CGFloat)

func bar(_ color: CGColor, _ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) {
    ctx.setFillColor(color)
    ctx.fill(CGRect(x: x, y: y, width: w, height: h))
}

func line(_ color: CGColor, _ width: CGFloat, _ points: [Point]) {
    ctx.setStrokeColor(color)
    ctx.setLineWidth(width)
    ctx.addLines(between: points.map { CGPoint(x: $0.0, y: $0.1) })
    ctx.strokePath()
}

// Fit the inked glyphs to the sign as a condensed, hand-set lettering stencil.
func lettering(_ text: String, _ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat,
               weight: CGFloat = 790, tracking: CGFloat = 5) {
    let face = CTFontCreateWithGraphicsFont(source, 256, nil, nil)
    let axis = NSNumber(value: 0x77676874) // 'wght'
    let descriptor = CTFontDescriptorCreateCopyWithVariation(CTFontCopyFontDescriptor(face), axis, weight)
    let font = CTFontCreateCopyWithAttributes(face, 256, nil, descriptor)
    let label = NSAttributedString(string: text, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): ivory,
        NSAttributedString.Key(kCTKernAttributeName as String): tracking
    ])
    let row = CTLineCreateWithAttributedString(label)
    let bounds = CTLineGetBoundsWithOptions(row, .useGlyphPathBounds)
    ctx.saveGState()
    ctx.translateBy(x: x, y: y)
    ctx.scaleBy(x: w / bounds.width, y: h / bounds.height)
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x: -bounds.minX, y: -bounds.minY)
    CTLineDraw(row, ctx)
    ctx.restoreGState()
}

// Each band occupies a full quarter of the atlas. Local Y points up.
func panel(_ index: Int, _ draw: () -> Void) {
    ctx.saveGState()
    ctx.translateBy(x: 0, y: CGFloat((3 - index) * 512))
    bar(index == 0 ? green : enamel, 0, 0, 2048, 512)
    ctx.setStrokeColor(ivory)
    ctx.stroke(CGRect(x: 33, y: 33, width: 1982, height: 446), width: 9)
    draw()
    ctx.restoreGState()
}

panel(0) {
    // Exit door and running figure.
    line(ivory, 23, [(105, 88), (105, 418), (285, 418), (285, 404)])
    bar(ivory, 72, 81, 134, 20)
    ctx.setLineJoin(.round)
    ctx.setLineCap(.round)
    ctx.setFillColor(ivory)
    ctx.fillEllipse(in: CGRect(x: 234, y: 317, width: 75, height: 75))
    line(ivory, 33, [(185, 251), (239, 251), (290, 288), (376, 300), (418, 246)])
    line(ivory, 62, [(300, 281), (338, 205)])
    line(ivory, 41, [(331, 210), (263, 189), (233, 108)])
    line(ivory, 41, [(335, 211), (394, 137), (474, 159)])
    lettering("ВЫХОД", 600, 101, 1320, 310, weight: 805, tracking: 11)
}

for (i, title) in ["РАЗДЕВАЛКА", "ИНВЕНТАРНАЯ"].enumerated() {
    panel(i + 1) {
        for y: CGFloat in [33, 479] {
            bar(enamel, 838, y - 10, 372, 20)
            for dx: CGFloat in [-96, 0, 96] {
                line(ochre, 21, [(1003 + dx, y - 17), (1045 + dx, y + 17)])
            }
        }
        lettering(title, 129, i == 0 ? 121 : 138, 1790, i == 0 ? 252 : 236, tracking: 11)
    }
}

panel(3) {
    // The triangular pediment and four columns form one campus emblem.
    line(ochre, 26, [(103, 312), (284, 400), (465, 312)])
    bar(ochre, 144, 285, 280, 20)
    for column in 0..<4 {
        bar(ivory, 161 + 70 * CGFloat(column), 155, 36, 110)
    }
    bar(ochre, 144, 119, 280, 18)
    bar(ochre, 110, 89, 348, 16)
    bar(ochre, 518, 98, 9, 316)
    lettering("КАФЕДРА", 599, 270, 766, 130, weight: 750, tracking: 15)
    lettering("ФИЗВОСПИТАНИЯ", 593, 115, 1340, 119)
}

let url = URL(fileURLWithPath: CommandLine.arguments[1])
let png = CGImageDestinationCreateWithURL(url as CFURL, "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(png, ctx.makeImage()!, nil)
guard CGImageDestinationFinalize(png) else { fatalError("Cannot write \(url.path)") }

// Separate silk-screened face behind the seven-segment lamps.
bar(ink(21, 33, 54), 0, 0, 2048, 1024)
for x: CGFloat in [42, 1494] {
    bar(ink(8, 15, 25), x, 280, 512, 504)
    bar(ochre, x, 205, 512, 7)
}
bar(ink(8, 15, 25), 594, 400, 860, 523)
bar(ink(8, 15, 25), 932, 25, 184, 231)
lettering("ХОЗЯЕВА", 74, 837, 448, 97, tracking: 11)
lettering("ГОСТИ", 1577, 837, 346, 97, tracking: 11)
lettering("ПЕРИОД", 829, 292, 390, 68, tracking: 19)
for x: CGFloat in [85, 1537] {
    for j in 0..<5 {
        ctx.setFillColor(ink(109, 53, 53))
        ctx.fillEllipse(in: CGRect(x: x+95*CGFloat(j), y: 80, width: 49, height: 49))
    }
}
let boardURL = url.deletingLastPathComponent().appendingPathComponent("scoreboard.png")
let board = CGImageDestinationCreateWithURL(boardURL as CFURL, "public.png" as CFString, 1, nil)!
let image = ctx.makeImage()!.cropping(to: CGRect(x: 0, y: 1024, width: 2048, height: 1024))!
CGImageDestinationAddImage(board, image, nil)
guard CGImageDestinationFinalize(board) else { fatalError("Cannot write board") }
