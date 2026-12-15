#include <windows.h>
#include <bcrypt.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
static DWORD problem, mock_error, mock_len=300, probe_len=300;
static unsigned security_calls, security_first, security_final, crypto_calls, calls;
static unsigned long long requests;
static unsigned long long descriptor_initial_requests, descriptor_final_requests, access_initial_requests, access_fallback_requests;
static unsigned descriptor_probes, access_fallbacks;
static int access_mode, access_invocations;
static unsigned char descriptor_hash[128][32], descriptor[4096];
static DWORD descriptor_length[128];
static HANDLE ordinary_token=(HANDLE)(uintptr_t)1;
static PSID admin_sid=(PSID)(uintptr_t)1, installer_sid=(PSID)(uintptr_t)2;
static const unsigned EXPECTED_OWNER_KIND[128]={1};
static int extra_success, deny_access, valid_descriptor=1;
static unsigned long mix;
static int charge(ULONGLONG n){calls++;requests+=n;return 1;}
static void mSetLastError(DWORD n){mock_error=n;}
static DWORD mGetLastError(void){return mock_error;}
static BOOL mSecurity(HANDLE h,DWORD flags,PSECURITY_DESCRIPTOR sd,DWORD cap,LPDWORD needed){
 (void)h;(void)flags;
 if(!cap){*needed=probe_len;if(extra_success)return TRUE;mock_error=ERROR_INSUFFICIENT_BUFFER;return FALSE;}
 *needed=mock_len;if(cap<mock_len){mock_error=ERROR_INSUFFICIENT_BUFFER;return FALSE;} memcpy(sd,descriptor,mock_len);return TRUE;
}
static BOOL mValid(PSECURITY_DESCRIPTOR p){(void)p;return valid_descriptor;}
static BOOL mControl(PSECURITY_DESCRIPTOR p,PSECURITY_DESCRIPTOR_CONTROL c,LPDWORD r){(void)p;*c=SE_DACL_PROTECTED;*r=1;return TRUE;}
static BOOL mOwner(PSECURITY_DESCRIPTOR p,PSID *sid,LPBOOL d){(void)p;*sid=admin_sid;*d=FALSE;return TRUE;}
static BOOL mEqual(PSID a,PSID b){return a==b;}
static BOOL mAccess(PSECURITY_DESCRIPTOR d,HANDLE t,DWORD desired,PGENERIC_MAPPING m,PPRIVILEGE_SET priv,LPDWORD plen,LPDWORD granted,LPBOOL ok){
 (void)d;(void)t;(void)desired;(void)m;(void)priv;access_invocations++;
 if (access_mode==1 && *plen<64) { *plen=64; mock_error=ERROR_INSUFFICIENT_BUFFER; return FALSE; }
 if (access_mode==2) { *plen=1025; mock_error=ERROR_INSUFFICIENT_BUFFER; return FALSE; }
 if (access_mode==3) { mock_error=ERROR_ACCESS_DENIED; return FALSE; }
 if (access_mode==4 && access_invocations==1) { *plen=64; mock_error=ERROR_INSUFFICIENT_BUFFER; return FALSE; }
 if (access_mode==4) { mock_error=ERROR_ACCESS_DENIED; return FALSE; }
 *granted=0x1200a9;*ok=deny_access?FALSE:TRUE;return TRUE;
}
static NTSTATUS mCreate(BCRYPT_ALG_HANDLE a,BCRYPT_HASH_HANDLE *h,PUCHAR o,ULONG os,PUCHAR sec,ULONG sl,ULONG f){
 (void)a;(void)o;(void)os;(void)sec;(void)sl;(void)f;*h=(BCRYPT_HASH_HANDLE)(uintptr_t)1;mix=2166136261UL;return 0;
}
static NTSTATUS mHash(BCRYPT_HASH_HANDLE h,PUCHAR b,ULONG n,ULONG f){(void)h;(void)f;for(ULONG i=0;i<n;i++)mix=(mix^b[i])*16777619UL;return 0;}
static NTSTATUS mFinish(BCRYPT_HASH_HANDLE h,PUCHAR d,ULONG n,ULONG f){(void)h;(void)f;for(ULONG i=0;i<n;i++)d[i]=(unsigned char)(mix>>((i%4)*8));return 0;}
static NTSTATUS mDestroy(BCRYPT_HASH_HANDLE h){(void)h;return 0;}
#define GetKernelObjectSecurity mSecurity
#define SetLastError mSetLastError
#define GetLastError mGetLastError
#define IsValidSecurityDescriptor mValid
#define GetSecurityDescriptorControl mControl
#define GetSecurityDescriptorOwner mOwner
#define EqualSid mEqual
#define AccessCheck mAccess
#define BCryptCreateHash mCreate
#define BCryptHashData mHash
#define BCryptFinishHash mFinish
#define BCryptDestroyHash mDestroy
static int check_security(HANDLE file, unsigned index, int final, BCRYPT_ALG_HANDLE algorithm,
                          PUCHAR hash_object, DWORD object_size) {
    union { BYTE data[4096]; SECURITY_DESCRIPTOR alignment; } sd;
    BYTE digest[32];
    union { BYTE data[1024]; PRIVILEGE_SET alignment; } privileges;
    DWORD needed = 0, revision = 0, granted = 0, privilege_size = sizeof(PRIVILEGE_SET);
    SECURITY_DESCRIPTOR_CONTROL control;
    PSID owner = NULL;
    BOOL defaulted = FALSE, granted_status = FALSE;
    GENERIC_MAPPING mapping = { FILE_GENERIC_READ, FILE_GENERIC_WRITE, FILE_GENERIC_EXECUTE, FILE_ALL_ACCESS };
    BCRYPT_HASH_HANDLE hash = NULL;
    NTSTATUS status;
    unsigned needed_owner = EXPECTED_OWNER_KIND[index];
    PSID expected_owner = needed_owner == 1 ? admin_sid : needed_owner == 2 ? installer_sid : NULL;
    if (!expected_owner) { problem = ERROR_INVALID_OWNER; return 0; }
    {
        DWORD capacity = 0;
        if (!final) {
            DWORD required = 0;
            ++security_calls;
            if (!charge(0)) return 0;
            ++descriptor_probes;
            SetLastError(ERROR_SUCCESS);
            if (GetKernelObjectSecurity(file, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                                        DACL_SECURITY_INFORMATION, NULL, 0, &required)) {
                problem = ERROR_INVALID_DATA; return 0;
            }
            problem = GetLastError();
            if (problem != ERROR_INSUFFICIENT_BUFFER || required < 20 || required > sizeof(sd.data)) return 0;
            problem = 0;
            capacity = required;
        } else {
            capacity = descriptor_length[index];
            if (capacity < 20 || capacity > sizeof(sd.data)) { problem = ERROR_INVALID_SECURITY_DESCR; return 0; }
        }
        ++security_calls;
        if (!charge(capacity)) return 0;
        if (final) descriptor_final_requests += capacity;
        else descriptor_initial_requests += capacity;
        if (!GetKernelObjectSecurity(file, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                                     DACL_SECURITY_INFORMATION, (PSECURITY_DESCRIPTOR)sd.data,
                                     capacity, &needed)) {
            if (!problem) problem = GetLastError();
            return 0;
        }
        if (needed > capacity) { problem = ERROR_INVALID_SECURITY_DESCR; return 0; }
    }
    ++security_calls;
    if (needed < 20 || needed > sizeof(sd.data) || !IsValidSecurityDescriptor(sd.data)) {
        problem = ERROR_INVALID_SECURITY_DESCR; return 0;
    }
    ++security_calls;
    if (!GetSecurityDescriptorControl(sd.data, &control, &revision) || !(control & SE_DACL_PROTECTED)) {
        problem = ERROR_INVALID_SECURITY_DESCR; return 0;
    }
    ++security_calls;
    if (!GetSecurityDescriptorOwner(sd.data, &owner, &defaulted)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!owner || !EqualSid(owner, expected_owner)) { problem = ERROR_INVALID_OWNER; return 0; }
    ++security_calls;
    if (!charge(privilege_size)) return 0;
    access_initial_requests += privilege_size;
    SetLastError(ERROR_SUCCESS);
    if (!AccessCheck(sd.data, ordinary_token, MAXIMUM_ALLOWED, &mapping,
                     (PPRIVILEGE_SET)&privileges, &privilege_size, &granted, &granted_status)) {
        DWORD error = GetLastError();
        if (error != ERROR_INSUFFICIENT_BUFFER || privilege_size <= sizeof(PRIVILEGE_SET) ||
            privilege_size > sizeof(privileges.data)) {
            problem = error ? error : ERROR_INVALID_DATA; return 0;
        }
        ++security_calls;
        if (!charge(privilege_size)) return 0;
        ++access_fallbacks;
        access_fallback_requests += privilege_size;
        granted = 0; granted_status = FALSE;
        SetLastError(ERROR_SUCCESS);
        if (!AccessCheck(sd.data, ordinary_token, MAXIMUM_ALLOWED, &mapping,
                         (PPRIVILEGE_SET)&privileges, &privilege_size, &granted, &granted_status)) {
            problem = GetLastError(); if (!problem) problem = ERROR_ACCESS_DENIED;
            return 0;
        }
    }
    if (!granted_status || (granted & 0xD0156) || granted != 0x1200a9) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    ++crypto_calls; status = BCryptCreateHash(algorithm, &hash, hash_object, object_size, NULL, 0, 0);
    if (status < 0) { problem = (DWORD)status; return 0; }
    ++crypto_calls; status = BCryptHashData(hash, sd.data, needed, 0);
    if (status >= 0) { ++crypto_calls; status = BCryptFinishHash(hash, digest, sizeof(digest), 0); }
    ++crypto_calls;
    if (BCryptDestroyHash(hash) < 0 || status < 0) { problem = (DWORD)status; return 0; }
    if (!final) {
        descriptor_length[index] = needed;
        memcpy(descriptor_hash[index], digest, sizeof(digest));
        ++security_first;
    } else {
        if (descriptor_length[index] != needed || memcmp(descriptor_hash[index], digest, sizeof(digest))) {
            problem = ERROR_FILE_INVALID; return 0;
        }
        ++security_final;
    }
    return 1;
}

static void reset(void){problem=mock_error=security_calls=security_first=security_final=crypto_calls=calls=0;requests=0;descriptor_initial_requests=descriptor_final_requests=access_initial_requests=access_fallback_requests=0;descriptor_probes=access_fallbacks=0;access_mode=access_invocations=0;mock_len=probe_len=300;extra_success=deny_access=0;valid_descriptor=1;memset(descriptor,7,sizeof(descriptor));memset(descriptor_length,0,sizeof(descriptor_length));memset(descriptor_hash,0,sizeof(descriptor_hash));}
int main(void){int pass=1,first,second;
 reset();first=check_security((HANDLE)1,0,0,NULL,NULL,0);second=check_security((HANDLE)1,0,1,NULL,NULL,0);int nominal=first&&second&&calls==5&&requests==640&&access_initial_requests==40&&access_fallbacks==0;pass&=nominal;
 reset();access_mode=1;first=check_security((HANDLE)1,0,0,NULL,NULL,0);int fallback=first&&access_invocations==2&&access_initial_requests==20&&access_fallback_requests==64&&access_fallbacks==1&&requests==384;pass&=fallback;
 reset();access_mode=2;int oversize=!check_security((HANDLE)1,0,0,NULL,NULL,0)&&access_invocations==1&&access_fallbacks==0;pass&=oversize;
 reset();access_mode=3;int denied=!check_security((HANDLE)1,0,0,NULL,NULL,0)&&access_invocations==1&&access_fallbacks==0;pass&=denied;
 reset();access_mode=4;int fallback_failure=!check_security((HANDLE)1,0,0,NULL,NULL,0)&&access_invocations==2&&access_fallbacks==1&&access_fallback_requests==64;pass&=fallback_failure;
 reset();first=check_security((HANDLE)1,0,0,NULL,NULL,0);descriptor[3]^=1;second=check_security((HANDLE)1,0,1,NULL,NULL,0);int changed=first&&!second;pass&=changed;
 printf("{\"nominal\":%s,\"fallback_64\":%s,\"oversize_rejected\":%s,\"access_error_rejected\":%s,\"fallback_failure_rejected\":%s,\"final_descriptor_change_rejected\":%s}\n",nominal?"true":"false",fallback?"true":"false",oversize?"true":"false",denied?"true":"false",fallback_failure?"true":"false",changed?"true":"false");return pass?0:1;}
