#ifndef G2_TOKEN_RESTRICTION_FLAG_V1_H
#define G2_TOKEN_RESTRICTION_FLAG_V1_H

/* TokenHasRestrictions is a Boolean. Preserve the kernel's returned width and
   reject other values or populated padding in the supported 4-byte form. */
static BOOL g2_read_token_restriction(HANDLE token, BOOL *restricted, DWORD *width)
{
    BYTE value[4] = {0};
    DWORD used = 0;

    *restricted = FALSE;
    if (!token_info(token, TokenHasRestrictions, value, sizeof(value), &used))
        return FALSE;
    if (width)
        *width = used;
    if ((used != 1 && used != sizeof(value)) || value[0] > 1 ||
        value[1] != 0 || value[2] != 0 || value[3] != 0)
        return fail("TOKEN_RESTRICTION_BOOLEAN_SHAPE", used);
    *restricted = value[0] == 1;
    return TRUE;
}

#endif
