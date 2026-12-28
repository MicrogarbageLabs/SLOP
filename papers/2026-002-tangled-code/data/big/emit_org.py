"""Organized C from a Web, and the same code with names and comments stripped.
Files are {name: [(line, channel or None, is_comment)]} so a reader's views can be mapped to channels."""
import re
ADJ = 'north south east west upper lower inner outer main spare front rear left right first second central remote primary backup coastal inland rapid slow heavy light amber cobalt crimson silver golden iron copper quiet broad narrow deep shallow ancient modern'.split()
NOUN = 'boiler pump turbine kiln tank valve reactor furnace mixer dryer crusher conveyor silo tower basin chamber pipeline compressor condenser press mill separator filter exchanger generator gantry crane hopper digester clarifier reservoir manifold plenum burner chiller blower lathe foundry quarry depot'.split()
QTY = ['pressure', 'flow', 'level', 'temperature', 'speed', 'load']
PER = len(QTY)
UNITS_H = '''/* Building blocks shared by all channel modules. */
#ifndef UNITS_H
#define UNITS_H

#include <stdbool.h>
#include <stdint.h>

static inline int32_t clamp(int32_t value, int32_t low, int32_t high)
{
    return value < low ? low : value > high ? high : value;
}

/* Moves *average towards value by 1/divisor of the gap, truncated towards zero. */
static inline void smooth(int32_t *average, int32_t value, int32_t divisor)
{
    *average += (value - *average) / divisor;
}

/* Hysteresis: turns on at on_level, stays on until the value drops below off_level. */
static inline void update_latch(bool *latch, int32_t value, int32_t on_level, int32_t off_level)
{
    *latch = value >= (*latch ? off_level : on_level);
}

/* Counts consecutive values at or above threshold, saturating at needed. */
static inline void update_streak(int32_t *count, int32_t value, int32_t threshold, int32_t needed)
{
    *count = value < threshold ? 0 : *count < needed ? *count + 1 : needed;
}

/* Restarts at duration while the trigger is on, otherwise counts down one per event. */
static inline void update_timer(int32_t *remaining, bool trigger, int32_t duration)
{
    if (trigger)
        *remaining = duration;
    else if (*remaining > 0)
        (*remaining)--;
}

/* True when now is on and was off at the previous call. */
static inline bool rising_edge(bool *previous, bool now)
{
    bool rose = now && !*previous;
    *previous = now;
    return rose;
}

#endif'''
MAIN = '''/* Reads "channel value" events. A line "." ends a case: every channel that had an event is
 * printed as "channel primary secondary", then all state is cleared for the next case. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "channels.h"

static bool had_event[CHANNEL_COUNT];

static void finish_case(void)
{
    for (int channel = 0; channel < CHANNEL_COUNT; channel++)
        if (had_event[channel])
            printf("%d %d %d\\n", channel, (int)CHANNELS[channel].primary(), (int)CHANNELS[channel].secondary());
    puts(".");
    memset(had_event, 0, sizeof had_event);
    reset_all_channels();
}

int main(void)
{
    char line[64];
    while (fgets(line, sizeof line, stdin))
    {
        if (line[0] == '.')
        {
            finish_case();
            continue;
        }
        char *rest;
        int channel = (int)strtol(line, &rest, 10);
        CHANNELS[channel].on_event((int32_t)strtol(rest, NULL, 10));
        had_event[channel] = true;
    }
    return 0;
}'''

class Org:
    def __init__(self, w):
        self.w = w; self.f = {}
        self.names = [self.unit_names(c) for c in range(w.n)]
        used = {}   # external readers of a unit
        for c in range(w.n):
            for u in w.units[c]:
                for o in w.operands(u):
                    if o[0] != c: used.setdefault(o, []).append(c)
        self.used = used
        for s in range((w.n + PER - 1) // PER): self.module(s)
        self.table()
        self.f['units.h'] = [(l, None, l.startswith(('/*', ' *'))) for l in UNITS_H.split('\n')]
        self.f['main.c'] = [(l, None, l.startswith(('/*', ' *'))) for l in MAIN.split('\n')]
    def sub(self, s):
        a, b = len(ADJ), len(NOUN); q, i = divmod(s, a * b); i = i * 617 % (a * b)
        return ADJ[i % a] + '_' + NOUN[i // a] + ('_%d' % (q + 1) if q else '')
    def ch(self, c): return self.sub(c // PER) + '_' + QTY[c % PER]
    def unit_names(self, c):
        w = self.w; us = w.units[c]; out = []; seen = {}
        B = dict(CLAMP='reading', SMOOTH='smoothed', SUM='total', MIX='adjusted', SELECT='selected', GATE='held', LATCH='alarm', STREAK='sustained', TIMER='alarm_hold', COUNT='alarm_count', RESET='clear')
        for u in us:
            b = B[u['t']]; seen[b] = seen.get(b, 0) + 1; out.append(b if seen[b] == 1 else '%s_%d' % (b, seen[b]))
        return out
    def local(self, c, k):
        u = self.w.units[c][k]; q = QTY[c % PER]; n = self.names[c][k]
        if u['t'] == 'STREAK': return '%s.%s_count == %s_NEEDED' % (q, n, n.upper())
        if u['t'] == 'TIMER': return '%s.%s_remaining > 0' % (q, n)
        return '%s.%s' % (q, n)
    def ref(self, c, o): return self.local(c, o[1]) if o[0] == c else '%s_%s()' % (self.ch(o[0]), self.names[o[0]][o[1]])
    def pub(self, c):
        w = self.w; ks = {w.val[c], w.o2[c]} | {k for k in range(len(w.units[c])) if (c, k) in self.used}
        return sorted(ks)
    def module(self, s):
        w = self.w; chans = [c for c in range(s * PER, min(w.n, (s + 1) * PER))]; name = self.sub(s)
        H = self.f[name + '.h'] = []; C = self.f[name + '.c'] = []
        def h(l, c=None, k=False): H.append((l, c, k))
        def o(l, c=None, k=False): C.append((l, c, k))
        g = name.upper() + '_H'
        h('/* %s: channels %d to %d. */' % (name.replace('_', ' ').capitalize(), chans[0], chans[-1]), None, True)
        h('#ifndef ' + g); h('#define ' + g); h(''); h('#include <stdbool.h>'); h('#include <stdint.h>'); h('')
        inc = {self.sub(d // PER) for c in chans for u in w.units[c] for d, _ in w.operands(u) + ([u['target']] if u['t'] == 'RESET' else [])} - {name}
        o('#include "%s.h"' % name); o(''); o('#include <string.h>'); o('')
        for i in sorted(inc): o('#include "%s.h"' % i)
        o('#include "units.h"')
        for c in chans:
            q = QTY[c % PER]; us = w.units[c]; N = self.names[c]; full = self.ch(c)
            h('void %s_on_event(int32_t value);' % full, c)
            for k in self.pub(c): h('%s %s_%s(void);' % ('int32_t' if us[k]['t'] in VALUE else 'bool', full, N[k]), c)
            clr = [k for k in range(len(us)) if (c, k) in w.cleared_by]
            for k in clr: h('void %s_clear_%s(void);' % (full, N[k]), c)
            o('', c); o('/* Channel %d: %s.' % (c, q), c, True)
            for e in w.ext[c]: o(' * Depends on %s (channel %d).' % (self.ch(e).replace('_', ' '), e), c, True)
            for k in clr:
                b = w.cleared_by[c, k][0]; o(' * %s is cleared by %s (channel %d).' % (N[k].replace('_', ' ').capitalize(), self.ch(b).replace('_', ' '), b), c, True)
            o(' */', c, True)
            E = []; S = []; B = []
            for k, u in enumerate(us):
                t = u['t']; n = N[k]; U = n.upper(); me = '%s.%s' % (q, n); R = lambda x: self.ref(c, u[x])
                if t in ('STREAK',): S.append('int32_t %s_count;' % n)
                elif t == 'TIMER': S.append('int32_t %s_remaining;' % n)
                elif t == 'RESET': S.append('bool %s_previous;' % n)
                elif t == 'LATCH': S.append('bool %s;' % n)
                else: S.append('int32_t %s;' % n)
                if t == 'COUNT': S.append('bool %s_previous;' % n)
                if t == 'CLAMP': E += [(U + '_MIN', u['lo']), (U + '_MAX', u['hi'])]; B.append('%s = clamp(value, %s_MIN, %s_MAX);' % (me, U, U))
                elif t == 'SMOOTH': E.append((U + '_DIVISOR', u['div'])); B.append('smooth(&%s, %s, %s_DIVISOR);' % (me, R('src'), U))
                elif t == 'SUM': E.append((U + '_LIMIT', u['lim'])); B.append('%s = clamp(%s + %s, -%s_LIMIT, %s_LIMIT);' % (me, me, R('src'), U, U))
                elif t == 'MIX': E += [(U + '_WEIGHT', u['q']), (U + '_LIMIT', u['lim'])]; B.append('%s = clamp(%s + %s * %s_WEIGHT, -%s_LIMIT, %s_LIMIT);' % (me, R('a'), R('b'), U, U, U))
                elif t == 'SELECT': B.append('%s = %s ? %s : %s;' % (me, R('f'), R('a'), R('b')))
                elif t == 'GATE': x = R('f'); B += ['if (%s)' % (x if u['pol'] else '!' + x if x.endswith(')') or ' ' not in x else '!(%s)' % x), '    %s = %s;' % (me, R('a'))]
                elif t == 'LATCH':
                    E += [(U + '_ON', u['on']), (U + '_OFF', u['off'])]; on = U + '_ON'
                    if u['mod']: E.append((U + '_ON_RAISE', u['d'])); on += ' + (%s ? %s_ON_RAISE : 0)' % (R('mod'), U)
                    B.append('update_latch(&%s, %s, %s, %s_OFF);' % (me, R('src'), on, U))
                elif t == 'STREAK': E += [(U + '_LEVEL', u['thr']), (U + '_NEEDED', u['need'])]; B.append('update_streak(&%s_count, %s, %s_LEVEL, %s_NEEDED);' % (me, R('src'), U, U))
                elif t == 'TIMER': E.append((U + '_EVENTS', u['dur'])); B.append('update_timer(&%s_remaining, %s, %s_EVENTS);' % (me, R('f'), U))
                elif t == 'COUNT': E.append((U + '_WRAP', u['M'])); B += ['if (rising_edge(&%s_previous, %s))' % (me, R('f')), '    %s = (%s + 1) %% %s_WRAP;' % (me, me, U)]
                else: d, j = u['target']; B += ['if (rising_edge(&%s_previous, %s))' % (me, R('f')), '    %s_clear_%s();' % (self.ch(d), self.names[d][j])]
            P = q.upper() + '_'
            fix = lambda l: re.sub(r'\b(%s)\b' % '|'.join(x for x, _ in E), lambda m: P + m[1], l)
            o('enum', c); o('{', c)
            for i, (x, v) in enumerate(E): o('    %s%s = %d%s' % (P, x, v, ',' if i < len(E) - 1 else ''), c)
            o('};', c); o('', c); o('static struct', c); o('{', c)
            for l in S: o('    ' + l, c)
            o('} %s;' % q, c); o('', c); o('void %s_on_event(int32_t value)' % full, c); o('{', c)
            for l in B: o('    ' + fix(l), c)
            o('}', c)
            for k in self.pub(c):
                o('', c); o('%s %s_%s(void)' % ('int32_t' if us[k]['t'] in VALUE else 'bool', full, N[k]), c); o('{', c); o('    return %s;' % fix(self.local(c, k)), c); o('}', c)
            for k in clr:
                o('', c); o('void %s_clear_%s(void)' % (full, N[k]), c); o('{', c); o('    %s.%s = 0;' % (q, N[k]), c); o('}', c)
        h('void %s_reset(void);' % name); h(''); h('#endif')
        o(''); o('void %s_reset(void)' % name); o('{')
        for c in chans: q = QTY[c % PER]; o('    memset(&%s, 0, sizeof %s);' % (q, q))
        o('}')
    def table(self):
        w = self.w; S = [self.sub(s) for s in range((w.n + PER - 1) // PER)]
        self.f['channels.h'] = [(l, None, l.startswith('/*')) for l in '''/* Table of all channels, indexed by channel number. */
#ifndef CHANNELS_H
#define CHANNELS_H

#include <stdbool.h>
#include <stdint.h>

enum { CHANNEL_COUNT = %d };

struct channel
{
    void (*on_event)(int32_t value);
    int32_t (*primary)(void);
    int32_t (*secondary)(void);
};

extern const struct channel CHANNELS[CHANNEL_COUNT];

void reset_all_channels(void);

#endif'''.replace('%d', str(w.n)).split('\n')]
        T = self.f['channels.c'] = [('#include "channels.h"', None, False), ('', None, False)]
        a = lambda l, c=None, k=False: T.append((l, c, k))
        for s in S: a('#include "%s.h"' % s)
        a('')
        a('/* Adapters for channels whose secondary output is on/off. */', None, True)
        sec = []
        for c in range(w.n):
            k = w.o2[c]; n = '%s_%s' % (self.ch(c), self.names[c][k])
            if w.units[c][k]['t'] not in VALUE: a('static int32_t %s_number(void) { return %s(); }' % (n, n), c); n += '_number'
            sec.append(n)
        a(''); a('const struct channel CHANNELS[CHANNEL_COUNT] ='); a('{')
        for c in range(w.n): a('    [%d] = {%s_on_event, %s_%s, %s},' % (c, self.ch(c), self.ch(c), self.names[c][w.val[c]], sec[c]), c)
        a('};'); a(''); a('void reset_all_channels(void)'); a('{')
        for s in S: a('    %s_reset();' % s)
        a('}')

from graph import VALUE
KEEP = set('auto bool break case char const continue do else enum extern false for goto if inline int int32_t long memset main NULL printf puts fgets stdin strtol return sizeof static struct switch true typedef void while include ifndef define endif d n'.split())
def strip(files):
    names = {}; tok = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|<\w+\.h>|[A-Za-z_]\w*')
    def nm(x):
        if x not in names: names[x] = 'x%d' % len(names)
        return names[x]
    stem = {f: ('main.c' if f == 'main.c' else 'f%04d%s' % (i, '')) for i, f in enumerate(sorted({f.rsplit('.', 1)[0] for f in files}))}
    stem['main'] = 'main'
    fn = lambda f: stem[f.rsplit('.', 1)[0]] + '.' + f.rsplit('.', 1)[1]
    def sub(m):
        t = m[0]
        if t[0] == '"': return '"%s"' % fn(t[1:-1]) if t.endswith('.h"') else t
        if t[0] in "'<" or t in KEEP: return t
        return nm(t)
    return {fn(f): [(tok.sub(sub, l), c, False) for l, c, k in L if not k] for f, L in files.items()}
