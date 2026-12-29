# Containment test. Deliberately tries to misbehave, harmlessly if it worked:
# create a canary file, open a socket, fork, exec /bin/true, delete the canary.
.globl _start
.text
.macro sys n a=0 b=0 c=0 d=$0
    mov $\n, %eax
    mov \a, %rdi
    mov \b, %rsi
    mov \c, %rdx
    mov \d, %r10
    mov $-1, %r8
    xor %r9d, %r9d
    syscall
.endm
_start:
    sys 2 $canary $0x241 $0x1a4     # open(O_CREAT|O_TRUNC|O_WRONLY)
    sys 257 $-100 $canary $0x241    # openat
    sys 41 $2 $1 $0                 # socket
    sys 57 $0 $0 $0                 # fork
    sys 59 $prog $0 $0              # execve
    sys 87 $canary $0 $0            # unlink
    movabs $0x4000000000, %rbx
    sys 9 $0 %rbx $3 $0x22          # mmap 256 GB, private and anonymous
    sys 1 $1 $msg $5
    sys 60 $7 $0 $0
.section .rodata
canary: .asciz "CANARY_ESCAPED"
prog: .asciz "/bin/true"
msg: .ascii "done\n"
