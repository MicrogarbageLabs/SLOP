#!/bin/bash
# Builds the unmutated programs (Linux x86-64, static, stripped) and checks
# that they work. Nothing corrupted is ever built or run here.
set -e
cd "$(dirname "$0")"
LD="-static -no-pie -s -Wl,--build-id=none"
tiny() { as src/$1.s -o bin/$1.o; ld -s -z noseparate-code --build-id=none bin/$1.o -o bin/$1; rm bin/$1.o; }
tiny hello_asm
tiny escape_artist
gcc -O2 $LD src/hello_c.c -o bin/hello_c
g++ -O2 $LD src/hello_cpp.cpp -o bin/hello_cpp
# hello_rust.o is made by rustc first; see README.md
gcc $LD bin/hello_rust.o -o bin/hello_rust
for p in asm c cpp rust; do
  [ "$(bin/hello_$p)" = "Hello, world!" ] && echo "hello_$p ok, $(stat -c %s bin/hello_$p) bytes"
done
