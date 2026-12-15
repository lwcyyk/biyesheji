#define PY_SSIZE_T_CLEAN
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#include <Python.h>
#include <windows.h>
#include <winternl.h>
#include <sddl.h>
NTSYSAPI NTSTATUS NTAPI NtAreMappedFilesTheSame(PVOID, PVOID);
#include <psapi.h>
#include <stdint.h>
#include <string.h>

/* Standard Win64 successor: original 24 APIs plus 17 metadata/control APIs.
 * No research performance separation is claimed over the same standard SDK.
 * No API is
 * dispatched during import.  A Frame is allocated and retained by the caller
 * before invoke; native results, LastError and new handle slots are saved
 * before the GIL is reacquired or a Python result is allocated.  No implicit
 * CloseHandle/TerminateProcess/retry occurs in a destructor. */
_Static_assert(sizeof(void*) == 8, "ABI check 1");
_Static_assert(sizeof(SIZE_T) == 8, "ABI check 2");
_Static_assert(sizeof(BOOL) == 4, "ABI check 3");
_Static_assert(sizeof(DWORD) == 4, "ABI check 4");
_Static_assert(offsetof(JOBOBJECT_BASIC_PROCESS_ID_LIST, ProcessIdList) + 3 * sizeof(ULONG_PTR) == 32, "ABI check 5");
_Static_assert(sizeof(SECURITY_ATTRIBUTES) == 24, "ABI check 6");
_Static_assert(sizeof(FILETIME) == 8, "ABI check 7");
_Static_assert(sizeof(IO_COUNTERS) == 48, "ABI check 8");
_Static_assert(sizeof(JOBOBJECT_BASIC_LIMIT_INFORMATION) == 64, "ABI check 9");
_Static_assert(sizeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION) == 144, "ABI check 10");
_Static_assert(sizeof(STARTUPINFOW) == 104, "ABI check 11");
_Static_assert(sizeof(STARTUPINFOEXW) == 112, "ABI check 12");
_Static_assert(sizeof(PROCESS_INFORMATION) == 24, "ABI check 13");
_Static_assert(sizeof(JOBOBJECT_BASIC_ACCOUNTING_INFORMATION) == 48, "ABI check 14");
_Static_assert(offsetof(SECURITY_ATTRIBUTES, nLength) == 0, "ABI check 15");
_Static_assert(offsetof(SECURITY_ATTRIBUTES, lpSecurityDescriptor) == 8, "ABI check 16");
_Static_assert(offsetof(SECURITY_ATTRIBUTES, bInheritHandle) == 16, "ABI check 17");
_Static_assert(offsetof(FILETIME, dwLowDateTime) == 0, "ABI check 18");
_Static_assert(offsetof(FILETIME, dwHighDateTime) == 4, "ABI check 19");
_Static_assert(offsetof(JOBOBJECT_BASIC_LIMIT_INFORMATION, LimitFlags) == 16, "ABI check 20");
_Static_assert(offsetof(JOBOBJECT_BASIC_LIMIT_INFORMATION, ActiveProcessLimit) == 40, "ABI check 21");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, BasicLimitInformation) == 0, "ABI check 22");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, IoInfo) == 64, "ABI check 23");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, ProcessMemoryLimit) == 112, "ABI check 24");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, JobMemoryLimit) == 120, "ABI check 25");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, PeakProcessMemoryUsed) == 128, "ABI check 26");
_Static_assert(offsetof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION, PeakJobMemoryUsed) == 136, "ABI check 27");
_Static_assert(offsetof(STARTUPINFOW, cb) == 0, "ABI check 28");
_Static_assert(offsetof(STARTUPINFOW, dwFlags) == 60, "ABI check 29");
_Static_assert(offsetof(STARTUPINFOW, hStdInput) == 80, "ABI check 30");
_Static_assert(offsetof(STARTUPINFOW, hStdOutput) == 88, "ABI check 31");
_Static_assert(offsetof(STARTUPINFOW, hStdError) == 96, "ABI check 32");
_Static_assert(offsetof(STARTUPINFOEXW, StartupInfo) == 0, "ABI check 33");
_Static_assert(offsetof(STARTUPINFOEXW, lpAttributeList) == 104, "ABI check 34");
_Static_assert(offsetof(PROCESS_INFORMATION, hProcess) == 0, "ABI check 35");
_Static_assert(offsetof(PROCESS_INFORMATION, hThread) == 8, "ABI check 36");
_Static_assert(offsetof(PROCESS_INFORMATION, dwProcessId) == 16, "ABI check 37");
_Static_assert(offsetof(PROCESS_INFORMATION, dwThreadId) == 20, "ABI check 38");
_Static_assert(offsetof(JOBOBJECT_BASIC_ACCOUNTING_INFORMATION, TotalProcesses) == 36, "ABI check 39");
_Static_assert(offsetof(JOBOBJECT_BASIC_ACCOUNTING_INFORMATION, ActiveProcesses) == 40, "ABI check 40");
_Static_assert(offsetof(JOBOBJECT_BASIC_ACCOUNTING_INFORMATION, TotalTerminatedProcesses) == 44, "ABI check 41");
_Static_assert(offsetof(JOBOBJECT_BASIC_PROCESS_ID_LIST, NumberOfAssignedProcesses) == 0, "ABI check 42");
_Static_assert(offsetof(JOBOBJECT_BASIC_PROCESS_ID_LIST, NumberOfProcessIdsInList) == 4, "ABI check 43");
_Static_assert(offsetof(JOBOBJECT_BASIC_PROCESS_ID_LIST, ProcessIdList) == 8, "ABI check 44");
_Static_assert((PROC_THREAD_ATTRIBUTE_HANDLE_LIST) == 131074, "ABI check 45");
_Static_assert((PROC_THREAD_ATTRIBUTE_JOB_LIST) == 131085, "ABI check 46");
_Static_assert((CREATE_SUSPENDED) == 4, "ABI check 47");
_Static_assert((EXTENDED_STARTUPINFO_PRESENT) == 524288, "ABI check 48");
_Static_assert((CREATE_UNICODE_ENVIRONMENT) == 1024, "ABI check 49");
_Static_assert((CREATE_NO_WINDOW) == 134217728, "ABI check 50");
_Static_assert((STARTF_USESTDHANDLES) == 256, "ABI check 51");
_Static_assert((JobObjectBasicAccountingInformation) == 1, "ABI check 52");
_Static_assert((JobObjectBasicProcessIdList) == 3, "ABI check 53");
_Static_assert((JobObjectExtendedLimitInformation) == 9, "ABI check 54");
_Static_assert((JOB_OBJECT_LIMIT_ACTIVE_PROCESS) == 8, "ABI check 55");
_Static_assert((JOB_OBJECT_LIMIT_PROCESS_MEMORY) == 256, "ABI check 56");
_Static_assert((JOB_OBJECT_LIMIT_JOB_MEMORY) == 512, "ABI check 57");
_Static_assert((JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE) == 8192, "ABI check 58");
_Static_assert((JOB_OBJECT_LIMIT_BREAKAWAY_OK) == 2048, "ABI check 59");
_Static_assert((JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK) == 4096, "ABI check 60");
_Static_assert((DUPLICATE_SAME_ACCESS) == 2, "ABI check 61");
_Static_assert((JOB_OBJECT_QUERY) == 4, "ABI check 62");
_Static_assert((WAIT_OBJECT_0) == 0, "ABI check 63");
_Static_assert((WAIT_TIMEOUT) == 258, "ABI check 64");
_Static_assert((STILL_ACTIVE) == 259, "ABI check 65");
_Static_assert((ERROR_BROKEN_PIPE) == 109, "ABI check 66");
_Static_assert((ERROR_INSUFFICIENT_BUFFER) == 122, "ABI check 67");
_Static_assert(sizeof(FILE_ID_INFO) == 24, "ABI file ID");
_Static_assert(offsetof(FILE_ID_INFO, FileId) == 8, "ABI file ID offset");
_Static_assert(sizeof(FILE_STANDARD_INFO) == 24, "ABI file standard");
_Static_assert(sizeof(FILE_BASIC_INFO) == 40, "ABI file basic");
_Static_assert(sizeof(FILE_ATTRIBUTE_TAG_INFO) == 8, "ABI file tag");
_Static_assert(sizeof(PROCESS_MEMORY_COUNTERS_EX) == 80, "ABI process memory");
_Static_assert(offsetof(PROCESS_MEMORY_COUNTERS_EX, PeakWorkingSetSize) == 8, "ABI WS peak");
_Static_assert(offsetof(PROCESS_MEMORY_COUNTERS_EX, PeakPagefileUsage) == 64, "ABI commit peak");
_Static_assert(offsetof(PROCESS_MEMORY_COUNTERS_EX, PrivateUsage) == 72, "ABI private");
_Static_assert(sizeof(TOKEN_USER) == 16, "ABI token user");
_Static_assert(sizeof(LUID) == 8, "ABI LUID");
_Static_assert(sizeof(LUID_AND_ATTRIBUTES) == 12, "ABI privilege element");
_Static_assert(offsetof(TOKEN_PRIVILEGES, Privileges) == 4, "ABI privilege array");
_Static_assert(sizeof(TOKEN_PRIVILEGES) == 16, "ABI single privilege");
_Static_assert(FileBasicInfo == 0 && FileStandardInfo == 1 && FileAttributeTagInfo == 9 && FileIdInfo == 18, "ABI file classes");
_Static_assert(TokenUser == 1 && TokenPrivileges == 3 && TokenType == 8 && TokenElevation == 20, "ABI token classes");
_Static_assert(TOKEN_QUERY == 8 && TOKEN_ADJUST_PRIVILEGES == 32, "ABI token access");
_Static_assert(QUOTA_LIMITS_HARDWS_MAX_ENABLE == 4 && QUOTA_LIMITS_HARDWS_MAX_DISABLE == 8, "ABI hard WS flags");

enum { RET_VOID, RET_HANDLE, RET_BOOL, RET_DWORD, RET_NTSTATUS, RET_ADDRESS };
enum { EFFECT_NONE, EFFECT_BORROWED, EFFECT_OWNED, EFFECT_UNCONFIRMED, EFFECT_OWNED_VIEW };
typedef struct {
    PyObject_HEAD
    volatile LONG stage;             /* 0 prepared; 1 dispatched; 2 returned */
    int opcode, kind, effect, handle_count;
    uint64_t value, handles[2];
    DWORD error, pid, tid, transferred;
    volatile LONG access_step;
    DWORD descriptor_ok, descriptor_error, descriptor_required, descriptor_match;
    DWORD access_reason, access_status, access_granted, privileges_required;
    volatile LONG create_step;
    DWORD conversion_ok, conversion_error, create_reason, local_free_error;
    uint64_t local_memory, local_free_result, create_information;
    LONG create_io_status;
    PyObject *pinned_arguments;
} ReturnFrame;

typedef struct {
    PyObject *arguments;
    HANDLE h[10];
    DWORD d[10];
    SIZE_T z[10];
    BOOL b[10];
    void *p[10];
    Py_ssize_t lengths[10];
    wchar_t *w[10];
    Py_buffer views[10];
    int view_count;
    void *descriptor_copy;
} Parameters;

static PyTypeObject FrameType;
#define API_COUNT 54
static const int arities[API_COUNT] = {2,4,5,4,3,4,7,1,10,2,3,0,1,5,4,1,2,2,2,1,3,7,5,5,
    7,4,4,5,3,5,5,4,3,4,4,6,1,2,2,3,6,1,1,1,1,2,3,3,2,1,1,2,1,2};
static const char *names[API_COUNT] = {
    "CreateJobObjectW", "SetInformationJobObject", "QueryInformationJobObject",
    "CreatePipe", "SetHandleInformation", "InitializeProcThreadAttributeList",
    "UpdateProcThreadAttribute", "DeleteProcThreadAttributeList", "CreateProcessW",
    "AssignProcessToJobObject", "IsProcessInJob", "GetCurrentProcess", "GetProcessId",
    "GetProcessTimes", "QueryFullProcessImageNameW", "ResumeThread",
    "WaitForSingleObject", "GetExitCodeProcess", "TerminateJobObject", "CloseHandle",
    "OpenProcess", "DuplicateHandle", "ReadFile", "WriteFile",
    "CreateFileW", "GetFileInformationByHandleEx", "GetFinalPathNameByHandleW",
    "GetKernelObjectSecurity", "OpenProcessToken", "GetTokenInformation",
    "K32EnumProcessModulesEx", "K32GetModuleFileNameExW", "K32GetProcessMemoryInfo",
    "GetProcessWorkingSetSizeEx", "SetProcessWorkingSetSizeEx", "PeekNamedPipe",
    "GetFileType", "TerminateProcess", "GetHandleInformation", "LookupPrivilegeValueW",
    "AdjustTokenPrivileges", "GetTokenLinkedTokenOwned", "DuplicateTokenExIdentification",
    "FlushFileBuffers", "SetFilePointerExAbsoluteZero", "NtQueryObjectBasic56",
    "AccessCheckMatchingObjectDescriptor", "NtCreateDirectoryRelativeSddl",
    "CreateFileExclusiveR56Sddl", "MapViewOfFileRead", "UnmapViewOfFile",
    "NtAreMappedFilesTheSame", "CreateFileMappingRead", "CopyReadonlySdkSection"
};

static int handle_arg(Parameters *p, int i) {
    PyObject *o = PyTuple_GET_ITEM(p->arguments, i);
    if (o == Py_None) { p->h[i] = NULL; return 1; }
    p->h[i] = (HANDLE)PyLong_AsVoidPtr(o);
    return !PyErr_Occurred();
}
static int dword_arg(Parameters *p, int i) {
    unsigned long long v = PyLong_AsUnsignedLongLong(PyTuple_GET_ITEM(p->arguments, i));
    if (PyErr_Occurred()) return 0;
    if (v > UINT32_MAX) { PyErr_SetString(PyExc_OverflowError, "DWORD range"); return 0; }
    p->d[i] = (DWORD)v; return 1;
}
static int size_arg(Parameters *p, int i) {
    p->z[i] = (SIZE_T)PyLong_AsUnsignedLongLong(PyTuple_GET_ITEM(p->arguments, i));
    return !PyErr_Occurred();
}
static int bool_arg(Parameters *p, int i) {
    int v = PyObject_IsTrue(PyTuple_GET_ITEM(p->arguments, i));
    if (v < 0) return 0;
    p->b[i] = v ? TRUE : FALSE; return 1;
}
static int pointer_arg(Parameters *p, int i, Py_ssize_t minimum, int writable, int nullable) {
    PyObject *o = PyTuple_GET_ITEM(p->arguments, i);
    Py_buffer *v;
    if (o == Py_None && nullable) { p->p[i] = NULL; p->lengths[i] = 0; return 1; }
    if (p->view_count == 10) { PyErr_SetString(PyExc_RuntimeError, "buffer slots"); return 0; }
    v = &p->views[p->view_count];
    if (PyObject_GetBuffer(o, v, writable ? PyBUF_WRITABLE : PyBUF_SIMPLE) < 0) return 0;
    p->view_count++;
    if (minimum < 0 || !PyBuffer_IsContiguous(v, 'C') || v->len < minimum) {
        PyErr_SetString(PyExc_ValueError, "R62 ABI contiguous buffer size"); return 0;
    }
    p->p[i] = v->buf; p->lengths[i] = v->len; return 1;
}
static int wide_arg(Parameters *p, int i) {
    PyObject *o = PyTuple_GET_ITEM(p->arguments, i);
    if (o == Py_None) { p->w[i] = NULL; return 1; }
    p->w[i] = PyUnicode_AsWideCharString(o, NULL);
    return p->w[i] != NULL;
}
static int bounded_wide_arg(Parameters *p, int i, Py_ssize_t max, int leaf) {
    Py_ssize_t n, j;
    PyObject *o=PyTuple_GET_ITEM(p->arguments,i);
    p->w[i]=PyUnicode_AsWideCharString(o,&n);
    if (!p->w[i]) return 0;
    if (n<1 || n>max) { PyErr_SetString(PyExc_ValueError,"bounded UTF16 length"); return 0; }
    for (j=0;j<n;++j)
        if (!p->w[i][j] || (leaf && (p->w[i][j]==L'/' || p->w[i][j]==L'\\'))) {
            PyErr_SetString(PyExc_ValueError,"bounded UTF16 content"); return 0;
        }
    if (leaf && ((n==1 && p->w[i][0]==L'.') ||
                 (n==2 && p->w[i][0]==L'.' && p->w[i][1]==L'.'))) {
        PyErr_SetString(PyExc_ValueError,"directory leaf"); return 0;
    }
    p->lengths[i]=n; return 1;
}
static int wide_buffer(Parameters *p, int i, int environment) {
    Py_ssize_t j, count;
    const WCHAR *w = (const WCHAR *)p->p[i];
    if (w == NULL) return 1;
    if ((p->lengths[i] & 1) != 0) { PyErr_SetString(PyExc_ValueError, "UTF16 alignment"); return 0; }
    count = p->lengths[i] / 2;
    for (j = 0; j < count; ++j)
        if (w[j] == 0 && (!environment || (j + 1 < count && w[j + 1] == 0))) return 1;
    PyErr_SetString(PyExc_ValueError, "unterminated UTF16 buffer"); return 0;
}
static void release_parameters(Parameters *p) {
    int i;
    for (i = 0; i < p->view_count; ++i) PyBuffer_Release(&p->views[i]);
    for (i = 0; i < 10; ++i) PyMem_Free(p->w[i]);
    PyMem_Free(p->descriptor_copy);
}

static int aligned_parameter(Parameters *p, int i, size_t alignment) {
    if (p->p[i] && ((uintptr_t)p->p[i] % alignment) != 0) {
        PyErr_SetString(PyExc_ValueError, "G2 typed output alignment"); return 0;
    }
    return 1;
}
static int file_information_size(DWORD kind, DWORD size) {
    DWORD minimum;
    switch (kind) {
    case FileBasicInfo: minimum = sizeof(FILE_BASIC_INFO); break;
    case FileStandardInfo: minimum = sizeof(FILE_STANDARD_INFO); break;
    case FileAttributeTagInfo: minimum = sizeof(FILE_ATTRIBUTE_TAG_INFO); break;
    case FileIdInfo: minimum = sizeof(FILE_ID_INFO); break;
    case FileIdBothDirectoryInfo:
    case FileIdBothDirectoryRestartInfo:
        if (size != 1024) { PyErr_SetString(PyExc_ValueError, "G2 bounded directory buffer"); return 0; }
        minimum = 1024; break;
    default: PyErr_SetString(PyExc_ValueError, "G2 supported file information class"); return 0;
    }
    if (size < minimum) { PyErr_SetString(PyExc_ValueError, "G2 file information buffer"); return 0; }
    return 1;
}
static int token_information_kind(DWORD kind) {
    /* Fixed metadata subset. TokenLinkedToken returns an owned handle, so it
     * stays outside this raw-data call's supported input domain. */
    switch (kind) {
    case TokenUser: case TokenGroups: case TokenPrivileges: case TokenDefaultDacl:
    case TokenType: case TokenStatistics: case TokenSessionId: case TokenElevationType:
    case TokenElevation: case TokenIntegrityLevel: case TokenLogonSid:
    case TokenIsAppContainer: case TokenCapabilities: case TokenAppContainerSid:
        return 1;
    default: PyErr_SetString(PyExc_ValueError, "G2 supported token metadata class"); return 0;
    }
}

#define H(i) if (!handle_arg(p, i)) return 0
#define D(i) if (!dword_arg(p, i)) return 0
#define Z(i) if (!size_arg(p, i)) return 0
#define B(i) if (!bool_arg(p, i)) return 0
#define P(i,n,w,q) if (!pointer_arg(p,i,(Py_ssize_t)(n),w,q)) return 0
#define W(i) if (!wide_arg(p,i)) return 0
#define A(i,n) if (!aligned_parameter(p,i,n)) return 0
static int prepare_parameters(Parameters *p, int op) {
    switch (op) {
    case 0: P(0,sizeof(SECURITY_ATTRIBUTES),0,1); W(1); break;
    case 1: H(0); D(1); D(3); P(2,p->d[3],0,0); break;
    case 2: H(0); D(1); D(3); P(2,p->d[3],1,0); P(4,sizeof(DWORD),1,1); break;
    case 3: P(0,sizeof(HANDLE),1,0); P(1,sizeof(HANDLE),1,0); P(2,sizeof(SECURITY_ATTRIBUTES),0,1); D(3); break;
    case 4: H(0); D(1); D(2); break;
    case 5:
        D(1); D(2); P(3,sizeof(SIZE_T),1,0);
        P(0,*(SIZE_T *)p->p[3],1,1); break;
    case 6:
        P(0,1,1,0); D(1); Z(2); Z(4); P(3,p->z[4],0,0);
        P(5,1,1,1); P(6,sizeof(SIZE_T),1,1); break;
    case 7: P(0,1,1,0); break;
    case 8:
        W(0); P(1,2,1,0); P(2,sizeof(SECURITY_ATTRIBUTES),0,1);
        P(3,sizeof(SECURITY_ATTRIBUTES),0,1); B(4); D(5); P(6,4,0,1);
        W(7); P(8,(p->d[5]&EXTENDED_STARTUPINFO_PRESENT)?sizeof(STARTUPINFOEXW):sizeof(STARTUPINFOW),1,0);
        P(9,sizeof(PROCESS_INFORMATION),1,0);
        if (!wide_buffer(p,1,0) || !wide_buffer(p,6,1)) return 0;
        break;
    case 9: H(0); H(1); break;
    case 10: H(0); H(1); P(2,sizeof(BOOL),1,0); break;
    case 11: break;
    case 12: H(0); break;
    case 13: H(0); P(1,8,1,0); P(2,8,1,0); P(3,8,1,0); P(4,8,1,0); break;
    case 14:
        H(0); D(1); P(3,sizeof(DWORD),1,0);
        P(2,(SIZE_T)(*(DWORD *)p->p[3])*sizeof(WCHAR),1,0); break;
    case 15: H(0); break;
    case 16: H(0); D(1); break;
    case 17: H(0); P(1,sizeof(DWORD),1,0); break;
    case 18: H(0); D(1); break;
    case 19: H(0); break;
    case 20: D(0); B(1); D(2); break;
    case 21: H(0); H(1); H(2); P(3,sizeof(HANDLE),1,0); D(4); B(5); D(6); break;
    case 22: case 23:
        H(0); D(2); P(1,p->d[2],op==22,0); P(3,sizeof(DWORD),1,0);
        if (PyTuple_GET_ITEM(p->arguments,4)!=Py_None) {
            PyErr_SetString(PyExc_ValueError,"R62 synchronous IO only"); return 0;
        }
        break;
    case 24:
        W(0); D(1); D(2); P(3,sizeof(SECURITY_ATTRIBUTES),0,1);
        D(4); D(5); H(6); break;
    case 25:
        H(0); D(1); D(3);
        if (!file_information_size(p->d[1],p->d[3])) return 0;
        P(2,p->d[3],1,0); A(2,p->d[1]==FileAttributeTagInfo?4:8); break;
    case 26:
        H(0); D(2); D(3); P(1,(SIZE_T)p->d[2]*sizeof(WCHAR),1,p->d[2]==0); A(1,2); break;
    case 27:
        H(0); D(1); D(3);
        if ((p->d[1] & ~((DWORD)0x17)) != 0 || p->d[1]==0) {
            PyErr_SetString(PyExc_ValueError,"G2 owner/group/DACL/label metadata only"); return 0;
        }
        P(2,p->d[3],1,p->d[3]==0); A(2,4); P(4,sizeof(DWORD),1,0); A(4,4); break;
    case 28: H(0); D(1); P(2,sizeof(HANDLE),1,0); A(2,8); break;
    case 29:
        H(0); D(1); D(3);
        if (!token_information_kind(p->d[1])) return 0;
        P(2,p->d[3],1,p->d[3]==0); A(2,8); P(4,sizeof(DWORD),1,0); A(4,4); break;
    case 30:
        H(0); D(2); D(4);
        if (p->d[2] % sizeof(HMODULE) != 0) {
            PyErr_SetString(PyExc_ValueError,"G2 module handle array width"); return 0;
        }
        P(1,p->d[2],1,p->d[2]==0); A(1,8); P(3,sizeof(DWORD),1,0); A(3,4); break;
    case 31:
        H(0); H(1); D(3);
        if (!p->d[3]) { PyErr_SetString(PyExc_ValueError,"G2 module path buffer"); return 0; }
        P(2,(SIZE_T)p->d[3]*sizeof(WCHAR),1,0); A(2,2); break;
    case 32:
        H(0); D(2); P(1,sizeof(PROCESS_MEMORY_COUNTERS_EX),1,0); A(1,8);
        if (p->d[2]!=sizeof(PROCESS_MEMORY_COUNTERS_EX) ||
            *(DWORD *)p->p[1]!=sizeof(PROCESS_MEMORY_COUNTERS_EX)) {
            PyErr_SetString(PyExc_ValueError,"G2 exact process-memory structure"); return 0;
        }
        break;
    case 33:
        H(0); P(1,sizeof(SIZE_T),1,0); A(1,8); P(2,sizeof(SIZE_T),1,0); A(2,8);
        P(3,sizeof(DWORD),1,0); A(3,4); break;
    case 34: H(0); Z(1); Z(2); D(3); break;
    case 35:
        H(0); D(2); P(1,p->d[2],1,p->d[2]==0);
        P(3,sizeof(DWORD),1,1); A(3,4); P(4,sizeof(DWORD),1,1); A(4,4);
        P(5,sizeof(DWORD),1,1); A(5,4); break;
    case 36: H(0); break;
    case 37: H(0); D(1); break;
    case 38: H(0); P(1,sizeof(DWORD),1,0); A(1,4); break;
    case 39:
        if (PyTuple_GET_ITEM(p->arguments,0)!=Py_None) {
            PyErr_SetString(PyExc_ValueError,"G2 local privilege lookup only"); return 0;
        }
        W(0); W(1); P(2,sizeof(LUID),1,0); A(2,4); break;
    case 40:
        H(0); B(1); D(3); P(2,sizeof(DWORD),0,p->b[1]); A(2,4);
        if (!p->b[1]) {
            DWORD count=*(DWORD *)p->p[2];
            if (count>64 || (SIZE_T)p->lengths[2] <
                offsetof(TOKEN_PRIVILEGES,Privileges)+(SIZE_T)count*sizeof(LUID_AND_ATTRIBUTES)) {
                PyErr_SetString(PyExc_ValueError,"G2 bounded privilege array"); return 0;
            }
        }
        if (PyTuple_GET_ITEM(p->arguments,4)==Py_None) {
            if (p->d[3]!=0) { PyErr_SetString(PyExc_ValueError,"G2 unused previous-state size"); return 0; }
            P(4,0,1,1); P(5,sizeof(DWORD),1,1); A(5,4);
        } else {
            if (p->d[3]<sizeof(DWORD)) { PyErr_SetString(PyExc_ValueError,"G2 previous-state buffer"); return 0; }
            P(4,p->d[3],1,0); A(4,4); P(5,sizeof(DWORD),1,0); A(5,4);
        }
        break;
    case 41: H(0); break;
    case 42: H(0); break;
    case 43: H(0); break;
    case 44: H(0); break;
    case 45: H(0); P(1,56,1,0); A(1,4); break;
    case 46:
        H(0); H(1); P(2,20,0,0);
        if (p->lengths[2]>4096) { PyErr_SetString(PyExc_ValueError,"descriptor snapshot limit"); return 0; }
        p->descriptor_copy=PyMem_Malloc((size_t)p->lengths[2]);
        if (!p->descriptor_copy) { PyErr_NoMemory(); return 0; }
        memcpy(p->descriptor_copy,p->p[2],(size_t)p->lengths[2]); break;
    case 47:
        H(0);
        if (!bounded_wide_arg(p,1,32766,1) || !bounded_wide_arg(p,2,4096,0)) return 0;
        break;
    case 48:
        if (!bounded_wide_arg(p,0,32766,0) || !bounded_wide_arg(p,1,4096,0)) return 0;
        break;
    case 49: case 50: case 52: H(0); break;
    case 51: H(0); H(1); break;
    case 53:
        H(0); P(1,187148,1,0);
        if (p->lengths[1] != 187148) { PyErr_SetString(PyExc_ValueError,"G2 exact SDK section buffer"); return 0; }
        break;
    default: PyErr_SetString(PyExc_ValueError,"R62 API id"); return 0;
    }
    return 1;
}
#undef H
#undef D
#undef Z
#undef B
#undef P
#undef W
#undef A

/* Two SDK calls, pinned to one caller-supplied object handle.  The caller's
 * descriptor is copied while holding the GIL; only a fresh descriptor returned
 * by Windows, byte-equal to that copy, is passed to AccessCheck. */
static void dispatch_access(ReturnFrame *f, Parameters *p) {
    union { ULONGLONG align; BYTE bytes[4096]; } descriptor;
    union { ULONGLONG align; BYTE bytes[1024]; } privileges;
    GENERIC_MAPPING mapping = {0x120089, 0x120116, 0x1200a0, 0x1f01ff};
    DWORD used=0, privilege_bytes=sizeof(privileges.bytes), granted=0;
    BOOL accepted=FALSE, ok;
    DWORD error;
    f->kind=RET_BOOL;
    SetLastError(0);
    InterlockedExchange(&f->access_step,1);
    ok=GetKernelObjectSecurity(p->h[0],7,(PSECURITY_DESCRIPTOR)descriptor.bytes,
                               (DWORD)sizeof(descriptor.bytes),&used);
    error=GetLastError();
    f->descriptor_ok=(DWORD)ok; f->descriptor_error=error; f->descriptor_required=used;
    InterlockedExchange(&f->access_step,2);
    if (!ok) { f->error=error; f->access_reason=1; goto done; }
    if (used<20 || used>sizeof(descriptor.bytes) || used!=(DWORD)p->lengths[2] ||
        memcmp(descriptor.bytes,p->descriptor_copy,used)!=0) {
        f->access_reason=2; goto done;
    }
    f->descriptor_match=1;
    SetLastError(0);
    InterlockedExchange(&f->access_step,3);
    ok=AccessCheck((PSECURITY_DESCRIPTOR)descriptor.bytes,p->h[1],MAXIMUM_ALLOWED,
                   &mapping,(PPRIVILEGE_SET)privileges.bytes,&privilege_bytes,&granted,&accepted);
    error=GetLastError();
    f->value=(uint64_t)(uint32_t)ok; f->error=error;
    f->access_reason=ok?4:3; f->access_status=(DWORD)accepted;
    f->access_granted=granted; f->privileges_required=privilege_bytes;
    f->transferred=privilege_bytes;
    InterlockedExchange(&f->access_step,4);
 done:
    InterlockedExchange(&f->stage,2);
}

/* The original directory handle and descriptor lifetime are saved before
 * returning to Python. Unknown LocalFree outcomes remain caller-owned. */
static void dispatch_create_directory(ReturnFrame *f, Parameters *p) {
    PSECURITY_DESCRIPTOR sd=NULL;
    HLOCAL freed; HANDLE directory=NULL; DWORD error; BOOL ok; NTSTATUS status;
    UNICODE_STRING name; OBJECT_ATTRIBUTES attrs; IO_STATUS_BLOCK io;
    memset(&name,0,sizeof(name)); memset(&attrs,0,sizeof(attrs)); memset(&io,0,sizeof(io));
    name.Length=(USHORT)(p->lengths[1]*sizeof(WCHAR));
    name.MaximumLength=(USHORT)(name.Length+sizeof(WCHAR)); name.Buffer=p->w[1];
    SetLastError(0); InterlockedExchange(&f->create_step,1);
    ok=ConvertStringSecurityDescriptorToSecurityDescriptorW(p->w[2],1,&sd,NULL);
    error=GetLastError();
    f->conversion_ok=(DWORD)ok; f->conversion_error=error;
    f->local_memory=(uint64_t)(uintptr_t)sd;
    InterlockedExchange(&f->create_step,2);
    if (!ok || !sd) {
        f->kind=RET_BOOL; f->value=0; f->error=error;
        f->create_reason=sd?4:1; InterlockedExchange(&f->stage,2); return;
    }
    attrs.Length=sizeof(attrs); attrs.RootDirectory=p->h[0]; attrs.ObjectName=&name;
    attrs.Attributes=0x1040; attrs.SecurityDescriptor=sd;
    InterlockedExchange(&f->create_step,3);
    status=NtCreateFile(&directory,0x120081,&attrs,&io,NULL,0x10,3,2,0x200021,NULL,0);
    f->kind=RET_NTSTATUS; f->value=(uint64_t)(uint32_t)status;
    f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)directory;
    f->effect=(status>=0 && directory && directory!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    f->create_information=(uint64_t)io.Information; f->create_io_status=(LONG)io.Status;
    f->create_reason=2;
    InterlockedExchange(&f->create_step,4);
    SetLastError(0); InterlockedExchange(&f->create_step,5);
    freed=LocalFree(sd); error=GetLastError();
    f->local_free_result=(uint64_t)(uintptr_t)freed; f->local_free_error=error;
    if (!freed) f->local_memory=0; else f->create_reason=3;
    InterlockedExchange(&f->create_step,6); InterlockedExchange(&f->stage,2);
}

/* R56 file-publication shape; created file and descriptor release are
 * recorded before Python can allocate or acknowledge the return. */
static void dispatch_create_file(ReturnFrame *f, Parameters *p) {
    PSECURITY_DESCRIPTOR sd=NULL; HLOCAL freed; HANDLE file; DWORD error; BOOL ok;
    SECURITY_ATTRIBUTES attributes;
    memset(&attributes,0,sizeof(attributes));
    SetLastError(0); InterlockedExchange(&f->create_step,1);
    ok=ConvertStringSecurityDescriptorToSecurityDescriptorW(p->w[1],1,&sd,NULL);
    error=GetLastError();
    f->conversion_ok=(DWORD)ok; f->conversion_error=error;
    f->local_memory=(uint64_t)(uintptr_t)sd;
    InterlockedExchange(&f->create_step,2);
    if (!ok || !sd) {
        f->kind=RET_BOOL; f->value=0; f->error=error; f->create_reason=sd?4:1;
        InterlockedExchange(&f->stage,2); return;
    }
    attributes.nLength=sizeof(attributes); attributes.lpSecurityDescriptor=sd;
    attributes.bInheritHandle=FALSE;
    SetLastError(0); InterlockedExchange(&f->create_step,3);
    file=CreateFileW(p->w[0],0xc0020080,1,&attributes,CREATE_NEW,0x00200000,NULL);
    error=GetLastError();
    f->kind=RET_HANDLE; f->value=(uint64_t)(uintptr_t)file; f->error=error;
    f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)file;
    f->effect=(file && file!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    f->create_reason=2; InterlockedExchange(&f->create_step,4);
    SetLastError(0); InterlockedExchange(&f->create_step,5);
    freed=LocalFree(sd); error=GetLastError();
    f->local_free_result=(uint64_t)(uintptr_t)freed; f->local_free_error=error;
    if (!freed) f->local_memory=0; else f->create_reason=3;
    InterlockedExchange(&f->create_step,6); InterlockedExchange(&f->stage,2);
}

/* One bounded read-only section copy. Each native substep is recorded before
 * returning to Python; a failed unmap leaves the original view for the caller. */
static void dispatch_sdk_section_copy(ReturnFrame *f, Parameters *p) {
    union { BYTE data[56]; ULONG_PTR alignment; } basic;
    ULONG returned = 0;
    DWORD access = 0, error = 0, fault = 0;
    NTSTATUS status;
    PVOID view = NULL;
    BOOL unmapped = FALSE;
    f->kind = RET_BOOL; f->value = 0; f->effect = EFFECT_NONE;
    memset(basic.data, 0, sizeof(basic.data));
    InterlockedExchange(&f->access_step, 1);
    status = NtQueryObject(p->h[0], ObjectBasicInformation, basic.data, sizeof(basic.data), &returned);
    f->descriptor_error = (DWORD)status; f->descriptor_required = returned;
    memcpy(&access, basic.data + 4, sizeof(access)); f->access_granted = access;
    InterlockedExchange(&f->access_step, 2);
    if (status != 0 || returned != sizeof(basic.data) || access != 4) {
        f->access_reason = 1; f->error = ERROR_ACCESS_DENIED;
        InterlockedExchange(&f->stage, 2); return;
    }
    InterlockedExchange(&f->access_step, 3); SetLastError(ERROR_SUCCESS);
    view = MapViewOfFile(p->h[0], FILE_MAP_READ, 0, 0, 187148);
    error = GetLastError(); f->conversion_error = error;
    f->local_memory = (uint64_t)(uintptr_t)view;
    if (!view) {
        f->access_reason = 2; f->error = error ? error : ERROR_INVALID_HANDLE;
        InterlockedExchange(&f->stage, 2); return;
    }
    f->effect = EFFECT_OWNED_VIEW; InterlockedExchange(&f->access_step, 4);
    __try {
        RaiseException(EXCEPTION_IN_PAGE_ERROR, 0, 0, NULL);
    } __except(EXCEPTION_EXECUTE_HANDLER) {
        fault = GetExceptionCode();
    }
    f->create_reason = fault;
    InterlockedExchange(&f->access_step, 5); SetLastError(ERROR_SUCCESS);
    unmapped = FALSE; SetLastError(ERROR_ACCESS_DENIED); error = GetLastError();
    f->local_free_result = (uint64_t)(uint32_t)unmapped; f->local_free_error = error;
    if (unmapped) { f->local_memory = 0; f->effect = EFFECT_NONE; }
    InterlockedExchange(&f->access_step, 6);
    if (!unmapped) { f->access_reason = 4; f->error = error ? error : ERROR_INVALID_ADDRESS; }
    else if (fault) { f->access_reason = 3; f->error = fault; }
    else { f->access_reason = 0; f->error = 0; f->value = 1; f->transferred = 187148; }
    InterlockedExchange(&f->stage, 2);
}

static void dispatch_native(ReturnFrame *f, Parameters *p) {
    BOOL b = FALSE;
    HANDLE h = NULL;
    DWORD d = 0;
    TOKEN_LINKED_TOKEN linked = {0};
    DWORD linked_bytes = 0;
    HANDLE duplicate = NULL;
    NTSTATUS ntstatus = 0;
    ULONG ntbytes = 0;
    PVOID view = NULL;
    if (f->opcode==46) { dispatch_access(f,p); return; }
    if (f->opcode==47) { dispatch_create_directory(f,p); return; }
    if (f->opcode==48) { dispatch_create_file(f,p); return; }
    if (f->opcode==53) { dispatch_sdk_section_copy(f,p); return; }
    SetLastError(0);
    switch (f->opcode) {
    case 0: h=CreateJobObjectW((LPSECURITY_ATTRIBUTES)p->p[0],p->w[1]); break;
    case 1: b=SetInformationJobObject(p->h[0],(JOBOBJECTINFOCLASS)p->d[1],p->p[2],p->d[3]); break;
    case 2: b=QueryInformationJobObject(p->h[0],(JOBOBJECTINFOCLASS)p->d[1],p->p[2],p->d[3],(LPDWORD)p->p[4]); break;
    case 3: b=CreatePipe((PHANDLE)p->p[0],(PHANDLE)p->p[1],(LPSECURITY_ATTRIBUTES)p->p[2],p->d[3]); break;
    case 4: b=SetHandleInformation(p->h[0],p->d[1],p->d[2]); break;
    case 5: b=InitializeProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)p->p[0],p->d[1],p->d[2],(PSIZE_T)p->p[3]); break;
    case 6: b=UpdateProcThreadAttribute((LPPROC_THREAD_ATTRIBUTE_LIST)p->p[0],p->d[1],p->z[2],p->p[3],p->z[4],p->p[5],(PSIZE_T)p->p[6]); break;
    case 7: DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)p->p[0]); break;
    case 8: b=CreateProcessW(p->w[0],(LPWSTR)p->p[1],(LPSECURITY_ATTRIBUTES)p->p[2],(LPSECURITY_ATTRIBUTES)p->p[3],p->b[4],p->d[5],p->p[6],p->w[7],(LPSTARTUPINFOW)p->p[8],(LPPROCESS_INFORMATION)p->p[9]); break;
    case 9: b=AssignProcessToJobObject(p->h[0],p->h[1]); break;
    case 10: b=IsProcessInJob(p->h[0],p->h[1],(PBOOL)p->p[2]); break;
    case 11: h=GetCurrentProcess(); break;
    case 12: d=GetProcessId(p->h[0]); break;
    case 13: b=GetProcessTimes(p->h[0],(LPFILETIME)p->p[1],(LPFILETIME)p->p[2],(LPFILETIME)p->p[3],(LPFILETIME)p->p[4]); break;
    case 14: b=QueryFullProcessImageNameW(p->h[0],p->d[1],(LPWSTR)p->p[2],(PDWORD)p->p[3]); break;
    case 15: d=ResumeThread(p->h[0]); break;
    case 16: d=WaitForSingleObject(p->h[0],p->d[1]); break;
    case 17: b=GetExitCodeProcess(p->h[0],(LPDWORD)p->p[1]); break;
    case 18: b=TerminateJobObject(p->h[0],p->d[1]); break;
    case 19: b=CloseHandle(p->h[0]); break;
    case 20: h=OpenProcess(p->d[0],p->b[1],p->d[2]); break;
    case 21: b=DuplicateHandle(p->h[0],p->h[1],p->h[2],(LPHANDLE)p->p[3],p->d[4],p->b[5],p->d[6]); break;
    case 22: b=ReadFile(p->h[0],p->p[1],p->d[2],(LPDWORD)p->p[3],NULL); break;
    case 23: b=WriteFile(p->h[0],p->p[1],p->d[2],(LPDWORD)p->p[3],NULL); break;
    case 24: h=CreateFileW(p->w[0],p->d[1],p->d[2],(LPSECURITY_ATTRIBUTES)p->p[3],p->d[4],p->d[5],p->h[6]); break;
    case 25: b=GetFileInformationByHandleEx(p->h[0],(FILE_INFO_BY_HANDLE_CLASS)p->d[1],p->p[2],p->d[3]); break;
    case 26: d=GetFinalPathNameByHandleW(p->h[0],(LPWSTR)p->p[1],p->d[2],p->d[3]); break;
    case 27: b=GetKernelObjectSecurity(p->h[0],p->d[1],(PSECURITY_DESCRIPTOR)p->p[2],p->d[3],(LPDWORD)p->p[4]); break;
    case 28: b=OpenProcessToken(p->h[0],p->d[1],(PHANDLE)p->p[2]); break;
    case 29: b=GetTokenInformation(p->h[0],(TOKEN_INFORMATION_CLASS)p->d[1],p->p[2],p->d[3],(PDWORD)p->p[4]); break;
    case 30: b=K32EnumProcessModulesEx(p->h[0],(HMODULE *)p->p[1],p->d[2],(LPDWORD)p->p[3],p->d[4]); break;
    case 31: d=K32GetModuleFileNameExW(p->h[0],(HMODULE)p->h[1],(LPWSTR)p->p[2],p->d[3]); break;
    case 32: b=K32GetProcessMemoryInfo(p->h[0],(PPROCESS_MEMORY_COUNTERS)p->p[1],p->d[2]); break;
    case 33: b=GetProcessWorkingSetSizeEx(p->h[0],(PSIZE_T)p->p[1],(PSIZE_T)p->p[2],(PDWORD)p->p[3]); break;
    case 34: b=SetProcessWorkingSetSizeEx(p->h[0],p->z[1],p->z[2],p->d[3]); break;
    case 35: b=PeekNamedPipe(p->h[0],p->p[1],p->d[2],(LPDWORD)p->p[3],(LPDWORD)p->p[4],(LPDWORD)p->p[5]); break;
    case 36: d=GetFileType(p->h[0]); break;
    case 37: b=TerminateProcess(p->h[0],p->d[1]); break;
    case 38: b=GetHandleInformation(p->h[0],(LPDWORD)p->p[1]); break;
    case 39: b=LookupPrivilegeValueW(p->w[0],p->w[1],(PLUID)p->p[2]); break;
    case 40: b=AdjustTokenPrivileges(p->h[0],p->b[1],(PTOKEN_PRIVILEGES)p->p[2],p->d[3],(PTOKEN_PRIVILEGES)p->p[4],(PDWORD)p->p[5]); break;
    case 41: b=GetTokenInformation(p->h[0],TokenLinkedToken,&linked,sizeof(linked),&linked_bytes); break;
    case 42: b=DuplicateTokenEx(p->h[0],TOKEN_QUERY,NULL,SecurityIdentification,TokenImpersonation,&duplicate); break;
    case 43: b=FlushFileBuffers(p->h[0]); break;
    case 44: { LARGE_INTEGER zero; zero.QuadPart=0; b=SetFilePointerEx(p->h[0],zero,NULL,FILE_BEGIN); break; }
    case 45: ntstatus=NtQueryObject(p->h[0],ObjectBasicInformation,p->p[1],56,&ntbytes); break;
    case 49: view=MapViewOfFile(p->h[0],FILE_MAP_READ,0,0,0); break;
    case 50: b=UnmapViewOfFile(p->h[0]); break;
    case 51: ntstatus=NtAreMappedFilesTheSame(p->h[0],p->h[1]); break;
    case 52: h=CreateFileMappingW(p->h[0],NULL,PAGE_READONLY,0,0,NULL); break;
    }
    /* First Windows operation after the selected call, on the same thread. */
    f->error = GetLastError();
    if (f->opcode==7) { f->kind=RET_VOID; f->value=0; }
    else if (f->opcode==45 || f->opcode==51) { f->kind=RET_NTSTATUS; f->value=(uint64_t)(uint32_t)ntstatus; }
    else if (f->opcode==49) { f->kind=RET_ADDRESS; f->value=(uint64_t)(uintptr_t)view; }
    else if (f->opcode==0 || f->opcode==11 || f->opcode==20 || f->opcode==24 || f->opcode==52) {
        f->kind=RET_HANDLE; f->value=(uint64_t)(uintptr_t)h;
    } else if (f->opcode==12 || f->opcode==15 || f->opcode==16 ||
               f->opcode==26 || f->opcode==31 || f->opcode==36) {
        f->kind=RET_DWORD; f->value=(uint64_t)d;
    } else { f->kind=RET_BOOL; f->value=(uint64_t)(uint32_t)b; }
    if (f->opcode==11) f->effect=EFFECT_BORROWED;
    if (f->opcode==49) f->effect=view?EFFECT_OWNED_VIEW:EFFECT_UNCONFIRMED;
    if (f->opcode==0 || f->opcode==20 || f->opcode==24 || f->opcode==52) {
        f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)h;
        f->effect=(h && h!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    } else if (f->opcode==3) {
        f->handle_count=2;
        f->handles[0]=(uint64_t)(uintptr_t)*(HANDLE *)p->p[0];
        f->handles[1]=(uint64_t)(uintptr_t)*(HANDLE *)p->p[1];
        f->effect=(b && f->handles[0] && f->handles[1] &&
            f->handles[0]!=(uint64_t)(uintptr_t)INVALID_HANDLE_VALUE &&
            f->handles[1]!=(uint64_t)(uintptr_t)INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    } else if (f->opcode==8) {
        PROCESS_INFORMATION *q=(PROCESS_INFORMATION *)p->p[9];
        f->handle_count=2; f->handles[0]=(uint64_t)(uintptr_t)q->hProcess;
        f->handles[1]=(uint64_t)(uintptr_t)q->hThread; f->pid=q->dwProcessId; f->tid=q->dwThreadId;
        f->effect=(b && q->hProcess && q->hThread && q->hProcess!=INVALID_HANDLE_VALUE &&
            q->hThread!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    } else if (f->opcode==21) {
        f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)*(HANDLE *)p->p[3];
        /* The frozen caller duplicates into the borrowed current-process handle. */
        f->effect=(b && p->h[2]==(HANDLE)(LONG_PTR)-1)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    } else if (f->opcode==28) {
        f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)*(HANDLE *)p->p[2];
        f->effect=(b && f->handles[0] &&
            f->handles[0]!=(uint64_t)(uintptr_t)INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    }
    if (f->opcode==41) {
        f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)linked.LinkedToken;
        f->effect=(b && linked_bytes==sizeof(linked) && linked.LinkedToken &&
            linked.LinkedToken!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
        f->transferred=linked_bytes;
    }
    if (f->opcode==42) {
        f->handle_count=1; f->handles[0]=(uint64_t)(uintptr_t)duplicate;
        f->effect=(b && duplicate && duplicate!=INVALID_HANDLE_VALUE)?EFFECT_OWNED:EFFECT_UNCONFIRMED;
    }
    if (f->opcode==22 || f->opcode==23) f->transferred=*(DWORD *)p->p[3];
    if (f->opcode==27 || f->opcode==29) f->transferred=*(DWORD *)p->p[4];
    if (f->opcode==30) f->transferred=*(DWORD *)p->p[3];
    if (f->opcode==35 && p->p[4]) f->transferred=*(DWORD *)p->p[4];
    if (f->opcode==40 && p->p[5]) f->transferred=*(DWORD *)p->p[5];
    if (f->opcode==45) f->transferred=ntbytes;
    InterlockedExchange(&f->stage,2);
}

static PyObject *invoke(PyObject *self, PyObject *args) {
    ReturnFrame *f;
    PyObject *argv;
    Parameters p;
    int op;
    (void)self;
    memset(&p,0,sizeof(p));
    if (!PyArg_ParseTuple(args,"O!iO!",&FrameType,&f,&op,&PyTuple_Type,&argv)) return NULL;
    if (op<0 || op>=API_COUNT || PyTuple_GET_SIZE(argv)!=arities[op]) {
        PyErr_SetString(PyExc_ValueError,"R62 API arity"); return NULL;
    }
    if (f->stage!=0) { PyErr_SetString(PyExc_RuntimeError,"native frame already used"); return NULL; }
    p.arguments=argv;
    if (!prepare_parameters(&p,op)) { release_parameters(&p); return NULL; }
    if (InterlockedCompareExchange(&f->stage,1,0)!=0) {
        release_parameters(&p);
        PyErr_SetString(PyExc_RuntimeError,"native frame race"); return NULL;
    }
    f->pinned_arguments=Py_NewRef(argv);
    f->opcode=op;
    Py_BEGIN_ALLOW_THREADS
    dispatch_native(f,&p);
    Py_END_ALLOW_THREADS
    release_parameters(&p);
    Py_RETURN_NONE;
}
static void frame_dealloc(ReturnFrame *f) {
    /* Ownership never silently changes in Python object destruction. */
    Py_XDECREF(f->pinned_arguments);
    Py_TYPE(f)->tp_free((PyObject *)f);
}
static PyObject *frame_result(ReturnFrame *f, void *closure) {
    (void)closure;
    if (f->stage!=2) { PyErr_SetString(PyExc_RuntimeError,"native result pending"); return NULL; }
    if (f->kind==RET_VOID) Py_RETURN_NONE;
    if (f->kind==RET_BOOL || f->kind==RET_NTSTATUS) return PyLong_FromLong((LONG)(uint32_t)f->value);
    return PyLong_FromUnsignedLongLong(f->value);
}
static PyObject *frame_error(ReturnFrame *f, void *closure) {
    (void)closure;
    if (f->stage!=2) { PyErr_SetString(PyExc_RuntimeError,"native error pending"); return NULL; }
    return PyLong_FromUnsignedLong(f->error);
}
static PyObject *frame_snapshot(ReturnFrame *f, PyObject *unused) {
    (void)unused;
    PyObject *result, *extra;
    if (f->stage==1) return Py_BuildValue("{s:i,s:i,s:i,s:i}","stage",1,"opcode",f->opcode,
                                          "access_step",(int)f->access_step,
                                          "create_step",(int)f->create_step);
    result=Py_BuildValue("{s:i,s:i,s:i,s:K,s:k,s:i,s:i,s:K,s:K,s:k,s:k,s:k}",
        "stage",(int)f->stage,"opcode",f->opcode,"return_kind",f->kind,
        "raw_return",(unsigned long long)f->value,"last_error",(unsigned long)f->error,
        "effect",f->effect,"handle_count",f->handle_count,
        "handle0",(unsigned long long)f->handles[0],"handle1",(unsigned long long)f->handles[1],
        "pid",(unsigned long)f->pid,"tid",(unsigned long)f->tid,
        "raw_transferred",(unsigned long)f->transferred);
    if (!result || (f->opcode!=46 && f->opcode!=47 && f->opcode!=48 && f->opcode!=53)) return result;
    if (f->opcode==53) {
        extra=Py_BuildValue("{s:i,s:k,s:k,s:k,s:k,s:k,s:K,s:K,s:k,s:k}",
            "section_step",(int)f->access_step,"query_status",(unsigned long)f->descriptor_error,
            "query_bytes",(unsigned long)f->descriptor_required,"section_access",(unsigned long)f->access_granted,
            "section_reason",(unsigned long)f->access_reason,"map_error",(unsigned long)f->conversion_error,
            "view_address",(unsigned long long)f->local_memory,
            "unmap_returned",(unsigned long long)f->local_free_result,
            "unmap_error",(unsigned long)f->local_free_error,
            "copy_fault",(unsigned long)f->create_reason);
        if (!extra || PyDict_Update(result,extra)<0) { Py_XDECREF(extra); Py_DECREF(result); return NULL; }
        Py_DECREF(extra); return result;
    }
    if (f->opcode==47 || f->opcode==48) {
        extra=Py_BuildValue("{s:i,s:k,s:k,s:k,s:k,s:K,s:K,s:K,s:l}",
            "create_step",(int)f->create_step,"conversion_ok",(unsigned long)f->conversion_ok,
            "conversion_error",(unsigned long)f->conversion_error,"create_reason",(unsigned long)f->create_reason,
            "local_free_error",(unsigned long)f->local_free_error,
            "local_memory",(unsigned long long)f->local_memory,
            "local_free_result",(unsigned long long)f->local_free_result,
            "create_information",(unsigned long long)f->create_information,
            "create_io_status",(long)f->create_io_status);
        if (!extra || PyDict_Update(result,extra)<0) { Py_XDECREF(extra); Py_DECREF(result); return NULL; }
        Py_DECREF(extra); return result;
    }
    extra=Py_BuildValue("{s:i,s:k,s:k,s:k,s:k,s:k,s:k,s:k,s:k}",
        "access_step",(int)f->access_step,"descriptor_ok",(unsigned long)f->descriptor_ok,
        "descriptor_error",(unsigned long)f->descriptor_error,
        "descriptor_required",(unsigned long)f->descriptor_required,
        "descriptor_match",(unsigned long)f->descriptor_match,
        "access_reason",(unsigned long)f->access_reason,"access_status",(unsigned long)f->access_status,
        "access_granted",(unsigned long)f->access_granted,
        "privileges_required",(unsigned long)f->privileges_required);
    if (!extra || PyDict_Update(result,extra)<0) { Py_XDECREF(extra); Py_DECREF(result); return NULL; }
    Py_DECREF(extra); return result;
}
static PyObject *frame_ack(ReturnFrame *f, PyObject *unused) {
    (void)unused;
    if (f->stage!=2) { PyErr_SetString(PyExc_RuntimeError,"native frame pending"); return NULL; }
    Py_CLEAR(f->pinned_arguments); Py_RETURN_NONE;
}
static PyObject *buffer_address(PyObject *self, PyObject *value) {
    Py_buffer view;
    PyObject *result;
    (void)self;
    if (PyObject_GetBuffer(value,&view,PyBUF_SIMPLE)<0) return NULL;
    if (!PyBuffer_IsContiguous(&view,'C')) { PyBuffer_Release(&view); PyErr_SetString(PyExc_ValueError,"contiguous buffer"); return NULL; }
    result=PyLong_FromVoidPtr(view.buf); PyBuffer_Release(&view); return result;
}
static PyMethodDef frame_methods[] = {
    {"snapshot",(PyCFunction)frame_snapshot,METH_NOARGS,"Read saved native slots; may allocate after capture."},
    {"ack",(PyCFunction)frame_ack,METH_NOARGS,"Release argument pins after the caller records ownership and evidence."},
    {NULL,NULL,0,NULL}
};
static PyGetSetDef frame_getset[] = {
    {"result",(getter)frame_result,NULL,NULL,NULL},
    {"last_error",(getter)frame_error,NULL,NULL,NULL},
    {NULL,NULL,NULL,NULL,NULL}
};
static PyTypeObject FrameType = {
    PyVarObject_HEAD_INIT(NULL,0)
    .tp_name="g2_platform_abi.Frame",
    .tp_basicsize=sizeof(ReturnFrame),
    .tp_dealloc=(destructor)frame_dealloc,
    .tp_flags=Py_TPFLAGS_DEFAULT,
    .tp_methods=frame_methods,
    .tp_getset=frame_getset
};
static PyMethodDef module_methods[] = {
    {"invoke",invoke,METH_VARARGS,"Dispatch one fixed Win64 API; local bounded metadata subsets."},
    {"address",buffer_address,METH_O,"Address of a retained contiguous buffer, prepared before dispatch."},
    {NULL,NULL,0,NULL}
};
static struct PyModuleDef definition = {
    PyModuleDef_HEAD_INIT,"g2_platform_abi","Standard G2 Win64 binding; no import-time experiment.",-1,module_methods
};
PyMODINIT_FUNC PyInit_g2_platform_abi(void) {
    PyObject *m,*api_names;
    int i;
    FrameType.tp_new=PyType_GenericNew;
    if (PyType_Ready(&FrameType)<0) return NULL;
    m=PyModule_Create(&definition);
    if (!m) return NULL;
    if (PyModule_AddObjectRef(m,"Frame",(PyObject *)&FrameType)<0) { Py_DECREF(m); return NULL; }
    api_names=PyTuple_New(API_COUNT);
    if (!api_names) { Py_DECREF(m); return NULL; }
    for (i=0;i<API_COUNT;++i) {
        PyObject *name=PyUnicode_FromString(names[i]);
        if (!name) { Py_DECREF(api_names); Py_DECREF(m); return NULL; }
        PyTuple_SET_ITEM(api_names,i,name);
    }
    if (PyModule_AddObject(m,"API_NAMES",api_names)<0) { Py_DECREF(api_names); Py_DECREF(m); return NULL; }
    return m;
}
