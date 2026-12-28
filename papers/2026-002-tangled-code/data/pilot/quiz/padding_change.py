"""Rebuilds one tangled-version reader's proposed layout change (question P8). Run from pilot/ :
   python quiz/padding_change.py ; python lab.py v_pad        the change as proposed
   python quiz/padding_change.py fixed ; python lab.py v_pad  plus the constant the reader missed"""
import os, sys
s = open('v_tangled/a.c').read()
def r(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
r('typedef struct{S s[3];i t;i c;}R;', 'typedef struct{S s[3];i t;i c;i z[4];}R;')
r('_mm256_slli_epi32(B,6),_mm256_slli_epi32(B,4)', '_mm256_slli_epi32(B,6),_mm256_slli_epi32(B,5)')
if 'fixed' in sys.argv: r('-80000;if(h<81)', '-96000;if(h<97)')
os.makedirs('v_pad', exist_ok=True); open('v_pad/a.c', 'w').write(s)
