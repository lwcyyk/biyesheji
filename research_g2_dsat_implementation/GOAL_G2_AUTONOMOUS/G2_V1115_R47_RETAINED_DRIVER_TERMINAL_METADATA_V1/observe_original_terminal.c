#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <processsnapshot.h>
#include <stdio.h>

static unsigned long long ticks(FILETIME value)
{
    return ((unsigned long long)value.dwHighDateTime << 32) | value.dwLowDateTime;
}

static BOOL observe(HANDLE process, unsigned long long *born, unsigned long long *exited)
{
    FILETIME created, done, kernel, user;
    if (!GetProcessTimes(process, &created, &done, &kernel, &user)) return FALSE;
    *born = ticks(created);
    *exited = ticks(done);
    return TRUE;
}

int main(void)
{
    const DWORD holder_pid = 17676;
    const DWORD driver_pid = 23436;
    const unsigned long long holder_birth = 134414312292265246ULL;
    const unsigned long long driver_birth = 134414312304211465ULL;
    HANDLE holder = NULL, observation = NULL;
    HPSS snapshot = NULL;
    HPSSWALK cursor = NULL;
    PSS_HANDLE_ENTRY row;
    BOOL found = FALSE, holder_same_and_live = FALSE;
    BOOL marker_released = TRUE, snapshot_released = TRUE, holder_closed = TRUE, duplicate_closed = TRUE;
    DWORD result = ERROR_GEN_FAILURE, exit = MAXDWORD;
    DWORD candidate_status = MAXDWORD;
    unsigned long long holder_created = 0, holder_done = 0, driver_created = 0, driver_done = 0;
    unsigned count = 0;
    const char *stage = "open_holder";

    holder = OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_DUP_HANDLE | SYNCHRONIZE, FALSE, holder_pid);
    if (!holder) {result = GetLastError(); goto finish;}
    stage = "holder_identity";
    if (!observe(holder, &holder_created, &holder_done) || holder_created != holder_birth || holder_done ||
        WaitForSingleObject(holder,0) != WAIT_TIMEOUT) {result = ERROR_INVALID_DATA; goto finish;}
    stage = "handle_metadata_snapshot";
    result = PssCaptureSnapshot(holder, PSS_CAPTURE_HANDLES | PSS_CAPTURE_HANDLE_BASIC_INFORMATION |
                                PSS_CAPTURE_HANDLE_TYPE_SPECIFIC_INFORMATION, 0, &snapshot);
    if (result != ERROR_SUCCESS) goto finish;
    stage = "walk_marker";
    result = PssWalkMarkerCreate(NULL, &cursor);
    if (result != ERROR_SUCCESS) goto finish;

    stage = "matching_driver_handle";
    for (count=0; count<4096; ++count) {
        result = PssWalkSnapshot(snapshot, PSS_WALK_HANDLES, cursor, &row, sizeof(row));
        if (result != ERROR_SUCCESS) break;
        if (row.ObjectType != PSS_OBJECT_TYPE_PROCESS ||
            !(row.Flags & PSS_HANDLE_HAVE_TYPE_SPECIFIC_INFORMATION) ||
            row.TypeSpecificInformation.Process.ProcessId != driver_pid)
            continue;

        stage = "query_and_wait_duplicate";
        if (!DuplicateHandle(holder, row.Handle, GetCurrentProcess(), &observation,
                             PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, FALSE, 0)) {
            result = GetLastError();
            goto finish;
        }
        stage = "exact_driver_original_terminal";
        candidate_status = row.TypeSpecificInformation.Process.ExitStatus;
        if (GetProcessId(observation) != driver_pid ||
            !observe(observation, &driver_created, &driver_done) || driver_created != driver_birth ||
            driver_done <= driver_created || WaitForSingleObject(observation,0) != WAIT_OBJECT_0 ||
            !GetExitCodeProcess(observation,&exit)) {
            result = ERROR_INVALID_DATA;
            goto finish;
        }
        result = ERROR_SUCCESS;
        found = TRUE;
        break;
    }
    if (count==4096) result=ERROR_BUFFER_OVERFLOW;

finish:
    if (observation) duplicate_closed = CloseHandle(observation);
    if (cursor) marker_released = PssWalkMarkerFree(cursor)==ERROR_SUCCESS;
    if (snapshot) snapshot_released = PssFreeSnapshot(GetCurrentProcess(),snapshot)==ERROR_SUCCESS;
    if (holder) {
        holder_same_and_live = observe(holder,&holder_created,&holder_done) && holder_created==holder_birth &&
                              !holder_done && WaitForSingleObject(holder,0)==WAIT_TIMEOUT;
        holder_closed = CloseHandle(holder);
    }
    BOOL ok=found && holder_same_and_live && duplicate_closed && marker_released && snapshot_released && holder_closed;
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"winerror\":%lu,"
           "\"custodian_pid\":%lu,\"custodian_created\":\"%llu\",\"custodian_same_and_live\":%u,"
           "\"driver_pid\":%lu,\"driver_created\":\"%llu\",\"driver_exited\":\"%llu\",\"exit_code\":%lu,"
           "\"snapshot_exit_status\":%lu,\"found_same_original\":%u,\"original_left_with_custodian\":true,"
           "\"copied_observation_closed\":%u,\"marker_released\":%u,\"snapshot_released\":%u,\"custodian_query_closed\":%u,"
           "\"formal_R47_starts\":0,\"new_driver_starts\":0}\n",
           ok ? "SAME_RETAINED_DRIVER_TERMINAL_OBSERVED" : "UNKNOWN_NO_RETRY",
           stage,result,holder_pid,holder_created,(unsigned)holder_same_and_live,driver_pid,
           driver_created,driver_done,exit,candidate_status,(unsigned)found,(unsigned)duplicate_closed,
           (unsigned)marker_released,(unsigned)snapshot_released,(unsigned)holder_closed);
    return ok ? 0 : 2;
}
