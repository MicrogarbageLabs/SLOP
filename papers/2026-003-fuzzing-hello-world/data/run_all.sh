#!/bin/bash
# Everything, one after another. About fifteen minutes on 16 threads.
cd "$(dirname "$0")"
python test_jail.py || exit 1
python fuzz.py every asm
for p in asm c rust cpp; do
  for e in repeat shortcut executed dose; do python fuzz.py $e $p; done
  [ $p = asm ] || python fuzz.py single $p
  python check_addresses.py $p $([ $p = asm ] && echo 3584 || echo 1000)
done
python analyze.py > /dev/null
