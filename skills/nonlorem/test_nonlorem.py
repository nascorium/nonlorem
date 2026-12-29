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
srt = '1\r\n00:00:01,000 --> 00:00:02,500\r\n<i>Clara:</i> Quem\r\nestá aí?\r\n\r\n2\r\n00:00:02,000 --> 00:00:03,000\r\n<i>Clara:</i> Quem\r\nestá aí?\r\n\r\n3\r\n00:00:09,000 --> 00:00:10,000\r\n{\\an8}Silêncio.\r\n'
assert nl.srt_to_text(srt) == 'Clara: Quem está aí?\n\nSilêncio.\n', repr(nl.srt_to_text(srt))  # no numbers/times/tags, repeats dropped, pause -> blank line
lrc = '[ti:Clara]\n[ar:Banda]\n[00:05.00]Ela partiu\n[00:10.00][00:30.00]Volta, <00:11.00>Clara\n[00:20.00]\n[00:21.00]Ninguém viu\n'
assert nl.lrc_to_text(lrc, 'faixa1') == '# Clara\n\nEla partiu\nVolta, Clara\n\nNinguém viu\nVolta, Clara\n', repr(nl.lrc_to_text(lrc))  # chorus repeats at each time
assert nl.lrc_to_text('[00:01.00]Oi\n', 'faixa1').startswith('# faixa1')  # no [ti:]: file name
assert nl.validate(dict(s, device='mobile')) == [] and any('device' in e for e in nl.validate(dict(s, device='tablet')))
tr = {'title': 'The Inheritance', 'characters': {'ana': {'name': 'Ann'}}, 'issues': [{'text': 'Translated.'}]}
two = dict(s, languages=['pt', 'en'], translations={'en': tr})
assert nl.validate(two) == [], nl.validate(two)
en = nl.localize(s, tr)
assert en['title'] == 'The Inheritance' and next(c for c in en['characters'] if c['id'] == 'ana')['name'] == 'Ann'
assert en['issues'][0]['text'] == 'Translated.' and en['issues'][0]['scenes'] == s['issues'][0]['scenes']  # by position, other fields kept
assert any('falta a tradução' in e for e in nl.validate(dict(s, languages=['pt', 'en'])))
assert any('[en]' in e for e in nl.validate(dict(two, translations={'en': {'scenes': {s['scenes'][0]['id']: {'location': 'nowhere'}}}})))
pics = dict(s, images='web', characters=[dict(s['characters'][0], image='https://upload.wikimedia.org/x.jpg', sketch='<svg viewBox="0 0 90 120"><path d="M1 1"/></svg>')] + s['characters'][1:])
assert nl.validate(pics) == [], nl.validate(pics)
assert any('"image"' in e for e in nl.validate(dict(s, characters=[dict(s['characters'][0], image='javascript:alert(1)')] + s['characters'][1:])))
assert any('"sketch"' in e for e in nl.validate(dict(s, characters=[dict(s['characters'][0], sketch='<svg onload="x()"></svg>')] + s['characters'][1:])))
assert nl.validate(dict(s, focus='standard')) == []
assert nl.validate(dict(s, form='lyrics')) == [] and nl.validate(dict(s, form='film')) == []
cue = lambda n, a, b, x: f'{n}\n00:{a} --> 00:{b}\n{x}\n\n'
sung = cue(1, '00:01,000', '00:03,000', '♪ Volta ♪') + cue(2, '00:03,500', '00:05,000', '♪ Volta ♪')
assert nl.srt_to_text(sung) == '♪ Volta ♪\n♪ Volta ♪\n'  # a sung repeat is not a rolling caption
assert nl.srt_guess(sung)[0] == 'lyrics'
film = cue(1, '00:01,000', '00:03,000', 'Oi.') + cue(2, '95:00,000', '95:02,000', 'Fim.')
assert nl.srt_guess(film)[0] == 'film' and nl.srt_guess(film, 'Serie.S01E02.srt')[0] == 'episode'
assert nl.srt_guess(cue(1, '00:01,000', '00:03,000', 'Oi.') + cue(2, '42:00,000', '42:02,000', 'Fim.'))[0] == 'episode'
import json, tempfile, types
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    st = Path(d, 'story.json'); st.write_text(json.dumps(s), encoding='utf-8')
    Path(d, 'Ána.png').write_bytes(b'\x89PNG fake'); Path(d, 'ninguem.jpg').write_bytes(b'x')
    nl.cmd_pics(types.SimpleNamespace(story=str(st), files=[d], credit=None))
    got = json.loads(st.read_text(encoding='utf-8'))
    ana = next(c for c in got['characters'] if c['id'] == 'ana')
    assert ana['image'].startswith('data:image/png;base64,') and nl.validate(got) == [], nl.validate(got)  # name match ignores accents and case
import zipfile
with tempfile.TemporaryDirectory() as d:
    ep = Path(d, 'livro.epub')
    words = lambda n: ' '.join(['palavra'] * n)
    with zipfile.ZipFile(ep, 'w') as z:
        z.writestr('META-INF/container.xml', '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>')
        z.writestr('OEBPS/content.opf', '<package xmlns="http://www.idpf.org/2007/opf"><manifest>'
                   '<item id="n" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
                   '<item id="c" href="capa.xhtml" media-type="application/xhtml+xml"/>'
                   '<item id="b" href="b%20um.xhtml" media-type="application/xhtml+xml"/>'
                   '<item id="a" href="a.xhtml" media-type="application/xhtml+xml"/></manifest>'
                   '<spine><itemref idref="n"/><itemref idref="c"/><itemref idref="a"/><itemref idref="b"/></spine></package>')
        z.writestr('OEBPS/nav.xhtml', f'<html><body><h1>Sumário</h1><p>{words(40)}</p></body></html>')
        z.writestr('OEBPS/capa.xhtml', '<html><body><h1>Capa</h1></body></html>')
        z.writestr('OEBPS/a.xhtml', f'<html><body><h2>Primeiro</h2><p>Clara &amp; Davi. {words(30)}</p><p>Segundo parágrafo.</p><script>x</script></body></html>')
        z.writestr('OEBPS/b um.xhtml', f'<html><body><h2>Segundo</h2><p>{words(25)}</p></body></html>')
    got = nl.epub_to_text(str(ep))
    assert got.startswith('# Primeiro\n\nClara & Davi.') and '\n\n# Segundo\n\n' in got, got  # spine order, title from heading, entities decoded
    assert 'Sumário' not in got and 'Capa' not in got and 'x\n' not in got  # nav, cover and scripts dropped
    out = Path(d, 'm.txt')
    nl.cmd_epub(types.SimpleNamespace(epub=[str(ep)], out=str(out)))
    assert out.read_text(encoding='utf-8') == got
print('ok')
