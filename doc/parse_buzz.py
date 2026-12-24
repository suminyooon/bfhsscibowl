# Reads buzz markers like (MN+) / (JBx) from the packets in the BFHS scrim doc and works out where
# in each question the buzz came: the share of the question's words (options included) read before
# the marker. Writes doc/buzzpoints.json: per day section, per question, each marker's position.
import re, json, sys
SRC = sys.argv[1]
lines = open(SRC, encoding='utf-8').read().split('\n')
# line ranges of the packets (1-based, inclusive) and the scrim day each belongs to
SECTIONS = [
  ('day8', 189, 1166, 'MOSFET 2025 Round 11'),
  ('day6-7', 1289, 2279, 'MOSFET 2025 Rounds 9-10'),
  ('day5', 2361, 2870, 'MOSFET 2025 Round 8'),
  ('day4', 3014, 3495, 'MOSFET 2025 Round 7'),
  ('extra', 3628, 4122, 'MOSFET 2025 Round 6'),
  ('day3', 4129, 4362, 'Day 3 math duel log'),
  ('day1', 6120, 6415, 'Day 1 question log'),
]
KNOWN = ['AKSK', 'KSK', 'TTT', 'MH', 'MN', 'RZ', 'Ron', 'ron', 'ES', 'AS', 'AV', 'JB', 'JY', 'LP', 'IG']
MARK = re.compile(r'\(\s*(' + '|'.join(KNOWN) + r'|[A-Za-z]{1,5}?)\s*([xX+])?\s*(?:\\?\+\s*STALL)?\s*\)')
SKIP = {'CHS', 'BFHS', 'x', 'dead', 'bonus', 'end', 'moons', 'tauon', 'IR', 'II'}
def clean(t):
    t = t.replace('\\', '')
    t = re.sub(r'\*\*', '', t)
    t = re.sub(r'\$', '', t)
    return t
def words(t):
    return [w for w in re.split(r'\s+', t) if re.search(r'[A-Za-z0-9]', w)]
out = []
for name, a, b, label in SECTIONS:
    kind = None; buf = []; qs = []
    def flush():
        if not buf: return
        text = clean(' '.join(buf))
        m0 = re.match(r'\s*(?:TOSS-UP:|BONUS:|Bonus)?\s*(\d+)\s*[.)]\s*([A-Za-z &]+?)\s+(Short Answer|Multiple Choice)', text, re.I)
        # split on markers, counting words before each
        parts = MARK.split(text)
        # parts: [text, init, out, text, init, out, ...]
        segs, marks = [], []
        n = 0
        for i in range(0, len(parts), 3):
            ws = words(parts[i]); n += len(ws)
            if i + 1 < len(parts):
                ini, oc = parts[i + 1], parts[i + 2]
                if ini in SKIP or ini.upper() in SKIP: continue
                marks.append([ini, (oc or '').lower() or None, n])
        if not marks and not m0: return
        total = n
        qs.append({'type': kind, 'num': int(m0.group(1)) if m0 else None, 'subj': m0.group(2).strip().lower() if m0 else None,
                   'words': total, 'marks': [[ini, oc, round(min(1, w / max(1, total)), 3)] for ini, oc, w in marks]})
    for ln in lines[a - 1:b]:
        s = ln.strip()
        if re.match(r'^(\*\s*)?\*?\*?(TOSS-UP|BONUS)\b', s, re.I) or re.match(r'^\*\s*\*\*Bonus', s):
            flush(); buf = []
            kind = 'tossup' if 'TOSS' in s.upper() else 'bonus'
            rest = re.sub(r'^(\*\s*)?\*?\*?(TOSS-UP|BONUS)\*?\*?:?\*?\*?', '', s, flags=re.I).strip()
            rest = re.sub(r'^\*\*Bonus', '', rest)
            if rest: buf = [rest]
            continue
        if re.match(r'^(\*\s*)?\*?\*?ANSWER', s):
            flush(); buf = []; continue
        if kind and s and not s.startswith('#'):
            buf.append(s.lstrip('* '))
    flush()
    out.append({'section': name, 'packet': label, 'questions': qs})
json.dump(out, open(sys.argv[2], 'w'), indent=0)
# summary
from collections import defaultdict
for sec in out:
    c = defaultdict(lambda: [0, 0, 0, []])
    for q in sec['questions']:
        for ini, oc, pos in q['marks']:
            k = ini.upper()
            if oc == '+': c[k][0] += 1; c[k][3].append(pos)
            elif oc == 'x': c[k][1] += 1
            else: c[k][2] += 1
    print(sec['section'], len(sec['questions']), 'questions |', ', '.join(f"{k} {v[0]}+/{v[1]}x" + (f"/{v[2]}?" if v[2] else '') + f" avg {sum(v[3])/len(v[3]):.2f}" if v[3] else f"{k} {v[0]}+/{v[1]}x" for k, v in sorted(c.items())))
