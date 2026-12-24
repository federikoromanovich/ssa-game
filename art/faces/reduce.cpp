#include "vendor/meshopt/meshoptimizer.h"
#include <vector>
#include <cstdio>
int main(){
    unsigned count,n,target;
    while(fread(&count,4,1,stdin)==1) {
        if(fread(&n,4,1,stdin)!=1||fread(&target,4,1,stdin)!=1)return 1;
        std::vector<unsigned> idx(count),reduced(count);
        std::vector<float> p(3*n);
        if(fread(idx.data(),4,count,stdin)!=count||fread(p.data(),4,n*3,stdin)!=n*3)return 1;
        std::vector<unsigned char> lock(n);
        if(fread(lock.data(),1,n,stdin)!=n)return 1;
        float error=0;
        unsigned length=meshopt_simplifyWithAttributes(reduced.data(),idx.data(),count,p.data(),n,12,
            nullptr,0,nullptr,0,lock.data(),target,
            .00115f,meshopt_SimplifyErrorAbsolute|meshopt_SimplifyPreserveFolds|meshopt_SimplifyRegularizeLight,&error);
        fwrite(&length,4,1,stdout);
        fwrite(reduced.data(),4,length,stdout);
    }
}
