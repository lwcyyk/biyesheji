#ifndef G2_NATIVE_KEEPER_RECEIPTS_V1_H
#define G2_NATIVE_KEEPER_RECEIPTS_V1_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_external_raw_keeper_v1.h"

typedef struct {
    const char *name;
    const char *body;
    size_t length;
} G2ReceiptField;

typedef struct {
    HANDLE original[2];
    Identity identity[2];
    char sha[2][65];
    wchar_t path[2][PATH_CAP];
    BOOL joined;
} G2KeeperReceiptEvidence;

static const char *g2_receipt_space(const char *p, const char *end)
{
    while (p < end && (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n'))
        p++;
    return p;
}

/* Receipt serializers use literal ASCII member names and escaped string data. */
static const char *g2_receipt_string(const char *p, const char *end, BOOL key)
{
    if (p == end || *p++ != '"')
        return NULL;
    while (p < end) {
        unsigned char c = (unsigned char)*p++;
        unsigned int index;
        if (c == '"')
            return p;
        if (c < 32 || c >= 127)
            return NULL;
        if (c != '\\')
            continue;
        if (key || p == end || !*p || !strchr("\"\\/bfnrtu", *p))
            return NULL;
        if (*p++ != 'u')
            continue;
        if (end - p < 4)
            return NULL;
        for (index = 0; index < 4; ++index)
            if (hx((unsigned char)*p++) < 0)
                return NULL;
    }
    return NULL;
}

static BOOL g2_receipt_digit(const char *p, const char *end)
{
    return p < end && *p >= '0' && *p <= '9';
}

static const char *g2_receipt_number(const char *p, const char *end)
{
    if (p < end && *p == '-')
        p++;
    if (!g2_receipt_digit(p, end))
        return NULL;
    if (*p++ != '0')
        while (g2_receipt_digit(p, end))
            p++;
    if (p < end && *p == '.') {
        if (!g2_receipt_digit(++p, end))
            return NULL;
        while (g2_receipt_digit(p, end))
            p++;
    }
    if (p < end && (*p == 'e' || *p == 'E')) {
        p++;
        if (p < end && (*p == '+' || *p == '-'))
            p++;
        if (!g2_receipt_digit(p, end))
            return NULL;
        while (g2_receipt_digit(p, end))
            p++;
    }
    return p;
}

static const char *g2_receipt_skip(const char *p, const char *end, unsigned int depth)
{
    char close;
    BOOL object;
    if (p == end || depth > 32)
        return NULL;
    switch (*p) {
    case '"': return g2_receipt_string(p, end, FALSE);
    case 't': return end - p >= 4 && !memcmp(p, "true", 4) ? p + 4 : NULL;
    case 'f': return end - p >= 5 && !memcmp(p, "false", 5) ? p + 5 : NULL;
    case 'n': return end - p >= 4 && !memcmp(p, "null", 4) ? p + 4 : NULL;
    case '{':
    case '[':
        object = *p == '{';
        close = object ? '}' : ']';
        p = g2_receipt_space(p + 1, end);
        if (p < end && *p == close)
            return p + 1;
        for (;;) {
            if (object) {
                p = g2_receipt_string(p, end, TRUE);
                if (!p)
                    return NULL;
                p = g2_receipt_space(p, end);
                if (p == end || *p++ != ':')
                    return NULL;
            }
            p = g2_receipt_skip(g2_receipt_space(p, end), end, depth + 1);
            if (!p)
                return NULL;
            p = g2_receipt_space(p, end);
            if (p == end)
                return NULL;
            if (*p == close)
                return p + 1;
            if (*p++ != ',')
                return NULL;
            p = g2_receipt_space(p, end);
        }
    default: return g2_receipt_number(p, end);
    }
}

static BOOL g2_receipt_capture(const char *body, size_t length, G2ReceiptField *fields, size_t count)
{
    const char *end = body + length, *p, *key, *after_key, *value, *after_value;
    size_t i, key_bytes;
    if (!length || length >= REPORT_CAP)
        return FALSE;
    p = g2_receipt_space(body, end);
    if (p == end || *p++ != '{')
        return FALSE;
    for (;;) {
        key = g2_receipt_space(p, end);
        after_key = g2_receipt_string(key, end, TRUE);
        if (!after_key)
            return FALSE;
        key_bytes = (size_t)(after_key - key) - 2;
        p = g2_receipt_space(after_key, end);
        if (p == end || *p++ != ':')
            return FALSE;
        value = g2_receipt_space(p, end);
        after_value = g2_receipt_skip(value, end, 0);
        if (!after_value)
            return FALSE;
        for (i = 0; i < count; ++i) {
            if (strlen(fields[i].name) != key_bytes || memcmp(key + 1, fields[i].name, key_bytes))
                continue;
            if (fields[i].body)
                return FALSE;
            fields[i].body = value;
            fields[i].length = (size_t)(after_value - value);
            break;
        }
        p = g2_receipt_space(after_value, end);
        if (p == end)
            return FALSE;
        if (*p == '}')
            break;
        if (*p++ != ',')
            return FALSE;
    }
    for (i = 0; i < count; ++i)
        if (!fields[i].body)
            return FALSE;
    return g2_receipt_space(p + 1, end) == end;
}

static BOOL g2_receipt_text(const G2ReceiptField *field, const char *text)
{
    size_t length = strlen(text);
    return field->length == length + 2 && field->body[0] == '"' &&
           field->body[length + 1] == '"' && !memcmp(field->body + 1, text, length);
}

static BOOL g2_receipt_parse(const G2ReceiptField *field, Json *view)
{
    return parse(view, field->body, field->length, C.dt);
}

static BOOL g2_receipt_false(Json *view, int object, const char *field)
{
    int token = member(view, object, field);
    return token >= 0 && view->tokens[token].type == JT_FALSE;
}

static BOOL g2_receipt_root_identity(const G2ReceiptField *field, const G2NativeRawKeeper *keeper,
                                    BOOL binding)
{
    Json view;
    uint64_t pid, born;
    wchar_t created[32];
    return g2_receipt_parse(field, &view) &&
           number_member(&view, 0, "pid", &pid) && pid == keeper->root_pid &&
           wide_string(&view, member(&view, 0, "created"), created, _countof(created)) &&
           root_decimal(created, &born) && born == keeper->root_created &&
           (!binding || (boolean_member(&view, 0, "verified") &&
                         g2_receipt_false(&view, 0, "inspect_only")));
}

static BOOL g2_receipt_child_terminal(const G2ReceiptField *field,
                                      const G2NativeRawKeeper *keeper, BOOL root)
{
    Json view;
    uint64_t code, pid, born, exited;
    wchar_t text[32];
    if (!g2_receipt_parse(field, &view) || !number_member(&view, 0, "pid", &pid) || !pid ||
        pid > MAXDWORD || pid == keeper->root_pid ||
        !number_member(&view, 0, "exit", &code) || code != 0 ||
        !boolean_member(&view, 0, "terminal") ||
        !wide_string(&view, member(&view, 0, "created"), text, _countof(text)) ||
        !root_decimal(text, &born) || born < keeper->root_created ||
        !wide_string(&view, member(&view, 0, "exited"), text, _countof(text)) ||
        !root_decimal(text, &exited) || exited < born || exited > keeper->root_exited)
        return FALSE;
    return root ? boolean_member(&view, 0, "original_handle") &&
                  boolean_member(&view, 0, "create_issued") && boolean_member(&view, 0, "resumed") :
                  boolean_member(&view, 0, "same_original_handle");
}

static BOOL g2_receipt_job(const G2ReceiptField *field, BOOL root)
{
    Json view;
    uint64_t active, total;
    return g2_receipt_parse(field, &view) &&
           number_member(&view, 0, "active", &active) && active == (root ? 1u : 0u) &&
           number_member(&view, 0, "total", &total) && total == (root ? 6u : 4u);
}

static BOOL g2_receipt_snapshot_pair(const G2ReceiptField *field, const G2NativeRawKeeper *keeper,
                                     BOOL root, G2ExternalRawSnapshot pair[2])
{
    Json view;
    int index, object, pending;
    if (!g2_receipt_parse(field, &view) || view.tokens[0].type != JT_ARRAY)
        return FALSE;
    object = 1;
    for (index = 0; index < 2; ++index) {
        G2ExternalRawSnapshot *fresh = &pair[index];
        const Sink *lane = &keeper->lanes[(root ? 2 : 4) + index];
        uint64_t bytes, cap, links, attributes;
        char id[49];
        if (object >= view.tokens[0].next || view.tokens[object].type != JT_OBJECT)
            return FALSE;
        identity_text(lane->initial.id, id);
        pending = member(&view, object, "external_terminal_snapshot");
        if (pending < 0 || !boolean_member(&view, pending, "writer_terminal") ||
            !jeq(&view, member(&view, pending, "attempt_sha256"), keeper->attempt) ||
            !jeq(&view, member(&view, pending, "final_EOF_authority"), "OUTER_KEEPER_AFTER_WHOLE_JOB_TERMINAL") ||
            !g2_receipt_false(&view, object, "finalized") || !g2_receipt_false(&view, object, "eof") ||
            !jeq(&view, member(&view, object, "sha256"), "") ||
            !jeq(&view, member(&view, object, "identity"), id) ||
            !wide_string(&view, member(&view, object, "path"), fresh->path, PATH_CAP) ||
            !number_member(&view, object, "cap", &cap) || cap != lane->cap ||
            !number_member(&view, object, "bytes", &bytes) || bytes > cap ||
            !number_member(&view, pending, "observed_links", &links) || links != 1 ||
            !number_member(&view, pending, "observed_attributes", &attributes) || attributes > MAXDWORD)
            return FALSE;
        memcpy(fresh->file.id, lane->initial.id, sizeof(fresh->file.id));
        fresh->file.bytes = (LONGLONG)bytes;
        fresh->file.links = (DWORD)links;
        fresh->file.attributes = (DWORD)attributes;
        fresh->cap = (DWORD)cap;
        fresh->writer_terminal = TRUE;
        strcpy_s(fresh->attempt, sizeof(fresh->attempt), keeper->attempt);
        if (!g2_raw_snapshot_matches(fresh, lane, keeper->attempt))
            return FALSE;
        object = view.tokens[object].next;
    }
    return object == view.tokens[0].next;
}

static BOOL g2_keeper_parse_role_receipt(const G2NativeRawKeeper *keeper, BOOL root,
                                        const char *image_sha, const char *body, size_t bytes,
                                        G2ExternalRawSnapshot pair[2])
{
    G2ReceiptField fields[] = {
        {"schema", NULL, 0}, {root ? "state" : "status", NULL, 0},
        {"manifest_sha256", NULL, 0}, {root ? "root_source_sha256" : "supervisor_sha256", NULL, 0},
        {root ? "ROOT" : "ROOT_binding", NULL, 0}, {root ? "S" : "child", NULL, 0},
        {root ? "Y" : "guardian", NULL, 0}, {root ? "raw_S_streams" : "raw_streams", NULL, 0},
        {"issue", NULL, 0}, {"scope", NULL, 0}
    };
    size_t count = _countof(fields) - (root ? 1 : 0);

    if (!keeper->all_sealed || !keeper->root_exited || keeper->root_exit ||
        !valid_digest(image_sha) || !g2_receipt_capture(body, bytes, fields, count) ||
        !g2_receipt_text(&fields[0], root ? "g2-native-outer-original-S-receipt/1" :
                                         "g2-native-Win32-supervisor-receipt/1") ||
        !g2_receipt_text(&fields[1], root ? "ROOT_EXPECTATIONS_COLLECTED_PENDING_EXTERNAL_ACCEPTANCE" :
                                         "LOCAL_EXPECTATIONS_COLLECTED") ||
        !g2_receipt_text(&fields[2], keeper->attempt) || !g2_receipt_text(&fields[3], image_sha) ||
        !g2_receipt_text(&fields[8], "") || (!root && !g2_receipt_text(&fields[9], "FORMAL_NATIVE")) ||
        !g2_receipt_root_identity(&fields[4], keeper, !root) ||
        !g2_receipt_child_terminal(&fields[5], keeper, root) || !g2_receipt_job(&fields[6], root))
        return FALSE;
    return g2_receipt_snapshot_pair(&fields[7], keeper, root, pair);
}

/* Reads the protected role receipts once each, after the whole Job is terminal.
   C.report is scratch here and is available again only after this call returns. */
static BOOL g2_keeper_join_protected_receipts(const G2NativeRawKeeper *keeper,
                                              const char *root_sha, const char *s_sha,
                                              G2KeeperReceiptEvidence *evidence)
{
    G2ExternalRawSnapshot inner[4] = {0};
    size_t index;
    if (!keeper->all_sealed || !keeper->root_exited || keeper->root_exit ||
        evidence->joined || evidence->original[0] || evidence->original[1])
        return fail("EXTERNAL_KEEPER_RECEIPT_SCOPE", 0);
    for (index = 0; index < 2; ++index) {
        wchar_t dir[PATH_CAP], *slash;
        Identity *id = &evidence->identity[index];
        HANDLE *original = &evidence->original[index];
        DWORD cap = index == 0 ? 107520u : REPORT_CAP - 1;
        wcscpy_s(dir, PATH_CAP, keeper->lanes[2 + 2 * index].path);
        slash = wcsrchr(dir, L'\\');
        if (!slash)
            return fail("EXTERNAL_KEEPER_RECEIPT_PARENT", 0);
        *slash = 0;
        if (!beneath(dir, RESEARCH_PATH) ||
            !join(evidence->path[index], dir, index == 0 ? L"ROOT_RECEIPT.json" : L"supervisor_receipt.json"))
            return fail("EXTERNAL_KEEPER_RECEIPT_PATH", 0);
        *original = open_file(evidence->path[index], GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                              OPEN_EXISTING, FALSE, FALSE, NULL);
        if (!*original || !file_identity(*original, evidence->path[index], id, FALSE) ||
            id->links != 1 || id->bytes <= 0 || (uint64_t)id->bytes > cap ||
            !acl_read_only(*original, TRUE, NULL) ||
            !hash_handle(*original, id, evidence->sha[index], C.report, sizeof(C.report)) ||
            !g2_keeper_parse_role_receipt(keeper, index == 0, index == 0 ? root_sha : s_sha,
                                         C.report, (size_t)id->bytes, inner + 2 * index))
            return fail("EXTERNAL_KEEPER_PROTECTED_RECEIPT", 0);
    }
    if (!g2_keeper_join_inner(keeper, inner))
        return fail("EXTERNAL_KEEPER_RECEIPT_JOIN", 0);
    for (index = 0; index < 2; ++index) {
        if (!same_file_end(evidence->original[index], &evidence->identity[index]) ||
            !close_held(evidence->original[index]))
            return FALSE;
        evidence->original[index] = NULL;
    }
    evidence->joined = TRUE;
    return TRUE;
}

#pragma warning(pop)
#endif
