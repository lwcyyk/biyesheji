
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef int BOOL;
typedef unsigned long DWORD;
typedef uintptr_t HANDLE;
#define FALSE 0
#define TRUE 1
#undef NULL
#define NULL 0
static BOOL root_s_suspended_prepared, root_s_resume_issued, root_s_resume_returned;
static BOOL root_resumed, root_binding_check, meter_allows, close_returns;
static DWORD root_s_resume_value, resume_value, resume_count, close_count;
static struct { HANDLE process, thread; char issue[96]; BOOL uncertain; DWORD last_error; } C;

static BOOL fail(const char *issue, DWORD ignored)
{
    (void)ignored;
    strcpy_s(C.issue, sizeof(C.issue), issue);
    return FALSE;
}

static DWORD ResumeThread(HANDLE thread)
{
    if (thread != 2)
        return (DWORD)-1;
    ++resume_count;
    return resume_value;
}

static BOOL close_held(HANDLE thread)
{
    if (thread != 2)
        return FALSE;
    ++close_count;
    return close_returns;
}

#define CALL(OP, RD, WR, EXPR) (meter_allows ? (EXPR) : 0UL)
static BOOL root_resume_prepared_S(void)
{
    if (!root_s_suspended_prepared || !C.process || !C.thread ||
        root_s_resume_issued || root_resumed || C.issue[0] || C.uncertain)
        return fail("ROOT_S_RESUME_PRECONDITION", 0);

    /* Inspect mode has its established independent scope. The formal transport
       has yet to deliver an independently qualified release for this S. */
    if (!root_binding_check)
        return fail("ROOT_S_BOUND_ACK_PENDING", 0);

    CALL(O_RESUME, 0, 0,
         (root_s_resume_issued = TRUE,
          root_s_resume_value = ResumeThread(C.thread),
          root_s_resume_returned = TRUE, root_s_resume_value));
    if (!root_s_resume_returned || root_s_resume_value != 1)
        return fail("ROOT_RESUME_S_UNKNOWN", C.last_error);
    root_resumed = TRUE;
    if (!close_held(C.thread))
        return FALSE;
    C.thread = NULL;
    return TRUE;
}


static void reset(void)
{
    memset(&C, 0, sizeof(C));
    C.process = 1;
    C.thread = 2;
    root_s_suspended_prepared = TRUE;
    root_s_resume_issued = root_s_resume_returned = root_resumed = FALSE;
    root_s_resume_value = 0;
    root_binding_check = meter_allows = close_returns = TRUE;
    resume_value = 1;
    resume_count = close_count = 0;
}

#define EXPECT(COND) do { if (!(COND)) { fprintf(stderr, "line %d: %s\n", __LINE__, #COND); return 2; } } while (0)

int main(void)
{
    reset();
    root_binding_check = FALSE;
    EXPECT(!root_resume_prepared_S());
    EXPECT(strcmp(C.issue, "ROOT_S_BOUND_ACK_PENDING") == 0 && !resume_count && !close_count && C.thread == 2);

    reset();
    root_s_suspended_prepared = FALSE;
    EXPECT(!root_resume_prepared_S() && !resume_count && !close_count);
    EXPECT(strcmp(C.issue, "ROOT_S_RESUME_PRECONDITION") == 0);

    reset();
    C.uncertain = TRUE;
    EXPECT(!root_resume_prepared_S() && !resume_count && !close_count);

    reset();
    C.thread = 0;
    EXPECT(!root_resume_prepared_S() && !resume_count && !close_count);

    reset();
    meter_allows = FALSE;
    EXPECT(!root_resume_prepared_S() && !root_s_resume_issued && !root_s_resume_returned && !resume_count && !close_count);
    EXPECT(strcmp(C.issue, "ROOT_RESUME_S_UNKNOWN") == 0);

    for (size_t i = 0; i < 3; ++i) {
        const DWORD unexpected[] = {0UL, 2UL, (DWORD)-1};
        reset();
        resume_value = unexpected[i];
        EXPECT(!root_resume_prepared_S() && resume_count == 1 && !close_count);
        EXPECT(root_s_resume_issued && root_s_resume_returned && root_s_resume_value == resume_value && !root_resumed);
        EXPECT(!root_resume_prepared_S() && resume_count == 1);
    }

    reset();
    EXPECT(root_resume_prepared_S());
    EXPECT(root_s_resume_issued && root_s_resume_returned && root_resumed && resume_count == 1 && close_count == 1 && !C.thread);
    EXPECT(!root_resume_prepared_S() && resume_count == 1);

    reset();
    close_returns = FALSE;
    EXPECT(!root_resume_prepared_S() && root_resumed && root_s_resume_value == 1 && C.thread == 2);
    EXPECT(!root_resume_prepared_S() && resume_count == 1 && close_count == 1);

    puts("PASS ten checks of the extracted production resume function; stubbed API calls only");
    return 0;
}
