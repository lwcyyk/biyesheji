#ifndef G2_FIXTURE_PROVIDER_LIFECYCLE_H
#define G2_FIXTURE_PROVIDER_LIFECYCLE_H

/* Ordinary component only: real catalog IDs and mapped-file comparisons.
   Privileged source authority and formal execution remain separate. */
typedef struct {
    Pin providers[G2_FORMAL_PROVIDER_COUNT],self;
    G2FormalProviders set;
    HANDLE self_section;
    DWORD initial_mask,final_mask;
    BOOL begun,ended,inherited;
} FixtureProviderLifecycle;
static FixtureProviderLifecycle fixture_providers;

static BOOL fixture_meter_init(void)
{
    ZeroMemory(&C,sizeof(C));C.handle_cap=96;C.work_cap=1600;C.tail_cap=800;
    C.native_work_cap=12000;C.native_tail_cap=6000;C.clock_cap=12000;
    C.read_cap=C.work_read_cap=C.tail_read_cap=33554432;C.write_cap=8192;C.deadline=1e100;
    return QueryPerformanceFrequency(&C.frequency)&&C.frequency.QuadPart>0;
}

static BOOL fixture_provider_self_begin(void)
{
    DWORD chars;Pin *self=&fixture_providers.self;
    if(fixture_providers.begun||fixture_providers.ended)return fail("FIXTURE_PROVIDER_STATE",0);
    chars=(DWORD)CALL(O_SELF_IMAGE,sizeof(self->path),0,GetModuleFileNameW(NULL,self->path,PATH_CAP));
    if(!chars||chars>=PATH_CAP)return fail("FIXTURE_PROVIDER_SELF_PATH",C.last_error);
    self->handle=open_file(self->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!self->handle||!file_identity(self->handle,self->path,&self->identity,FALSE))return FALSE;
    fixture_providers.self_section=g2_source_map_grant(self->handle);
    return fixture_providers.self_section &&
       CALL(O_INHERIT,0,0,SetHandleInformation(fixture_providers.self_section,HANDLE_FLAG_INHERIT,0));
}

/* Issuer-only local source construction; issuer's full source guards remain independent. */
static BOOL fixture_provider_begin_local(void)
{
    size_t i;Pin *self=&fixture_providers.self;
    if(!fixture_provider_self_begin())return FALSE;
    for(i=0;i<G2_FORMAL_PROVIDER_COUNT;++i){
        Pin *pin=&fixture_providers.providers[i];
        wcscpy_s(pin->path,PATH_CAP,g2_formal_providers[i].path);
        pin->handle=open_file(pin->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
        if(!pin->handle||!file_identity(pin->handle,pin->path,&pin->identity,FALSE)||
           !g2_source_identity_matches(&pin->identity,g2_formal_providers[i].id,g2_formal_providers[i].bytes))return FALSE;
        fixture_providers.set.handles[2*i]=g2_source_observer_duplicate(pin->handle,FALSE);
        fixture_providers.set.handles[2*i+1]=g2_source_map_grant(pin->handle);
        if(!fixture_providers.set.handles[2*i]||!fixture_providers.set.handles[2*i+1]||
           !CALL(O_INHERIT,0,0,SetHandleInformation(fixture_providers.set.handles[2*i+1],HANDLE_FLAG_INHERIT,0)))return FALSE;
    }
    if(!g2_formal_provider_bind(&fixture_providers.set,self->handle,fixture_providers.self_section))return FALSE;
    fixture_providers.initial_mask=fixture_providers.set.matched;fixture_providers.begun=TRUE;return TRUE;
}

/* The vector must originate from issuer's guarded sources; this function checks
   handle access, inheritance, source IDs and actual loaded module backing. */
static BOOL fixture_provider_begin_inherited(wchar_t **arguments)
{
    Pin *self=&fixture_providers.self;
    if(!arguments||!fixture_provider_self_begin()||!g2_formal_provider_accept(arguments,&fixture_providers.set))return FALSE;
    fixture_providers.inherited=TRUE;
    if(!g2_formal_provider_bind(&fixture_providers.set,self->handle,fixture_providers.self_section))return FALSE;
    fixture_providers.initial_mask=fixture_providers.set.matched;fixture_providers.begun=TRUE;return TRUE;
}

static BOOL fixture_provider_end(void)
{
    size_t i;
    if(!fixture_providers.begun||fixture_providers.ended)return fail("FIXTURE_PROVIDER_END_STATE",0);
    fixture_providers.set.matched=0;
    if(!g2_formal_provider_bind(&fixture_providers.set,fixture_providers.self.handle,fixture_providers.self_section))return FALSE;
    fixture_providers.final_mask=fixture_providers.set.matched;
    if(fixture_providers.final_mask!=fixture_providers.initial_mask ||
       !same_file_end(fixture_providers.self.handle,&fixture_providers.self.identity))
        return fail("FIXTURE_PROVIDER_SET_CHANGED",0);
    for(i=0;i<G2_FORMAL_PROVIDER_COUNT;++i){
        if(fixture_providers.inherited){
            Identity actual={0};DWORD access=0;
            if(!g2_source_observer_identity(fixture_providers.set.handles[2*i],g2_formal_providers[i].path,&actual,&access)||
               !g2_source_identity_matches(&actual,g2_formal_providers[i].id,g2_formal_providers[i].bytes))return FALSE;
        }else if(!same_file_end(fixture_providers.providers[i].handle,&fixture_providers.providers[i].identity))return FALSE;
    }
    for(i=0;i<2*G2_FORMAL_PROVIDER_COUNT;++i)if(!close_held(fixture_providers.set.handles[i]))return FALSE;
    if(!fixture_providers.inherited)for(i=0;i<G2_FORMAL_PROVIDER_COUNT;++i)
        if(!close_held(fixture_providers.providers[i].handle))return FALSE;
    if(!close_held(fixture_providers.self_section)||!close_held(fixture_providers.self.handle))return FALSE;
    fixture_providers.ended=TRUE;return TRUE;
}

static int fixture_provider_retain(void)
{
    printf("{\"stage\":\"PROVIDER_ORIGINALS_RETAINED_UNKNOWN\",\"issue\":\"%s\","
           "\"error\":%lu,\"formal_starts\":0}\n",C.issue,C.last_error);
    fflush(stdout);Sleep(INFINITE);return 90;
}
#endif
