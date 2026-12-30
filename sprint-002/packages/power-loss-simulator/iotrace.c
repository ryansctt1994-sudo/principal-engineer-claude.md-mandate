/* LD_PRELOAD shim: logs every change a process makes to files under $IOTRACE_DIR.
 * Record: 1 byte op, u32 path length, u64 offset, u64 data length, path, data (little endian).
 * Ops: C create, W write, T truncate(offset=size), S fsync/fdatasync, D fsync of a directory,
 *      U unlink, R rename (data = new path), M mkdir, X rmdir, A acknowledgement (write to a file named "ACK").
 * Single-threaded workloads only. mmap writes are not seen (SQLite: only -shm, rebuilt on open). */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <limits.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#define REAL(ret, name, ...) static ret (*real)(__VA_ARGS__); if (!real) real = dlsym(RTLD_NEXT, name)
static ssize_t rawwrite(int fd, const void *b, size_t n) { REAL(ssize_t, "write", int, const void *, size_t); return real(fd, b, n); }
static int logfd(void) {
    static int fd = -1;
    if (fd < 0) { REAL(int, "open", const char *, int, ...); const char *p = getenv("IOTRACE_LOG");
        if (p) fd = real(p, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0644); }
    return fd;
}
static int inside(const char *p) {
    const char *d = getenv("IOTRACE_DIR"); size_t n = d ? strlen(d) : 0;
    return n && !strncmp(p, d, n) && (p[n] == '/' || !p[n]);
}
static int fdpath(int fd, char *out) {
    char l[64]; snprintf(l, sizeof l, "/proc/self/fd/%d", fd);
    ssize_t n = readlink(l, out, PATH_MAX - 1); if (n < 0) return 0; out[n] = 0; return inside(out);
}
static void rec(char op, const char *path, uint64_t off, const void *data, uint64_t len) {
    char h[21]; uint32_t pl = strlen(path); h[0] = op;
    memcpy(h + 1, &pl, 4); memcpy(h + 5, &off, 8); memcpy(h + 13, &len, 8);
    rawwrite(logfd(), h, 21); rawwrite(logfd(), path, pl); if (len) rawwrite(logfd(), data, len);
}
static int is_ack(const char *p) { const char *b = strrchr(p, '/'); return b && !strcmp(b, "/ACK"); }
static int do_open(int dir, const char *path, int flags, mode_t mode) {
    REAL(int, "openat", int, const char *, int, ...); struct stat st; char p[PATH_MAX];
    int existed = !fstatat(dir, path, &st, 0), fd = real(dir, path, flags, mode);
    if (fd >= 0 && fdpath(fd, p) && !is_ack(p)) {
        if (!existed && (flags & O_CREAT)) rec('C', p, 0, 0, 0);
        else if (flags & O_TRUNC) rec('T', p, 0, 0, 0);
    }
    return fd;
}
#define MODE mode_t m = 0; if (f & (O_CREAT | O_TMPFILE)) { va_list a; va_start(a, f); m = va_arg(a, mode_t); va_end(a); }
int open(const char *p, int f, ...) { MODE return do_open(AT_FDCWD, p, f, m); }
int open64(const char *p, int f, ...) { MODE return do_open(AT_FDCWD, p, f, m); }
int openat(int d, const char *p, int f, ...) { MODE return do_open(d, p, f, m); }
int openat64(int d, const char *p, int f, ...) { MODE return do_open(d, p, f, m); }
ssize_t write(int fd, const void *b, size_t n) {
    char p[PATH_MAX]; ssize_t r = rawwrite(fd, b, n);
    if (r > 0 && fdpath(fd, p)) rec(is_ack(p) ? 'A' : 'W', p, lseek(fd, 0, SEEK_CUR) - r, b, r);
    return r;
}
static ssize_t pw(int fd, const void *b, size_t n, off_t o) {
    REAL(ssize_t, "pwrite64", int, const void *, size_t, off_t); char p[PATH_MAX]; ssize_t r = real(fd, b, n, o);
    if (r > 0 && fdpath(fd, p)) rec('W', p, o, b, r);
    return r;
}
ssize_t pwrite(int fd, const void *b, size_t n, off_t o) { return pw(fd, b, n, o); }
ssize_t pwrite64(int fd, const void *b, size_t n, off_t o) { return pw(fd, b, n, o); }
static int tr(int fd, off_t n) {
    REAL(int, "ftruncate64", int, off_t); char p[PATH_MAX]; int r = real(fd, n);
    if (!r && fdpath(fd, p)) rec('T', p, n, 0, 0);
    return r;
}
int ftruncate(int fd, off_t n) { return tr(fd, n); }
int ftruncate64(int fd, off_t n) { return tr(fd, n); }
static void synced(int fd) { char p[PATH_MAX]; struct stat st;
    if (fdpath(fd, p) && !fstat(fd, &st)) rec(S_ISDIR(st.st_mode) ? 'D' : 'S', p, 0, 0, 0); }
int fsync(int fd) { REAL(int, "fsync", int); int r = real(fd); if (!r) synced(fd); return r; }
int fdatasync(int fd) { REAL(int, "fdatasync", int); int r = real(fd); if (!r) synced(fd); return r; }
int unlink(const char *p) { REAL(int, "unlink", const char *); int r = real(p); if (!r && inside(p)) rec('U', p, 0, 0, 0); return r; }
int rename(const char *a, const char *b) {
    REAL(int, "rename", const char *, const char *); int r = real(a, b);
    if (!r && inside(a)) rec('R', a, 0, b, strlen(b));
    return r;
}
int unlinkat(int d, const char *n, int f) {
    REAL(int, "unlinkat", int, const char *, int); char p[PATH_MAX] = "", b[PATH_MAX];
    if (n[0] == '/' || d == AT_FDCWD) snprintf(b, sizeof b, "%s", n);
    else { char l[64]; snprintf(l, sizeof l, "/proc/self/fd/%d", d); ssize_t k = readlink(l, p, PATH_MAX - 1); p[k < 0 ? 0 : k] = 0; if (snprintf(b, sizeof b, "%s/%s", p, n) >= (int)sizeof b) b[0] = 0; }
    int r = real(d, n, f); if (!r && inside(b)) rec(f & AT_REMOVEDIR ? 'X' : 'U', b, 0, 0, 0); return r;
}
int mkdir(const char *p, mode_t m) { REAL(int, "mkdir", const char *, mode_t); int r = real(p, m); if (!r && inside(p)) rec('M', p, 0, 0, 0); return r; }
int rmdir(const char *p) { REAL(int, "rmdir", const char *); int r = real(p); if (!r && inside(p)) rec('X', p, 0, 0, 0); return r; }
