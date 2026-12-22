#import <AppKit/AppKit.h>
#import <Vision/Vision.h>
static NSArray *readText(CGImageRef image) {
    VNRecognizeTextRequest *req=[VNRecognizeTextRequest new];
    req.recognitionLevel=VNRequestTextRecognitionLevelAccurate;
    req.usesLanguageCorrection=NO;req.minimumTextHeight=0.001;
    req.recognitionLanguages=@[@"ru-RU",@"en-US"];
    VNImageRequestHandler *handler=[[VNImageRequestHandler alloc] initWithCGImage:image options:@{}];
    NSError *error=nil;
    if (![handler performRequests:@[req] error:&error]) {NSLog(@"%@",error);exit(1);}
    NSMutableArray *out=[NSMutableArray array];
    for(VNRecognizedTextObservation *obs in req.results) {
        VNRecognizedText *v=[obs topCandidates:1].firstObject;
        if(!v) continue;
        CGRect b=obs.boundingBox;
        [out addObject:@{@"text":v.string,@"confidence":@(v.confidence),
            @"w":@(b.size.width),@"h":@(b.size.height),@"x":@(CGRectGetMidX(b)),@"y":@(1-CGRectGetMidY(b))}];
    }
    return out;
}
int main(int argc,char **argv){
 for(int i=1;i<argc;i++)@autoreleasepool {
  NSString *path=[NSString stringWithUTF8String:argv[i]];
  NSBitmapImageRep *im=(NSBitmapImageRep *)[NSBitmapImageRep imageRepWithContentsOfFile:path];
  NSArray *hits=readText(im.CGImage);
  if(![[NSJSONSerialization dataWithJSONObject:hits options:0 error:NULL] writeToFile:[path stringByAppendingString:@".json"] atomically:YES])return 1;
 }
}
