#!/usr/bin/env python3
"""NonLorem: splits a manuscript into chapters, checks story.json for continuity and draws the thread map (map.html).

  python3 nonlorem.py srt legendas.srt [ep2.srt ...] --out nonlorem/manuscript.txt
  python3 nonlorem.py lrc faixa1.lrc [faixa2.lrc ...] --out nonlorem/manuscript.txt
  python3 nonlorem.py epub livro.epub [livro2.epub ...] --out nonlorem/manuscript.txt
  python3 nonlorem.py split manuscript.txt --out nonlorem/chapters [--story nonlorem/story.json]
  python3 nonlorem.py render nonlorem/story.json [--out nonlorem/map.html]
  python3 nonlorem.py pics nonlorem/story.json Thor.jpg Doom.png ...   (or a folder)
"""
import argparse
import base64
import datetime
import hashlib
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).parent

# shortcut: recognizes only prose headings (markdown #, Capítulo/Chapter X, Parte/Part/Ato/Act + number);
# for screenplays, Claude adds "# " headings at sequence breaks before splitting.
HEADING = re.compile(
    r'^[ \t]*(#{1,3}[ \t]+\S.*'
    r'|(?:cap[ií]tulo|chapter)[ \t]+\S.{0,80}'
    r'|(?:parte|part|ato|act)[ \t]+(?:\d+|[IVXLCDM]+)\b.{0,80})[ \t]*$',
    re.I | re.M)

T = {
    'pt': {
        'never': '{0} está no elenco mas não aparece em nenhuma cena.',
        'vanished': '{0} não aparece mais depois de "{1}" e não tem saída marcada (morte, partida...).',
        'object': 'Objeto "{0}" foi apresentado e nunca mais usado.',
        'promise': 'Promessa/pergunta sem resposta: "{0}".',
        'plot': 'Trama "{0}" não foi resolvida.',
        'attr': 'Em "{3}", {0} tem {1} "{2}"; em "{5}", "{4}". Nada indica a mudança.',
        'where': '{0} está em {1} ("{2}") e em {3} ("{4}") no mesmo momento.',
    },
    'en': {
        'never': '{0} is in the cast but appears in no scene.',
        'vanished': '{0} no longer appears after "{1}" and has no marked exit (death, departure...).',
        'object': 'Object "{0}" was introduced and never used again.',
        'promise': 'Unanswered promise/question: "{0}".',
        'plot': 'Plot "{0}" is never resolved.',
        'attr': 'In "{3}", {0} has {1} "{2}"; in "{5}", "{4}". Nothing explains the change.',
        'where': '{0} is in {1} ("{2}") and in {3} ("{4}") at the same moment.',
    },
}
KINDS = ('chapters', 'scenes', 'characters', 'plots', 'locations', 'concepts', 'objects', 'promises')
THREADS = ('characters', 'plots', 'locations', 'concepts')  # each becomes a thread on the map


def split_chapters(text):
    marks = list(HEADING.finditer(text))
    head = text[:marks[0].start()] if marks else text
    pieces = [('(início)', head)] if head.strip() else []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        pieces.append((m.group(1).lstrip('#').strip(), text[m.end():end]))
    chapters, carry = [], ''
    for title, body in pieces:
        title = f'{carry} / {title}' if carry else title
        if not body.strip():  # "Parte I" with no text of its own: joins the next chapter's title
            carry = title
            continue
        carry = ''
        norm = ' '.join(body.split())
        chapters.append({'order': len(chapters) + 1, 'title': title, 'words': len(norm.split()),
                         'hash': hashlib.sha256(norm.encode()).hexdigest()[:12], 'body': body.strip()})
    return chapters


SRT_TIME = re.compile(r'(\d+):(\d\d):(\d\d)[,.](\d{1,3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{1,3})')
SRT_GAP = 3  # seconds of silence between cues that start a new paragraph (a hint for sequence breaks)


def srt_span(line):
    h1, m1, s1, ms1, h2, m2, s2, ms2 = SRT_TIME.search(line).groups()
    sec = lambda h, m, s, ms: int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, '0')) / 1000
    return sec(h1, m1, s1, ms1), sec(h2, m2, s2, ms2)


def srt_guess(srt, name=''):
    """Film, episode or song? A hint for step 0 (Claude still confirms with the author): returns (form, reason)."""
    spans = [srt_span(m.group(0)) for m in SRT_TIME.finditer(srt)]
    if not spans:
        return 'transcript', 'sem tempos'
    minutes = max(e for _, e in spans) / 60
    sung = len(re.findall(r'^[^\n]*[♪♫]', srt, re.M)) / len(spans)
    why = f'{minutes:.0f} min, ♪ em {sung:.0%} das falas'
    if re.search(r'S\d{1,2}\s*E\d{1,3}|\b\d{1,2}x\d{2}\b', name, re.I):
        return 'episode', why + ', nome de episódio'
    if sung >= .5 or minutes < 10:  # shortcut: a short film or a music video with spoken parts can fool this; the author confirms
        return 'lyrics', why
    return ('episode', why) if minutes < 70 else ('film', why)


def srt_to_text(srt):
    """Subtitles -> plain text: drops cue numbers, times and tags; one line per cue, a blank line at long pauses."""
    out, last, prev_end = [], None, None
    for block in re.split(r'\n\s*\n', srt.replace('\r', '')):
        lines = [l for l in block.strip().split('\n') if l.strip()]
        i = next((n for n, l in enumerate(lines) if SRT_TIME.search(l)), None)
        if i is None:
            continue
        start, end = srt_span(lines[i])
        text = ' '.join(re.sub(r'<[^>]*>|\{[^}]*\}', '', l).strip() for l in lines[i + 1:]).strip()
        if not text or (text == last and start < prev_end):  # rolling auto-captions repeat the cue still on screen; a sung repeat comes after it
            continue
        if prev_end is not None and start - prev_end >= SRT_GAP:
            out.append('')
        out.append(text)
        last, prev_end = text, end
    return '\n'.join(out) + '\n'


LRC_TIME = re.compile(r'\[(\d+):(\d\d)(?:[.:](\d+))?\]')
LRC_META = re.compile(r'^\[([a-z#]+):(.*)\]$', re.I)


def lrc_to_text(lrc, name=''):
    """Song lyrics (.lrc) -> "# title" + plain text: drops time and metadata tags, sorts lines by time
    (a chorus tagged with several times is repeated), an empty timed line becomes a stanza break."""
    title, rows, t = name, [], 0.0
    for n, line in enumerate(lrc.replace('\r', '').split('\n')):
        line = line.strip()
        meta = LRC_META.match(line)
        if meta and not LRC_TIME.match(line):
            if meta.group(1).lower() == 'ti' and meta.group(2).strip():
                title = meta.group(2).strip()
            continue
        times = [int(m) * 60 + int(s) + float('0.' + (f or '0')) for m, s, f in LRC_TIME.findall(line)]
        text = re.sub(r'<\d+:\d\d(?:[.:]\d+)?>', '', LRC_TIME.sub('', line)).strip()  # also drops word-by-word timing
        if not times and not text:  # blank untimed lines carry no timing, so no stanza break either
            continue
        for t in times or [t]:  # untimed lines stay after the last timed one
            rows.append((t, n, text))
    out = []
    for _, _, text in sorted(rows):
        if text or (out and out[-1]):
            out.append(text)
    body = '\n'.join(out).strip()
    return (f'# {title}\n\n' if title else '') + body + '\n'


DEVICES = ('desktop', 'mobile')  # where the map will mostly be read; mobile = phone layout and touch at any size
FOCUS = ('general', 'characters', 'concepts', 'plots', 'places', 'standard')  # standard = general + characters and plots
IMAGES = ('web', 'sketch', 'none')  # pictures in the panels: reference images (sketch when none is found), sketches only, none
SKETCH_BAD = re.compile(r'<\s*(script|foreignObject|iframe|image|use)\b|\bon\w+\s*=|javascript:|href\s*=', re.I)
FORMS = ('book', 'script', 'transcript', 'notes', 'lyrics', 'film', 'episode')  # changes the map's words (livro/roteiro, capítulo/sequência)


def localize(s, tr):
    """A story in another language: the translation overlay replaces text field by field.
    Lists of items with ids take {id: {field: text}}; lists without ids (issues, analysis, rules...) take a list in the same order."""
    out = dict(s)
    for k, v in tr.items():
        base = s.get(k)
        if isinstance(base, list) and isinstance(v, dict):
            out[k] = [dict(x, **v.get(x.get('id'), {})) if isinstance(x, dict) else x for x in base]
        elif isinstance(base, list) and isinstance(v, list):
            out[k] = [dict(b, **o) if isinstance(b, dict) and isinstance(o, dict) else o for b, o in zip(base, v)] + base[len(v):]
        else:
            out[k] = v
    return out


def languages(s):
    """The main language first, then each translation listed in "languages"."""
    main = s.get('language', 'pt')
    return [main] + [l for l in s.get('languages', []) if l != main]


def sections(v):
    return isinstance(v, list) and all(isinstance(d, dict) and isinstance(d.get('topic'), str) and isinstance(d.get('text'), str) for d in v)


def validate(s):
    """story.json is written by the AI: check every reference before trusting it."""
    errs, ids = [], {}
    for k in KINDS:
        items = s.get(k, [])
        ids[k] = {x.get('id') for x in items}
        if None in ids[k]:
            errs.append(f'{k}: item sem "id"')
        if len(ids[k]) != len(items):
            errs.append(f'{k}: ids repetidos')

    shared = {x for i, a in enumerate(THREADS) for b in THREADS[i + 1:] for x in ids[a] & ids[b]}
    if shared - {None}:  # all become threads on the map, so they share one id space
        errs.append(f'ids usados em mais de um tipo (personagem/trama/lugar/conceito): {sorted(shared - {None})}')

    def ref(where, kind, v):
        if v is not None and v not in ids[kind]:
            errs.append(f'{where}: "{v}" não existe em {kind}')

    for sc in s.get('scenes', []):
        w = f"cena {sc.get('id')}"
        ref(w, 'chapters', sc.get('chapter'))
        ref(w, 'locations', sc.get('location'))
        for c in sc.get('characters', []):
            ref(w, 'characters', c)
        for p in sc.get('plots', []):
            ref(w, 'plots', p)
        for p in sc.get('concepts', []):
            ref(w, 'concepts', p)
    for c in s.get('characters', []):
        ref(f"personagem {c.get('id')}.exit", 'scenes', c.get('exit'))
        for a in c.get('attributes', []):
            ref(f"personagem {c.get('id')}.attributes", 'scenes', a.get('scene'))
    for o in s.get('objects', []):
        ref(f"objeto {o.get('id')}", 'scenes', o.get('introduced'))
        for u in o.get('used_in', []):
            ref(f"objeto {o.get('id')}.used_in", 'scenes', u)
    for p in s.get('promises', []):
        ref(f"promessa {p.get('id')}", 'scenes', p.get('opened'))
        ref(f"promessa {p.get('id')}", 'scenes', p.get('resolved'))
    for p in s.get('plots', []):
        ref(f"trama {p.get('id')}", 'scenes', p.get('resolved_in'))
    for i in s.get('issues', []):
        for x in i.get('scenes', []):
            ref('issue', 'scenes', x)
        for x in i.get('threads', []):
            if not any(x in ids[k] for k in THREADS):
                errs.append(f'issue: thread "{x}" não é personagem, trama, lugar nem conceito')
    an = s.get('analysis', [])
    if not isinstance(an, list) or not all(isinstance(x, dict) and isinstance(x.get('step'), str) and isinstance(x.get('detail'), str) for x in an):
        errs.append('analysis: deve ser uma lista de {"step": texto, "detail": texto}')
        an = []
    for k in THREADS:
        for x in s.get(k, []):
            for f in ('note', 'about'):
                if f in x and not isinstance(x[f], str):
                    errs.append(f'{k}: "{f}" de {x.get("id")} deve ser texto')
            if not sections(x.get('deep', [])):
                errs.append(f'{k}: "deep" de {x.get("id")} deve ser uma lista de {{"topic": texto, "text": texto}}')
    if s.get('focus', 'general') not in FOCUS:
        errs.append(f'focus: use um de {FOCUS}')
    if s.get('form', 'book') not in FORMS:
        errs.append(f'form: use um de {FORMS}')
    if s.get('images', 'none') not in IMAGES:
        errs.append(f'images: use um de {IMAGES}')
    for k in ('characters', 'locations', 'concepts', 'objects'):  # pictures are shown in the page: only plain images and inert drawings
        for x in s.get(k, []):
            img, sk = x.get('image'), x.get('sketch')
            if img is not None and not (isinstance(img, str) and re.match(r'(https://|data:image/(png|jpe?g|gif|webp);base64,)', img)):
                errs.append(f'{k}: "image" de {x.get("id")} deve ser um endereço https:// ou data:image/...;base64')
            if sk is not None and not (isinstance(sk, str) and sk.lstrip().startswith('<svg') and not SKETCH_BAD.search(sk) and len(sk) < 20000):
                errs.append(f'{k}: "sketch" de {x.get("id")} deve ser um <svg> simples (sem script, links, imagens ou eventos; até 20 mil caracteres)')
    if s.get('device', 'desktop') not in DEVICES:
        errs.append(f'device: use um de {DEVICES}')
    tr = s.get('translations', {})
    for lang in languages(s)[1:]:
        if not isinstance(tr.get(lang), dict):
            errs.append(f'translations: falta a tradução "{lang}" (listada em languages)')
        elif 'translations' not in tr[lang]:  # a broken overlay must not break the map in that language
            errs += [f'[{lang}] {e}' for e in validate(dict(localize(s, tr[lang]), language=lang, languages=[], translations={}))]
    for lang in tr:
        if lang not in languages(s):
            errs.append(f'translations: "{lang}" não está em languages')
    if not sections(s.get('focus_notes', [])):
        errs.append('focus_notes: deve ser uma lista de {"topic": texto, "text": texto}')
    # the reader never sees chapter/scene ids ("c3" is chapter 2 when the book has an intro); catch them leaking into text
    internal = (ids['chapters'] | ids['scenes']) - {None}
    if internal:
        leak = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, internal), key=len, reverse=True)) + r')\b')
        texts = [('chapters.title', c.get('title')) for c in s.get('chapters', [])] + \
                [('scenes.summary', x.get('summary')) for x in s.get('scenes', [])] + \
                [('issues.text', i.get('text')) for i in s.get('issues', [])] + \
                [('issues.suggestions', g) for i in s.get('issues', []) for g in i.get('suggestions', [])] +                 [('analysis.detail', x['detail']) for x in an] +                 [(f'{k}.{f}', x.get(f)) for k in THREADS for x in s.get(k, []) for f in ('note', 'about') if isinstance(x.get(f), str)] +                 [(f'{k}.deep', d.get('text')) for k in THREADS for x in s.get(k, []) if sections(x.get('deep', [])) for d in x.get('deep', [])] +                 [('focus_notes', d.get('text')) for d in s.get('focus_notes', []) if isinstance(d, dict)]
        for where, txt in texts:
            m = leak.search(txt or '')
            if m:
                errs.append(f'{where}: cita o id interno "{m.group()}" ({txt[:60]!r}); use o título do capítulo')
    return errs


def narrative(s):
    chap = {c['id']: c.get('order', i) for i, c in enumerate(s.get('chapters', []))}
    return sorted(s.get('scenes', []), key=lambda sc: (chap.get(sc.get('chapter'), 0), sc.get('order', 0)))


def check(s):
    """Deterministic checks (no AI). Expects a story that already passed validate()."""
    t = T.get(s.get('language') or 'pt', T['en'])  # other languages: English alerts
    scenes = narrative(s)
    pos = {sc['id']: i for i, sc in enumerate(scenes)}
    n = len(scenes)
    names = {c['id']: c.get('name', c['id']) for c in s.get('characters', [])}
    places = {l['id']: l.get('name', l['id']) for l in s.get('locations', [])}
    chap = {c['id']: c.get('title', c['id']) for c in s.get('chapters', [])}
    at_ch = {sc['id']: chap.get(sc.get('chapter'), sc['id']) for sc in scenes}  # alerts cite chapters, not internal ids
    out = []

    def add(kind, sev, text, sc, threads=()):
        out.append({'type': kind, 'severity': sev, 'text': text, 'scenes': [x for x in sc if x],
                    'threads': list(threads), 'source': 'check'})

    seen = defaultdict(list)
    for sc in scenes:
        for x in sc.get('characters', []) + sc.get('plots', []):
            seen[x].append(sc['id'])

    for c in s.get('characters', []):
        if c.get('role') in ('minor', 'cited'):  # cited = only mentioned or quoted, never on stage
            continue
        if not seen[c['id']]:
            add('vanished', 'medium', t['never'].format(names[c['id']]), [], [c['id']])
        elif not c.get('exit') and n >= 4 and pos[seen[c['id']][-1]] < 0.75 * (n - 1):
            add('vanished', 'medium', t['vanished'].format(names[c['id']], at_ch[seen[c['id']][-1]]), [seen[c['id']][-1]], [c['id']])

    for o in s.get('objects', []):
        if not o.get('used_in'):
            add('unused_object', 'low', t['object'].format(o.get('name', o['id'])), [o.get('introduced')])
    for p in s.get('promises', []):
        if not p.get('resolved'):
            add('open_promise', 'medium', t['promise'].format(p.get('text', p['id'])), [p.get('opened')])
    for p in s.get('plots', []):
        if p.get('status') != 'resolved':
            add('open_plot', 'medium', t['plot'].format(p.get('name', p['id'])), seen[p['id']][-1:], [p['id']])

    for c in s.get('characters', []):
        by_key = defaultdict(list)
        for a in c.get('attributes', []):
            by_key[a['key'].strip().lower()].append(a)
        for key, vals in by_key.items():
            vals.sort(key=lambda a: pos.get(a.get('scene'), -1))
            for prev, cur in zip(vals, vals[1:]):  # "change": true marks an intentional change and becomes the new baseline
                if prev['value'].strip().lower() != cur['value'].strip().lower() and not cur.get('change'):
                    add('contradiction', 'high', t['attr'].format(names[c['id']], key, prev['value'], at_ch.get(prev.get('scene'), '?'),
                                                                   cur['value'], at_ch.get(cur.get('scene'), '?')),
                        [prev.get('scene'), cur.get('scene')], [c['id']])

    cited = {c['id'] for c in s.get('characters', []) if c.get('role') == 'cited'}
    at = defaultdict(dict)  # same "time" = same moment: one character cannot be in two places
    for sc in scenes:
        if sc.get('time') is None or not sc.get('location'):
            continue
        for c in sc.get('characters', []):
            if c in cited:
                continue
            prev = at[sc['time']].setdefault(c, (sc['location'], sc['id']))
            if prev[0] != sc['location']:
                add('contradiction', 'high', t['where'].format(names[c], places[prev[0]], at_ch[prev[1]],
                                                                places[sc['location']], at_ch[sc['id']]), [prev[1], sc['id']], [c])
    return out


def issue_key(i):
    # shortcut: an alert is "the same" across versions when type and threads match; reworded text does not count as new
    return f"{i.get('type', '')}|{','.join(sorted(i.get('threads', [])))}"


def compare(s, issues, today):
    """Alerts new and gone since the previous version of the text. The snapshot lives in story.json ("last_render"),
    so it travels with the file; re-rendering the same text keeps the older baseline."""
    lr = s.get('last_render') or {}
    hashes = [c.get('hash') for c in s.get('chapters', [])]
    base = lr.get('before') if lr.get('hashes') == hashes else (lr or None)
    snap = {'hashes': hashes, 'date': today, 'issues': [{'key': issue_key(i), 'type': i.get('type'), 'text': i.get('text')} for i in issues],
            'before': base and {'date': base.get('date'), 'issues': base.get('issues', [])}}
    if not base:
        return snap, None
    old, cur = {i['key'] for i in base.get('issues', [])}, {issue_key(i) for i in issues}
    return snap, {'since': base.get('date'), 'new': sorted(cur - old), 'gone': [i for i in base.get('issues', []) if i['key'] not in cur]}


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def cmd_split(a):
    chapters = split_chapters(Path(a.manuscript).read_text(encoding='utf-8-sig'))
    old = {}
    if a.story and Path(a.story).exists():
        old = {c['hash']: c['id'] for c in load(a.story).get('chapters', []) if c.get('hash')}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('c[0-9][0-9][0-9].txt'):  # chapter files from a previous run
        f.unlink()
    for c in chapters:
        f = out / f"c{c['order']:03d}.txt"
        f.write_text(c['title'] + '\n\n' + c['body'] + '\n', encoding='utf-8')
        status = f"igual ({old[c['hash']]})" if c['hash'] in old else 'novo/alterado'
        print(f"{f.name}  hash={c['hash']}  {c['words']:>6} palavras  {status:<20} {c['title']}")
    for h in set(old) - {c['hash'] for c in chapters}:
        print(f'removido ou alterado: capítulo {old[h]} (hash {h})')
    print(f'{len(chapters)} capítulos em {out}')


def read_subs(path):
    raw = Path(path).read_bytes()
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:  # older subtitle and lyrics files are often Windows-1252
        return raw.decode('cp1252', errors='replace')


def cmd_lrc(a):
    text = '\n'.join(lrc_to_text(read_subs(f), Path(f).stem) for f in a.lrc)  # one "# title" chapter per song
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text, encoding='utf-8')
    print(f'{len(a.lrc)} música(s), {len(text.split())} palavras -> {a.out}')


FORM_PT = {'lyrics': 'letra de música', 'film': 'filme', 'episode': 'episódio de série', 'transcript': 'transcrição'}


def cmd_srt(a):
    parts = []
    for f in a.srt:
        srt = read_subs(f)
        form, why = srt_guess(srt, Path(f).name)
        print(f'{Path(f).name}: parece {FORM_PT[form]} (form "{form}"; {why})')
        parts.append((f'# {Path(f).stem}\n\n' if len(a.srt) > 1 else '') + srt_to_text(srt))  # several files: one chapter each
    text = '\n'.join(parts)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text, encoding='utf-8')
    print(f'{len(text.split())} palavras, {text.count(chr(10) * 2)} pausas longas -> {a.out}')


class _Html(HTMLParser):
    """Plain text from one XHTML chapter; the first heading becomes the "# title" line."""
    BLOCK = {'p', 'div', 'br', 'li', 'tr', 'blockquote', 'section', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.title, self.skip, self.head = [], '', 0, None

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.skip += 1
        elif tag in ('h1', 'h2', 'h3') and not self.title and self.head is None:
            self.head = []
        if tag in self.BLOCK:
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip = max(0, self.skip - 1)
        elif tag in ('h1', 'h2', 'h3') and self.head is not None:
            self.title, self.head = ' '.join(''.join(self.head).split()), 0  # 0: heading already taken
        if tag in self.BLOCK:
            self.out.append('\n')

    def handle_data(self, data):
        if self.skip:
            return
        (self.head if isinstance(self.head, list) else self.out).append(data)


def epub_to_text(path):
    # shortcut: no DRM, footnotes or images; a chapter shorter than 20 words (cover, title page) is dropped. Upgrade if real books need more.
    with zipfile.ZipFile(path) as z:
        opf_path = ET.fromstring(z.read('META-INF/container.xml')).find('.//{*}rootfile').get('full-path')
        opf = ET.fromstring(z.read(opf_path))
        base = opf_path.rpartition('/')[0]
        items = {i.get('id'): i for i in opf.iterfind('.//{*}manifest/{*}item')}
        chapters = []
        for ref in opf.iterfind('.//{*}spine/{*}itemref'):
            item = items.get(ref.get('idref'))
            if item is None or 'nav' in (item.get('properties') or '') or 'html' not in (item.get('media-type') or ''):
                continue
            name = unquote(item.get('href')).split('#')[0]
            h = _Html()
            h.feed(z.read(f'{base}/{name}' if base else name).decode('utf-8', errors='replace'))
            body = re.sub(r'\n\s*\n+', '\n\n', re.sub(r'[ \t]+', ' ', ''.join(h.out))).strip()
            if len(body.split()) >= 20:
                chapters.append((f'# {h.title}\n\n' if h.title else '') + body)
    return '\n\n'.join(chapters) + '\n'


def cmd_epub(a):
    parts = []
    for f in a.epub:
        text = epub_to_text(f)
        parts.append((f'# {Path(f).stem}\n\n' if len(a.epub) > 1 and not text.startswith('#') else '') + text)  # several books: one chapter each
    text = '\n'.join(parts)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text, encoding='utf-8')
    print(f'{len(a.epub)} epub(s), {len(text.split())} palavras, {len(re.findall(r"^# ", text, re.M))} capítulos -> {a.out}')


PIC_TYPES = {'.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png', '.gif': 'gif', '.webp': 'webp'}


def pic_key(t):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower())


def cmd_pics(a):
    s = load(a.story)
    items = [x for k in ('characters', 'locations', 'concepts', 'objects') for x in s.get(k, [])]
    keys = defaultdict(list)  # id, full name and each word of the name -> items; a word counts only if one item has it
    for x in items:
        for t in {pic_key(x.get('id', '')), pic_key(x.get('name', ''))} | {pic_key(w) for w in re.split(r'\W+', x.get('name', ''))}:
            if t:
                keys[t].append(x)
    files = [f for p in a.files for f in (sorted(Path(p).iterdir()) if Path(p).is_dir() else [Path(p)])
             if f.suffix.lower() in PIC_TYPES]
    for f in files:
        hit = {id(x): x for x in keys.get(pic_key(f.stem), [])}
        if len(hit) != 1:
            print(f'{f.name}: {"nenhum item com esse nome" if not hit else "mais de um item com esse nome"}, renomeie para o id')
            continue
        x = next(iter(hit.values()))
        b = f.read_bytes()
        if len(b) > 1_500_000:
            print(f'{f.name}: maior que 1,5 MB, reduza antes (o mapa embute a imagem)')
            continue
        x['image'] = f'data:image/{PIC_TYPES[f.suffix.lower()]};base64,' + base64.b64encode(b).decode()
        x['image_credit'] = a.credit or x.get('image_credit') or 'imagem enviada pelo autor'
        print(f'{f.name} -> {x["id"]}')
    Path(a.story).write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')


def cmd_render(a):
    s = load(a.story)
    errs = validate(s)
    if errs:
        print('story.json inválido, corrija antes de desenhar:', *errs, sep='\n  ')
        sys.exit(1)
    issues = [dict(i, source='ai') for i in s.get('issues', [])] + check(s)
    lang = s.get('language') or 'pt'
    lang = lang if lang in T else 'en'  # map menus exist in pt and en
    snap, diff = compare(s, issues, datetime.date.today().isoformat())
    s['last_render'] = snap
    Path(a.story).write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')  # carries the baseline to the next version
    if diff:
        print(f"desde {diff['since']}: {len(diff['new'])} alerta(s) novo(s), {len(diff['gone'])} resolvido(s)")
    plain = {k: v for k, v in s.items() if k not in ('last_render', 'translations')}
    alt = {}
    for code in languages(s)[1:]:  # one translated copy per extra language; the map switches between them
        ls = dict(localize(plain, s['translations'][code]), language=code)
        alt[code] = {'story': ls, 'issues': [dict(i, source='ai') for i in ls.get('issues', [])] + check(ls), 'lang': code if code in T else 'en'}
    data = json.dumps({'story': plain, 'issues': issues, 'lang': lang, 'diff': diff, 'langs': languages(s), 'alt': alt,
                       'generated': datetime.datetime.now().astimezone().isoformat(timespec='minutes')}, ensure_ascii=False).replace('</', '<\\/')
    html = (HERE / 'template.html').read_text(encoding='utf-8').replace('/*DATA*/null', data)
    out = Path(a.out) if a.out else Path(a.story).with_name('map.html')
    out.write_text(html, encoding='utf-8')
    for i in sorted(issues, key=lambda i: ['high', 'medium', 'low'].index(i.get('severity', 'low'))):
        print(f"[{i.get('severity', 'low')}/{i['source']}] {i['text']}")
    print(f'{len(s.get("scenes", []))} cenas, {len(issues)} alertas -> {out}')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    sp = sub.add_parser('split', help='divide o manuscrito em capítulos e mostra quais mudaram')
    sp.add_argument('manuscript')
    sp.add_argument('--out', required=True)
    sp.add_argument('--story')
    sp.set_defaults(fn=cmd_split)
    tp = sub.add_parser('srt', help='converte legendas .srt em texto puro (sem números nem tempos)')
    tp.add_argument('srt', nargs='+')
    tp.add_argument('--out', required=True)
    tp.set_defaults(fn=cmd_srt)
    lp = sub.add_parser('lrc', help='converte letras de música .lrc em texto puro, um capítulo por música')
    lp.add_argument('lrc', nargs='+')
    lp.add_argument('--out', required=True)
    lp.set_defaults(fn=cmd_lrc)
    ep = sub.add_parser('epub', help='converte livros .epub (sem DRM) em texto puro, um capítulo por arquivo do livro')
    ep.add_argument('epub', nargs='+')
    ep.add_argument('--out', required=True)
    ep.set_defaults(fn=cmd_epub)
    rp = sub.add_parser('render', help='valida, checa e desenha map.html')
    rp.add_argument('story')
    rp.add_argument('--out')
    rp.set_defaults(fn=cmd_render)
    pp = sub.add_parser('pics', help='embute imagens enviadas pelo autor (arquivo com o nome ou id do item)')
    pp.add_argument('story')
    pp.add_argument('files', nargs='+')
    pp.add_argument('--credit')
    pp.set_defaults(fn=cmd_pics)
    a = p.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
