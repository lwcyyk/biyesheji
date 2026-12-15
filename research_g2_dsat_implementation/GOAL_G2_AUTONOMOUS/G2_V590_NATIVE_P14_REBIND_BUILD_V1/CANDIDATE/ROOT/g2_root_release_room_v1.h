#ifndef G2_ROOT_RELEASE_ROOM_V1_H
#define G2_ROOT_RELEASE_ROOM_V1_H

/* Closure slots follow the existing ROOT meter. This reserve covers the
   bounded release and resume, plus the existing per-handle close allowance
   and adjacent tail operation. It does not certify the complete tail path. */
#define G2_ROOT_RELEASE_WORK_CALLS 48ULL
#define G2_ROOT_RELEASE_READ_BYTES 172ULL

typedef struct {
    uint64_t work, work_cap, native_work, native_work_cap;
    uint64_t work_source, work_source_cap, all_source, all_source_cap;
    uint64_t clocks, clock_cap, tail, tail_cap, native_tail, native_tail_cap;
    uint64_t trace, trace_cap, close_slots;
} G2RootReleaseRoom;

static int g2_release_fits(uint64_t used, uint64_t cap, uint64_t wanted)
{
    return used<=cap && wanted<=cap-used;
}

static int g2_root_release_room(const G2RootReleaseRoom *r)
{
    const uint64_t work=G2_ROOT_RELEASE_WORK_CALLS;
    uint64_t tail;
    if (!r || r->close_slots>UINT32_MAX) return 0;
    tail=r->close_slots+1;
    return g2_release_fits(r->work,r->work_cap,work) &&
           g2_release_fits(r->native_work,r->native_work_cap,6*work) &&
           g2_release_fits(r->work_source,r->work_source_cap,G2_ROOT_RELEASE_READ_BYTES) &&
           g2_release_fits(r->all_source,r->all_source_cap,G2_ROOT_RELEASE_READ_BYTES) &&
           g2_release_fits(r->clocks,r->clock_cap,3*(work+tail)) &&
           g2_release_fits(r->tail,r->tail_cap,tail) &&
           g2_release_fits(r->native_tail,r->native_tail_cap,6*tail) &&
           g2_release_fits(r->trace,r->trace_cap,work+tail);
}
#endif
