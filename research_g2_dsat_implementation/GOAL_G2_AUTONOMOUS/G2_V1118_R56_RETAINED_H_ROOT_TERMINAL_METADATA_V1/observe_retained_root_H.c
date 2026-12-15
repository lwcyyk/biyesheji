#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <processsnapshot.h>
#include <stdio.h>
#include <wchar.h>
#include <io.h>
#include <fcntl.h>

typedef struct {
    DWORD pid;
    unsigned long long creation;
    unsigned long long exit_time;
    DWORD exit_code;
    BOOL found;
} Original;

static unsigned long long ticks(FILETIME t)
{
    return ((unsigned long long)t.dwHighDateTime << 32) | t.dwLowDateTime;
}

static BOOL observe(HANDLE process, unsigned long long *created, unsigned long long *exited)
{
    FILETIME born, done, kernel, user;
    if (!GetProcessTimes(process,&born,&done,&kernel,&user)) return FALSE;
    *created=ticks(born);
    *exited=ticks(done);
    return TRUE;
}

static BOOL root_pipe(const PSS_HANDLE_ENTRY *row)
{
    static const wchar_t prefix[]=L"\\Device\\NamedPipe\\g2-r56-v825-";
    static const wchar_t suffix[]=L"-root";
    const size_t head=(sizeof(prefix)/sizeof(*prefix))-1;
    const size_t tail=(sizeof(suffix)/sizeof(*suffix))-1;
    if (!(row->Flags&PSS_HANDLE_HAVE_NAME) || !row->ObjectName ||
        row->ObjectNameLength!=(head+32+tail)*sizeof(wchar_t) ||
        _wcsnicmp(row->ObjectName,prefix,head) ||
        _wcsnicmp(row->ObjectName+head+32,suffix,tail))
        return FALSE;
    for(size_t i=head;i<head+32;++i) {
        wchar_t value=row->ObjectName[i];
        if(!((value>=L'0'&&value<=L'9')||(value>=L'a'&&value<=L'f')))return FALSE;
    }
    return TRUE;
}

int main(void)
{
    Original actors[]={{13768,134414319801982620ULL,0,MAXDWORD,FALSE},
                       {42624,134414319805688358ULL,0,MAXDWORD,FALSE}};
    HANDLE holder=OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_DUP_HANDLE|SYNCHRONIZE,FALSE,44688);
    HPSS snapshot=NULL;
    HPSSWALK marker=NULL;
    PSS_HANDLE_ENTRY row;
    unsigned long long holder_born=0, holder_done=0;
    DWORD rc=ERROR_GEN_FAILURE, pipe_size=0, available=0, pipe_error=0;
    BYTE pipe_bytes[16384];
    unsigned matches=0;
    BOOL holder_live=FALSE, duplicate_closes=TRUE, marker_freed=TRUE, snapshot_freed=TRUE, holder_closed=TRUE;
    const char *stage="holder";
    if(!holder){rc=GetLastError();goto done;}
    if(!observe(holder,&holder_born,&holder_done)||holder_born!=134414319793200377ULL||holder_done||
       WaitForSingleObject(holder,0)!=WAIT_TIMEOUT){rc=ERROR_INVALID_DATA;goto done;}

    stage="handle_metadata";
    rc=PssCaptureSnapshot(holder, PSS_CAPTURE_HANDLES|PSS_CAPTURE_HANDLE_NAME_INFORMATION|
                          PSS_CAPTURE_HANDLE_BASIC_INFORMATION|PSS_CAPTURE_HANDLE_TYPE_SPECIFIC_INFORMATION,0,&snapshot);
    if(rc!=ERROR_SUCCESS)goto done;
    rc=PssWalkMarkerCreate(NULL,&marker);
    if(rc!=ERROR_SUCCESS)goto done;
    stage="bound_role_terminals_and_root_pipe";
    for(unsigned step=0;step<4096;++step){
        rc=PssWalkSnapshot(snapshot,PSS_WALK_HANDLES,marker,&row,sizeof(row));
        if(rc==ERROR_NO_MORE_ITEMS){rc=ERROR_SUCCESS;break;}
        if(rc!=ERROR_SUCCESS)goto done;
        for(unsigned i=0;i<sizeof(actors)/sizeof(actors[0]);++i){
            Original *item=&actors[i];
            if(item->found || row.ObjectType!=PSS_OBJECT_TYPE_PROCESS ||
               !(row.Flags&PSS_HANDLE_HAVE_TYPE_SPECIFIC_INFORMATION) ||
               row.TypeSpecificInformation.Process.ProcessId!=item->pid)continue;
            HANDLE copy=NULL;
            if(DuplicateHandle(holder,row.Handle,GetCurrentProcess(),&copy,
                               PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,FALSE,0)){
                unsigned long long born=0,exited=0;
                if(GetProcessId(copy)==item->pid&&observe(copy,&born,&exited)&&born==item->creation&&
                   exited>born&&WaitForSingleObject(copy,0)==WAIT_OBJECT_0&&GetExitCodeProcess(copy,&item->exit_code)){
                    item->found=TRUE;
                    item->exit_time=exited;
                }
                duplicate_closes=CloseHandle(copy)&&duplicate_closes;
            }
        }
        if(root_pipe(&row)){
            ++matches;
            if(matches==1){
                HANDLE pipe=NULL;
                if(DuplicateHandle(holder,row.Handle,GetCurrentProcess(),&pipe,FILE_READ_DATA,FALSE,0)){
                    if(!PeekNamedPipe(pipe,pipe_bytes,sizeof(pipe_bytes),&pipe_size,&available,NULL))
                        pipe_error=GetLastError();
                    duplicate_closes=CloseHandle(pipe)&&duplicate_closes;
                }else{
                    pipe_error=GetLastError();
                }
            }
        }
        if(step==4095)rc=ERROR_BUFFER_OVERFLOW;
    }

done:
    if(marker)marker_freed=PssWalkMarkerFree(marker)==ERROR_SUCCESS;
    if(snapshot)snapshot_freed=PssFreeSnapshot(GetCurrentProcess(),snapshot)==ERROR_SUCCESS;
    if(holder){
        holder_live=observe(holder,&holder_born,&holder_done)&&holder_born==134414319793200377ULL&&
                    !holder_done&&WaitForSingleObject(holder,0)==WAIT_TIMEOUT;
        holder_closed=CloseHandle(holder);
    }
    if(matches==1 && pipe_size && !pipe_error && available==pipe_size && rc==ERROR_SUCCESS){
        _setmode(_fileno(stdout),_O_BINARY);
        if(fwrite(pipe_bytes,1,pipe_size,stdout)!=pipe_size||fflush(stdout)!=0)rc=ERROR_WRITE_FAULT;
    }
    fprintf(stderr,"{\"stage\":\"%s\",\"winerror\":%lu,\"custodian_same_and_live\":%u,"
                   "\"roles\":[{\"role\":\"ROOT\",\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"same_original\":%u},"
                   "{\"role\":\"H\",\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"same_original\":%u}],"
                   "\"root_pipe_matches\":%u,\"peek_error\":%lu,\"peek_bytes\":%lu,\"available_bytes\":%lu,"
                   "\"snapshot_released\":%u,\"walk_released\":%u,\"query_closed\":%u,\"duplicate_closes\":%u,"
                   "\"new_roles\":0,\"original_handles_unchanged\":true}\n",
           stage,rc,(unsigned)holder_live,
           actors[0].pid,actors[0].creation,actors[0].exit_time,actors[0].exit_code,(unsigned)actors[0].found,
           actors[1].pid,actors[1].creation,actors[1].exit_time,actors[1].exit_code,(unsigned)actors[1].found,
           matches,pipe_error,pipe_size,available,(unsigned)snapshot_freed,(unsigned)marker_freed,
           (unsigned)holder_closed,(unsigned)duplicate_closes);
    return rc==ERROR_SUCCESS && holder_live && snapshot_freed && marker_freed && holder_closed && duplicate_closes ? 0 : 2;
}
