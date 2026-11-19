#!/usr/bin/env python3
"""Converte un manuale Word (.docx) nell'impaginazione MASTER delle Istruzioni (logo, titolo, sezioni, passi numerati, foto, avvertenze, smaltimento, piè di pagina).
Il testo resta quello del manuale: cambia solo la grafica. Uso: istruzioni-da-docx.py <file.docx> <out.pdf> <codice> <lingua> [titolo] [nome_prodotto]"""
import sys, os, re, io, json, zipfile, importlib.util
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from PIL import Image as PI
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUTF, SKU, LANG = sys.argv[1:5]; TITOLO_ARG = sys.argv[5] if len(sys.argv) > 5 else ''
IMGCE = os.environ.get('IMGCE', '')
spec = importlib.util.spec_from_file_location('mod', os.path.join(HERE, 'modelli-documenti.py')); keep = sys.argv; sys.argv = [keep[0], '/tmp/_x', IMGCE]
M_ = importlib.util.module_from_spec(spec); spec.loader.exec_module(M_); sys.argv = keep
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, CondPageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
NAVY, GREY, INK, CYAN, ORANGE, W, H, MG, ST, Section, Step, bullets, callout = M_.NAVY, M_.GREY, M_.INK, M_.CYAN, M_.ORANGE, M_.W, M_.H, M_.M, M_.ST, M_.Section, M_.Step, M_.bullets, M_.callout
PALE, LINE = M_.PALE, M_.LINE
cw = W - 2 * MG
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main', 'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006'}
q = lambda p, t: '{%s}%s' % (NS[p], t)
JSON_MODE = SRC.lower().endswith('.json')  # manuale nuovo da modulo (Consolle/archivio): sezioni strutturate invece del Word
if JSON_MODE:
    J = json.load(open(SRC, encoding='utf-8')); z = None; doc = None; rels = {}; num_bullet = {}
else:
    z = zipfile.ZipFile(SRC); doc = ET.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
    num_bullet = {}
if z is not None and 'word/numbering.xml' in z.namelist():
    nx = ET.fromstring(z.read('word/numbering.xml')); absf = {}
    for a in nx.iter(q('w', 'abstractNum')):
        lv = a.find(q('w', 'lvl')); f = lv.find(q('w', 'numFmt')) if lv is not None else None; absf[a.get(q('w', 'abstractNumId'))] = f.get(q('w', 'val')) if f is not None else ''
    for n in nx.iter(q('w', 'num')):
        ab = n.find(q('w', 'abstractNumId')); num_bullet[n.get(q('w', 'numId'))] = absf.get(ab.get(q('w', 'val')), '') == 'bullet'

LBL = {'IT': ('ISTRUZIONI', 'Installazione e uso', 'Italiano'), 'EN': ('INSTRUCTIONS', 'Installation and use', 'English'), 'FR': ('INSTRUCTIONS', 'Installation et utilisation', 'Français'),
       'ES': ('INSTRUCCIONES', 'Instalación y uso', 'Español'), 'PT': ('INSTRUÇÕES', 'Instalação e utilização', 'Português'), 'DE': ('ANLEITUNG', 'Installation und Gebrauch', 'Deutsch')}
SMALT = {'IT': ('Smaltimento', 'Il prodotto non va smaltito con i rifiuti urbani. A fine vita va conferito presso i centri di raccolta dei rifiuti di apparecchiature elettriche ed elettroniche (RAEE), come previsto dalla Direttiva 2012/19/UE.', 'La dichiarazione di conformità CE di questo prodotto è un documento separato, scaricabile dalla scheda prodotto.'),
         'EN': ('Disposal', 'Do not dispose of this product with household waste. At end of life take it to a collection point for waste electrical and electronic equipment (WEEE), as required by Directive 2012/19/EU.', 'The EC declaration of conformity of this product is a separate document available from the product page.'),
         'FR': ('Élimination', 'Ce produit ne doit pas être jeté avec les déchets ménagers. En fin de vie, il doit être déposé dans un point de collecte des déchets d\'équipements électriques et électroniques (DEEE), conformément à la Directive 2012/19/UE.', 'La déclaration de conformité CE de ce produit est un document séparé, disponible sur la fiche produit.'),
         'ES': ('Eliminación', 'El producto no debe eliminarse con los residuos domésticos. Al final de su vida útil debe entregarse en un punto de recogida de residuos de aparatos eléctricos y electrónicos (RAEE), según la Directiva 2012/19/UE.', 'La declaración de conformidad CE de este producto es un documento aparte, disponible en la ficha del producto.'),
         'PT': ('Eliminação', 'O produto não deve ser eliminado com o lixo doméstico. No fim de vida deve ser entregue num ponto de recolha de resíduos de equipamentos elétricos e eletrónicos (REEE), conforme a Diretiva 2012/19/UE.', 'A declaração de conformidade CE deste produto é um documento separado, disponível na ficha do produto.')}
STOP = re.compile(r'dichiarazione di conformit|smaltimento|d[ée]claration de conformit|[ée]limination|declaraci[oó]n de conformidad|disposal|declaration of conformity|avvertenze sullo smaltimento', re.I)

def txt(p):
    out = []
    for e in p.iter():
        if e.tag == q('w', 't'): out.append(e.text or '')
        elif e.tag in (q('w', 'tab'), q('w', 'br')): out.append(' ')
    return re.sub(r'\s+', ' ', ''.join(out)).strip()

def runs_md(p):
    """testo con <b> per i tratti in grassetto"""
    out = []
    for r in p.iter(q('w', 'r')):
        t = ''.join((e.text or '') if e.tag == q('w', 't') else ' ' for e in r if e.tag in (q('w', 't'), q('w', 'tab'), q('w', 'br')))
        if not t: continue
        rp = r.find(q('w', 'rPr')); b = rp is not None and rp.find(q('w', 'b')) is not None and rp.find(q('w', 'b')).get(q('w', 'val')) not in ('0', 'false')
        t = escape(t); out.append('<b>%s</b>' % t if b else t)
    s = re.sub(r'\s+', ' ', ''.join(out).replace('</b><b>', '')).strip()
    return s

def blocks_json():
    res = []
    mk = lambda t, md=None, imgs=(), sz=0, bold=False, num=None, bul=False: dict(t=t, md=escape(t) if md is None else md, imgs=list(imgs), sz=sz, bold=bold, num=num, bul=bul)
    for sez in J.get('sezioni', []):
        if sez.get('titolo'): res.append(mk(sez['titolo'], sz=24, bold=True))
        for b_ in sez.get('blocchi', []):
            k_ = b_.get('t'); tx = (b_.get('testo') or '').strip()
            if k_ == 'p' and tx: res.append(mk(tx))
            elif k_ == 'bul' and tx: res.append(mk(tx, num='8', bul=True))
            elif k_ == 'step' and tx: res.append(mk(tx, num='9'))
            elif k_ == 'nota' and tx: res.append(mk(tx if re.match(r'(?i)^(nota|note|attenzione|avvertenza|warning|attention|aviso)\b', tx) else 'Nota: ' + tx))
            elif k_ == 'img':
                if b_.get('didascalia'): res.append(mk(b_['didascalia'], md='<b>%s</b>' % escape(b_['didascalia'])))
                res.append(mk('', imgs=[b_['file']]))
    return res

def blocks():
    if JSON_MODE: return blocks_json()
    res = []; started = False
    def walk(el, in_fb=False):
        for ch in el:
            if ch.tag == q('mc', 'Fallback'): continue
            if ch.tag == q('w', 'p'):
                yield ch
                for d in ch.iter(q('w', 'txbxContent')):  # testo dentro caselle di testo
                    for sub in walk(d): yield sub
            else: yield from walk(ch)
    seen = set()
    for p in walk(doc.find(q('w', 'body'))):
        if id(p) in seen: continue
        seen.add(id(p))
        t = txt(p); imgs = [rels.get(b.get(q('r', 'embed'))) for b in p.iter(q('a', 'blip'))]
        sz = [int(s.get(q('w', 'val'))) for s in p.iter(q('w', 'sz'))]; bold = bool(t) and all((r.find(q('w', 'rPr')) is not None and r.find(q('w', 'rPr')).find(q('w', 'b')) is not None) for r in p.iter(q('w', 'r')) if ''.join(x.text or '' for x in r.iter(q('w', 't'))).strip())
        npr = p.find('.//' + q('w', 'numPr')); nid = npr.find(q('w', 'numId')).get(q('w', 'val')) if npr is not None and npr.find(q('w', 'numId')) is not None else None
        res.append(dict(t=t, md=runs_md(p), imgs=[i for i in imgs if i], sz=max(sz) if sz else 0, bold=bold, num=nid, bul=num_bullet.get(nid, False) if nid else False))
    return res

def image_flow(target):
    try:
        _sw = dict(x.split('=', 1) for x in os.environ.get('IMGSWAP', '').split(';') if '=' in x)  # sostituzione foto del Word: media/imageN.ext=percorso
        if _sw.get(target) == 'SKIP': return None
        data = open(_sw[target], 'rb').read() if target in _sw else (open(target, 'rb').read() if JSON_MODE else z.read('word/' + target)); im = PI.open(io.BytesIO(data)); im.load()
    except Exception: return None
    if im.width < 60 or im.height < 40: return None
    if im.width / im.height > 5: return None
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = PI.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    else: im = im.convert('RGB')
    k = min(1, 1100 / max(im.size)); im = im.resize((int(im.width * k), int(im.height * k)))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86); buf.seek(0)
    # dimensione naturale a ~110 dpi, mai ingrandita; tetto 105x70 mm (schemi larghi: 130x70)
    wide = im.width / im.height > 1.5
    sq = .75 < im.width / im.height < 1.33
    mw, mh = (150 if wide else 70) * mm, (62 if wide else (42 if sq else 58)) * mm
    s = min(mw / im.width, mh / im.height, 72 / 110); w, h = im.width * s, im.height * s
    sm = im.resize((64, 64)).convert('RGB'); px = [p_ for p_ in sm.getdata() if sum(p_) < 720]
    logo = bool(px) and sum(1 for r_, g_, b_ in px if r_ > 170 and g_ < 100 and b_ < 100) / len(px) > .6
    f_ = Image(buf, width=w, height=h, hAlign='CENTER'); f_.isLogo = logo
    return f_

B = blocks()
# titolo = primo paragrafo grande in grassetto (>=28 half-points) oppure argomento
BRAND = re.compile(r'gettoniere-shop|tullio serci|mirrionis|info@|commerciale@|www\.|p\.? ?iva|\bpi\b|cagliari|selargius|pasteur', re.I)
_T0 = next((b['t'] for b in B if b['t'] and b['sz'] >= 28 and b['bold'] and not BRAND.search(b['t'])), '')
titolo = TITOLO_ARG or next((b['t'] for b in B if b['t'] and b['sz'] >= 28 and b['bold'] and not BRAND.search(b['t'])), '') or SKU
titolo = titolo.strip().capitalize() if titolo.isupper() else titolo
titolo = re.sub(r"\s*[-–:]?\s*(istruzioni|manuale|manuel|manual|instructions|instrucciones|notice)\s+(per|for|para|pour|de)\s+(l.?installazione|installation|instalaci[oó]n|l.?installation)[^.]*$", '', titolo, flags=re.I).strip(' -–:')
titolo = re.sub(r'(?<=\d)(v|w|vac|vcc)\b', lambda m: m.group(1).upper() if m.group(1) in ('v', 'w') else m.group(1).capitalize(), titolo)
_NOME = os.environ.get('PRODNAME', '').strip()
if _NOME and LANG == 'IT' and (len(titolo) < 8 or titolo == SKU or re.match(r"^(per )?(l.?installazione|istruzioni|manuale|instructions|installation)\b", titolo, re.I)):
    titolo = _NOME
body = []; i = 0; first_img_skipped = False; steps = 0; in_steps_num = None
class SecW(M_.Section):
    keepWithNext = 1
    def wrap(self, aw, ah):
        self.aw = aw; self.p = Paragraph(self.text, ParagraphStyle('sw', fontName='Helvetica-Bold', fontSize=12, leading=14, textColor=NAVY)); w, h = self.p.wrap(aw - 5 * mm, ah); self.h = max(h, 6.5 * mm) + 4.5 * mm; return aw, self.h
    def draw(self):
        c = self.canv; c.setFillColor(CYAN); c.rect(0, 2.2 * mm, 1.6 * mm, self.h - 4.4 * mm, stroke=0, fill=1); self.p.drawOn(c, 4.5 * mm, 2.2 * mm + (self.h - 4.4 * mm - self.p.height) / 2)
H2 = lambda t: SecW(t)
n = len(B); stopped = False
while i < n:
    b = B[i]; t = b['t']; i += 1
    if STOP.search(t) and len(t) < 90: break
    seen_h2 = any(isinstance(x, tuple) and x[0] == 'H2' for x in body)
    for tg in b['imgs']:
        f = image_flow(tg)
        if f and not seen_h2 and (f.drawWidth / f.drawHeight > 1.8 or f.isLogo): continue  # logo/intestazione del vecchio manuale
        if f: body.append(f); body.append(Spacer(1, 2 * mm))
    if not t:
        if not os.environ.get('CONTSTEPS'): steps = 0
        continue
    if not seen_h2 and BRAND.search(t): continue  # intestazione del vecchio manuale (indirizzo, sito, email)
    if _T0 and t.lower().rstrip(': ') == _T0.lower().rstrip(': ') or t.lower().rstrip(': ') in (titolo.lower().rstrip(': '),) or re.fullmatch(r'\W*(istruzioni|instructions|manuale)[^.]{0,40}', t, re.I) and b['bold']: continue
    is_head = b['bold'] and len(t) <= 80 and not t.endswith('.') and not b['num'] and (b['sz'] == 0 or b['sz'] >= 22 or t.isupper()) and (len(t.split()) <= 7 or t.isupper() and len(t.split()) <= 10)
    if is_head:
        nxt = ''
        small = b['sz'] and b['sz'] <= 24 and not t.isupper() and (len(t) < 40)
        if t[:1].islower() and body and isinstance(body[-1], tuple) and body[-1][0] in ('H2', 'H3'):
            body[-1] = (body[-1][0], body[-1][1] + ' ' + t.rstrip(':')); steps = 0; continue  # titolo di sezione spezzato in due paragrafi
        body.append(('H3', t.rstrip(':')) if (small and body) else ('H2', t.rstrip(':'))); steps = 0; continue
    if b['num']:
        if b['bul'] or re.match(r'(?i)^\s*(esempio|example|exemple|ejemplo|p\d\s*=)', t): body.append(('BUL', b['md'])); steps = 0  # gli esempi non sono passi numerati
        else: steps += 1; body.append(('STEP', steps, b['md']))
        continue
    steps = 0
    if re.match(r'^(nota|note|attenzione|avvertenza|warning|attention|aviso|nota importante)\b', t, re.I): body.append(('NOTE', b['md']))
    elif b['bold'] and len(t) > 25: body.append(('NOTE', b['md']))
    else: body.append(('P', b['md']))

body = [(x[:-1] + (re.sub(r'schema a pag\.? ?\d', 'schema riportato di seguito', re.sub(r'\s*\(\s*\)', '', x[-1])),)) if isinstance(x, tuple) and isinstance(x[-1], str) else x for x in body]
# --- composizione (MASTER INSTRUCTION: caselle dati, specifiche a sinistra + foto a destra, miniature in righe, titoli che vanno a capo)
LT = {'IT': ('ALIMENTAZIONE', 'USCITA', 'IMPOSTAZIONI DI DEFAULT', 'DIMENSIONI', 'Dato', 'Valore'), 'EN': ('POWER SUPPLY', 'OUTPUT', 'DEFAULT SETTINGS', 'DIMENSIONS', 'Item', 'Value'),
      'FR': ('ALIMENTATION', 'SORTIE', 'RÉGLAGES PAR DÉFAUT', 'DIMENSIONS', 'Donnée', 'Valeur'), 'ES': ('ALIMENTACIÓN', 'SALIDA', 'AJUSTES PREDETERMINADOS', 'DIMENSIONES', 'Dato', 'Valor')}.get(LANG)
PMAX = {'IT': 'POTENZA MAX', 'EN': 'MAX POWER', 'FR': 'PUISSANCE MAX', 'ES': 'POTENCIA MÁX'}.get(LANG, 'POTENZA MAX')
LT = LT or ('ALIMENTAZIONE', 'USCITA', 'IMPOSTAZIONI DI DEFAULT', 'DIMENSIONI', 'Dato', 'Valore')
story = [M_.title_box(escape(titolo), 'Cod. ' + escape(SKU), cw), Spacer(1, 3 * mm)]
_foto = J.get('foto_principale') if JSON_MODE and J.get('foto_principale') else os.path.join(os.environ.get('FOTODIR', ''), SKU + '.jpg')
_fimg = None
if os.path.exists(_foto):
    _pi = PI.open(_foto).convert('RGB'); _k = min(72 * mm / _pi.width, 72 * mm / _pi.height)
    _b = io.BytesIO(); _pi.save(_b, 'JPEG', quality=88); _b.seek(0)
    _fimg = Image(_b, width=_pi.width * _k, height=_pi.height * _k, hAlign='CENTER')
buf_b = []
def flush_bul():
    global buf_b
    if buf_b: story.append(bullets(buf_b)); story.append(Spacer(1, 2 * mm)); buf_b = []
def cap_ok(x): return isinstance(x, tuple) and x[0] in ('H2', 'H3', 'NOTE', 'P') and len(re.sub(r'<[^>]+>', '', x[1])) <= 90
def is_img(x): return isinstance(x, Image) and not getattr(x, 'isLogo', False)
def gallery(pairs):
    cols = 3 if len(pairs) >= 3 else 2; gw = cw / cols; rows = []
    for i0 in range(0, len(pairs), cols):
        cells = []
        for cap_, im_ in pairs[i0:i0 + cols]:
            k = min(1, (gw - 5 * mm) / im_.drawWidth, 46 * mm / im_.drawHeight); im_.drawWidth *= k; im_.drawHeight *= k; im_.hAlign = 'CENTER'
            cells.append([Paragraph('<b>%s</b>' % re.sub(r'</?b>', '', cap_[1]), ParagraphStyle('gc', parent=ST['small'], fontSize=8, leading=10)) if cap_ else Spacer(1, 1), Spacer(1, 1 * mm), im_])
        cells += [''] * (cols - len(cells)); rows.append(cells)
    t = Table(rows, colWidths=[gw] * cols); t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 3 * mm), ('BOTTOMPADDING', (0, 0), (-1, -1), 3 * mm)]))
    return t
def raggruppa(items):
    out = []; i = 0; n_ = len(items)
    while i < n_:
        j = i; pairs = []
        while j < n_:
            if is_img(items[j]) and items[j].drawWidth / items[j].drawHeight <= 1.5: pairs.append((None, items[j])); j += 1
            elif cap_ok(items[j]) and j + 1 < n_ and is_img(items[j + 1]) and items[j + 1].drawWidth / items[j + 1].drawHeight <= 1.5: pairs.append((items[j], items[j + 1])); j += 2
            else: break
        if len(pairs) >= 2: out.append(('GAL', pairs)); i = j
        else: out.append(items[i]); i += 1
    return out
class NewPage(CondPageBreak):  # nuova pagina, ma niente pagina vuota se siamo già in cima
    def __init__(self): CondPageBreak.__init__(self, 1)
    def wrap(self, aw, ah):
        fr = getattr(self, '_frame', None); full = getattr(fr, '_height', None) or 700
        self.height = full - 30
        return CondPageBreak.wrap(self, aw, ah)
_STEPRX = re.compile(r'(?i)^\s*((step|paso|[eé]tape|schritt)\s*\d|impostazione dei parametri)')
def render(items):
    items = raggruppa([x for x in items if not isinstance(x, Spacer)]); k_ = 0; sec = [None]
    def close_sec():  # una sezione breve (solo testo) non si spezza tra due pagine: se non ci sta, passa intera alla successiva
        flush_bul()
        if sec[0] is not None:
            seg = story[sec[0]:]
            if len(seg) > 2 and len(seg) <= 16 and not any(isinstance(f, (Image, KeepTogether)) for f in seg): story[sec[0]:] = [KeepTogether(seg)]
            sec[0] = None
    while k_ < len(items):
        it = items[k_]; k_ += 1
        if isinstance(it, Image): flush_bul(); it.hAlign = 'CENTER'; story.extend([it, Spacer(1, 2 * mm)]); continue
        k = it[0]
        if k != 'BUL': flush_bul()
        if k == 'GAL': story.extend([gallery(it[1]), Spacer(1, 2 * mm)])
        elif k in ('H2', 'H3'):
            if k == 'H2':
                close_sec()
                if (_STEPRX.match(plain(it[1])) or plain(it[1]) in NEWPAGE_T) and len(story) > 0: story.append(NewPage())  # ogni STEP inizia su una pagina nuova
            head = [Spacer(1, 2 * mm), H2(it[1])] if k == 'H2' else [Paragraph(it[1], ParagraphStyle('h3k', parent=ST['h3'], keepWithNext=1))]
            nxt = items[k_] if k_ < len(items) else None
            if isinstance(nxt, Image) or (isinstance(nxt, tuple) and nxt[0] == 'GAL'):  # il titolo non resta mai solo in fondo alla pagina
                k_ += 1; story.append(KeepTogether(head + ([nxt, Spacer(1, 2 * mm)] if isinstance(nxt, Image) else [gallery(nxt[1]), Spacer(1, 2 * mm)])))
            else:
                if k == 'H2': sec[0] = len(story)
                story.extend(head)
        elif k in ('NOTE', 'P') and cap_ok(it) and k_ < len(items) and isinstance(items[k_], Image):  # la frase che introduce una figura resta con la figura
            fl = callout([Paragraph(it[1], ST['small'])], cw, CYAN, M_.PALE) if k == 'NOTE' else Paragraph(it[1], ST['body'])
            story.append(KeepTogether([fl, Spacer(1, 1.5 * mm), items[k_], Spacer(1, 2 * mm)])); k_ += 1
        elif k == 'P': story.append(Paragraph(it[1], ST['body'])); story.append(Spacer(1, 1.5 * mm))
        elif k == 'BUL': buf_b.append(it[1])
        elif k == 'STEP': story.append(Step(it[1], it[2]))
        elif k == 'NOTE': story.extend([callout([Paragraph(it[1], ST['small'])], cw, CYAN, M_.PALE), Spacer(1, 2 * mm)])
    close_sec()
_SPEC = re.compile(r'sp[eé]cific|technical|caract[eé]r|caratter|^\s*(il prodotto|the product|le produit|el producto)\s*$|dati tecnici|donn[eé]es tech|datos t[eé]c', re.I)
SPX = None
NEWPAGE_T = set(); SHORT = {}
if JSON_MODE:
    NEWPAGE_T = {x['titolo'].rstrip(':') for x in J.get('sezioni', []) if x.get('nuova_pagina') and x.get('titolo')}
    for r_ in J.get('specifiche', {}).get('righe', []):
        if len(r_) > 2 and r_[2]: SHORT[r_[0]] = r_[2]
if JSON_MODE and J.get('specifiche'): SPX = {'intro': J['specifiche'].get('intro'), 'rows': [r_[:2] for r_ in J['specifiche'].get('righe', [])]}
_si = next((j for j, x in enumerate(body) if isinstance(x, tuple) and x[0] in ('H2', 'H3') and _SPEC.search(re.sub(r'<[^>]+>', '', x[1]).strip())), None)
plain = lambda t_: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t_)).strip()
if _si is not None:
    _se = next((j for j in range(_si + 1, len(body)) if isinstance(body[j], tuple) and body[j][0] in ('H2', 'H3')), len(body))
    sp_items = [x for x in body[_si + 1:_se] if isinstance(x, tuple)]; head_i = (_si, _se); stitle = body[_si][1]
elif SPX is not None or os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'specifiche-extra', '%s_%s.json' % (SKU, LANG))):  # specifiche fornite a parte (dal sito/dall'utente)
    SPX = SPX or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'specifiche-extra', '%s_%s.json' % (SKU, LANG)), encoding='utf-8'))
    sp_items = []; head_i = (0, 0); stitle = {'IT': 'SPECIFICHE TECNICHE', 'EN': 'TECHNICAL SPECIFICATIONS', 'FR': 'SPÉCIFICATIONS TECHNIQUES', 'ES': 'ESPECIFICACIONES TÉCNICAS'}.get(LANG, 'SPECIFICHE TECNICHE')
else:  # nessuna sezione "specifiche": a sinistra il testo introduttivo prima del primo titolo
    _se = next((j for j, x in enumerate(body) if isinstance(x, tuple) and x[0] in ('H2', 'H3')), 0)
    sp_items = [x for x in body[:_se] if isinstance(x, tuple)]; head_i = (0, _se); stitle = ''
# righe dato/valore: "Etichetta: valore"; le righe senza due punti si accodano alla precedente; la confezione resta fuori dalla tabella
rows_ = [list(r) for r in SPX['rows']] if SPX else []; conf = []; extra = []; intro_x = SPX.get('intro') if SPX else None
ROWS_OK = _si is not None or (not SPX and sum(1 for x in sp_items if x[0] in ('BUL', 'P') and re.match(r'^[^:]{2,60}:\s*\S', plain(x[-1]))) >= 2)
for x in sp_items:
    t_ = plain(x[-1]); m_ = re.match(r'^([^:]{2,60}):\s*(.*)$', t_) if x[0] in ('BUL', 'P') else None
    if m_ and re.match(r'(?i)contenuto|content|contenu|contenido', m_.group(1)): conf.append(x[1]); continue
    if m_ and ROWS_OK: rows_.append([m_.group(1).strip(), m_.group(2).strip()])
    elif ROWS_OK and rows_ and x[0] in ('P', 'BUL') and (not rows_[-1][1] or t_.startswith('€')): rows_[-1][1] = (rows_[-1][1] + ' ' + t_).strip()
    else: extra.append(x)
_xf = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'specifiche-extra', '%s_%s.json' % (SKU, LANG))
if _si is not None and os.path.exists(_xf):  # specifiche del sito da UNIRE a quelle del Word ("unisci": true)
    _xj = json.load(open(_xf, encoding='utf-8'))
    if _xj.get('unisci'):
        rows_ += [list(r) for r in _xj['rows']]; intro_x = intro_x or _xj.get('intro'); _TOV = _xj.get('tile_override', {})
        for _lk, _lv in _xj.get('override', {}).items():  # sostituisce il valore delle righe del Word la cui etichetta corrisponde
            for _r in rows_:
                if re.search(_lk, _r[0], re.I): _r[1] = _lv
if JSON_MODE and J.get('specifiche', {}).get('confezione'): conf = ['<b>%s</b>: %s' % ({'IT': 'CONTENUTO DELLA CONFEZIONE', 'EN': 'PACKAGE CONTENTS', 'FR': 'CONTENU DE L\'EMBALLAGE', 'ES': 'CONTENIDO DEL EMBALAJE'}.get(LANG, 'CONTENUTO DELLA CONFEZIONE'), escape(J['specifiche']['confezione']))]
def val_di(rx):
    for a_, v_ in rows_:
        if re.search(rx, a_, re.I): return v_
    return None
_tl = [(LT[0], val_di(r'alimentaz|supply|alimentation|alimentaci')), (LT[1], val_di(r'uscita|output|sortie|salida')) if val_di(r'uscita|output|sortie|salida') else (PMAX, val_di(r'^(?!.*(alimentaz|supply|alimentation|alimentaci)).*(potenza|power|puissance|potencia)')), (LT[2], val_di(r'default|predefinit|predetermin|d[ée]faut')), (LT[3], val_di(r'dimension'))]
_lab2val = {v_: SHORT[a_] for a_, v_ in rows_ if a_ in SHORT}
_tl = [(a_, (_lab2val.get(v_) or re.split(r'\s*\(', v_.replace('&amp;', '&'))[0][:44]).replace('€', '€&nbsp;'), '') for a_, v_ in _tl if v_]
for _k, _v in globals().get('_TOV', {}).items():
    if int(_k) < len(_tl): _tl[int(_k)] = (_tl[int(_k)][0], _v, '')
if len(_tl) >= 3: story += [M_.tiles(_tl, cw), Spacer(1, 3 * mm)]
left = []
if rows_:
    _tb = [[LT[4], LT[5]]] + rows_; _st = ParagraphStyle('tb', parent=ST['small'], fontSize=8.5, leading=10.5)
    _lw = cw * .58 if _fimg is not None else cw
    _cells = [[Paragraph(('<b>%s</b>' if (i_ == 0 or j_ == 0) else '%s') % c_.replace('€', '€&nbsp;'), _st) for j_, c_ in enumerate(r_)] for i_, r_ in enumerate(_tb)]
    _tt = Table(_cells, colWidths=[_lw * .38, _lw * .62 - 3 * mm]); _tt.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), PALE), ('LINEBELOW', (0, 0), (-1, -1), .4, LINE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 2.5 * mm), ('TOPPADDING', (0, 0), (-1, -1), 1.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6)]))
    left = [_tt]
_keep = story; story = []; render(extra); left += story; story = _keep
if intro_x: left += [Spacer(1, 1.5 * mm), Paragraph(intro_x.replace('€', '€&nbsp;'), ST['small'])]
if conf: left += [Spacer(1, 1.5 * mm), Paragraph(conf[0], ST['small'])]
if _fimg is not None and left:
    story.append(M_.Section(stitle or {'IT': 'IL PRODOTTO', 'EN': 'THE PRODUCT', 'FR': 'LE PRODUIT', 'ES': 'EL PRODUCTO'}.get(LANG, 'IL PRODOTTO')))
    _lw = cw * .58; _rw = cw - _lw; _k2 = min((_rw - 3 * mm) / _fimg.drawWidth, 1.0); _fimg.drawWidth *= _k2; _fimg.drawHeight *= _k2
    _t2 = Table([[left, _fimg]], colWidths=[_lw, _rw]); _t2.setStyle(TableStyle([('VALIGN', (0, 0), (0, 0), 'TOP'), ('VALIGN', (1, 0), (1, 0), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
    story += [_t2, Spacer(1, 3 * mm)]
else:
    if _fimg is not None: _fimg.drawWidth *= .8; _fimg.drawHeight *= .8; story += [_fimg, Spacer(1, 3 * mm)]
    if left: story += [M_.Section(stitle)] * bool(stitle) + left + [Spacer(1, 2 * mm)]
rest = body[:head_i[0]] + body[head_i[1]:]
# la foto del Word prima del primo titolo duplica quella del prodotto
if _fimg is not None and _si is None and not JSON_MODE: rest = [x for x in rest if not (isinstance(x, Image) and x.drawWidth / x.drawHeight < 1.5 and rest.index(x) < 3)]
render(rest)
# chiusura: avvertenze standard + pittogrammi + smaltimento
sm = SMALT.get(LANG, SMALT['IT'])
rows = []
try:
    raee = Image(os.path.join(IMGCE, 'raee.png'), width=17 * mm, height=17 * mm)
    t = Table([[raee, [Paragraph('<b>%s.</b> %s' % (sm[0], sm[1]), ST['small'])]]], colWidths=[22 * mm, cw - 22 * mm]); t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    rows = [t, Spacer(1, 1 * mm), Paragraph(sm[2], ST['grey'])]
except Exception: rows = [Paragraph('<b>%s.</b> %s' % (sm[0], sm[1]), ST['small'])]
story += [Spacer(1, 3 * mm), KeepTogether([Section(sm[0]) ] + rows)]

DOCQR = {'IT': ('Documenti online', 'Inquadrate il codice per consultare e scaricare il manuale aggiornato e la dichiarazione di conformità CE di questo prodotto.'),
         'EN': ('Documents online', 'Scan the code to read and download the latest manual and the EC declaration of conformity of this product.'),
         'FR': ('Documents en ligne', 'Scannez le code pour consulter et télécharger le manuel à jour et la déclaration de conformité CE de ce produit.'),
         'ES': ('Documentos en línea', 'Escanee el código para consultar y descargar el manual actualizado y la declaración de conformidad CE de este producto.'),
         'PT': ('Documentos online', 'Leia o código para consultar e descarregar o manual atualizado e a declaração de conformidade CE deste produto.')}
from reportlab.graphics.barcode import qr as _qr
from reportlab.graphics.shapes import Drawing
_url = 'https://doc.gettoniere.shop/%s/' % SKU + ('' if LANG == 'IT' else '?lang=' + LANG.lower())
REVN = os.environ.get('REVN', '1')
_w = _qr.QrCodeWidget(_url); _b = _w.getBounds(); _bw, _bh = _b[2] - _b[0], _b[3] - _b[1]
_d = Drawing(24 * mm, 24 * mm, transform=[24 * mm / _bw, 0, 0, 24 * mm / _bh, 0, 0]); _d.add(_w)
dq = DOCQR.get(LANG, DOCQR['IT'])
_t = Table([[_d, [Paragraph('<b>%s</b>' % dq[0], ST['small']), Paragraph(dq[1], ST['small']), Paragraph(_url.replace('https://', ''), ST['grey'])]]], colWidths=[29 * mm, cw - 29 * mm])
_t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
story += [Spacer(1, 3 * mm), KeepTogether([Section(dq[0]), _t])]

lab = LBL.get(LANG, LBL['IT']); FOOT1 = 'www.gettoniere-shop.it - PAYSOLUTION S.R.L.S. - P.Iva 04206000921'; FOOT2 = 'Via Pasteur 19 - 09047 Selargius (CA) - Italia - 3400069549 - commerciale@gettoniere-shop.it'
MARCHIO = 'Gettoniere-Shop di Tullio Serci srl - prodotto e distribuito da PaySolution srls'
HT = {'IT': ('ISTRUZIONI PER', "L'INSTALLAZIONE E L'USO"), 'EN': ('INSTRUCTIONS FOR', 'INSTALLATION AND USE'), 'FR': ('INSTRUCTIONS POUR', "L'INSTALLATION ET L'UTILISATION"), 'ES': ('INSTRUCCIONES PARA', 'LA INSTALACIÓN Y EL USO')}.get(LANG, ('ISTRUZIONI PER', "L'INSTALLAZIONE E L'USO"))
def header(c, d):
    c.drawImage(M_.LOGO, MG, H - 22.5 * mm, width=62 * mm, height=10.5 * mm, mask='auto', preserveAspectRatio=True)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 15); c.drawRightString(W - MG, H - 16 * mm, HT[0]); c.drawRightString(W - MG, H - 22.5 * mm, HT[1])
    c.setFillColor(GREY); c.setFont('Helvetica', 8.5); c.drawRightString(W - MG, H - 29.5 * mm, 'Rev. %s - %s - %s' % (REVN, os.environ.get('DATAREV', '18/11/2026'), lab[2]))
    c.setStrokeColor(NAVY); c.setLineWidth(.8); c.line(MG, H - 36 * mm, W - MG, H - 36 * mm)
def footer(c, d, nn):
    c.setStrokeColor(CYAN); c.setLineWidth(.5); c.line(MG, 16 * mm, W - MG, 16 * mm)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 8); c.drawCentredString(W / 2, 11.5 * mm, FOOT1)
    c.setFillColor(GREY); c.setFont('Helvetica', 8); c.drawCentredString(W / 2, 7 * mm, FOOT2)
    c.setFont('Helvetica', 6.5); c.drawString(MG, 3 * mm, MARCHIO); c.drawRightString(W - MG, 3 * mm, '%s - %s rev. %s - pag. %s/%s' % (SKU, lab[0].capitalize(), REVN, d.page, nn))
M_.build(OUTF, story, header, footer)
print('ok', OUTF)
