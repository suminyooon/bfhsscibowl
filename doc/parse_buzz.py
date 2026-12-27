# Reads buzz markers like (MN+) / (JBx) from the packets in the BFHS scrim doc and works out where
# in each question the buzz came: the share of the question's words (options included) read before
# the marker. Writes doc/buzzpoints.json: per day section, per question, each marker's position.
import re, json, sys
SRC = sys.argv[1]
lines = open(SRC, encoding='utf-8').read().split('\n')
# Scrim doc export (Drive read_file_content, the fileContent text): each tab starts with a "# <tab name>"
# line. Each packet section is one tab, found by its name; it runs to the next tab heading.
SECTIONS = [
  ('day9', '12/24 buzzpoints', 'MOSFET 2025 RR3 and DE1'),
  ('day8', '12/23 buzzpoints', 'MOSFET 2025 Round 11'),
  ('day6-7', '12/21 buzzpoints', 'MOSFET 2025 Rounds 9-10'),
  ('day5', '12/19 buzzpoints', 'MOSFET 2025 Round 8'),
  ('day4', '12/18 buzzpoints', 'MOSFET 2025 Round 7'),
  ('extra', '12/17 buzzpoints? idk', 'MOSFET 2025 Round 6'),
  ('day3', '12/16 Buzzpoints 3', 'Day 3 math duel log'),
  ('day1', '12/16 Buzzpoints 1', 'Day 1 question log'),
]
TAB = re.compile(r'^# (?!\*)(Tab \d+|\d\d?/\d\d?\b.*?)\s*$')
def tab_range(name):
    starts = [i for i, ln in enumerate(lines) if TAB.match(ln)]
    hit = [i for i in starts if TAB.match(lines[i]).group(1).strip().lower() == name.lower()]
    if len(hit) != 1: sys.exit('tab not found once: ' + name)
    a = hit[0]; nxt = [i for i in starts if i > a]
    return a + 2, (nxt[0] if nxt else len(lines))  # 1-based first line after the heading, last line before the next tab
KNOWN = ['AKSK', 'KSK', 'TTT', 'TA', 'MH', 'MN', 'RZ', 'Ron', 'ron', 'ES', 'AS', 'AV', 'JB', 'JY', 'LP', 'IG']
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
for name, tab, label in SECTIONS:
    a, b = tab_range(tab)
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
        s = re.sub(r'^-\s+(?=\*\*)', '* ', s)  # this export writes bullets as '- '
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
