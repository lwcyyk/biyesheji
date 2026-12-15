
#include <Python.h>
#include <windows.h>
#include <bcrypt.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

typedef struct {
    const wchar_t *path;
    const char *name;
    DWORD size;
    const char *expected;
    unsigned long long expected_volume;
    const char *expected_id;
    unsigned char *verified;
    unsigned opens;
    unsigned reads;
    unsigned compiler_calls;
} Input;

static Input inputs[] = {
{L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\_collections_abc.py", "Lib/_collections_abc.py", 32089, "d4945c8410c4bab351741b04bca3de066f7c27ed7e38df89e206a96617102ffb", 0xea66413a66410931ULL, "16441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\_weakrefset.py", "Lib/_weakrefset.py", 5893, "91895a451d06e9f521a1171b31b9b19bc9740f35af00d4fa106338ab7167c9ac", 0xea66413a66410931ULL, "17441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\abc.py", "Lib/abc.py", 6538, "e558702a95cdce3febd289da021715d2b92bc43995b8a1bc58dfa1c3d8010287", 0xea66413a66410931ULL, "18441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\argparse.py", "Lib/argparse.py", 101155, "7cc582dcb3b76e2c957f78a3f74e9809d6c311d6aab7bcaa2c9954d0cbff5f30", 0xea66413a66410931ULL, "19441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\ast.py", "Lib/ast.py", 64452, "b515c23dbbc459329d3b802a3aac742cc456d7472e66f7ed6e9dc97e40596d7d", 0xea66413a66410931ULL, "1a441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\codecs.py", "Lib/codecs.py", 36870, "7b7839e53a77961153240aecfe11edc8054d05b1dedd83894450dae21ec05785", 0xea66413a66410931ULL, "1b441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\collections\\__init__.py", "Lib/collections/__init__.py", 52378, "7fdb04dd248ab37909f46d2085bfee56b32d7e91e49ad3a2fad99c453295659b", 0xea66413a66410931ULL, "1c441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\collections\\abc.py", "Lib/collections/abc.py", 119, "9cb4208f99128a0489b6c8e6c61637617dd7d4250c59e065491957eda084dd10", 0xea66413a66410931ULL, "21441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\contextlib.py", "Lib/contextlib.py", 27637, "8b7a477f978a8532852fd81e241c78182516bc4975d672d580a5848a76e11eb6", 0xea66413a66410931ULL, "22441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\copyreg.py", "Lib/copyreg.py", 7614, "c8eda41f05c6bf95a4da4726a530409d2485ae060b8d019b3a8034389a15d3e9", 0xea66413a66410931ULL, "23441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\ctypes\\__init__.py", "Lib/ctypes/__init__.py", 18210, "e0db1242e78267cba0124ee9fe5963b72d1c8a1832bb51a88abcf012a9cbce76", 0xea66413a66410931ULL, "24441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\ctypes\\_endian.py", "Lib/ctypes/_endian.py", 2535, "c5d692bdce10dfee242752620061bab684633bc72445a3def484961ef1bdbf3a", 0xea66413a66410931ULL, "25441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\__init__.py", "Lib/encodings/__init__.py", 5884, "78c4744d407690f321565488710b5aaf6486b5afa8d185637aa1e7633ab59cd8", 0xea66413a66410931ULL, "26441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\aliases.py", "Lib/encodings/aliases.py", 15677, "6fdcc49ba23a0203ae6cf28e608f8e6297d7c4d77d52e651db3cb49b9564c6d2", 0xea66413a66410931ULL, "27441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\ascii.py", "Lib/encodings/ascii.py", 1248, "578aa1173f7cc60dad2895071287fe6182bd14787b3fbf47a6c7983dfe3675e3", 0xea66413a66410931ULL, "28441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\base64_codec.py", "Lib/encodings/base64_codec.py", 1533, "cf9ac7a464f541492486241d1b4bf33e37b45c6499275cc4d69c5a8e564e5976", 0xea66413a66410931ULL, "29441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\big5.py", "Lib/encodings/big5.py", 1019, "98fac6f86a20dd05da197e2058176ebfd47edee7074c3248f5f48fe0fb672d7c", 0xea66413a66410931ULL, "2a441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\big5hkscs.py", "Lib/encodings/big5hkscs.py", 1039, "21d051a00fb5c6a86ba187e0c50e811d659ce00991fd5f5b408f71ebb2ef0f16", 0xea66413a66410931ULL, "2b441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\bz2_codec.py", "Lib/encodings/bz2_codec.py", 2249, "1181a2a89102a2b1d2b2f1f4473236d5d1ececdd0be8fdaa498a3dbe21a185ab", 0xea66413a66410931ULL, "2c441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\charmap.py", "Lib/encodings/charmap.py", 2084, "1b8b5fdb36ce3becc62a6115ed904a17083949ec8aaef5a80f7078cec232f43b", 0xea66413a66410931ULL, "2d441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp037.py", "Lib/encodings/cp037.py", 13121, "fda6ca994d710e4e0c760e0204c29a4273fc0f14ebe3169306d2eb54c9953f58", 0xea66413a66410931ULL, "2e441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1006.py", "Lib/encodings/cp1006.py", 13568, "eaded38b427841bdf280e878f1e26da506e743eaa9429075332af60cce429473", 0xea66413a66410931ULL, "33441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1026.py", "Lib/encodings/cp1026.py", 13113, "f5227237dd7ce5005b16a8e4d8342f0d193193c878e3cf35b9305d22b3b1aaf9", 0xea66413a66410931ULL, "34441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1125.py", "Lib/encodings/cp1125.py", 34597, "f84c7d30ce222e6a50cff1a4c9737173411da108cbd2c9bb57c854480103c470", 0xea66413a66410931ULL, "35441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1140.py", "Lib/encodings/cp1140.py", 13105, "3379d78b244aa905ffe1171a968caaf41b9a0154d1ddc76c05a2abaca2b289fd", 0xea66413a66410931ULL, "36441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1250.py", "Lib/encodings/cp1250.py", 13686, "ebcec1adf9167863fb0bab29708c546300c80a77ef07838c9e0437a59e265970", 0xea66413a66410931ULL, "37441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1251.py", "Lib/encodings/cp1251.py", 13361, "d57f8cfa34494c5acb6692ddb31f616ae2dd89a075d2af6d36b0b7ec2ffe7af1", 0xea66413a66410931ULL, "38441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1252.py", "Lib/encodings/cp1252.py", 13511, "19aa5bee667f5fb387924a813aec9fa1dda47769d09e8483a748bdb202be6a84", 0xea66413a66410931ULL, "39441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1253.py", "Lib/encodings/cp1253.py", 13094, "8c27696dcfb6894b378869bc89f113703fbd1e9b13a83934463d5999b055d1e8", 0xea66413a66410931ULL, "3a441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1254.py", "Lib/encodings/cp1254.py", 13502, "06517ec2f74f1c6562d0a1a500c48ba43f2e6e9d0c3d28356d747f274f1a4c8d", 0xea66413a66410931ULL, "3b441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1255.py", "Lib/encodings/cp1255.py", 12466, "54a1b5087578fa78e5bdd0afa6a9e80e8c5467c1e4226cf6e586cfe7a674a653", 0xea66413a66410931ULL, "3c441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1256.py", "Lib/encodings/cp1256.py", 12814, "ad3768ac2fef2a646b3301c20af705f4d4a1544f22fa8a84241bada27ab84133", 0xea66413a66410931ULL, "3d441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1257.py", "Lib/encodings/cp1257.py", 13374, "d9149d2925b3f719809ef2297e541461079f15c658af207a3e498be314ab2c6b", 0xea66413a66410931ULL, "42441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp1258.py", "Lib/encodings/cp1258.py", 13364, "672e05b51952a82c8dbd5603769195fcedf565e457bb86c0d5bae04955d04630", 0xea66413a66410931ULL, "43441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp273.py", "Lib/encodings/cp273.py", 14132, "6c6aec3b213ea3aebc2c526dd4d121c95d4a25a2fc928a87cd80f8448988185f", 0xea66413a66410931ULL, "44441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp424.py", "Lib/encodings/cp424.py", 12055, "30414c2186ea0802bbf3db034122ddec1f8a10061b97c50871e14b74ee36d0ca", 0xea66413a66410931ULL, "45441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp437.py", "Lib/encodings/cp437.py", 34564, "5c2a5015cd36cf7f561269f33dec4c323093d3d88b0673969accdabdcb9ce2cb", 0xea66413a66410931ULL, "46441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp500.py", "Lib/encodings/cp500.py", 13121, "630f503f9110d98ea3e1529f2f965ebc275a2f78d3de47f8e9b69d35589d764b", 0xea66413a66410931ULL, "47441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp720.py", "Lib/encodings/cp720.py", 13686, "395496001271b92efe5df07fc0ae7c3410d1dd2bdfebbd3e4d8e806c8166beb0", 0xea66413a66410931ULL, "48441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp737.py", "Lib/encodings/cp737.py", 34681, "be3ca1785a3970ec62310710eaf7de82932181b04d06fe4528f8adaba9fb8c4b", 0xea66413a66410931ULL, "49441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp775.py", "Lib/encodings/cp775.py", 34476, "e0dba85b99329d7f16907e620adada06be5216abcb964406c827b569b2cf1aeb", 0xea66413a66410931ULL, "4f441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp850.py", "Lib/encodings/cp850.py", 34105, "257e29f235e2a8790dd68cee45668776648bab809ce8584f893cdd8fd007993c", 0xea66413a66410931ULL, "50441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp852.py", "Lib/encodings/cp852.py", 35002, "cc6faaa9dc4a933127da0aaacd1dc7a44c09266051af56bfe3215ff228636b6b", 0xea66413a66410931ULL, "51441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp855.py", "Lib/encodings/cp855.py", 33850, "7b25c61c9e8c47b218d3fbb801541a2861926ac712843d2113fff90e2074f5ba", 0xea66413a66410931ULL, "52441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp856.py", "Lib/encodings/cp856.py", 12423, "2e52ec5cb1eafa6739b5569b0b98ee89df5f7358b84ccdc8da64e86f017d359f", 0xea66413a66410931ULL, "53441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp857.py", "Lib/encodings/cp857.py", 33908, "8d1b769058bfccdb3c6c70c49a104f5081a2fcc9fad68f7b5eb3e4f67f0b33da", 0xea66413a66410931ULL, "54441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp858.py", "Lib/encodings/cp858.py", 34015, "a24930c4a6ad0ff66dde9a69f2027e4b92c2c9c61dcda2992e940654c606577b", 0xea66413a66410931ULL, "55441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp860.py", "Lib/encodings/cp860.py", 34681, "2dfae7e31d3d9aa3013cff44a4d7ad842f257ac63765a9998436701b629cd86a", 0xea66413a66410931ULL, "56441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp861.py", "Lib/encodings/cp861.py", 34633, "701930d77a2177497586e99bc3fe60f2d4beffb645608f167c76874a72ff405e", 0xea66413a66410931ULL, "57441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp862.py", "Lib/encodings/cp862.py", 33370, "15a2844b6ed9544c6400cf7299b42d0c2bef93c9bee70a9e89f66b8610ad6d6d", 0xea66413a66410931ULL, "5d441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp863.py", "Lib/encodings/cp863.py", 34252, "a3d57f61fce1b98fc81ea8e4ebebaf402fae40bbcdd35d4b8297b9bb49a79aa2", 0xea66413a66410931ULL, "5e441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp864.py", "Lib/encodings/cp864.py", 33663, "15ad8f1fdfdd842c7522241372e7eddda7df687e815692a89157c5f256f21a08", 0xea66413a66410931ULL, "64441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp865.py", "Lib/encodings/cp865.py", 34618, "bdbaded987242ed2a8de7133ec2f61ddcc1c2e9de27816ab7cd0a4c678a3a907", 0xea66413a66410931ULL, "6a441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp866.py", "Lib/encodings/cp866.py", 34396, "9efcc8e85bbd1687272a0991f6d0429a4c06679db2d114b2ac95db27a70f9d13", 0xea66413a66410931ULL, "6b441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp869.py", "Lib/encodings/cp869.py", 32965, "52582d9fb769b24eac7154f18d7dae856588297d6da98f37fb5efd8da883826d", 0xea66413a66410931ULL, "6c441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp874.py", "Lib/encodings/cp874.py", 12595, "fe4752fa2e65741e08a563a31ff914fe71068942ce9c6f4070b1dfd7b25e5e7f", 0xea66413a66410931ULL, "72441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp875.py", "Lib/encodings/cp875.py", 12854, "2fe72632015db2cba2bb4367055551da6fe22051b96d170c7b96fa271c46b257", 0xea66413a66410931ULL, "73441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp932.py", "Lib/encodings/cp932.py", 1023, "99748e28113d2d49f5d666b49b78accd2c6e10a7852f7dd6dece9b5b71aa83c4", 0xea66413a66410931ULL, "79441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp949.py", "Lib/encodings/cp949.py", 1023, "950a7d29467ce0590b4a1137830d43d88d8f20e4035dcaaa8b2a5c3c3f1de962", 0xea66413a66410931ULL, "7f441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\cp950.py", "Lib/encodings/cp950.py", 1023, "27811178b450731fc955b1247656a605d04e5ee98e0d585e4596b94b703a27f6", 0xea66413a66410931ULL, "85441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\euc_jis_2004.py", "Lib/encodings/euc_jis_2004.py", 1051, "9fa426cd9f17629f6320700ed18baa94839304cf1bcabbee7edb501747dc055d", 0xea66413a66410931ULL, "86441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\euc_jisx0213.py", "Lib/encodings/euc_jisx0213.py", 1051, "e28315910da20218dae8b7d5becd81de1e283dfd8b0415a4980d67065de73a0b", 0xea66413a66410931ULL, "87441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\euc_jp.py", "Lib/encodings/euc_jp.py", 1027, "b453a439787b0efa031e43416a7d852a6be705c985e1200693eb96d87ea79cdc", 0xea66413a66410931ULL, "8d441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\euc_kr.py", "Lib/encodings/euc_kr.py", 1027, "633a1a5504bfad04b1ec9c96d44d4ebb3bb99066a218318e7d67d866e20887a6", 0xea66413a66410931ULL, "8e441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\gb18030.py", "Lib/encodings/gb18030.py", 1031, "6c10b4dc49bc63724e539137ede6936304fcca1c97c28d16d89f381e10849521", 0xea66413a66410931ULL, "8f441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\gb2312.py", "Lib/encodings/gb2312.py", 1027, "3d2d567d8d079b78f3f3b566ed52ad2f38af61bf832b7dc28858b0039a032d6b", 0xea66413a66410931ULL, "90441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\gbk.py", "Lib/encodings/gbk.py", 1015, "eff9b8cbc9ad2ef2e10e96afa83d3db1f775ea044aed275b7a35574ae0d8645b", 0xea66413a66410931ULL, "96441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\hex_codec.py", "Lib/encodings/hex_codec.py", 1508, "fc5f0a31b59efe990b86efb98936769f33dd91d912ce55b49a5a4cfc516cd047", 0xea66413a66410931ULL, "9f441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\hp_roman8.py", "Lib/encodings/hp_roman8.py", 13475, "c43cce763d12e8f71a63dbc16641bd87147eaf5f9d9054ea856864b216b2735b", 0xea66413a66410931ULL, "a0441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\hz.py", "Lib/encodings/hz.py", 1011, "025a9531e3046e52d3e039c0be04f9a5a74651d7683a13c7c7ebd4c7dfb5996a", 0xea66413a66410931ULL, "a1441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\idna.py", "Lib/encodings/idna.py", 9710, "9ca58e82d12b171f25d57239ad237dae5c44214a70f2f4f39358c2759b8b9013", 0xea66413a66410931ULL, "a2441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp.py", "Lib/encodings/iso2022_jp.py", 1053, "461a0e7f72eccb8b29f351c4e7926cfbda58e0edd6d0770bd82e0b36c5febe77", 0xea66413a66410931ULL, "a3441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp_1.py", "Lib/encodings/iso2022_jp_1.py", 1061, "63bacad13a979a5519fcaa4f1e1e07b2c7415005167fac3a689408c7d886fabd", 0xea66413a66410931ULL, "a4441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp_2.py", "Lib/encodings/iso2022_jp_2.py", 1061, "5d4248181548b0fc89a9f5ee9cf52ebecb235708ba87d47896ad14130884ef9f", 0xea66413a66410931ULL, "a5441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp_2004.py", "Lib/encodings/iso2022_jp_2004.py", 1073, "b4d1468bcd608b46f38cb0c6ef115510dcf9aa0f71e590792f407efc6e165164", 0xea66413a66410931ULL, "a6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp_3.py", "Lib/encodings/iso2022_jp_3.py", 1061, "3aceaa5661909de14e2861d864443b8472460ce39b99cce5c6965346d47aa5ac", 0xea66413a66410931ULL, "a7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_jp_ext.py", "Lib/encodings/iso2022_jp_ext.py", 1069, "f4c9ed8f3031995faa224bcb10153d2b6144944477d1f27d1a6cc4a879fac34c", 0xea66413a66410931ULL, "a8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso2022_kr.py", "Lib/encodings/iso2022_kr.py", 1053, "1c86362e17944f0bcf68db02f4995bdeea605867795fff7ab4079073f96705e4", 0xea66413a66410931ULL, "a9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_1.py", "Lib/encodings/iso8859_1.py", 13176, "b5cebd515e057d670bf54e10b8a6f162ef3daa7f21b146aee3249160caf3c32d", 0xea66413a66410931ULL, "aa441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_10.py", "Lib/encodings/iso8859_10.py", 13589, "54c886b41819ebb7f4fb34b8dbae1c45f4fc0864f019ecd772676ccfac5fae7b", 0xea66413a66410931ULL, "ab441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_11.py", "Lib/encodings/iso8859_11.py", 12335, "ed5a964470a241b4da7a6cfb718e4149d09644933af38f0497602baab6e563ef", 0xea66413a66410931ULL, "ac441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_13.py", "Lib/encodings/iso8859_13.py", 13271, "7312237e8e5d201d920b4130f057cfdf1b0be9baafaa246826e6d93204fcc206", 0xea66413a66410931ULL, "ad441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_14.py", "Lib/encodings/iso8859_14.py", 13652, "82778b995a0ee87c5f1180fcc52900359eee15bd9a6e3a0e25f0d963e0b2a343", 0xea66413a66410931ULL, "ae441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_15.py", "Lib/encodings/iso8859_15.py", 13212, "01976a81811873dc9a0c79db9fc00d1c30103487f3c6bc3a6d81b4043cd48e02", 0xea66413a66410931ULL, "b3441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_16.py", "Lib/encodings/iso8859_16.py", 13557, "b5ac8f5a5d8f84c0f903b2b7c342184758d590d8bcf810d561f942fe5b372d66", 0xea66413a66410931ULL, "b4441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_2.py", "Lib/encodings/iso8859_2.py", 13404, "2b57cab6111cae9021505e3ae1b2adbbfc344ec48165fda322f6b069fbb18adc", 0xea66413a66410931ULL, "b5441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_3.py", "Lib/encodings/iso8859_3.py", 13089, "4ffdf89004bf0c5230caa7079f7ca3142fc112f8b923ddb2c7358369d2d3c242", 0xea66413a66410931ULL, "b6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_4.py", "Lib/encodings/iso8859_4.py", 13376, "87bd130daa0eaef3e4cb465e10cffb2bcd194ff74097e0c186b4b8eb7be41ac5", 0xea66413a66410931ULL, "b7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_5.py", "Lib/encodings/iso8859_5.py", 13015, "9961d96cc7b9fdf011ebcaaeaeca7b50b8670fadbd7b75fde66192f8c1f68f30", 0xea66413a66410931ULL, "b8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_6.py", "Lib/encodings/iso8859_6.py", 10833, "4840e68014346517680f593ca22f67133c39ba7e46f34b9be62c980a728448c6", 0xea66413a66410931ULL, "b9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_7.py", "Lib/encodings/iso8859_7.py", 12844, "b352eca3b819488f64fb3338fd93f39c1e30f32bb13f2f9c577925e58f2960e4", 0xea66413a66410931ULL, "ba441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_8.py", "Lib/encodings/iso8859_8.py", 11036, "4cf9e8a8bbe04accb1c1a80853efb19ae0772d18f81e270adefc1b2386cb368e", 0xea66413a66410931ULL, "bb441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\iso8859_9.py", "Lib/encodings/iso8859_9.py", 13156, "84d9b15263e81685f7513c5ab45caf80b2f73c301c68e659f7162c1b1882d359", 0xea66413a66410931ULL, "bc441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\johab.py", "Lib/encodings/johab.py", 1023, "9586615917afd3d848c1c4328656603b2834af6115f2aec932fccc935e1a60fb", 0xea66413a66410931ULL, "bd441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\koi8_r.py", "Lib/encodings/koi8_r.py", 13779, "4d4e353aee8039bb71e2145a6e68fe1e6833a1b4250b70ee0ac5ec70bbb8c51d", 0xea66413a66410931ULL, "be441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\koi8_t.py", "Lib/encodings/koi8_t.py", 13193, "9c9043814abdbe7dc39ff98f3857d5d110a84c978ad2304158d810a4e9eacef1", 0xea66413a66410931ULL, "c3441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\koi8_u.py", "Lib/encodings/koi8_u.py", 13762, "d449f9858e357fa8c2edbd4b9fe739337e9f201cac3ded20f99bfcecd4970ff7", 0xea66413a66410931ULL, "c4441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\kz1048.py", "Lib/encodings/kz1048.py", 13723, "76beb30e98a911f72f97609a2373782573c17c88a5fb3537db338aa382979ffc", 0xea66413a66410931ULL, "c5441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\latin_1.py", "Lib/encodings/latin_1.py", 1264, "b75503e532a27c636477396c855209ff5f3036536d2a4bede0a576c89382b60c", 0xea66413a66410931ULL, "c6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_arabic.py", "Lib/encodings/mac_arabic.py", 36467, "5eafd9a3136abfbd8ed52df9c90203c7a283e7429ed60502a87a02511e0fb777", 0xea66413a66410931ULL, "c7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_croatian.py", "Lib/encodings/mac_croatian.py", 13633, "a880cd05c82a8d11a29c65ee86a396def3344465dd71441b0bb4a73826024953", 0xea66413a66410931ULL, "c8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_cyrillic.py", "Lib/encodings/mac_cyrillic.py", 13454, "83616786a1c6308b03a0dc82536908d24d0974b2248d67393d613fe558cea4bd", 0xea66413a66410931ULL, "c9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_farsi.py", "Lib/encodings/mac_farsi.py", 15170, "f5763c38fb4ab0423fafe2fdca34d6f9932ac7f1a74c0cd8109d60234c7dc624", 0xea66413a66410931ULL, "ca441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_greek.py", "Lib/encodings/mac_greek.py", 13721, "63016a323ddf98cb3aa9cfa78f3bab4768bedbfe9a5262a36a5aecb13d291f6e", 0xea66413a66410931ULL, "cb441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_iceland.py", "Lib/encodings/mac_iceland.py", 13498, "753cc1ac635caa7e1b4630fbcebef8db8db332c098154a5b11f652912bf64f37", 0xea66413a66410931ULL, "cc441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_latin2.py", "Lib/encodings/mac_latin2.py", 14118, "31670da18ce8b5394cd53fe6bf216268e7e8eae4c0247532e420e2e103727d50", 0xea66413a66410931ULL, "cd441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_roman.py", "Lib/encodings/mac_roman.py", 13480, "230367d96aef8e8d7f185b4acfb84923714f39ddbcbf9cf38a06bf6f5d621c22", 0xea66413a66410931ULL, "d2441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_romanian.py", "Lib/encodings/mac_romanian.py", 13661, "49630cf035c19e896a123ed6e5fee18b5e485123daf2f15da38bf727ff387bee", 0xea66413a66410931ULL, "d3441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mac_turkish.py", "Lib/encodings/mac_turkish.py", 13513, "99758a5cad2825cb3be3fa5d031e0821e4eba910a46f417fd890207b9b6be77b", 0xea66413a66410931ULL, "d4441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\mbcs.py", "Lib/encodings/mbcs.py", 1211, "f6ed445ed537c9f856d8defe8b56505727737d0dc9348d0a877abedab4bdd864", 0xea66413a66410931ULL, "d5441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\oem.py", "Lib/encodings/oem.py", 1019, "481656d3a35f792d0e5109e3f821e6dbfcf097163a19b0cdfcbff3b3db99292f", 0xea66413a66410931ULL, "d6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\palmos.py", "Lib/encodings/palmos.py", 13519, "eccf7418adefcc2a59e9a07fc4e34363bd62f7e878d48c8a02730a8ed1c584c8", 0xea66413a66410931ULL, "d7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\ptcp154.py", "Lib/encodings/ptcp154.py", 14015, "0eabcb2c287d335e86b71b0abe5718bd6ddc9aaee234f0f0f2363845d2926d8d", 0xea66413a66410931ULL, "d8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\punycode.py", "Lib/encodings/punycode.py", 6883, "34edc8fb1c50e4d1cbaa1e008bb491cd7c12116c316e51974f333fe7b628eb7c", 0xea66413a66410931ULL, "d9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\quopri_codec.py", "Lib/encodings/quopri_codec.py", 1525, "502a213c34c05a94ed063ee03f47680bd6efbb35036e06fb4dc809bf398cfa64", 0xea66413a66410931ULL, "da441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\raw_unicode_escape.py", "Lib/encodings/raw_unicode_escape.py", 1332, "fa6328486b8f5a5cbd10e377e80adb8cf94acbbe19c38b4e1bf708d831a80a3a", 0xea66413a66410931ULL, "db441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\rot_13.py", "Lib/encodings/rot_13.py", 2448, "14767f475acdc0bf48e6272280dd15b80efaecafb93c06be21136f83dd1ee7e4", 0xea66413a66410931ULL, "dc441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\shift_jis.py", "Lib/encodings/shift_jis.py", 1039, "ad4ac50ebf58294304e412cc0f1b12980988dd6edc414e4110029c0a1abbe966", 0xea66413a66410931ULL, "dd441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\shift_jis_2004.py", "Lib/encodings/shift_jis_2004.py", 1059, "d21c5930f21063ea78fea3b0f76dfb8fd92858d2a4a200064a52126a43dd1a99", 0xea66413a66410931ULL, "de441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\shift_jisx0213.py", "Lib/encodings/shift_jisx0213.py", 1059, "2c8d0b93bb36edf31c1236b1b4d1c0008553868bd2fc9137570115b96b834f2e", 0xea66413a66410931ULL, "df441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\tis_620.py", "Lib/encodings/tis_620.py", 12300, "647c4719e2c1a7375105e15a89b377c66f6b699977dcabbb71d923a4607b7902", 0xea66413a66410931ULL, "e4441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\undefined.py", "Lib/encodings/undefined.py", 1299, "85bba5c5e1007cd8c1ade5c0214bcc825396d2bbd02054e62a9f162104748b64", 0xea66413a66410931ULL, "e5441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\unicode_escape.py", "Lib/encodings/unicode_escape.py", 1304, "507e7ca8f18df639fd823d7cc23ce4028a3550ceefdfa40b3c76f81d1a94531d", 0xea66413a66410931ULL, "e6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_16.py", "Lib/encodings/utf_16.py", 5236, "6c36257f7b8d214473560d195e71bccef0c69a53e1e52d2800b7a7890aad7e58", 0xea66413a66410931ULL, "e7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_16_be.py", "Lib/encodings/utf_16_be.py", 1037, "3357196f3fa52433326a6626880e34964e00c5570aee50e9a0a0a7c6d86f6e4f", 0xea66413a66410931ULL, "e8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_16_le.py", "Lib/encodings/utf_16_le.py", 1037, "3aedaf3eb49769282daef1eaedfd4fa1c31fe5eebeff67fe2307c89dc2e2fd80", 0xea66413a66410931ULL, "e9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_32.py", "Lib/encodings/utf_32.py", 5129, "2072eece5f6026ad2d3549ab193a9e38894ea15ca9d5b3cd408fd6b116acc0c2", 0xea66413a66410931ULL, "ea441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_32_be.py", "Lib/encodings/utf_32_be.py", 930, "cbba20e1f6d0879c7c4293446c371a9f79e7c90bf3c78a77a9b8fc72b18915dd", 0xea66413a66410931ULL, "eb441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_32_le.py", "Lib/encodings/utf_32_le.py", 930, "9134b91047d85b442898d59effe23e7e0cf4167ca341ae31119a731dbf880a7b", 0xea66413a66410931ULL, "ec441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_7.py", "Lib/encodings/utf_7.py", 946, "9ff32314f4f1fa074f206bbf7fdb851504e5313128636d73b4bf75b886e4a87d", 0xea66413a66410931ULL, "ed441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_8.py", "Lib/encodings/utf_8.py", 1005, "ba0cac060269583523ca9506473a755203037c57d466a11aa89a30a5f6756f3d", 0xea66413a66410931ULL, "ee441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\utf_8_sig.py", "Lib/encodings/utf_8_sig.py", 4133, "1ef3da8d8aa08149e7f274dc64dbfce2155da812e5258ca8e8f832428d3b5c2d", 0xea66413a66410931ULL, "ef441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\uu_codec.py", "Lib/encodings/uu_codec.py", 2851, "45ba92000718abf85f158563c755205e100356ce1b4ab9444b4d0a3d21f061a3", 0xea66413a66410931ULL, "f0441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\encodings\\zlib_codec.py", "Lib/encodings/zlib_codec.py", 2204, "6ef01e8d3a5fe1cc52f7b5ae008df12f1dbce7304111bf8d4758f1bfc0115759", 0xea66413a66410931ULL, "f1441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\enum.py", "Lib/enum.py", 81540, "f35e542d8c4c1d2b5e910138d726fa48774925f3c4dc5462793ebcb66aa55501", 0xea66413a66410931ULL, "f6441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\fnmatch.py", "Lib/fnmatch.py", 5999, "6683da36e47af523f3f41e18ad244d837783e19e98911cc0b7415dea81494ebc", 0xea66413a66410931ULL, "f7441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\functools.py", "Lib/functools.py", 37940, "de4a1d37c795e2a065124b5c49357893433bc6bb111b41277ccc9930ef08d4c9", 0xea66413a66410931ULL, "f8441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\genericpath.py", "Lib/genericpath.py", 5572, "2b0b35d2206778af4081cf81dd9b513876e72c35a55bec941402e1fa62b1f1aa", 0xea66413a66410931ULL, "f9441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\gettext.py", "Lib/gettext.py", 21320, "a5c249a522b6b8e3aa6f1b12a8bcc09508b99ad612b58d2fc973db27ea3b7cc3", 0xea66413a66410931ULL, "fa441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\hashlib.py", "Lib/hashlib.py", 9349, "6dbdebf270868b391080e21dc9687eddfaf321c965ad979f68d3f5c423c613ab", 0xea66413a66410931ULL, "fb441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\heapq.py", "Lib/heapq.py", 23024, "6d43277e5c76fc0f073cd388fcff852d14d068f6bb6d4886c340f8b75a1229a9", 0xea66413a66410931ULL, "fc441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\importlib\\_bootstrap_external.py", "Lib/importlib/_bootstrap_external.py", 69428, "e6ad72f3f0f9b65c99ab52598cd02ab748511dcdce1dd51f18dace9be9a680c6", 0xea66413a66410931ULL, "fd441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\io.py", "Lib/io.py", 3582, "7cec3cb8ac004058dd0a5af246e6d950fb59c7ddd0058fda48bcb3fcb98d8822", 0xea66413a66410931ULL, "fe441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\ipaddress.py", "Lib/ipaddress.py", 81414, "ba8d3389ff084fcb232b48204ec04f2b3ea4bd0eadf7b18c814947d185de2c64", 0xea66413a66410931ULL, "ff441b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\json\\__init__.py", "Lib/json/__init__.py", 14020, "d5d41e2c29049515d295d81a6d40b4890fbec8d8482cfb401630f8ef2f77e4d5", 0xea66413a66410931ULL, "00451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\json\\decoder.py", "Lib/json/decoder.py", 12525, "382cd02af6f7efede5a6d4abbcda1015e5c7a75794b0016022878f9cf32a24f6", 0xea66413a66410931ULL, "01451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\json\\encoder.py", "Lib/json/encoder.py", 16075, "52bfb1b66029cc70fa3bd7fe11df9f2e03922d413407a341b387a22c987f24f8", 0xea66413a66410931ULL, "06451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\json\\scanner.py", "Lib/json/scanner.py", 2434, "572958017eae8842eeddd0e3d18d3c56cc0a197348224915e1d87ce937841764", 0xea66413a66410931ULL, "07451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\keyword.py", "Lib/keyword.py", 1073, "18c2be738c04ad20ad375f6a71db34b3823c7f40b0340f5294d0e89f3c9b093b", 0xea66413a66410931ULL, "08451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\linecache.py", "Lib/linecache.py", 5800, "9eb9194707991b49f9fea67a5222b0e6a0e49c865cdffc69fbc80a1f829e77fb", 0xea66413a66410931ULL, "09451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\locale.py", "Lib/locale.py", 78599, "3988c5419552d5b9f0bef3695102376f79357f0f440e9cd1f32c501f966e6ef3", 0xea66413a66410931ULL, "0a451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\ntpath.py", "Lib/ntpath.py", 30404, "6c0d55ee892f98ef87b1ed3c50c9dfc7e267a98d2db47e08d3dc67529af56725", 0xea66413a66410931ULL, "0b451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\operator.py", "Lib/operator.py", 10965, "b2af20f67667203c1730e686cc5d0427becc94db4c97f1d3efe3ed2158473f6a", 0xea66413a66410931ULL, "0c451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\os.py", "Lib/os.py", 40821, "54c43a1fc69c979c70d8f7d097174cee163bfe59937723ee353043dd4a0211e1", 0xea66413a66410931ULL, "0d451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\pathlib.py", "Lib/pathlib.py", 51052, "10ba48ae8063cfe7589436041d0d4628c05f427c7709cf8e75e486f8930cc32c", 0xea66413a66410931ULL, "0e451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\posixpath.py", "Lib/posixpath.py", 17356, "03825681086638649a43480954f7f6a16b4da3bd41ece956864ae96e4f795cd9", 0xea66413a66410931ULL, "0f451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\queue.py", "Lib/queue.py", 11496, "f6c37fc37cd7440979f7d22d40ee818fa3b714c573610c08fa52911d541193f0", 0xea66413a66410931ULL, "10451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\re\\__init__.py", "Lib/re/__init__.py", 16315, "8ff3c37c63b917fcf8dc8d50993a502292a3dc159e41de4f4018c72a53d1c07b", 0xea66413a66410931ULL, "11451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\re\\_casefix.py", "Lib/re/_casefix.py", 5444, "1b12d9136f23db6c3f6f26053fefc15ca964b886838c7b9c1fabf8d2efc1e5c8", 0xea66413a66410931ULL, "12451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\re\\_compiler.py", "Lib/re/_compiler.py", 26399, "c75620761098a70ed75b9accef63ef2881d8abb6d4e5cbfd10074bd165eefe4d", 0xea66413a66410931ULL, "13451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\re\\_constants.py", "Lib/re/_constants.py", 5930, "fa4fdb200f238f9e7817b63892b0d69833d8165134801e775e10cc113348a375", 0xea66413a66410931ULL, "14451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\re\\_parser.py", "Lib/re/_parser.py", 41201, "a51a85b37cf3f44ba7ff25754da5f31306e4ccfa6eb3c017f9d37bdf4e770840", 0xea66413a66410931ULL, "19451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\reprlib.py", "Lib/reprlib.py", 7148, "e177bc70da83a7fbcde6fd261dc15da34e8a20873b1cccd4f9a1f8f27cca3779", 0xea66413a66410931ULL, "1a451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\signal.py", "Lib/signal.py", 2495, "0363c964c90ac0b3e515de5749205e6e6454051a1211058375d84d91eab6071a", 0xea66413a66410931ULL, "1b451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\stat.py", "Lib/stat.py", 5485, "052af0327eae6941b69b05c088b3e748f79995635f80ac4cc7125eb333eb4c77", 0xea66413a66410931ULL, "1c451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\struct.py", "Lib/struct.py", 257, "9c231f9497caf513a22dee8f790b07f969b0e45854a0bdd6dd84b492e08c2856", 0xea66413a66410931ULL, "1d451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\subprocess.py", "Lib/subprocess.py", 88747, "85d29b2bf0249f5436838298c9a60ee93508b1102e9ac43b001f8a7e7ae8f375", 0xea66413a66410931ULL, "1e451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\textwrap.py", "Lib/textwrap.py", 19718, "62867e40cdea6669b361f72af4d7daf0359f207c92cbeddfc7c7506397c1f31c", 0xea66413a66410931ULL, "1f451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\threading.py", "Lib/threading.py", 60200, "846f450ae794e4aab823a163f8c71d27751148af33e91dd3de886686a4e8ebfb", 0xea66413a66410931ULL, "20451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\token.py", "Lib/token.py", 2511, "1a4d994ce9744f4bfe2d964fc24d112a1e76796a08c2e45a2d73c82a8587f922", 0xea66413a66410931ULL, "21451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\tokenize.py", "Lib/tokenize.py", 21570, "026f566ac63e60d69c8185a3880831b657accc5eac984fadf271fc99a5e5825d", 0xea66413a66410931ULL, "22451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\traceback.py", "Lib/traceback.py", 46393, "2c44af2848836d9af0c7b3547469695cd22586c64274d362eafcf466af284bd6", 0xea66413a66410931ULL, "23451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\types.py", "Lib/types.py", 10993, "345474ef027a1273f353da9bdc1f7c18f65335e72e681bcc0376774cc51f2405", 0xea66413a66410931ULL, "24451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\urllib\\__init__.py", "Lib/urllib/__init__.py", 0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", 0xea66413a66410931ULL, "25451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\urllib\\parse.py", "Lib/urllib/parse.py", 45676, "e6af7f475262f1de335bb2e41e26adb94d6103977cf5fe1ddc430dc6a3b1623f", 0xea66413a66410931ULL, "26451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\warnings.py", "Lib/warnings.py", 21909, "6405e281882932205eae641b2d31fba7776f94517a206d289465a1caffbf310e", 0xea66413a66410931ULL, "27451b00000002000000000000000000", NULL, 0, 0, 0},
    {L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib\\zipimport.py", "Lib/zipimport.py", 27840, "a96f1d7a7b6aaf421a3cf382b94b1422f4f0ad452fdd0bb61d635b560d7a4e91", 0xea66413a66410931ULL, "28451b00000002000000000000000000", NULL, 0, 0, 0}
};
static const wchar_t *cache_prefix = L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\.g4-runtime-win32-binding-18ww663b\\absent_cache";
static const wchar_t *runtime_home = L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime";
static BCRYPT_ALG_HANDLE algo;
static int bad_case;
static int init_finished;
static unsigned missing_cache_requests;
static unsigned unknown_reads;
static unsigned rejected;
static unsigned compiler_mismatch;

static int starts_with_directory(const wchar_t *value, const wchar_t *prefix) {
    size_t len = wcslen(prefix);
    return _wcsnicmp(value, prefix, len) == 0 && value[len] == L'\\';
}

static void as_hex(const unsigned char *p, size_t n, char *output) {
    static const char chars[] = "0123456789abcdef";
    for (size_t i = 0; i < n; ++i) {
        output[2 * i] = chars[p[i] >> 4];
        output[2 * i + 1] = chars[p[i] & 15];
    }
    output[2 * n] = 0;
}

static PyObject *refuse(const char *why) {
    ++rejected;
    fprintf(stdout, "REFUSED|%s\n", why);
    fflush(stdout);
    PyErr_SetString(PyExc_PermissionError, "G4 bounded startup fixture rejected an input");
    return NULL;
}

static PyObject *verified_code(PyObject *path, void *unused) {
    (void)unused;
    wchar_t *name = PyUnicode_AsWideCharString(path, NULL);
    if (!name)
        return NULL;
    if (starts_with_directory(name, cache_prefix)) {
        ++missing_cache_requests;
        PyMem_Free(name);
        PyErr_SetString(PyExc_FileNotFoundError, "synthetic cache prefix is absent");
        return NULL;
    }
    Input *row = NULL;
    for (size_t i = 0; i < sizeof(inputs) / sizeof(inputs[0]); ++i) {
        if (_wcsicmp(name, inputs[i].path) == 0) {
            row = &inputs[i];
            break;
        }
    }
    PyMem_Free(name);
    if (!row) {
        ++unknown_reads;
        return refuse("outside fixed source set");
    }
    if (row->opens != 0)
        return refuse("unexpected repeat or post-init read");
    ++row->opens;
    HANDLE file = CreateFileW(row->path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING,
                              FILE_FLAG_OPEN_REPARSE_POINT, NULL);
    if (file == INVALID_HANDLE_VALUE)
        return refuse("source open");
    unsigned char *data = HeapAlloc(GetProcessHeap(), 0, (SIZE_T)row->size + 1);
    FILE_ID_INFO first = {0}, last = {0};
    FILE_ATTRIBUTE_TAG_INFO tag = {0};
    FILE_STANDARD_INFO size_before = {0}, size_after = {0};
    DWORD returned = 0;
    int ok = data != NULL
        && GetFileInformationByHandleEx(file, FileIdInfo, &first, sizeof(first))
        && GetFileInformationByHandleEx(file, FileAttributeTagInfo, &tag, sizeof(tag))
        && !(tag.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT)
        && GetFileInformationByHandleEx(file, FileStandardInfo, &size_before, sizeof(size_before))
        && !size_before.Directory && size_before.EndOfFile.QuadPart == row->size;
    if (ok) {
        ++row->reads;
        ok = ReadFile(file, data, row->size + 1, &returned, NULL)
            && returned == row->size
            && GetFileInformationByHandleEx(file, FileIdInfo, &last, sizeof(last))
            && first.VolumeSerialNumber == last.VolumeSerialNumber
            && memcmp(first.FileId.Identifier, last.FileId.Identifier, 16) == 0
            && GetFileInformationByHandleEx(file, FileStandardInfo, &size_after, sizeof(size_after))
            && !size_after.Directory && size_before.EndOfFile.QuadPart == size_after.EndOfFile.QuadPart;
    }
    if (!CloseHandle(file))
        ok = 0;
    unsigned char sum[32] = {0};
    char hex[65] = {0};
    if (ok)
        ok = BCRYPT_SUCCESS(BCryptHash(algo, NULL, 0, data, returned, sum, sizeof(sum)));
    if (!ok) {
        if (data)
            HeapFree(GetProcessHeap(), 0, data);
        return refuse("bounded read or object identity");
    }
    as_hex(sum, sizeof(sum), hex);
    char id[33];
    as_hex(first.FileId.Identifier, 16, id);
    const char *expected = (bad_case && row == &inputs[0]) ? "0000000000000000000000000000000000000000000000000000000000000000" : row->expected;
    int agreed = strcmp(hex, expected) == 0 && first.VolumeSerialNumber == row->expected_volume && strcmp(id, row->expected_id) == 0;
    fprintf(stdout, "SOURCE|%s|%lu|%lu|%016llx|%s|%s|%s\n", row->name,
            (unsigned long)row->size + 1, (unsigned long)returned,
            (unsigned long long)first.VolumeSerialNumber, id, hex, agreed ? "MATCH" : "REJECT");
    fflush(stdout);
    if (!agreed) {
        HeapFree(GetProcessHeap(), 0, data);
        return refuse("digest rejected");
    }
    row->verified = data;
    PyObject *bytes = PyBytes_FromStringAndSize((const char *)data, returned);
    if (!bytes)
        return NULL;
    PyObject *io = PyImport_ImportModule("_io");
    if (!io) {
        Py_DECREF(bytes);
        return NULL;
    }
    PyObject *stream = PyObject_CallMethod(io, "BytesIO", "O", bytes);
    Py_DECREF(io);
    Py_DECREF(bytes);
    return stream;
}

static int audit_compile(const char *event, PyObject *args, void *unused) {
    (void)unused;
    if (strcmp(event, "open") == 0 && PyTuple_Size(args) >= 1) {
        PyObject *path = PyTuple_GetItem(args, 0);
        if (path && PyUnicode_Check(path)) {
            wchar_t *name = PyUnicode_AsWideCharString(path, NULL);
            if (!name)
                return -1;
            if (starts_with_directory(name, runtime_home)) {
                const char *utf8 = PyUnicode_AsUTF8(path);
                if (!utf8) {
                    PyMem_Free(name);
                    return -1;
                }
                fprintf(stdout, "ORDINARY_OPEN_REQUEST|%s\n", utf8);
                fflush(stdout);
            }
            PyMem_Free(name);
        }
        return 0;
    }
    if (strcmp(event, "compile") != 0 || PyTuple_Size(args) != 2)
        return 0;
    PyObject *path = PyTuple_GetItem(args, 1);
    if (!PyUnicode_Check(path))
        return 0;
    wchar_t *name = PyUnicode_AsWideCharString(path, NULL);
    if (!name)
        return -1;
    Input *row = NULL;
    for (size_t i = 0; i < sizeof(inputs) / sizeof(inputs[0]); ++i)
        if (_wcsicmp(name, inputs[i].path) == 0)
            row = &inputs[i];
    PyMem_Free(name);
    if (!row)
        return 0;
    PyObject *source = PyTuple_GetItem(args, 0);
    int matches = PyBytes_Check(source) && row->verified != NULL
        && PyBytes_GET_SIZE(source) == row->size
        && memcmp(PyBytes_AS_STRING(source), row->verified, row->size) == 0;
    ++row->compiler_calls;
    fprintf(stdout, "COMPILER|%s|%s|%s\n", row->name, matches ? "EXACT" : "MISMATCH",
            init_finished ? "POST_INIT" : "PRE_INIT_RETURN");
    fflush(stdout);
    if (matches) {
        HeapFree(GetProcessHeap(), 0, row->verified);
        row->verified = NULL;
        return 0;
    }
    ++compiler_mismatch;
    PyErr_SetString(PyExc_PermissionError, "compiler did not receive the verified bytes");
    return -1;
}


static const char *required[] = {"CreateJobObjectW", "SetInformationJobObject", "QueryInformationJobObject", "CreatePipe", "SetHandleInformation", "InitializeProcThreadAttributeList", "UpdateProcThreadAttribute", "DeleteProcThreadAttributeList", "CreateProcessW", "AssignProcessToJobObject", "IsProcessInJob", "GetCurrentProcess", "GetProcessId", "GetProcessTimes", "QueryFullProcessImageNameW", "ResumeThread", "WaitForSingleObject", "GetExitCodeProcess", "TerminateJobObject", "CloseHandle", "OpenProcess", "DuplicateHandle", "ReadFile", "WriteFile"};
static FARPROC found[sizeof(required) / sizeof(required[0])];

static FARPROC locate(const char *name) {
    for (size_t i = 0; i < sizeof(required) / sizeof(required[0]); ++i)
        if (strcmp(required[i], name) == 0)
            return found[i];
    return NULL;
}

typedef HANDLE (WINAPI *CurrentProcessFn)(void);
typedef DWORD (WINAPI *ProcessIdFn)(HANDLE);
typedef BOOL (WINAPI *ProcessTimesFn)(HANDLE, LPFILETIME, LPFILETIME, LPFILETIME, LPFILETIME);
typedef BOOL (WINAPI *ProcessImageFn)(HANDLE, DWORD, LPWSTR, PDWORD);
typedef BOOL (WINAPI *ProcessExitFn)(HANDLE, LPDWORD);

static PyObject *measure_win32_surface(PyObject *self, PyObject *noargs) {
    (void)self;
    (void)noargs;
    HMODULE core = GetModuleHandleW(L"kernel32.dll");
    if (!core)
        return refuse("kernel32 not already mapped");
    for (size_t i = 0; i < sizeof(required) / sizeof(required[0]); ++i) {
        found[i] = GetProcAddress(core, required[i]);
        HMODULE resolved = NULL;
        if (!found[i] || !GetModuleHandleExW(
                    GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                    (LPCWSTR)found[i], &resolved))
            return refuse("native API owner unavailable");
        wchar_t owner[512];
        DWORD used = GetModuleFileNameW(resolved, owner, sizeof(owner) / sizeof(*owner));
        if (used == 0 || used >= sizeof(owner) / sizeof(*owner))
            return refuse("resolved module path unavailable");
        char utf8[2048] = {0};
        if (!WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, owner, -1, utf8, sizeof(utf8), NULL, NULL))
            return refuse("resolved module path encoding");
        fprintf(stdout, "NATIVE_SYMBOL|%s|%s\n", required[i], utf8);
    }

    CurrentProcessFn current = (CurrentProcessFn)locate("GetCurrentProcess");
    ProcessIdFn process_id = (ProcessIdFn)locate("GetProcessId");
    ProcessTimesFn times = (ProcessTimesFn)locate("GetProcessTimes");
    ProcessImageFn image = (ProcessImageFn)locate("QueryFullProcessImageNameW");
    ProcessExitFn code = (ProcessExitFn)locate("GetExitCodeProcess");
    if (!current || !process_id || !times || !image || !code)
        return refuse("missing readonly probe API");
    HANDLE own = current();
    DWORD pid = process_id(own);
    wchar_t own_name[512], exe_name[512];
    DWORD capacity = sizeof(own_name) / sizeof(*own_name);
    DWORD exe_count = GetModuleFileNameW(NULL, exe_name, sizeof(exe_name) / sizeof(*exe_name));
    DWORD running = 0;
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    if (!pid || pid != GetCurrentProcessId() || !times(own,&created,&exited,&kernel,&user)
            || !image(own, 0, own_name, &capacity)
            || exe_count == 0 || exe_count >= sizeof(exe_name) / sizeof(*exe_name)
            || _wcsicmp(own_name, exe_name) != 0 || !code(own, &running) || running != STILL_ACTIVE)
        return refuse("own process read-only metadata");
    wchar_t too_short[1] = {0};
    DWORD one = 1;
    SetLastError(0);
    BOOL status = image(own,0,too_short,&one);
    DWORD err = GetLastError();
    unsigned long long born = ((unsigned long long)created.dwHighDateTime << 32) | created.dwLowDateTime;
    fprintf(stdout, "NATIVE_SELF|%lu|%llu|%lu|%lu|%lu\n",
            (unsigned long)pid, born, (unsigned long)running,
            (unsigned long)status, (unsigned long)err);
    fflush(stdout);
    if (status || err != ERROR_INSUFFICIENT_BUFFER)
        return refuse("readonly negative probe result");
    Py_RETURN_TRUE;
}

static PyMethodDef g4_api_methods[] = {
    {"measure", measure_win32_surface, METH_NOARGS, NULL},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef g4_api_module = {
    PyModuleDef_HEAD_INIT, "_g4_win32_probe", NULL, -1, g4_api_methods, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit__g4_win32_probe(void) {
    return PyModule_Create(&g4_api_module);
}

int wmain(int argc, wchar_t **argv) {
    if (argc != 2 || (wcscmp(argv[1], L"matching") && wcscmp(argv[1], L"wrong_digest")))
        return 10;
    bad_case = wcscmp(argv[1], L"wrong_digest") == 0;
    if (!BCRYPT_SUCCESS(BCryptOpenAlgorithmProvider(&algo, BCRYPT_SHA256_ALGORITHM, NULL, 0)))
        return 11;
    if (PyImport_AppendInittab("_g4_win32_probe", PyInit__g4_win32_probe) < 0)
        return 16;
    if (PyFile_SetOpenCodeHook(verified_code, NULL) != 0 || PySys_AddAuditHook(audit_compile, NULL) < 0)
        return 12;
    PyPreConfig pre;
    PyPreConfig_InitIsolatedConfig(&pre);
    pre.utf8_mode = 1;
    PyStatus status = Py_PreInitialize(&pre);
    if (PyStatus_Exception(status))
        return 13;
    PyConfig cfg;
    PyConfig_InitIsolatedConfig(&cfg);
    cfg.site_import = 0;
    cfg.write_bytecode = 0;
    cfg.parse_argv = 0;
    status = PyConfig_SetString(&cfg, &cfg.home, runtime_home);
    if (!PyStatus_Exception(status))
        status = PyConfig_SetString(&cfg, &cfg.program_name, argv[0]);
    if (!PyStatus_Exception(status))
        status = PyConfig_SetArgv(&cfg, 1, argv);
    if (!PyStatus_Exception(status))
        status = PyConfig_SetString(&cfg, &cfg.pycache_prefix, cache_prefix);
    cfg.module_search_paths_set = 1;
    if (!PyStatus_Exception(status))
        status = PyWideStringList_Append(&cfg.module_search_paths, L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\Lib");
    if (!PyStatus_Exception(status))
        status = PyWideStringList_Append(&cfg.module_search_paths, L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_EARLY_PRE_WRITER_V1\\runtime\\DLLs");
    if (!PyStatus_Exception(status))
        status = PyConfig_SetString(&cfg, &cfg.run_command, L"import argparse, hashlib, json, os, stat, struct, subprocess, sys\nimport time, traceback, threading, queue\nfrom pathlib import Path\nhome=Path('D:\\\\毕业设计\\\\research_g2_dsat_implementation\\\\GOAL_G2_AUTONOMOUS\\\\CC02_EARLY_PRE_WRITER_V1\\\\runtime')\nassert [Path(p) for p in sys.path]==[home/'Lib',home/'DLLs']\nassert hashlib.sha256.__module__ == '_sha2'\nassert hashlib.sha256(b'abc').hexdigest()=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'\nprint('G4_RUNTIME_READY',flush=True)\nimport _g4_win32_probe\nassert _g4_win32_probe.measure() is True\ntry:\n    json.loads('?')\nexcept json.JSONDecodeError:\n    text=traceback.format_exc()\n    assert 'JSONDecodeError' in text and 'decoder.py' in text\nelse:\n    raise AssertionError('expected synthetic input failure')\nprint('G4_FORMATTING_READY',flush=True)\nraise SystemExit(37)\n");
    if (PyStatus_Exception(status)) {
        PyConfig_Clear(&cfg);
        return 14;
    }
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    if (!GetProcessTimes(GetCurrentProcess(), &created, &exited, &kernel, &user))
        return 15;
    unsigned long long born = ((unsigned long long)created.dwHighDateTime << 32) | created.dwLowDateTime;
    fprintf(stdout, "PROCESS|%lu|%llu\n", (unsigned long)GetCurrentProcessId(), born);
    fprintf(stdout, "BEFORE_INIT\n");
    fflush(stdout);
    status = Py_InitializeFromConfig(&cfg);
    PyConfig_Clear(&cfg);
    if (PyStatus_Exception(status)) {
        fprintf(stdout, "INIT_FAILURE|%u|%u|%u|%u\n", missing_cache_requests, rejected, unknown_reads, compiler_mismatch);
        fflush(stdout);
        /* The ordinary process will end; no Python calls after failed initialization. */
        return 38;
    }
    init_finished = 1;
    fprintf(stdout, "INIT_RETURNED|%u|%u|%u|%u\n", missing_cache_requests, rejected, unknown_reads, compiler_mismatch);
    fflush(stdout);
    return Py_RunMain();
}
