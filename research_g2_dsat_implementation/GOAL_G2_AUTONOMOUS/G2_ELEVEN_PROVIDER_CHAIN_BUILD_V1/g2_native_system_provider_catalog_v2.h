#ifndef G2_NATIVE_SYSTEM_PROVIDER_CATALOG_V2_H
#define G2_NATIVE_SYSTEM_PROVIDER_CATALOG_V2_H

/* Generated from the matching Origin15 S22 image and source pins. */
static const struct {
    const wchar_t *path;
    const char *id;
    uint64_t bytes;
    const char *sha256;
} g2_system_providers[] = {
    {L"C:\\Windows\\SYSTEM32\\ntdll.dll", "5eecea8decea5eb1e5592200000001000000000000000000", 2575008, "a0f81bf5c610c0ff0a550adc020a58446f214790c748057bb575042e972e6a34"},
    {L"C:\\Windows\\System32\\KERNEL32.DLL", "5eecea8decea5eb1cb532200000001000000000000000000", 862016, "970e5e15eed7d53c8b88e06ddc71884c31804f1cb5286abf01fbce39b7f0e29f"},
    {L"C:\\Windows\\System32\\KERNELBASE.dll", "5eecea8decea5eb1dd532200000001000000000000000000", 4288152, "9eb6768c3020992f8f616f7edfead6254dd6d4c6042d1468d790ec3004cb4bbc"},
    {L"C:\\Windows\\SYSTEM32\\apphelp.dll", "5eecea8decea5eb16e422200000001000000000000000000", 678520, "055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32"},
    {L"C:\\Windows\\System32\\ADVAPI32.dll", "5eecea8decea5eb11a422200000001000000000000000000", 795272, "85dcf04481d8362bc3b47b9a63db52d7ed9d5af90a28cf3532d9354e568d26a6"},
    {L"C:\\Windows\\System32\\msvcrt.dll", "5eecea8decea5eb1b36d1b00000045000000000000000000", 716104, "fc1447db4e4814cbcb002179a8003a41f383fc417879f628727043cab8c25093"},
    {L"C:\\Windows\\System32\\sechost.dll", "5eecea8decea5eb1bb5f2200000001000000000000000000", 716136, "bfba167e580dd8ceecc0ebf6087fc6dfac4e3a0d5fe53494ae26e7313df00878"},
    {L"C:\\Windows\\System32\\RPCRT4.dll", "5eecea8decea5eb1c75e2200000001000000000000000000", 1182928, "35fa5f92f985cba9b33bc5f17968211d84ebb910d639ba2db8f35596befca6a6"},
    {L"C:\\Windows\\SYSTEM32\\bcrypt.dll", "5eecea8decea5eb138442200000001000000000000000000", 195128, "fb658b74aea2fc655d86e6f567c69e251a527c413a750d3952a7830fc715b446"},
    {L"C:\\Windows\\System32\\kernel.appcore.dll", "5eecea8decea5eb1ca532200000001000000000000000000", 132512, "5da68e8d50b02fb8c90cf3bcd3c511723fc433612d0a441071b6e31f9544cf8d"},
    {L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\VCRUNTIME140.dll", "ea66413a664109314fa71b00000002000000000000000000", 124544, "d5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066"},
};

#define G2_PROVIDER_COUNT (sizeof(g2_system_providers) / sizeof(g2_system_providers[0]))
#endif
