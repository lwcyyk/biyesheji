
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef int BOOL;
typedef unsigned long DWORD;
typedef struct { int links; int64_t bytes; } Identity;
typedef struct { const char *name; const char *body; size_t length; } G2ReceiptField;
#define TRUE 1
#define FALSE 0
#define ROOT_CAP 131072
#define REPORT_CAP 262144
static int hx(unsigned char c) {
    if(c>='0' && c<='9') return c-'0';
    if(c>='a' && c<='f') return c-'a'+10;
    if(c>='A' && c<='F') return c-'A'+10;
    return -1;
}
static BOOL g2_keeper_receipt_length_valid(const Identity *id,DWORD cap)
{
    return id && id->links==1 && id->bytes>0 && (uint64_t)id->bytes<=cap;
}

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


static int run_case(const char *name, size_t bytes, int links, DWORD cap, BOOL malformed, BOOL expected) {
    static const char begin[]="{\"trace_guard\":{\"limit\":704},\"ROOT_image_capture_failure\":null,"
                              "\"native_backing_returns\":{\"rows\":[]},\"fixture_padding\":\"";
    static const char end[]="\"}\n";
    Identity id={links,(int64_t)bytes};
    G2ReceiptField fields[]={{"trace_guard",NULL,0},{"ROOT_image_capture_failure",NULL,0},
                              {"native_backing_returns",NULL,0}};
    BOOL length_ok=g2_keeper_receipt_length_valid(&id,cap);
    BOOL parsed=FALSE;
    if(length_ok){
        size_t front=sizeof(begin)-1, back=sizeof(end)-1;
        char *body;
        if(bytes<front+back) return 1;
        body=malloc(bytes);
        if(!body) return 1;
        memcpy(body,begin,front);
        memset(body+front,'x',bytes-front-back);
        memcpy(body+bytes-back,end,back);
        if(malformed) body[bytes-2]=']';
        parsed=g2_receipt_capture(body,bytes,fields,sizeof(fields)/sizeof(fields[0]));
        if(parsed && (!fields[0].length || fields[1].length!=4 || !fields[2].length)) parsed=FALSE;
        free(body);
    }
    printf("{\"case\":\"%s\",\"width\":%zu,\"length_ok\":%d,\"envelope_ok\":%d}\n",
           name,bytes,length_ok,parsed);
    return parsed!=expected;
}
int main(void) {
    int failures=0;
    failures+=run_case("old_width_plus_one",107521,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("current_root_source_upper",128513,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("root_cap_exact",ROOT_CAP,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("root_cap_plus_one",ROOT_CAP+1,1,ROOT_CAP,FALSE,FALSE);
    failures+=run_case("root_width_two_links",128513,2,ROOT_CAP,FALSE,FALSE);
    failures+=run_case("root_malformed_at_valid_width",128513,1,ROOT_CAP,TRUE,FALSE);
    failures+=run_case("S_cap_exact",REPORT_CAP-1,1,REPORT_CAP-1,FALSE,TRUE);
    failures+=run_case("S_cap_plus_one",REPORT_CAP,1,REPORT_CAP-1,FALSE,FALSE);
    return failures ? 1 : 0;
}
