#ifndef G2_KEEPER_ROLE_LINEAGE_V1_H
#define G2_KEEPER_ROLE_LINEAGE_V1_H

/* Root's retained child observation is compared with S's own report.
   This checks consistency only; the protected publisher and original-handle
   custody remain independent prerequisites. */
typedef struct {
    uint64_t pid, born, exited;
    BOOL captured;
} G2KeeperSLineage;

static BOOL g2_lineage_time(Json *view, int object, const char *name, uint64_t *out)
{
    wchar_t text[32];
    return wide_string(view, member(view, object, name), text, _countof(text)) &&
           root_decimal(text, out);
}

static BOOL g2_lineage_root(const G2NativeRawKeeper *keeper, const char *body,
                            size_t length, G2KeeperSLineage *lineage)
{
    G2ReceiptField field = {"S", NULL, 0};
    uint64_t pid, born, exited;
    Json view;
    if (!keeper || !lineage || lineage->captured ||
        !g2_receipt_capture(body, length, &field, 1) ||
        !g2_receipt_parse(&field, &view) || view.tokens[0].type != JT_OBJECT ||
        !number_member(&view, 0, "pid", &pid) || !pid || pid > MAXDWORD ||
        pid == keeper->root_pid || !g2_lineage_time(&view, 0, "created", &born) ||
        !g2_lineage_time(&view, 0, "exited", &exited) ||
        born < keeper->root_created || exited < born || exited > keeper->root_exited)
        return FALSE;
    lineage->pid = pid; lineage->born = born; lineage->exited = exited;
    lineage->captured = TRUE;
    return TRUE;
}

static BOOL g2_lineage_supervisor(const G2NativeRawKeeper *keeper, const char *body,
                                  size_t length, const G2KeeperSLineage *lineage)
{
    G2ReceiptField fields[] = {{"before_own_report", NULL, 0}, {"child", NULL, 0}};
    uint64_t self_pid, self_born, child_pid, child_born, child_exited;
    Json view;
    int self;
    if (!keeper || !lineage || !lineage->captured ||
        !g2_receipt_capture(body, length, fields, _countof(fields)) ||
        !g2_receipt_parse(&fields[0], &view) || view.tokens[0].type != JT_OBJECT ||
        (self = member(&view, 0, "self")) < 0 || view.tokens[self].type != JT_OBJECT ||
        !number_member(&view, self, "pid", &self_pid) || self_pid != lineage->pid ||
        !g2_lineage_time(&view, self, "created", &self_born) || self_born != lineage->born ||
        !g2_receipt_parse(&fields[1], &view) || view.tokens[0].type != JT_OBJECT ||
        !number_member(&view, 0, "pid", &child_pid) || !child_pid || child_pid > MAXDWORD ||
        child_pid == keeper->root_pid || child_pid == lineage->pid ||
        !g2_lineage_time(&view, 0, "created", &child_born) ||
        !g2_lineage_time(&view, 0, "exited", &child_exited) ||
        child_born < lineage->born || child_exited < child_born ||
        child_exited > lineage->exited)
        return FALSE;
    return TRUE;
}
#endif
