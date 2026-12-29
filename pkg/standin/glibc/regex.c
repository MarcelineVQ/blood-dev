/* For the tests: one search with the C library's matcher, called as GNU sed 4.10 calls it. */
#define _GNU_SOURCE
#include <regex.h>
#include <stdlib.h>
#include <string.h>

/* flags: 1 extended, 2 ignore case, 4 lines, 8 line anchors, 16 --posix, 32 lone ')', 64 groups.
   Fills `out` with starts and ends. Gives the number of groups + 1, 0 for no match, -1 for an error (text in `why`). */
int standin_regex(const char *p, size_t plen, const char *s, size_t slen, size_t from, int flags,
                  long *out, size_t room, char *why) {
    struct re_pattern_buffer b;
    struct re_registers r;
    reg_syntax_t x = (flags & 1) ? RE_SYNTAX_POSIX_EXTENDED : RE_SYNTAX_POSIX_BASIC;
    memset(&b, 0, sizeof b);
    memset(&r, 0, sizeof r);
    x &= ~RE_DOT_NOT_NULL;
    x |= RE_NO_POSIX_BACKTRACKING;
    if (!(flags & 1)) x &= ~RE_CONTEXT_INVALID_DUP;
    if (flags & 32) x |= RE_UNMATCHED_RIGHT_PAREN_ORD; else x &= ~RE_UNMATCHED_RIGHT_PAREN_ORD;
    if (flags & 16) x |= RE_NO_GNU_OPS | ((flags & 1) ? 0 : RE_LIMITED_OPS | RE_CONTEXT_INVALID_DUP);
    if (flags & 2) x |= RE_ICASE; else b.fastmap = malloc(256);
    if (flags & 4) x = (x & ~RE_DOT_NEWLINE) | RE_HAT_LISTS_NOT_NEWLINE;
    if (!(flags & 64)) x |= RE_NO_SUB;
    re_set_syntax(x);
    const char *e = re_compile_pattern(p, plen, &b);
    b.newline_anchor = (flags & 8) != 0;
    if (e) { strncpy(why, e, 99); regfree(&b); return -1; }
    b.regs_allocated = REGS_REALLOCATE;
    int at = re_search(&b, s, (int)slen, (int)from, (int)(slen - from), (flags & 64) ? &r : NULL);
    int n = 0;
    if (at >= 0) {
        n = (flags & 64) ? (int)b.re_nsub + 1 : 1;
        if (flags & 64) for (size_t i = 0; i < (size_t)n && 2 * i + 1 < room; i++) { out[2 * i] = r.start[i]; out[2 * i + 1] = r.end[i]; }
        else out[0] = at;
    }
    free(r.start); free(r.end);
    regfree(&b);
    return n;
}
