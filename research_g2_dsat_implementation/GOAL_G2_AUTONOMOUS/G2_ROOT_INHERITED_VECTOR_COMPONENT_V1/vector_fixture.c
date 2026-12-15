#include <stdio.h>
#include <string.h>
#include "root_inherited_vector_v1.h"

static void setup(const wchar_t **args, wchar_t values[54][32], uintptr_t standard[3])
{
    int i;
    for (i = 0; i < 54; ++i) { swprintf(values[i], 32, L"%d", 1000 + i); args[i] = values[i]; }
    args[1]=L"--observe"; args[4]=L"--root-parent"; args[6]=L"--root-job";
    args[8]=L"--root-pid"; args[10]=L"--root-created"; args[12]=L"--external-raw";
    args[25]=L"--root-source"; args[28]=L"--formal-providers"; args[51]=L"--parent-source";
    standard[0]=100; standard[1]=104; standard[2]=108;
}

int main(void)
{
    const wchar_t *args[54]; wchar_t values[54][32]; uintptr_t standard[3];
    G2RootVector result;
    unsigned passed=0;
    setup(args,values,standard);
    if (!g2_root_vector_shape(54,args,standard,&result) || result.count!=39 ||
        result.handles[3]!=1005 || result.handles[15]!=1029 || result.handles[38]!=1053) return 2;
    ++passed;
    args[29]=args[13];
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 3;
    ++passed;
    setup(args,values,standard); args[52]=args[26];
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 4;
    ++passed;
    setup(args,values,standard); args[7]=L"100";
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 5;
    ++passed;
    setup(args,values,standard); standard[2]=standard[1];
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 6;
    ++passed;
    setup(args,values,standard); args[53]=L"18446744073709551615";
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 7;
    ++passed;
    setup(args,values,standard); args[29]=L"18446744073709551616";
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 8;
    ++passed;
    setup(args,values,standard); args[51]=L"--wrong";
    if (g2_root_vector_shape(54,args,standard,&result) || result.count) return 9;
    ++passed;
    setup(args,values,standard);
    if (g2_root_vector_shape(53,args,standard,&result) || result.count) return 10;
    ++passed;
    printf("{\"state\":\"PASS\",\"cases\":%u,\"shape_only\":true,\"live_handles_tested\":false,\"formal_starts\":0}\n",passed);
    return 0;
}
