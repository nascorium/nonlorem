"""Self-check: python3 test_nonlorem.py"""
import json
from pathlib import Path

import nonlorem as nl

s = json.loads((Path(__file__).parent / 'example' / 'story.json').read_text(encoding='utf-8'))
assert nl.validate(s) == [], nl.validate(s)

types = sorted(i['type'] for i in nl.check(s))
assert types == ['contradiction', 'contradiction', 'open_plot', 'open_promise', 'unused_object', 'vanished'], types
assert all(i['threads'] for i in nl.check(s) if i['type'] == 'contradiction')  # conflicts point at their threads

bad = dict(s, scenes=s['scenes'] + [{'id': 's1', 'chapter': 'nope', 'characters': ['ghost']}],
           issues=[{'scenes': ['s1'], 'threads': ['phantom']}])
errs = nl.validate(bad)
assert any('mais de um tipo' in e for e in nl.validate(dict(s, plots=s['plots'] + [{'id': 'ana'}])))
assert any('repetidos' in e for e in errs) and any('nope' in e for e in errs) and any('ghost' in e for e in errs) and any('phantom' in e for e in errs), errs
quoted = dict(s, characters=s['characters'] + [{'id': 'cicero', 'name': 'Cícero', 'role': 'cited'}],
              scenes=[dict(s['scenes'][0], characters=s['scenes'][0]['characters'] + ['cicero'])] + s['scenes'][1:])
assert nl.validate(quoted) == [] and not any('cicero' in i['threads'] for i in nl.check(quoted))  # cited people raise no character alerts
leaky = dict(s, chapters=[dict(s['chapters'][0], title='(c1) Introdução')] + s['chapters'][1:])
assert any('"c1"' in e for e in nl.validate(leaky))  # internal ids never reach the reader
assert any('analysis' in e for e in nl.validate(dict(s, analysis=['texto solto'])))

con = dict(s, concepts=[{'id': 'engano', 'name': 'Engano', 'about': 'Toda guerra se baseia no engano.'}],
           scenes=[dict(s['scenes'][0], concepts=['engano', 'nada'])] + s['scenes'][1:])
assert any('"nada"' in e for e in nl.validate(con)) and len(nl.validate(con)) == 1, nl.validate(con)

deep = dict(s, focus='characters', focus_notes=[{'topic': 'Visão', 'text': 'ok'}],
            characters=[dict(s['characters'][0], deep=[{'topic': 'Quem é', 'text': 'ok'}])] + s['characters'][1:])
assert nl.validate(deep) == [], nl.validate(deep)
assert any('focus' in e for e in nl.validate(dict(s, focus='tudo')))
assert nl.validate(dict(s, form='script')) == [] and any('form' in e for e in nl.validate(dict(s, form='filme')))
assert any('"deep"' in e for e in nl.validate(dict(s, characters=[dict(s['characters'][0], deep='texto')] + s['characters'][1:])))

iss = [{'type': 'contradiction', 'threads': ['b', 'a'], 'text': 'x'}]
snap, d = nl.compare({'chapters': [{'hash': 'h1'}]}, iss, '2026-01-01')
assert d is None
snap2, d = nl.compare({'chapters': [{'hash': 'h2'}], 'last_render': snap}, [{'type': 'open_plot', 'threads': ['p'], 'text': 'y'}], '2026-02-01')
assert d['since'] == '2026-01-01' and d['new'] == ['open_plot|p'] and [g['key'] for g in d['gone']] == ['contradiction|a,b'], d
_, d2 = nl.compare({'chapters': [{'hash': 'h2'}], 'last_render': snap2}, [], '2026-02-02')  # same text again: same baseline
assert d2['since'] == '2026-01-01', d2

text = 'Título\n\nParte I\n\nCapítulo 1\nAna chegou.\nParte da casa estava vazia.\n\nCAPÍTULO 2: Fim\nBento saiu.\n# Epílogo\nFim.\n'
chs = nl.split_chapters(text)
assert [c['title'] for c in chs] == ['(início)', 'Parte I / Capítulo 1', 'CAPÍTULO 2: Fim', 'Epílogo'], [c['title'] for c in chs]
assert nl.split_chapters(text.replace('Bento saiu.', 'Bento  saiu.'))[2]['hash'] == chs[2]['hash']  # whitespace does not count as a change
print('ok')
