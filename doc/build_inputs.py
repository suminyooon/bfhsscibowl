# Builds count-format game files for the BFHS pipeline:
#   inperson/rice-2026.json        Rice x Berkeley Invitational (scibowl.live facts), in person
#   inperson/bfhs-scrims-2026.json scrim days from the team's scrim doc (practice, half weight)
import json
CATS = ['biology', 'chemistry', 'physics', 'math', 'earth_and_space', 'energy']
SCHOOL = {'Arthur Stoecker': 'Arthur Stoecker', 'Elainne Sun': 'Elaine Sun', 'Marianne Nguyen': 'Marianne Nguyen', 'Yizhou Huang': 'Maddox Huang'}
LINKS = {  # exact full-name matches with isobowl players
    'Andrew Chen': '6aab325b94390d8318e194d1', 'Stephen Tang': '6aa1ab24d1968a1d7eb42957',
    'Ammar Ashary': '6aa830b794390d8318e01db5', 'Augustya Varma': '6a98d344d1968a1d7eaf8cd0', 'Adam Ge': '6a1c4e0b8e3a52021faf0173'}

d = json.load(open('doc/rice/rice2026.json'))
tname = {t[0]: t[1] for t in d['teams']}
pname = {p[0]: p[1] for p in d['players']}
rnd = {g[0]: g[1] for g in d['games']}
games = []
for gid in sorted({r[0] for r in d['gt']}):
    gts = [r for r in d['gt'] if r[0] == gid]
    teams = []
    for r in gts:
        school = tname[r[1]] == 'Miller'
        teams.append({'name': 'Benjamin Franklin (Miller)' if school else tname[r[1]], 'school': school, 'score': r[2], 'tid': r[1]})
    players = {}
    for g, t, p, c, cor, inc, h in d['gpc']:
        if g != gid: continue
        nm = pname[p]
        key = 'name:' + SCHOOL[nm] if nm in SCHOOL else (LINKS[nm] if nm in LINKS else 'x:rice-2026:' + tname[t] + ':' + nm)
        side = [i for i, x in enumerate(teams) if x['tid'] == t][0]
        pl = players.setdefault(key, {'key': key, 'name': nm, 'team': side, 'cat': {}})
        pl['cat'][CATS[c]] = [cor, inc, h]
    for x in teams: x.pop('tid')
    games.append({'id': 'rice-2026-g' + str(gid), 'round': rnd[gid], 'teams': teams, 'players': list(players.values())})
rice = {'slug': 'rice-2026', 'name': 'Rice x Berkeley Invitational 2026', 'date': '2026-12-05', 'inPerson': True, 'format': 'counts',
        'note': 'From scibowl.live facts: per game, per player, per subject counts. BFHS played as "Miller".', 'games': games}
json.dump(rice, open('update/inperson/rice-2026.json', 'w'), separators=(',', ':'))

# ---- scrim doc. Each day: tossups that were open buzz races, as [wins, interrupt negs] per player, all one
# subject bucket ("other") because the doc doesn't split every day by subject.
P = {'MN': 'name:Marianne Nguyen', 'RZ': 'name:Ronald Zheng', 'Ron': 'name:Ronald Zheng', 'MH': 'name:Maddox Huang', 'ES': 'name:Elaine Sun', 'AS': 'name:Arthur Stoecker',
     'AV': '69c1f99e081cf06514827977', 'AKSK': '69c1fecb081cf065148279ac',
     'Indhraneel': '6a274c0b24079ae2a98e7bea', 'Santhosh': '69ffbf25a04dfd0d3cba8f64', 'jaco bell': '69b4161f51074be782cddc8a', 'Jihoon': '6a68006ed77d211987860e2e',
     'crunch and wrapper': 'x:bfhs-scrims:CHS:crunch and wrapper', 'Triple T': 'x:bfhs-scrims:CHS:Triple T',
     'TA': 'x:bfhs-scrims:TA'}
NAMES = {'AV': 'Achuth', 'AKSK': 'Abhinav KSK', 'jaco bell': 'jaco bell'}
days = [
  # day, date, label, N, {player: [wins, negs]}, opponents (side b), BFHS score, opp score
  (1, '2026-12-16', 'Day 1: MH vs ES (3 rounds, tossups)', 24, {'MH': [13, 1], 'ES': [5, 2]}, [], None, None),
  (4, '2026-12-18', 'Day 4: MOSFET 2025 R7, free-for-all (tossups and open bonuses)', 46, {'AV': [22, 0], 'Ron': [6, 2], 'MN': [4, 0], 'MH': [4, 3], 'ES': [1, 3], 'AS': [0, 0]}, ['AV'], None, None),
  (5, '2026-12-19', 'Day 5: MOSFET 2025 R8, free-for-all (tossups and bossups)', 35, {'AV': [13, 1], 'RZ': [5, 1], 'MN': [2, 0], 'MH': [3, 2], 'ES': [3, 0], 'AKSK': [5, 4]}, ['AV', 'AKSK'], 80, 52),
  (7, '2026-12-22', 'Day 7: vs Collierville (one half, 55 tossups)', 55, {'MN': [7, 1], 'RZ': [8, 1], 'MH': [4, 2], 'Indhraneel': [10, 0], 'crunch and wrapper': [8, 6], 'Triple T': [4, 5], 'Santhosh': [1, 0]}, ['Indhraneel', 'crunch and wrapper', 'Triple T', 'Santhosh'], 170, 198),
  (8, '2026-12-23', 'Day 8: vs Collierville (first half, tossups and bossups)', 27, {'MN': [7, 1], 'RZ': [4, 1], 'jaco bell': [6, 4], 'Jihoon': [2, 2]}, ['jaco bell', 'Jihoon'], 96, 38),
  (9, '2026-12-24', 'Day 9: Team A (TA, RZ) vs Team B (MN, JB), MOSFET 2025 RR3 and DE1 (bio/chem/energy, 23 tossups and 19 bossups)', 42, {'TA': [10, 4], 'RZ': [9, 4], 'MN': [9, 4], 'jaco bell': [5, 5]}, ['MN', 'jaco bell'], 44, 20),
]
# mixed scrims: side names when both sides aren't "BFHS vs guests"
SIDES = {9: ('Team A (TA, RZ)', 'Team B (MN, JB)')}
# buzz points from the doc's packet tags (doc/parse_buzz.py): where in the question each correct
# buzz came, as a share of the question read. Each day uses its own packet; Day 7 had no packet,
# so its buzzes use each player's positions from every packet in the doc.
BP = json.load(open('doc/buzzpoints.json'))
TAG = {'MH': 'MH', 'MN': 'MN', 'RZ': 'RZ', 'Ron': 'RZ', 'ron': 'RZ', 'ES': 'ES', 'AS': 'AS', 'AV': 'AV', 'AKSK': 'AKSK', 'KSK': 'AKSK',
       'JB': 'jaco bell', 'JY': 'Jihoon', 'TTT': 'Triple T', 'IG': 'Indhraneel', 'TA': 'TA'}
DAYSEC = {1: ('day1', 'tossup'), 4: ('day4', None), 5: ('day5', None), 8: ('day8', None), 9: ('day9', None)}
def positions(sec, only=None):
    out = {}
    for x in BP:
        if sec is not None and x['section'] != sec: continue
        for q in x['questions']:
            if only and q['type'] != only: continue
            for ini, oc, pos in q['marks']:
                if oc == '+' and ini in TAG: out.setdefault(TAG[ini], []).append(pos)
    return out
POOL = positions(None)
CANON = {'Ron': 'RZ'}
sg = []
for day, date, label, N, stats, opp, s1, s2 in days:
    wins = sum(v[0] for v in stats.values()); assert wins <= N, (day, wins, N)
    teams = [{'name': 'Benjamin Franklin (scrim)', 'school': True, 'score': s1}, {'name': 'Collierville' if day >= 7 else 'Guests', 'school': False, 'score': s2}]
    if day in SIDES: teams[0]['name'], teams[1]['name'] = SIDES[day]
    players = []
    dp = positions(*DAYSEC[day]) if day in DAYSEC else {}
    for k, (w, n) in stats.items():
        pl = {'key': P[k], 'name': NAMES.get(k, k), 'team': 1 if k in opp else 0, 'cat': {'other': [w, n, N]}}
        kk = CANON.get(k, k)
        pos = dp.get(kk) or POOL.get(kk)
        if w and pos: pl['pos'] = {'other': pos}
        players.append(pl)
    sg.append({'id': 'bfhs-scrim-day' + str(day), 'round': label.split(':')[0], 'label': label, 'date': date, 'teams': teams, 'players': players})
scr = {'slug': 'bfhs-scrims-2026', 'name': 'BFHS scrims (team doc)', 'date': '2026-12-16', 'practice': True, 'weight': 0.5, 'format': 'counts',
       'buzz': 'pos = where each correct buzz came (share of the question read), from the initials tagged in the doc\'s packets',
       'note': 'Days 1, 4, 5, 7, 8 and 9 of the BFHS scrim doc (open buzz races with complete counts). Days 2, 3 and 6 had a different format or no tossup total.',
       'games': sg}
json.dump(scr, open('update/inperson/bfhs-scrims-2026.json', 'w'), indent=1)
print('rice games', len(games), '| scrim days', len(sg))
mil = [g for g in games if any(t['school'] for t in g['teams'])]
print('Miller games', len(mil), mil[0]['teams'], [ (p['name'], p['cat']) for p in mil[0]['players'] if p['team'] == [i for i,t in enumerate(mil[0]['teams']) if t['school']][0]][:2])
