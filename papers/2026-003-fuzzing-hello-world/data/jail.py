"""A jail for corrupted hello worlds.

The program under test never runs on the real CPU or the real OS. Its bytes are
loaded into Unicorn, a CPU emulator with no operating system in it. When the
program makes a system call, the only thing that answers is syscall() below,
which can pretend to print, hand out emulated memory, and say no. It never opens
a file, a socket or a process for the guest. Mutants exist only in memory.
"""
import struct
from collections import Counter
from unicorn import *
from unicorn.x86_const import *

PAGE = 4096
GOOD = b"Hello, world!\n"
MAX_OUT = 65536            # stop a program that prints forever
MAX_MEM = 64 << 20         # emulated memory it may map after loading
MAX_CALLS = 1000            # healthy programs make about 15 system calls
MAX_REFUSED = 200          # stop a program that will not take no for an answer
STACK_TOP, STACK_SIZE = 0x7ffffffff000, 1 << 20
MMAP_BASE = 0x7f0000000000

ENOSYS, EBADF, EFAULT, ENOMEM, EINVAL = 38, 9, 14, 12, 22

NAMES = dict(enumerate("""read write open close stat fstat lstat poll lseek mmap
mprotect munmap brk rt_sigaction rt_sigprocmask rt_sigreturn ioctl pread64
pwrite64 readv writev access pipe select sched_yield mremap msync mincore
madvise shmget shmat shmctl dup dup2 pause nanosleep getitimer alarm setitimer
getpid sendfile socket connect accept sendto recvfrom sendmsg recvmsg shutdown
bind listen getsockname getpeername socketpair setsockopt getsockopt clone fork
vfork execve exit wait4 kill uname semget semop semctl shmdt msgget msgsnd
msgrcv msgctl fcntl flock fsync fdatasync truncate ftruncate getdents getcwd
chdir fchdir rename mkdir rmdir creat link unlink symlink readlink chmod fchmod
chown fchown lchown umask gettimeofday getrlimit getrusage sysinfo times ptrace
getuid syslog getgid setuid setgid geteuid getegid""".split()))
NAMES.update({158: "arch_prctl", 186: "gettid", 200: "tkill", 201: "time",
              202: "futex", 218: "set_tid_address", 228: "clock_gettime",
              231: "exit_group", 234: "tgkill", 257: "openat", 262: "newfstatat",
              267: "readlinkat", 273: "set_robust_list", 302: "prlimit64",
              318: "getrandom", 334: "rseq"})


class Rejected(Exception):
    """The program loader would refuse this file."""


def align(n):
    return (n + PAGE - 1) & ~(PAGE - 1)


def load(uc, data):
    """Roughly what Linux 6.12 checks and does for a static ELF file."""
    if len(data) < 64 or data[:4] != b"\x7fELF":
        raise Rejected("magic")
    typ, mach, _, entry, phoff, _, _, _, phsize, phnum = struct.unpack_from("<HHIQQQIHHH", data, 16)
    if typ not in (2, 3) or mach != 62:
        raise Rejected("type or machine")
    if phsize != 56 or not 0 < phnum <= 1170 or phoff + phnum * 56 > len(data):
        raise Rejected("program headers")
    pages, end, phaddr, total = {}, 0, 0, 0
    segs = []
    execstack = True                     # differs from Linux 6.12; see Limitations
    for i in range(phnum):
        t, flags, off, va, _, fsz, msz, _ = struct.unpack_from("<IIQQQQQQ", data, phoff + 56 * i)
        if t == 3:
            raise Rejected("interpreter")
        if t == 0x6474e551:
            execstack = bool(flags & 1)
        if t != 1:
            continue
        if msz > MAX_MEM:
            raise Rejected("bigger than the jail")   # our rule, not Linux's
        if fsz > msz or (va - off) % PAGE or va + msz >= STACK_TOP - STACK_SIZE:
            raise Rejected("bad segment")
        if va < 65536:
            raise Rejected("address too low")
        total += align(msz) + PAGE
        if total > MAX_MEM:
            raise Rejected("bigger than the jail")
        segs.append((flags, off, va, fsz, msz))
        if off <= phoff < off + fsz:
            phaddr = phoff - off + va
        end = max(end, va + msz)
    if not segs:
        raise Rejected("nothing to load")
    for flags, off, va, fsz, msz in segs:
        prot = (UC_PROT_READ if flags & 4 else 0) | (UC_PROT_WRITE if flags & 2 else 0) \
            | (UC_PROT_EXEC if flags & 1 else 0)
        if prot & (UC_PROT_WRITE | UC_PROT_EXEC):
            prot |= UC_PROT_READ         # true of the x86 page tables
        for p in range(va & ~(PAGE - 1), align(va + msz), PAGE):
            pages[p] = prot
    run = None                           # map runs of equal pages in one go
    for p in sorted(pages) + [None]:
        if run and p == run[1] and pages[p] == run[2]:
            run[1] += PAGE
            continue
        if run:
            uc.mem_map(run[0], run[1] - run[0], run[2])
        run = p is not None and [p, p + PAGE, pages[p]]
    for flags, off, va, fsz, msz in segs:
        # Linux maps whole file pages, so neighbouring bytes come along too. If
        # the segment is larger in memory, it clears the rest of the last page,
        # but (as of 6.12) shrugs when the segment is read-only.
        if fsz:
            lo = va & ~(PAGE - 1)
            uc.mem_write(lo, bytes(data[off - (va - lo):align(off + fsz)]))
            if msz > fsz and flags & 2:
                uc.mem_write(va + fsz, bytes(align(va + fsz) - va - fsz))
    return entry, phaddr, phnum, align(end), execstack


REGS = [globals()["UC_X86_REG_" + r] for r in
        "RAX RCX RDX RBX RSP RBP RSI RDI R8 R9 R10 R11 R12 R13 R14 R15".split()]


def aligned_operand(b, addr):
    """If this SSE instruction needs a 16-byte aligned operand in memory, say how
    its address is computed. Adapted from the Hardware Purist's review."""
    try:
        i, p66, rep, seg, rex = 0, False, False, None, 0
        while b[i] in (0x66, 0x67, 0xf2, 0xf3, 0x2e, 0x36, 0x3e, 0x26, 0x64, 0x65, 0xf0):
            p66 |= b[i] == 0x66
            rep |= b[i] in (0xf2, 0xf3)
            seg = b[i] if b[i] in (0x64, 0x65) else seg
            i += 1
        if 0x40 <= b[i] < 0x50:
            rex, i = b[i], i + 1
        if b[i] != 0x0f or rep:
            return None
        o, i = b[i + 1], i + 2
        if o in (0x28, 0x29, 0x2b, 0x14, 0x15, 0xc2, 0xc6) or 0x51 <= o <= 0x5f:
            need = o != 0x5a or p66
        elif p66 and o == 0x38:
            o, i = b[i], i + 1
            need = not (0x20 <= o <= 0x25 or 0x30 <= o <= 0x35 or o >= 0xf0)
        elif p66 and o == 0x3a:
            o, i = b[i], i + 1
            need = o in (8, 9, 0xc, 0xd, 0xe, 0xf, 0x40, 0x41, 0x42, 0x44)
        else:
            need = p66 and (0x60 <= o <= 0x6d or o in (0x6f, 0x70, 0x7f, 0x74, 0x75, 0x76, 0x7c, 0x7d, 0xe7)
                            or 0xd0 <= o <= 0xfe and o not in (0xd6, 0xd7, 0xf7, 0xe6))
        if not need:
            return None
        mod, rm, i = b[i] >> 6, b[i] & 7, i + 1
        if mod == 3:
            return None
        num = lambda n: int.from_bytes(b[i:i + n], "little", signed=True)
        base, index, scale, disp = rm | (rex & 1) << 3, None, 1, 0
        if rm == 4:
            sib, i = b[i], i + 1
            scale = 1 << (sib >> 6)
            index = (sib >> 3 & 7) | (rex & 2) << 2
            index = None if index == 4 else index
            base = (sib & 7) | (rex & 1) << 3
            if sib & 7 == 5 and mod == 0:
                base, disp = None, num(4)
        elif rm == 5 and mod == 0:
            base, disp = None, num(4) + addr + len(b)
        if mod:
            disp = num(1 if mod == 1 else 4)
        return base, index, scale, disp, seg
    except IndexError:
        return None


def effective(uc, op):
    base, index, scale, ea, seg = op
    if base is not None:
        ea += uc.reg_read(REGS[base])
    if index is not None:
        ea += uc.reg_read(REGS[index]) * scale
    if seg == 0x64:
        ea += uc.reg_read(UC_X86_REG_FS_BASE)
    return ea


class Jail:
    def __init__(self, data, max_insns, strict=False):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_64)
        self.data, self.max_insns, self.strict = data, max_insns, strict
        self.out, self.err = bytearray(), bytearray()
        self.calls, self.refused = Counter(), []
        self.end = None
        self.mmap_next, self.mapped = MMAP_BASE, 0
        self.clock, self.decoded = 0, {}

    def stop(self, *why):
        if self.end is None:
            self.end = why
        self.uc.emu_stop()

    def run(self):
        """Returns (how it ended, detail)."""
        uc = self.uc
        try:
            entry, phaddr, phnum, self.brk0, execstack = load(uc, self.data)
        except (Rejected, UcError) as e:
            return "rejected", str(e)
        if 1 << 47 <= entry < (1 << 64) - (1 << 47):
            return "crash", "impossible start address"   # Unicorn would ignore the top bits
        self.brk = self.brk0
        stack_prot = UC_PROT_READ | UC_PROT_WRITE | (UC_PROT_EXEC if execstack else 0)
        uc.mem_map(STACK_TOP - STACK_SIZE, STACK_SIZE, stack_prot)
        top = STACK_TOP - 256
        uc.mem_write(top, b"hello\0")
        uc.mem_write(top + 16, bytes(range(16)))
        aux = [(3, phaddr), (4, 56), (5, phnum), (6, PAGE), (9, entry), (11, 1000),
               (12, 1000), (13, 1000), (14, 1000), (23, 0), (25, top + 16), (31, top), (0, 0)]
        words = [1, top, 0, 0] + [w for a in aux for w in a]
        sp = (top - 8 * len(words)) & ~15
        uc.mem_write(sp, struct.pack("<%dQ" % len(words), *words))
        self.user_mode(sp)
        uc.hook_add(UC_HOOK_INSN, self.on_syscall, None, 1, 0, UC_X86_INS_SYSCALL)
        if self.strict:
            uc.hook_add(UC_HOOK_CODE, self.on_code)
        for ins in (UC_X86_INS_IN, UC_X86_INS_OUT):
            uc.hook_add(UC_HOOK_INSN, self.on_port, None, 1, 0, ins)
        uc.hook_add(UC_HOOK_INTR, self.on_intr)
        try:
            uc.emu_start(entry, 0, count=self.max_insns)
        except UcError as e:
            if self.end is None:
                self.end = ("crash", str(e).split("(")[-1].rstrip(")"))
        if self.end is None:
            rip = uc.reg_read(UC_X86_REG_RIP)
            try:
                halted = any(uc.mem_read(rip - d, 1) == b"\xf4" for d in (0, 1))
            except UcError:
                halted = False
            # hlt is privileged, so a real program would be killed for it
            self.end = ("crash", "privileged") if halted else ("hang", "")
        return self.end

    def user_mode(self, sp):
        """Unicorn starts in ring 0, where nothing is forbidden. Drop to ring 3
        the way a kernel does, so that privileged instructions fault. The page
        used is the one above the stack, and it is gone before the guest starts.
        It must not land on the guest's own code: Unicorn would translate that
        before the hooks exist, and they would then miss it."""
        uc, page = self.uc, STACK_TOP
        uc.mem_map(page, PAGE)
        uc.mem_write(page, struct.pack("<3Q", 0, 0x00affb000000ffff, 0x00cff3000000ffff) + b"\x48\xcf")
        uc.mem_write(page + 256, struct.pack("<5Q", page + 512, 0x0b, 0x202, sp, 0x13))
        uc.reg_write(UC_X86_REG_GDTR, (0, page, 23, 0))
        uc.reg_write(UC_X86_REG_RSP, page + 256)
        uc.emu_start(page + 24, 0, count=1)              # iretq
        uc.reg_write(UC_X86_REG_GDTR, (0, 0, 0, 0))
        uc.mem_unmap(page, PAGE)
        assert uc.reg_read(UC_X86_REG_CS) & 3 == 3 and uc.reg_read(UC_X86_REG_RSP) == sp

    def on_code(self, uc, addr, size, _):
        """Slow mode: Unicorn lets misaligned SSE operands pass; real CPUs do not."""
        if size > 15:
            return
        op = self.decoded.get(addr, 0)
        if op == 0:
            op = self.decoded[addr] = aligned_operand(bytes(uc.mem_read(addr, size)), addr)
        if op and effective(uc, op) & 15:
            self.stop("crash", "misaligned")

    def on_port(self, uc, *args):
        self.stop("crash", "privileged")
        return 0

    def on_intr(self, uc, n, _):
        # No interrupts are serviced, including the old int 0x80 system calls.
        self.stop("crash", "privileged" if n == 13 else "int 0x%x" % n)

    def on_syscall(self, uc, _):
        nr = uc.reg_read(UC_X86_REG_RAX) & 0xffffffff
        args = [uc.reg_read(r) for r in (UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RDX,
                                         UC_X86_REG_R10, UC_X86_REG_R8, UC_X86_REG_R9)]
        name = NAMES.get(nr, "#%d" % nr)
        self.calls[name] += 1
        if sum(self.calls.values()) > MAX_CALLS:
            self.stop("hang", "too many calls")
            return
        try:
            r = self.syscall(name, args)
        except UcError:
            r = -EFAULT
        if r is None:
            self.refused.append(name)
            r = -ENOSYS
            if len(self.refused) >= MAX_REFUSED:
                self.stop("hang", "refused calls")
        # the CPU itself overwrites rcx and r11 on a real syscall
        uc.reg_write(UC_X86_REG_RCX, uc.reg_read(UC_X86_REG_RIP) + 2)
        uc.reg_write(UC_X86_REG_R11, uc.reg_read(UC_X86_REG_EFLAGS))
        uc.reg_write(UC_X86_REG_RAX, r & 0xffffffffffffffff)

    def emit(self, fd, addr, n):
        fd &= 0xffffffff
        if fd not in (1, 2):
            return -EBADF
        buf = self.out if fd == 1 else self.err
        # like the kernel, print as much as is readable before giving up
        want, got = min(n, MAX_OUT - len(buf)), b""
        while len(got) < want:
            step = min(want - len(got), PAGE - (addr + len(got)) % PAGE)
            try:
                got += bytes(self.uc.mem_read(addr + len(got), step))
            except UcError:
                break
        if want and not got:
            return -EFAULT
        buf += got
        if len(buf) >= MAX_OUT:
            self.stop("hang", "endless output")
        return len(got)

    def syscall(self, name, a):
        """The entire operating system. None means refused and logged."""
        uc = self.uc
        if name == "write":
            return self.emit(a[0], a[1], a[2])
        if name == "writev":
            total = 0
            for i in range(min(a[2], 1024)):
                base, n = struct.unpack("<QQ", uc.mem_read(a[1] + 16 * i, 16))
                r = self.emit(a[0], base, n)
                if r < 0:
                    return total or r
                total += r
            return total
        if name in ("exit", "exit_group"):
            self.stop("exit", a[0] & 255)
            return 0
        if name == "brk":
            if self.brk0 <= a[0] <= self.brk0 + MAX_MEM // 2:
                old, new = align(self.brk), align(a[0])
                if new > old:
                    uc.mem_map(old, new - old, UC_PROT_READ | UC_PROT_WRITE)
                elif new < old:
                    uc.mem_unmap(new, old - new)
                self.brk = a[0]
            return self.brk
        if name == "mmap":
            n = align(a[1])
            if not a[3] & 0x20 or a[3] & 0x10:      # files and fixed addresses
                return None
            if not n:
                return -EINVAL
            if self.mapped + n > MAX_MEM:
                self.refused.append(name)
                return -ENOMEM
            addr = self.mmap_next
            uc.mem_map(addr, n, a[2] & 7)
            self.mmap_next += n + PAGE
            self.mapped += n
            return addr
        if name == "munmap":
            return 0
        if name == "mprotect":
            if a[0] % PAGE:
                return -EINVAL
            if a[1]:
                try:
                    uc.mem_protect(a[0], align(a[1]), a[2] & 7)
                except UcError:
                    return -ENOMEM
            return 0
        if name == "arch_prctl":
            if a[0] == 0x1002:
                uc.reg_write(UC_X86_REG_FS_BASE, a[1])
                return 0
            return -EINVAL
        if name in ("fstat", "newfstatat"):
            empty_path = name == "newfstatat" and uc.mem_read(a[1], 1) == b"\0"
            if name == "newfstatat" and not empty_path:
                return None
            if a[0] > 2:
                return -EBADF
            st = bytearray(144)                      # says: stdout is a pipe
            struct.pack_into("<I", st, 24, 0o010600)
            struct.pack_into("<Q", st, 56, PAGE)
            uc.mem_write(a[1] if name == "fstat" else a[2], bytes(st))
            return 0
        if name == "getrandom":
            n = min(a[1], 256)
            uc.mem_write(a[0], b"\x04" * n)          # chosen by fair dice roll
            return n
        if name in ("set_tid_address", "gettid", "getpid"):
            return 1000
        if name == "clock_gettime":                  # a fake clock, 1 ms per look
            self.clock += 1
            uc.mem_write(a[1], struct.pack("<QQ", self.clock // 1000, self.clock % 1000 * 10 ** 6))
            return 0
        if name == "set_robust_list":
            return 0
        if name in ("rt_sigprocmask", "rt_sigaction"):
            return 0                                 # accepted and ignored
        if name in ("kill", "tkill", "tgkill"):
            if a[0] != 1000:
                return None
            self.stop("crash", "signalled itself")   # this is how abort() works
            return 0
        if name == "futex":
            op = a[1] & 0x7f
            if op in (1, 10):
                return 0                             # woke nobody; nobody is there
            if op in (0, 9):
                if struct.unpack("<I", uc.mem_read(a[0], 4))[0] != a[2] & 0xffffffff:
                    return -11
                self.stop("hang", "waiting for nobody")
                return 0
            return -ENOSYS
        if name in ("rseq", "prlimit64", "readlinkat", "readlink"):
            return -ENOSYS                           # normal at start-up; harmless
        return None


def run(data, max_insns=3000000, strict=False):
    j = Jail(data, max_insns, strict)
    how, detail = j.run()
    return {"end": how, "detail": detail, "out": bytes(j.out), "err": bytes(j.err),
            "calls": dict(j.calls), "refused": dict(Counter(j.refused))}


def classify(r):
    """One label per run."""
    good = r["out"] == GOOD
    if r["end"] == "rejected":
        return "rejected"
    if r["end"] == "exit":
        if good:
            return "perfect" if r["detail"] == 0 else "wrong exit code"
        if r["out"]:
            return "wrong text"
        return "nothing, exit 0" if r["detail"] == 0 else "nothing, error exit"
    if r["end"] == "hang":
        return "hang"
    return "printed, then crashed" if good else "crash"


if __name__ == "__main__":
    import sys, time
    for p in sys.argv[1:]:
        d = open(p, "rb").read()
        t = time.time()
        r = run(d)
        print(p, len(d), classify(r), r, "%.3fs" % (time.time() - t))
