#import <AppKit/AppKit.h>
#import <Vision/Vision.h>
static NSArray *readText(CGImageRef image) {
    VNRecognizeTextRequest *req=[VNRecognizeTextRequest new];
    req.recognitionLevel=VNRequestTextRecognitionLevelAccurate;
    req.usesLanguageCorrection=NO;
    req.recognitionLanguages=@[@"en-US"];
    VNImageRequestHandler *handler=[[VNImageRequestHandler alloc] initWithCGImage:image options:@{}];
    NSError *error=nil;
    if (![handler performRequests:@[req] error:&error]) {NSLog(@"%@",error);exit(1);}
    NSMutableArray *out=[NSMutableArray array];
    for(VNRecognizedTextObservation *obs in req.results) {
        VNRecognizedText *v=[obs topCandidates:1].firstObject;
        if(!v) continue;
        CGRect b=obs.boundingBox;
        [out addObject:@{@"text":v.string,@"confidence":@(v.confidence),
            @"x":@(CGRectGetMidX(b)),@"y":@(1-CGRectGetMidY(b))}];
    }
    return out;
}
int main(int argc,char **argv){
    for(int k=1;k<argc;k++) @autoreleasepool {
        NSString *file=[NSString stringWithUTF8String:argv[k]];
        NSString *dest=[NSString stringWithFormat:@"vision/%@.json",file.lastPathComponent.stringByDeletingPathExtension];
        if([[NSFileManager defaultManager] fileExistsAtPath:dest])continue;
        NSBitmapImageRep *im=(NSBitmapImageRep *)[NSBitmapImageRep imageRepWithContentsOfFile:file];
        CGImageRef page=im.CGImage;
        if(!page)return 1;
        double start=CFAbsoluteTimeGetCurrent();
        NSArray *full=readText(page);
        double mid=CFAbsoluteTimeGetCurrent();
        NSMutableArray *cells=[NSMutableArray array];
        int n=file.lastPathComponent.intValue%3; int xs[3][2]={{320,570},{220,485},{285,520}}; int ys[]={206,176,228}; int steps[]={62,67,57}; for(int i=0;i<12;i++){
            CGImageRef sub=CGImageCreateWithImageInRect(page,CGRectMake(xs[n][i%2]-80,ys[n]-28+steps[n]*(i/2),160,56));
            [cells addObject:readText(sub)];
            CGImageRelease(sub);
        }
        NSDictionary *res=@{@"page":full,@"cells":cells,@"pageSeconds":@(mid-start),@"cropSeconds":@(CFAbsoluteTimeGetCurrent()-mid)};
        if(![[NSJSONSerialization dataWithJSONObject:res options:NSJSONWritingPrettyPrinted error:NULL] writeToFile:dest atomically:YES])return 1;
    }
}
