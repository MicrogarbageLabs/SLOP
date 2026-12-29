# Data and scripts for 2026-003

| File | What it is |
|---|---|
| `src/` | The four hello worlds, and `escape_artist.s`, which tries to break out |
| `bin/` | Those programs, built and **healthy**. Safe to run. |
| `build.sh` | Builds them on Linux x86-64 |
| `jail.py` | The emulator jail, including the entire pretend operating system |
| `test_jail.py` | Checks that the jail holds |
| `fuzz.py` | Flips bits and records what happens. Skips a slow check where it cannot matter; `fuzz.py shortcut` tests that reasoning. |
| `check_addresses.py` | Checks one known emulator quirk |
| `analyze.py` | Turns `results/` into `summary.json` and the tables |
| `bitmap.py` | Prints the map of which assembly bits matter |
| `run_all.sh`, `run_all.log` | The full run, and what it printed |
| `syscalls.txt` | Linux x86-64 system call numbers and names |

No corrupted program is stored here. The scripts recreate each one in memory from a fixed seed.

**Please do not write mutants to disk and run them.** They are random programs. Almost all of them crash. Almost.

The C, C++ and Rust programs contain parts of the GNU C library, and the C++ one also contains the GNU C++ library. Those parts keep their own licenses and are not CC0. The exact files are included because the results depend on every bit of them. The sources and build steps are here too.

## Running it

Needs Python 3 and Unicorn 2.1.4 (`pip install unicorn==2.1.4`).

    python test_jail.py
    python fuzz.py every asm      # a few seconds
    ./run_all.sh                  # everything

## Rebuilding the programs

Optional, and a different compiler will give different numbers. The Rust version is compiled first, with `RUSTC_BOOTSTRAP=1` because it uses unstable features:

    RUSTC_BOOTSTRAP=1 rustc --edition 2024 --target x86_64-unknown-linux-gnu --crate-type lib -O -C panic=abort -C relocation-model=static --emit=obj=bin/hello_rust.o src/hello_rust.rs
    ./build.sh

Versions used: GCC 15.2.0 (Ubuntu 26.04), rustc 1.95.0.
