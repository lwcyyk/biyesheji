#define main vector_basic_main
#include "vector_fixture.c"
#undef main

int main(void)
{
    const wchar_t *args[54]; wchar_t values[54][32], replacement[32];
    uintptr_t standard[3]; G2RootVector baseline, result;
    int positions[39] = {-1,-2,-3,5,7,13,14,16,17,19,20,22,23,26,27};
    size_t i,j,k=15, cases=0;
    for (i=29;i<51;++i) positions[k++]=(int)i;
    positions[k++]=52; positions[k++]=53;
    if (k!=39 || vector_basic_main()!=0) return 2;
    for (i=0;i<39;++i) for (j=i+1;j<39;++j) {
        setup(args,values,standard);
        if (!g2_root_vector_shape(54,args,standard,&baseline)) return 3;
        if (positions[j]<0) standard[j]=baseline.handles[i];
        else {
            if (swprintf(replacement,32,L"%llu",(unsigned long long)baseline.handles[i])<0) return 4;
            args[positions[j]]=replacement;
        }
        if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 5;
        ++cases;
    }
    printf("{\"alias_pairs\":%zu,\"state\":\"PASS\",\"synthetic\":true,\"formal_starts\":0}\n",cases);
    return cases==741?0:6;
}
