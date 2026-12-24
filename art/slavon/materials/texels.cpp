// Feed a local JPEG to the material sampler without persisting the photograph.
#include <CoreGraphics/CoreGraphics.h>
#include <ImageIO/ImageIO.h>
#include <cstdio>
#include <cstring>
#include <vector>
int main(int argc, char **argv){
    if (argc != 2) return 1;
    auto url = CFURLCreateFromFileSystemRepresentation(nullptr,
      reinterpret_cast<const UInt8 *>(argv[1]), strlen(argv[1]), false);
    auto src = CGImageSourceCreateWithURL(url, nullptr);
    if(!src) return 2;
    auto image = CGImageSourceCreateImageAtIndex(src,0,nullptr);
    if(!image) return 3;
    size_t width=CGImageGetWidth(image), height=CGImageGetHeight(image);
    if(!((width==960 && height==1280)||(width==4032 && height==3024))) return 3;
    auto space = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    std::vector<unsigned char> data(width*height*4);
    auto ctx = CGBitmapContextCreate(data.data(),width,height,8,width*4,space,kCGImageAlphaNoneSkipLast);
    if(!ctx) return 4;
    CGContextDrawImage(ctx,CGRectMake(0,0,width,height),image);
    fwrite(data.data(),1,data.size(),stdout);
    CGContextRelease(ctx); CGColorSpaceRelease(space);
    CGImageRelease(image); CFRelease(src); CFRelease(url);
}
