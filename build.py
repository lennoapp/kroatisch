#!/usr/bin/env python3
"""Baut aus daten/ und src/ die fertige App in docs/ (das ist der Ordner, den GitHub Pages ausliefert)."""
import hashlib, json, re, shutil, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
DATEN, SRC, OUT = ROOT / 'daten', ROOT / 'src', ROOT / 'docs'
KAT = {'gr': 'Grundlagen', 'zz': 'Zahlen & Zeit', 'al': 'Alltag', 'zu': 'Zuhause', 'es': 'Essen', 'me': 'Menschen & Gefühle',
       'kö': 'Körper & Gesundheit', 'na': 'Natur & Wetter', 'ar': 'Arbeit & Geld', 're': 'Freizeit & Reisen', 'ge': 'Gesellschaft', 'rw': 'Redewendungen'}
ART = {'nm': ('Nomen', 'männlich'), 'nf': ('Nomen', 'weiblich'), 'nn': ('Nomen', 'sächlich'), 'np': ('Nomen', 'nur Mehrzahl'),
       'aj': ('Adjektiv', ''), 'av': ('Adverb', ''), 'w': ('Kleines Wort', ''), 'au': ('Ausdruck', '')}
IMP = ['ti', 'mi', 'vi']
fehler = []


def melde(*a):
    fehler.append(' '.join(map(str, a)))


def slug(s):
    s = unicodedata.normalize('NFD', s.lower().replace('đ', 'd'))
    return re.sub(r'[^a-z]+', '-', ''.join(c for c in s if not unicodedata.combining(c))).strip('-')


def zusatz(text):
    """Letztes Feld: Hinweis, ' ;; ' trennt; =kroatische Alternativen, ~deutsche Alternativen."""
    note, alt, alt_de = [], [], []
    for p in filter(None, (x.strip() for x in text.split(';;'))):
        ziel = alt if p[0] == '=' else alt_de if p[0] == '~' else None
        if ziel is None:
            note.append(p)
        else:
            ziel += [x.strip() for x in p[1:].split(',')]
    return ' '.join(note), alt, alt_de


def praesens(ich, sie):
    v = ich[:-1]                      # radim -> radi, pišem -> piše, čitam -> čita
    if ich.endswith('am'):
        oni = v + 'ju'
    elif ich.endswith('im'):
        oni = v[:-1] + 'e'
    else:
        oni = v[:-1] + 'u'
    return [ich, v + 'š', v, v + 'mo', v + 'te', sie or oni]


BESONDERS = {
    'biti': ['sam', 'si', 'je', 'smo', 'ste', 'su'],
    'htjeti': ['hoću', 'hoćeš', 'hoće', 'hoćemo', 'hoćete', 'hoće'],
    'moći': ['mogu', 'možeš', 'može', 'možemo', 'možete', 'mogu'],
}
PERF = ['sam', 'si', 'je', 'smo', 'ste', 'su']
FUT = ['ću', 'ćeš', 'će', 'ćemo', 'ćete', 'će']
KOND = ['bih', 'bi', 'bi', 'bismo', 'biste', 'bi']


def partizip(inf, spec):
    if '/' in spec:
        m, f = spec.split('/')
    elif inf.endswith('jeti') and not inf.endswith('ijeti'):
        melde('Partizip fehlt', inf); m, f = spec, spec
    else:
        m, f = spec, spec[:-1] + 'la'
    st = f[:-1]
    return [m, m, m, st + 'i', st + 'i', st + 'i'], [f, f, f, st + 'e', st + 'e', st + 'e']


def konjugiere(inf, ich, part, imp):
    refl = inf.endswith(' se')
    if refl:
        part = part.replace(' se', '')
        ich, imp, kern = ich.replace(' se', ''), imp.replace(' se', ''), inf[:-3]
    else:
        kern = inf
    s = ' se' if refl else ''
    T = []
    if ich != '-':
        a = BESONDERS.get(kern)
        if not a:
            a = praesens(*(ich.split('/') + [None])[:2])
        f = [x + s for x in a]
        alt = [['se ' + x] if refl else [] for x in a]
        if kern == 'biti':
            alt = [['jesam'], ['jesi'], ['jest'], ['jesmo'], ['jeste'], ['jesu']]
        T.append({'n': 'Präsens', 'f': f, 'a': alt})
    m, w = partizip(kern, part)

    def zusammen(p, h):
        if refl:
            return (p + ' se', 'se ' + p) if h == 'je' else (f'{p} {h} se', f'{h} se {p}')
        return f'{p} {h}', f'{h} {p}'
    for name, hilf in (('Perfekt', PERF), ('Konditional', KOND)):
        f, alt = [], []
        for i in range(6):
            x, y = zusammen(m[i], hilf[i]); x2, y2 = zusammen(w[i], hilf[i])
            f.append(x); alt.append([y, x2, y2])
        T.append({'n': name, 'f': f, 'a': alt})
    kurz = kern[:-1] if kern.endswith('ti') else kern
    T.insert(-1, {'n': 'Futur', 'f': [f'{kurz} {h}{s}' for h in FUT], 'a': [[f'{h}{s} {kern}'] for h in FUT]})
    if imp != '-':
        T.append({'n': 'Imperativ', 'p': IMP, 'f': [imp + s, imp + 'mo' + s, imp + 'te' + s]})
    return {'inf': inf, 't': T}


def zeilen(name):
    for z in (DATEN / name).read_text('utf8').splitlines():
        if z.strip():
            yield [x.strip() for x in z.split('|')]


def lade_faelle():
    D = {}
    for z in (DATEN / 'faelle.txt').read_text('utf8').splitlines():
        if not z.strip():
            continue
        a, b = (x.split() for x in z.split(';'))
        if len(a) != 6 or len(b) not in (1, 5, 6):
            melde('Fälle', z); continue
        d = {'sg': [a[0], a[1], a[2], a[3], a[4], a[2], a[5]]}
        if len(b) > 1:
            n, g, ak, v, dli = b[:5]
            d['pl'] = [n, g, dli, ak, v, dli, b[5] if len(b) == 6 else dli]
        D[a[0]] = d
    return D


def main():
    faelle, karten, ids = lade_faelle(), [], set()

    def add(c):
        i = 'h-' + slug(c['es'])
        if i in ids:
            i += '-' + slug(c['t'])
        if i in ids:
            melde('doppelt', c['es'])
        ids.add(i); c['id'] = i; karten.append(c)
    for lv in ('A1', 'A2', 'B1', 'B2'):
        einfach, verben = [], []
        for r in zeilen(lv.lower() + '.txt'):
            if len(r) not in (6, 7) or r[2] not in ART or r[3] not in KAT:
                melde(lv, 'Zeile', r[:4], len(r)); continue
            note, alt, alt_de = zusatz(r[6] if len(r) > 6 else '')
            t, g = ART[r[2]]
            c = {'es': r[0], 'de': r[1], 't': t, 'lv': lv, 'cat': [KAT[r[3]]], 'ex': [[r[4], r[5]]], 'note': note, 'alt': alt, 'altDe': alt_de}
            if g:
                c['g'] = g
            if t == 'Nomen' and r[0] in faelle:
                c['decl'] = faelle[r[0]]
            einfach.append(c)
        for r in zeilen(lv.lower() + 'v.txt'):
            if len(r) not in (11, 12) or r[5] not in KAT:
                melde(lv, 'Verb', r[:3], len(r)); continue
            inf, de, ich, part, imp, kat, partner, e1, d1, e2, d2 = r[:11]
            note, alt, alt_de = zusatz(r[11] if len(r) > 11 else '')
            if partner.startswith('<'):
                note = f'Vollendet. Unvollendeter Partner: {partner[1:]}. {note}'.strip()
            elif partner:
                note = f'Unvollendet. Vollendeter Partner: {partner}. {note}'.strip()
            verben.append({'es': inf, 'de': de, 't': 'Verb', 'lv': lv, 'cat': [KAT[kat]], 'ex': [[e1, d1], [e2, d2]], 'note': note,
                           'alt': alt, 'altDe': alt_de, 'conj': konjugiere(inf, ich, part, imp)})
        # Verben gleichmäßig zwischen die übrigen Karten mischen, damit Anfänger beides früh sehen
        n = max(1, len(einfach) // max(1, len(verben)))
        while einfach or verben:
            for c in einfach[:n]:
                add(c)
            einfach = einfach[n:]
            if verben:
                add(verben.pop(0))

    for c in karten:
        for a, b in c['ex']:
            if len(re.findall(r'\*[^*]+\*', a)) != 1 or a.count('*') != 2 or not b or '~' in b:
                melde('Beispiel', c['es'], a, b)

    # Quizsätze zur Konjugation: Beispielsätze, deren markierte Form in der Tabelle steht
    csent = []
    for c in karten:
        if 'conj' not in c:
            continue
        for a, b in c['ex']:
            f = re.search(r'\*(.+?)\*', a).group(1).lower()
            treffer = [(t['n'], i) for t in c['conj']['t'] for i, x in enumerate(t['f']) if f == x or f in (t.get('a') or [[]] * 9)[i]]
            if treffer:
                # Präsens „radi“ und Imperativ „radi!“ sind gleich: am Satzzeichen erkennen
                bef = a.rstrip().endswith('!') or 'molim' in a.lower()
                treffer.sort(key=lambda x: (x[0] == 'Imperativ') != (bef or a.lower().startswith('*' + f) and any(t[0] == 'Imperativ' for t in treffer) and not b.endswith('?') and b.split()[0].lower() not in ('er', 'sie', 'es', 'wir')))
                csent.append([c['conj']['inf'], *treffer[0], a, b])
    saetze = []
    fidx = 'NGDAVLI'
    for r in zeilen('fallsaetze.txt'):
        wort, fall, zahl, a, b, warum = r
        form = re.search(r'\*(.+?)\*', a).group(1)
        d = faelle.get(wort, {}).get('sg' if zahl == 's' else 'pl')
        if not d or d[fidx.index(fall)] != form.lower():
            melde('Fallsatz', r, d)
        saetze.append([wort, fidx.index(fall), 0 if zahl == 's' else 1, a, b, warum])
    regeln = json.loads((DATEN / 'regeln.json').read_text('utf8'))
    namen = {c['es'] for c in karten}
    for r in regeln:
        for k in r.get('k', []):
            if k not in namen:
                melde('Regel', r['id'], 'kennt Karte nicht:', k)
    if fehler:
        print('\n'.join(fehler)); sys.exit(1)

    html = (SRC / 'app.html').read_text('utf8')
    for name, wert in {'base': karten, 'rules': regeln, 'csent': csent, 'fsent': saetze}.items():
        html = html.replace('/*' + name + '*/', json.dumps(wert, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    OUT.mkdir(exist_ok=True)
    for f in (SRC / 'statisch').iterdir():
        shutil.copy(f, OUT / f.name)
    (OUT / 'index.html').write_text(html, 'utf8')
    version = hashlib.sha256(b''.join(p.read_bytes() for p in sorted(OUT.iterdir()) if p.name != 'sw.js')).hexdigest()[:10]
    dateien = sorted(p.name for p in OUT.iterdir() if p.suffix in ('.woff2', '.png', '.webmanifest'))
    sw = (SRC / 'sw.js').read_text('utf8').replace('__VERSION__', version).replace('__DATEIEN__', json.dumps(['./', *dateien]))
    (OUT / 'sw.js').write_text(sw, 'utf8')
    print(len(karten), 'Karten,', sum('conj' in c for c in karten), 'Verben,', len(csent), 'Konjugationssätze,', len(saetze), 'Fallsätze,', len(regeln), 'Regeln')


if __name__ == '__main__':
    main()
