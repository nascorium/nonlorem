#!/usr/bin/env python3
"""NonLorem: splits a manuscript into chapters, checks story.json for continuity and draws the thread map (map.html).

  python3 nonlorem.py split manuscript.txt --out nonlorem/chapters [--story nonlorem/story.json]
  python3 nonlorem.py render nonlorem/story.json [--out nonlorem/map.html]
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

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


FOCUS = ('general', 'characters', 'concepts', 'plots', 'places')
FORMS = ('book', 'script', 'transcript', 'notes')  # changes the map's words (livro/roteiro, capítulo/sequência)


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
    t = T.get(s.get('language'), T['pt'])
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


def cmd_render(a):
    s = load(a.story)
    errs = validate(s)
    if errs:
        print('story.json inválido, corrija antes de desenhar:', *errs, sep='\n  ')
        sys.exit(1)
    issues = [dict(i, source='ai') for i in s.get('issues', [])] + check(s)
    lang = s.get('language') if s.get('language') in T else 'pt'
    snap, diff = compare(s, issues, datetime.date.today().isoformat())
    s['last_render'] = snap
    Path(a.story).write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')  # carries the baseline to the next version
    if diff:
        print(f"desde {diff['since']}: {len(diff['new'])} alerta(s) novo(s), {len(diff['gone'])} resolvido(s)")
    data = json.dumps({'story': {k: v for k, v in s.items() if k != 'last_render'}, 'issues': issues, 'lang': lang, 'diff': diff,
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
    rp = sub.add_parser('render', help='valida, checa e desenha map.html')
    rp.add_argument('story')
    rp.add_argument('--out')
    rp.set_defaults(fn=cmd_render)
    a = p.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
