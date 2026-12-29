/* A closed standard stream has to fail when it is used, as it does for GNU's tools. Blood's startup
   puts a working /dev/null there, so that no later file lands on 0, 1 or 2. This runs before it and
   opens /dev/null the wrong way round instead: reading 0 and writing 1 or 2 give EBADF. A stream
   that is open, on /dev/null or anything else, is left alone. */
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>

static int closed;

/* Whether the stream `fd` was closed when the program started. */
int standin_was_closed(int fd) { return closed >> fd & 1; }

__attribute__((constructor(101))) static void standin_closed_streams(void) {
    int before = errno;
    for (int fd = 0; fd <= 2; fd++) {
        if (fcntl(fd, F_GETFD) != -1 || errno != EBADF) continue;
        closed |= 1 << fd;
        int got = open("/dev/null", fd == 0 ? O_WRONLY : O_RDONLY);
        if (got != -1 && got != fd) close(got);
    }
    errno = before;
}
