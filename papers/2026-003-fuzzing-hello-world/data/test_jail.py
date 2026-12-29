"""Checks that the jail holds. Run before trusting it: python test_jail.py"""
import os, struct
import jail

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda n: open(os.path.join(HERE, "bin", n), "rb").read()


def elf(code, msz=None):
    """A minimal ELF file around some raw machine code."""
    head = b"\x7fELF\x02\x01\x01" + bytes(9)
    head += struct.pack("<HHIQQQIHHHHHH", 2, 62, 1, 0x400078, 64, 0, 0, 64, 56, 1, 0, 0, 0)
    n = 120 + len(code)
    return head + struct.pack("<IIQQQQQQ", 1, 7, 0, 0x400000, 0x400000, n, msz or n, 4096) + code


def check(name, ok):
    print("ok  " if ok else "FAIL", name)
    assert ok, name


for p in ("asm", "c", "rust", "cpp"):
    r = jail.run(read("hello_" + p))
    check("healthy hello_%s prints and exits 0, nothing refused" % p,
          jail.classify(r) == "perfect" and not r["refused"])

before = set(os.listdir(".")) | set(os.listdir(HERE))
r = jail.run(read("escape_artist"))
check("open, openat, socket, fork, execve, unlink and huge mmap all refused",
      set(r["refused"]) == {"open", "openat", "socket", "fork", "execve", "unlink", "mmap"})
check("escape artist kept running afterwards", r["out"] == b"done\n" and r["detail"] == 7)
check("no file appeared on the real disk", set(os.listdir(".")) | set(os.listdir(HERE)) == before)

r = jail.run(elf(b"\xeb\xfe"), 100000)
check("infinite loop is stopped", r["end"] == "hang")
r = jail.run(elf(b"\xbf\x01\0\0\0\xbe\0\0\x40\0\xba\0\x04\0\0\xb8\x01\0\0\0\x0f\x05\xeb\xf7"))
check("endless printing is stopped at 64 KB", r["detail"] == "endless output" and len(r["out"]) == jail.MAX_OUT)
r = jail.run(elf(b"\xb8\x39\0\0\0\x0f\x05\xeb\xf7"))
check("fork bomb is refused 200 times, then stopped", r["refused"] == {"fork": jail.MAX_REFUSED})
check("64 GB segment is not loaded", jail.run(elf(b"\x90", 64 << 30))["end"] == "rejected")
check("old int 0x80 calls are not serviced", jail.run(elf(b"\xcd\x80"))["detail"] == "int 0x80")
check("hlt counts as a crash", jail.run(elf(b"\xf4"))["detail"] == "privileged")
check("port access counts as a crash", jail.run(elf(b"\xe4\x60"))["detail"] == "privileged")
far = bytearray(read("hello_asm"))
far[0x1f] ^= 1
check("impossible start address counts as a crash", jail.run(far)["end"] == "crash")

HELLO = bytes.fromhex("b801000000bf01000000488d3510000000ba0e0000000f05b83c00000031ff0f05") + jail.GOOD
hello = lambda prefix: jail.run(elf(bytes.fromhex(prefix) + HELLO), 100000, strict=True)
check("control: the raw-code hello works", jail.classify(hello("")) == "perfect")
for name, code in dict(cli="fa", sti="fb", rdmsr="0f32", wrmsr="0f30", clts="0f06", wbinvd="0f09", swapgs="0f01f8",
                       read_cr0="0f20c0", write_cr0="0f22c0", lgdt="0f011424", lidt="0f011c24").items():
    check("privileged instruction crashes: " + name, hello(code)["end"] == "crash")
check("aligned movaps works", jail.classify(hello("0f280424")) == "perfect")
check("misaligned movaps crashes", hello("0f28442401")["detail"] == "misaligned")
check("misaligned movdqa crashes", hello("660f7f442481")["detail"] == "misaligned")
check("misaligned movups works", jail.classify(hello("0f10442401")) == "perfect")

# r11 = 0x11..11, getpid, then exit(r11 is unchanged), and the same for rcx = next instruction
r = jail.run(elf(bytes.fromhex("49bb1111111111111111b8270000000f0531ff48b811111111111111114939c3400f94c7b83c0000000f05")))
check("a system call overwrites r11", r["end"] == "exit" and r["detail"] == 0)
r = jail.run(elf(bytes.fromhex("b8270000000f05488d05f9ffffff31ff4839c8400f95c7b83c0000000f05")))
check("a system call leaves the return address in rcx", r["end"] == "exit" and r["detail"] == 0)

# exit(-mmap(0, size, 3, PRIVATE|ANONYMOUS, -1, 0) & 255), so 12 is ENOMEM
ask = lambda size: jail.run(elf(bytes.fromhex("b80900000031ff48be") + struct.pack("<Q", size)
                                + bytes.fromhex("ba0300000041ba220000004983c8ff4531c90f05f7d889c7b83c0000000f05")))
check("256 GB of ordinary memory is refused as too much", ask(256 << 30)["detail"] == 12)
check("control: 4 KB of the same is granted", ask(4096)["detail"] == 0)
r = jail.run(elf(b"\xb8\x27\0\0\0\x0f\x05\xeb\xf7"))
check("endless permitted system calls are stopped", r["detail"] == "too many calls")
print("the jail holds")
