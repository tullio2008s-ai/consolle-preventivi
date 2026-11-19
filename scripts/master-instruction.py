#!/usr/bin/env python3
"""MASTER INSTRUCTION (bozza): foglio istruzioni di riferimento per tutti i prodotti + regole di compilazione.
Esempio: BGMLAV4000 (gettoniera per lavatrice domestica). Fabbricante: PaySolution S.R.L.S.; marchio Gettoniere-Shop di Tullio Serci srl.
Uso: python3 scripts/master-instruction.py <cartella_uscita> <cartella_immagini>
Immagini attese: pittogrammi.jpg (ombrello/sole/tensione/acqua/collegamenti), raee.png (cassonetto barrato).
"""
import os, sys, importlib.util
OUT, IMG = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('mod', os.path.join(HERE, 'modelli-documenti.py')); sys.argv = [sys.argv[0], OUT, IMG]
M_ = importlib.util.module_from_spec(spec); spec.loader.exec_module(M_)
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
NAVY, GREY, INK, PALE, LINE, ORANGE, CYAN, W, H, MG, ST, Section = M_.NAVY, M_.GREY, M_.INK, M_.PALE, M_.LINE, M_.ORANGE, M_.CYAN, M_.W, M_.H, M_.M, M_.ST, M_.Section
Step, bullets, callout, title_box, tiles, Placeholder, build = M_.Step, M_.bullets, M_.callout, M_.title_box, M_.tiles, M_.Placeholder, M_.build
cw = W - 2 * MG
REV, DATA = 'Rev. 2', '18/11/2026'
FOOT1 = 'www.gettoniere-shop.it - PAYSOLUTION S.R.L.S. - P.Iva 04206000921'
FOOT2 = 'Via Pasteur 19 - 09047 Selargius (CA) - Italia - 3400069549 - commerciale@gettoniere-shop.it'
MARCHIO = 'Gettoniere-Shop di Tullio Serci srl - prodotto e distribuito da PaySolution srls'
B, S_, G = ST['body'], ST['small'], ST['grey']
TODO = '<font color="#b45309"><b>[DA COMPLETARE]</b></font>'
tbl_base = [('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 8), ('TEXTCOLOR', (0, 0), (-1, 0), GREY), ('BACKGROUND', (0, 0), (-1, 0), PALE), ('FONT', (0, 1), (-1, -1), 'Helvetica', 8.8),
            ('TEXTCOLOR', (0, 1), (-1, -1), INK), ('LINEBELOW', (0, 0), (-1, -1), .4, LINE), ('LEFTPADDING', (0, 0), (-1, -1), 2.5 * mm), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 1.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6)]


def P(t, st=None): return Paragraph(t, st or S_)


def tabella(rows, widths, bold_first=True):
    t = Table([[P(c, ParagraphStyle('c', parent=S_, fontName='Helvetica-Bold' if (i == 0) else 'Helvetica', textColor=GREY if i == 0 else INK)) if isinstance(c, str) else c for c in r] for i, r in enumerate(rows)], colWidths=widths)
    st = list(tbl_base)
    if bold_first: st.append(('FONT', (0, 1), (0, -1), 'Helvetica-Bold', 8.8)); st.append(('TEXTCOLOR', (0, 1), (0, -1), NAVY))
    t.setStyle(TableStyle(st)); return t


# ───────────── intestazione/piè di pagina ─────────────
def header_istr(c, d):
    c.drawImage(M_.LOGO, MG, H - 22.5 * mm, width=62 * mm, height=10.5 * mm, mask='auto', preserveAspectRatio=True)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 15); c.drawRightString(W - MG, H - 16 * mm, "ISTRUZIONI PER"); c.drawRightString(W - MG, H - 22.5 * mm, "L'INSTALLAZIONE E L'USO")
    c.setFillColor(GREY); c.setFont('Helvetica', 8.5); c.drawRightString(W - MG, H - 29.5 * mm, '%s - %s - Italiano' % (REV, DATA))
    c.setStrokeColor(NAVY); c.setLineWidth(.8); c.line(MG, H - 36 * mm, W - MG, H - 36 * mm)
    c.setFillColor(ORANGE); c.roundRect(W / 2 - 24 * mm, H - 12 * mm, 48 * mm, 5 * mm, 1 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 6.5); c.drawCentredString(W / 2, H - 10.4 * mm, 'BOZZA - MASTER INSTRUCTION')


def footer_istr(c, d, n):
    c.setStrokeColor(CYAN); c.setLineWidth(.5); c.line(MG, 16 * mm, W - MG, 16 * mm)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 8); c.drawCentredString(W / 2, 11.5 * mm, FOOT1)
    c.setFillColor(GREY); c.setFont('Helvetica', 8); c.drawCentredString(W / 2, 7 * mm, FOOT2)
    c.setFont('Helvetica', 6.5); c.drawString(MG, 3 * mm, MARCHIO); c.drawRightString(W - MG, 3 * mm, 'BGMLAV4000 - Istruzioni %s - pag. %d/%d' % (REV.lower(), d.page, n))


# ───────────── MASTER ─────────────
from reportlab.platypus import Flowable
from reportlab.lib.utils import ImageReader
from reportlab.graphics.barcode import qr as _qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
FIG = os.path.join(IMG, 'bgmlav4000')
VIDEO = 'https://youtu.be/opO434zui3w'


class PicFit(Flowable):
    def __init__(self, name, bw, bh):
        super().__init__(); self.path = os.path.join(FIG, name); iw, ih = ImageReader(self.path).getSize(); k = min(bw * mm / iw, bh * mm / ih)
        self.bw, self.bh, self.w, self.h = bw * mm, bh * mm, iw * k, ih * k
    def wrap(self, aw, ah): return self.bw, self.bh
    def draw(self): self.canv.drawImage(self.path, (self.bw - self.w) / 2, (self.bh - self.h) / 2, self.w, self.h, mask='auto')


class Pic(Flowable):
    """Immagine a larghezza fissa, con eventuali rettangoli bianchi di mascheratura (coordinate in pixel dell'originale)."""
    def __init__(self, name, wmm, mask=()):
        super().__init__(); self.path = os.path.join(FIG, name); iw, ih = ImageReader(self.path).getSize(); self.iw, self.ih = iw, ih
        self.w = wmm * mm; self.h = self.w * ih / iw; self.mask = mask
    def wrap(self, aw, ah): return self.w, self.h
    def draw(self):
        c = self.canv; c.drawImage(self.path, 0, 0, self.w, self.h, mask='auto'); k = self.w / self.iw
        c.setFillColor(colors.white)
        for x0, y0, x1, y1 in self.mask: c.rect(x0 * k, self.h - y1 * k, (x1 - x0) * k, (y1 - y0) * k, stroke=0, fill=1)
        c.setStrokeColor(LINE); c.setLineWidth(.4); c.rect(0, 0, self.w, self.h, stroke=1, fill=0)


def fig(name, wmm, cap, mask=()):
    t = Table([[Pic(name, wmm, mask)], [P(cap, ParagraphStyle('cap', parent=S_, fontSize=7.2, leading=9, textColor=GREY, fontName='Helvetica-Oblique'))]], colWidths=[wmm * mm])
    t.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 1), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)])); return t


def riga(cells, widths, valign='TOP'):
    t = Table([cells], colWidths=widths); t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), valign), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 2.5 * mm), ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)])); return t


URL_DOC = 'https://doc.gettoniere.shop/BGMLAV4000/'   # pagina permanente del prodotto: manuale e dichiarazione CE (consultabili e scaricabili)


def qrcode(url, size_mm):
    w = _qr.QrCodeWidget(url); b = w.getBounds(); bw, bh = b[2] - b[0], b[3] - b[1]; d = Drawing(size_mm * mm, size_mm * mm, transform=[size_mm * mm / bw, 0, 0, size_mm * mm / bh, 0, 0]); d.add(w); return d


def master():
    s = []
    RED, REDBG = colors.Color(.8, .1, .1), colors.Color(1, .95, .95)
    s += [title_box('Gettoniera per lavatrice domestica', 'Cod. BGMLAV4000', cw), Spacer(1, 3 * mm)]
    s += [tiles([('ALIMENTAZIONE', '230V', 'dalla rete'), ('POTENZA LAVATRICE', 'max 1900 W', '8 A - non superare'), ('IMPOSTAZIONI DI DEFAULT', '0,50 €&nbsp; / 15 minuti', 'prezzo / tempo'), ('USO', '1 lavatrice', 'domestica')], cw), Spacer(1, 3 * mm)]
    # specifiche + figura 1 (prodotto)
    spec = tabella([['Dato', 'Valore'], ['Alimentazione', '230V'], ['Potenza massima della lavatrice', '1900 W (8 A)'], ['Accettatore di monete', 'multimoneta, mod. DG600F, euro'], ['Display', '4 cifre'], ['Default', '0,50 €&nbsp; / 15 minuti'], ['Dimensioni e peso', TODO], ['Temperatura di esercizio', TODO]], [29 * mm, cw - 109 * mm - 29 * mm - 2.5 * mm])
    s += [Section('SPECIFICHE TECNICHE'),
          riga([fig('image2.png', 106, 'Figura 1 - Fronte e retro della gettoniera: il pulsante rosso ferma la lavatrice e azzera il tempo; la vite sul retro si svita per programmare.'), spec], [109 * mm, cw - 109 * mm]), Spacer(1, 1 * mm),
          P('<b>Nella confezione:</b> gettoniera con contenitore portamonete e chiave · scatola in resina con i morsetti Mammuth · istruzioni.', S_), Spacer(1, 3 * mm)]
    pic = Image(os.path.join(IMG, 'pittogrammi.jpg'), width=50 * mm, height=50 * mm * 124 / 417)
    av = [P('<b>PERICOLO - TENSIONE ELETTRICA 230V</b>', B), Spacer(1, 1.2 * mm),
          P('<b>Montaggio, collegamento elettrico e programmazione sono riservati all’installatore qualificato</b> (D.M. 37/2008). Durante la programmazione la scheda è in tensione: non toccate le parti metalliche e i collegamenti.', S_), Spacer(1, 1 * mm),
          P('Prima di eseguire i collegamenti <b>scollegate la gettoniera e la lavatrice dalla corrente</b>. L’impianto deve avere interruttore differenziale, protezione magnetotermica adeguata e messa a terra efficiente: il cavo di terra (giallo/verde) non va mai interrotto.', S_), Spacer(1, 1 * mm),
          P('Usate la gettoniera <b>solo al chiuso</b>, al riparo da pioggia, acqua, liquidi, agenti chimici e luce diretta del sole. <b>Non usate acqua per spegnere un incendio.</b>', S_)]
    box = Table([[av, pic]], colWidths=[cw - 4 * mm - 54 * mm, 52 * mm]); box.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 2 * mm)]))
    s += [Section('AVVERTENZE'), callout(box, cw, RED, REDBG), Spacer(1, 2 * mm),
          P('<b>Uso corretto.</b> La gettoniera comanda <b>una sola lavatrice domestica</b>, per il tempo e al prezzo programmati. Non usatela per altri apparecchi.', B), Spacer(1, 3 * mm)]
    s += [Section('MONTAGGIO'),
          bullets(['Posizionate la gettoniera vicino alla lavatrice, <b>sopra una mensola</b>, e fissatela alla base con del biadesivo. <b>Non montatela sulla lavatrice</b>: le vibrazioni la danneggiano.',
                   'Lasciate libere le feritoie di aerazione sul fianco, non appoggiate capi sopra la gettoniera e garantite una buona ventilazione dell’ambiente.']), Spacer(1, 3 * mm)]
    s += [PageBreak()]
    # collegamento elettrico
    s += [Section('COLLEGAMENTO ELETTRICO'),
          riga([fig('image6.JPG', 70, 'Figura 2 - La targhetta con la potenza si trova all’interno dell’oblò della lavatrice (nell’esempio: 1600 W).'),
                [callout([P('<b>Prima di collegare controllate la potenza della lavatrice.</b>', S_)], cw - 73 * mm, ORANGE), Spacer(1, 2 * mm),
                 P('Aprite l’oblò e cercate la targhetta con i dati della macchina (Figura 2). <b>La potenza non deve superare 1900 W (8 A).</b>', B),
                 P('Con potenze superiori non usate questo collegamento: contattate l’assistenza.', B)]], [73 * mm, cw - 73 * mm]), Spacer(1, 2 * mm)]
    th = [('image7.png', '1'), ('image8.png', '2'), ('image9.png', '3'), ('image10.png', '4'), ('image11.png', '5')]
    thumbs = Table([[PicFit(n, 33, 24) for n, _ in th], [P('<b>%s</b>' % k, ParagraphStyle('k', parent=S_, alignment=1)) for _, k in th]], colWidths=[34.8 * mm] * 5)
    thumbs.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 1), ('BOTTOMPADDING', (0, 0), (-1, -1), 1), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
    s += [P('Collegamento standard (Figura 3)', ST['h3']), thumbs, Spacer(1, 1 * mm),
          Step(1, 'Scollegate la lavatrice dalla corrente e <b>tagliate la spina</b> del suo cavo.'),
          Step(2, 'Il cavo della lavatrice va collegato alla gettoniera dentro la scatola in resina, sull’ingresso con l’etichetta “Collegate qui il cavo della lavatrice”.'),
          Step(3, 'Spelate i fili del cavo: troverete blu, giallo/verde e marrone.'),
          Step(4, 'Collegate i fili ai morsetti Mammuth della scatola, abbinando i colori. <b>Il cavo di terra (giallo/verde) deve restare collegato e continuo.</b> Controllate che i cavi siano integri e i morsetti ben stretti.'),
          Step(5, 'Chiudete la scatola e ricollegate la corrente solo a collegamenti ultimati.'), Spacer(1, 3 * mm)]
    alt = riga([fig('image12.png', 80, 'Figura 4 - Collegamento senza taglio della spina: la spina della lavatrice entra in una presa volante sul cavo della gettoniera; spina e presa si proteggono in una scatola.', mask=[(222, 238, 282, 258)]),
                [P('Collegamento alternativo (senza tagliare la spina)', ST['h3']),
                 P('Se non volete tagliare la spina, realizzate il collegamento di Figura 4:', B),
                 bullets(['la <b>spina della gettoniera</b> va alla presa a muro da 230V;', 'la <b>spina della lavatrice</b> si inserisce nella presa volante collegata alla gettoniera;', 'spina e presa volante vanno racchiuse nella scatola di protezione, che si richiude con le viti.'])]], [83 * mm, cw - 83 * mm])
    s += [alt, Spacer(1, 3 * mm)]
    # funzionamento
    qrb = riga([qrcode(VIDEO, 22), [P('<b>Video istruzioni</b>', B), P('Inquadrate il codice per vedere come si cambiano tempo e prezzo.', S_), P(VIDEO.replace('https://', ''), G)]], [27 * mm, 40 * mm])
    s += [Section('FUNZIONAMENTO'),
          riga([bullets(['Collegate la gettoniera alla corrente: è pronta con le impostazioni di default, <b>0,50 €&nbsp; per 15 minuti</b>.', 'Inserite le monete: raggiunto il prezzo impostato la gettoniera alimenta la lavatrice per il tempo acquistato.',
                         'Il <b>pulsante rosso</b> sul fronte ferma la lavatrice e <b>azzera il tempo</b>.', 'Prezzo e tempo si cambiano dalla scheda (vedi PROGRAMMAZIONE).']), qrb], [cw - 72 * mm, 72 * mm]), Spacer(1, 2 * mm),
          KeepTogether([P('Svuotamento e pulizia', ST['h3']),
          bullets(['Svuotate periodicamente il contenitore portamonete: girate la chiave ed estraetelo.', 'Pulite con un panno asciutto, <b>sempre a gettoniera scollegata dalla corrente</b>. Non usate acqua o detergenti.'])]), Spacer(1, 2 * mm),
          KeepTogether([P('Problemi e soluzioni', ST['h3']), tabella([['Problema', 'Verifica'],
              ['Il display non si accende', 'Controllate che la spina sia inserita e che l’impianto sia in tensione (differenziale e magnetotermico): è un controllo per l’installatore.'],
              ['Ho inserito le monete ma la lavatrice non parte', 'Il credito deve raggiungere il prezzo impostato (P3). Se avete impostato un ritardo (P6) attendete fino a 30 secondi. Controllate i collegamenti nella scatola in resina.'],
              ['Il tempo o il prezzo non sono quelli attesi', 'Verificate i parametri P1, P2, P3 e P7 (vedi PROGRAMMAZIONE).'],
              ['Le monete non vengono riconosciute', 'Non toccate mai i tasti “A” e “B” dell’accettatore di monete: contattate l’assistenza.']], [52 * mm, cw - 52 * mm])]), Spacer(1, 4 * mm)]
    # programmazione
    s += [Section('PROGRAMMAZIONE'),
          callout([P('<b>ATTENZIONE - SCHEDA IN TENSIONE.</b> Operazione riservata all’installatore qualificato: durante la programmazione la scheda è alimentata. <b>Non toccate mai i tasti “A” e “B”</b> dell’accettatore di monete (Figura 6).', S_)], cw, RED, REDBG), Spacer(1, 2 * mm),
          P('Accesso alla scheda', ST['h3']),
          Step(1, 'Spegnete e scollegate la gettoniera dalla corrente.'), Step(2, 'Svitate la vite sul retro, come indicato in Figura 1.'), Step(3, 'Girate la chiave e rimuovete il contenitore portamonete.'),
          Step(4, 'Sfilate il blocco superiore, che supporta il display e l’accettatore di monete: sulla scheda trovate i 4 tasti neri <b>SET</b>, <b>-</b>, <b>+</b> e <b>CLR</b> (Figura 5).'),
          Step(5, 'Ricollegate la gettoniera alla corrente e programmate. Al termine scollegatela di nuovo e rimontate blocco superiore, contenitore portamonete e vite.'), Spacer(1, 2 * mm),
          riga([fig('image4.png', 76, 'Figura 5 - I 4 tasti della scheda: SET, -, +, CLR.'), fig('image5.png', 76, 'Figura 6 - Non toccate mai i tasti A e B dell’accettatore di monete.')], [88 * mm, 88 * mm]), Spacer(1, 2 * mm)]
    par = tabella([['Par.', 'Funzione', 'Valori', 'Default'],
                   ['P1', 'Secondi di funzionamento', 'da 0 a 60', '0000'], ['P2', 'Minuti di funzionamento', 'da 0 a 120', '0015'],
                   ['P3', 'Prezzo che avvia il timer, in decimi di euro (1 unità = 0,10 €&nbsp;)', 'da 0 a 200', '0005'], ['P4', 'Visualizza il credito accumulato', 'sola lettura', '—'],
                   ['P5', 'Azzera il credito accumulato', '—', '—'], ['P6', 'Ritardo di attivazione dell’uscita', 'da 0 a 30 secondi', TODO],
                   ['P7', 'Prezzo fisso (il tempo non si somma) oppure cumulabile (più credito = più tempo)', '0001 = prezzo fisso<br/>0000 = cumulabile', '0000'], ['P8', 'Riservato: non modificate', '—', '—']],
                  [12 * mm, 78 * mm, 50 * mm, cw - 140 * mm])
    s += [KeepTogether([P('Parametri', ST['h3']), par, Spacer(1, 2 * mm),
          P('<b>SET</b> passa da un parametro al successivo, <b>+</b> e <b>-</b> cambiano il valore, <b>CLR</b> esce dalla programmazione.', B)]), Spacer(1, 2 * mm)]
    ex = tabella([['Valore di P3', '0005', '0010', '0015', '0020'], ['Prezzo', '0,50 €&nbsp;', '1,00 €&nbsp;', '1,50 €&nbsp;', '2,00 €&nbsp;']], [30 * mm, 28 * mm, 28 * mm, 28 * mm, 28 * mm])
    s += [KeepTogether([P('Come si programma', ST['h3']),
          Step(1, '<b>Tempo.</b> Premete SET: compare P1 (secondi); con + e - scegliete da 0 a 60. Premete SET: compare P2 (minuti); scegliete da 0 a 120. Esempio: P1 = 0030 e P2 = 0015 significa 15 minuti e 30 secondi.'),
          Step(2, '<b>Prezzo.</b> Premete SET: compare P3 (decimi di euro, ogni unità vale 0,10 €&nbsp;); scegliete da 0 a 200.'), ex, Spacer(1, 1.5 * mm),
          Step(3, '<b>Ritardo.</b> Per attendere qualche secondo prima di attivare l’uscita, premete SET fino a P6 e scegliete da 0 a 30 secondi.'),
          Step(4, '<b>Prezzo fisso o cumulabile.</b> Premete SET fino a P7. Con + compare 0001: prezzo fisso, il tempo non si somma una volta avviata la gettoniera. Con - compare 0000: credito cumulabile, più monete inserite = più tempo (default).'),
          Step(5, 'Premete CLR per uscire dalla programmazione.')])]
    s += [PageBreak()]
    # parte legale (sempre ultima pagina)
    s += [Section('DICHIARAZIONE DI CONFORMITÀ')]
    ident = tabella([['Identificazione', ''], ['Prodotto', 'Gettoniera per lavatrice domestica - modello BGMLAV4000'], ['Fabbricante', 'PaySolution S.R.L.S. - P.IVA 04206000921<br/>Via Pasteur 19, 09047 Selargius (CA) - Italia - commerciale@gettoniere-shop.it'],
                     ['Marchio', 'Gettoniere-Shop di Tullio Serci srl'], ['Lotto / n. di serie', 'riportato sulla targhetta del prodotto'], ['Documento', 'Istruzioni %s del %s' % (REV.lower(), DATA)]], [38 * mm, cw - 38 * mm])
    s += [ident, Spacer(1, 2 * mm),
          riga([qrcode(URL_DOC, 24), [P('<b>Dichiarazione UE di conformità e documenti aggiornati</b>', B),
                P('La Dichiarazione UE di conformità, emessa da PaySolution S.R.L.S. e firmata dal Direttore tecnico, è un documento separato. Inquadrate il codice per consultarla e scaricarla, insieme al manuale aggiornato.', S_),
                P(URL_DOC.replace('https://', ''), G)]], [29 * mm, cw - 29 * mm]), Spacer(1, 4 * mm)]
    raee = Image(os.path.join(IMG, 'raee.png'), width=17 * mm, height=17 * mm)
    sm = Table([[raee, P('Il prodotto non va smaltito con i rifiuti urbani. A fine vita va conferito presso i centri di raccolta dei rifiuti di apparecchiature elettriche ed elettroniche (RAEE), come previsto dalla Direttiva 2012/19/UE e dal D.Lgs. 49/2014.', S_)]], colWidths=[22 * mm, cw - 22 * mm])
    sm.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    s += [P('Smaltimento', ST['h3']), sm, Spacer(1, 3 * mm)]
    s += [P('Garanzia e assistenza', ST['h3']),
          P('<b>Garanzia.</b> Il prodotto è coperto dalla garanzia legale di conformità: <b>2 anni</b> dalla consegna per i consumatori, <b>12 mesi</b> per i clienti con partita IVA, come previsto dalle Condizioni generali di vendita (www.gettoniere-shop.it/it/legal). Per le installazioni integrate con altri impianti (lavatrici, elettrovalvole, controllo accessi) la garanzia decorre dalla data in cui il cliente trasmette la copia della dichiarazione di conformità dell’impianto.', B), Spacer(1, 1.5 * mm),
          P('La garanzia copre i difetti originari e di conformità. <b>Non copre</b> guasti derivanti da installazione eseguita da un installatore non qualificato o non conforme a queste istruzioni, collegamenti elettrici non conformi, manomissioni o modifiche, normale usura, ambienti non idonei (umidità, vapore, cloro, agenti corrosivi).', B), Spacer(1, 1.5 * mm),
          P('Il montaggio, le protezioni del circuito e la messa in sicurezza dell’impianto sono a carico dell’installatore, che deve rispettare le norme vigenti sulla sicurezza e sugli impianti elettrici.', B), Spacer(1, 1.5 * mm),
          P('<b>Assistenza.</b> Scrivete a <b>commerciale@gettoniere-shop.it</b> o telefonate al <b>375 669 1938</b> (da lunedì a venerdì, 8:30-13:00 e 14:30-18:00), indicando codice prodotto, numero d’ordine, descrizione del problema ed eventuali foto o video e, per gli impianti, lo schema di collegamento e la dichiarazione di conformità dell’impianto.', B)]
    build(os.path.join(OUT, '1_MASTER_INSTRUCTION_rev2_BOZZA.pdf'), s, header_istr, footer_istr)


# ───────────── REGOLE DI COMPILAZIONE ─────────────
def header_regole(c, d):
    c.drawImage(M_.LOGO, MG, H - 22.5 * mm, width=62 * mm, height=10.5 * mm, mask='auto', preserveAspectRatio=True)
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 17); c.drawRightString(W - MG, H - 18 * mm, 'MASTER INSTRUCTION')
    c.setFillColor(INK); c.setFont('Helvetica', 10); c.drawRightString(W - MG, H - 25 * mm, 'Regole di compilazione e punti aperti')
    c.setFillColor(GREY); c.setFont('Helvetica', 8.5); c.drawRightString(W - MG, H - 30.5 * mm, '%s - %s - uso interno' % (REV, DATA))
    c.setStrokeColor(NAVY); c.setLineWidth(.8); c.line(MG, H - 36 * mm, W - MG, H - 36 * mm)


def footer_regole(c, d, n):
    c.setStrokeColor(CYAN); c.setLineWidth(.5); c.line(MG, 12 * mm, W - MG, 12 * mm)
    c.setFillColor(GREY); c.setFont('Helvetica', 7.5); c.drawString(MG, 7.5 * mm, 'Uso interno - PaySolution S.R.L.S. - non distribuire ai clienti'); c.drawRightString(W - MG, 7.5 * mm, 'pag. %d/%d' % (d.page, n))


def regole():
    s = []
    s += [title_box('Come si compila un foglio istruzioni', 'Regole del MASTER INSTRUCTION - rev. 1 in discussione', cw), Spacer(1, 4 * mm)]
    s += [Section('1. Chi è chi (da riportare sempre)'),
          tabella([['Ruolo', 'Soggetto'], ['Fabbricante (DoC, targhetta, manuale)', 'PaySolution S.R.L.S. - P.IVA 04206000921 - Via Pasteur 19, 09047 Selargius (CA) - commerciale@gettoniere-shop.it - 3400069549'],
                   ['Marchio', 'Gettoniere-Shop di Tullio Serci srl (titolare del marchio)'], ['Firma della DoC', 'Ing. Tullio Serci, Direttore tecnico, a nome e per conto di PaySolution S.R.L.S. (delega esistente)'],
                   ['RAEE', 'Nei documenti non si riporta il numero di iscrizione. Fino a dicembre 2026 gli smaltimenti li dichiara Tullio Serci srl; da gennaio 2027 si iscrive PaySolution e si userà il suo numero']], [48 * mm, cw - 48 * mm]), Spacer(1, 4 * mm)]
    s += [Section('2. Struttura obbligatoria (sempre in questo ordine)'),
          bullets(['<b>Titolo e codice</b>, con le quattro caselle dei dati principali (alimentazione, corrente/potenza, impostazione di fabbrica, dimensioni).', '<b>Avvertenze di sicurezza in prima pagina</b>, con pittogrammi e livelli PERICOLO / ATTENZIONE.',
                   '<b>Uso previsto</b> (e cosa non è).', '<b>Specifiche tecniche e contenuto della confezione.</b>', '<b>Installazione</b> (posizionamento, requisiti dell’impianto, collegamento), poi <b>messa in funzione e utilizzo</b>.',
                   '<b>Programmazione</b> con tabella dei parametri (valori, fabbrica, esempi).', '<b>Manutenzione</b> e <b>problemi e soluzioni</b>.', '<b>Smaltimento</b> (simbolo RAEE, senza numero di iscrizione).', '<b>Garanzia e assistenza.</b>',
                   '<b>Identificazione</b> (modello, fabbricante, marchio, lotto) e rimando alla DoC separata.']), Spacer(1, 4 * mm)]
    s += [Section('3. Regole di scrittura'),
          bullets(['Italiano chiaro, frasi brevi, un’azione per passo numerato. Niente refusi: rilettura prima del rilascio.', 'Ogni figura ha numero e didascalia e richiama il testo (“Figura 2”). Foto a colori, almeno 150 × 100 mm per i dettagli di cablaggio.',
                   '<b>Le foto si analizzano prima di scrivere</b>: il testo descrive ciò che la foto mostra (cavi, colori, tasti, etichette) e non la contraddice; ogni scritta dentro una foto va letta e confrontata con il testo.', 'Mai dati inventati: se manca un valore, resta <font color="#b45309"><b>[DA COMPLETARE]</b></font> e il documento non esce.', 'Ogni avvertenza che riguarda tensione 230 V usa il testo fisso della pagina 1 (nessuna variante).',
                   'Revisione e data sempre in intestazione e nel piè di pagina; ogni modifica incrementa il numero e non sovrascrive il file precedente.', '<b>Lingue:</b> IT, EN, FR, ES. Il MASTER si valida in italiano; i testi fissi si traducono una volta sola e si riusano, la parte variabile si traduce per prodotto con rilettura.', 'L’avvertenza “solo personale qualificato” è sempre presente per l’installazione elettrica; per la <b>programmazione</b> solo dove la scheda è a vista e in tensione (altrimenti la programmazione è dell’utilizzatore).', 'La dichiarazione di conformità <b>non</b> è dentro il manuale: è il documento di famiglia (F1…F7), richiamato con una riga.']), Spacer(1, 4 * mm)]
    s += [Section('3-bis. Glossario obbligatorio (Matteo Serci, 13/11/2026)'),
          bullets(['<b>Titolo:</b> ISTRUZIONI PER L’INSTALLAZIONE E L’USO, sotto il nome del prodotto. <b>Sezioni nell’ordine:</b> SPECIFICHE TECNICHE, AVVERTENZE, MONTAGGIO, COLLEGAMENTO ELETTRICO (IDRAULICO se docce; ALLA RETE se WiFi/LAN), FUNZIONAMENTO, PROGRAMMAZIONE, DICHIARAZIONE DI CONFORMITÀ (parte legale, sempre ultima pagina).',
                   '<b>Forma “voi”</b> (“Collegate”), vi/vostro minuscoli. Termini fissi: box, contenitore portamonete, accettatore di monete, morsettiera, tessera, elettrovalvola, installatore, cavo (installatore) / cavetto (interni), pulsante (frontale) / tasto (scheda), scheda elettronica poi “scheda”.',
                   '<b>Formati:</b> 230V, 12Vcc, 1 mm², 0,50 €&nbsp; (simbolo dopo, due decimali), “5 kg circa”, “da 5 a 50 °C”, minuti e secondi per esteso, “impostazioni di default”.']), Spacer(1, 4 * mm)]
    s += [Section('4. Testi fissi (uguali in tutti i manuali)'),
          bullets(['Avvertenza sulla tensione e sul personale qualificato; requisiti dell’impianto (differenziale, magnetotermico, terra).', 'Smaltimento (Dir. 2012/19/UE, D.Lgs. 49/2014).',
                   'Garanzia: garanzia legale per i consumatori (D.Lgs. 206/2005) e condizioni di vendita per i professionali; <b>nessuna frase di esonero generale</b> dalla responsabilità del fabbricante.', 'Blocco identificazione e dicitura del marchio.']), Spacer(1, 4 * mm)]
    s += [KeepTogether([Section('5. Riferimenti normativi (verificare le edizioni prima di ogni DoC)'),
          tabella([['Tema', 'Riferimento', 'Nota'],
                   ['Sicurezza elettrica', 'Dir. 2014/35/UE (LVD); EN 62368-1 (o norma di prodotto: es. EN 60730-1 per i temporizzatori)', 'EN 60950-1 non è più utilizzabile'],
                   ['EMC', 'Dir. 2014/30/UE; EN IEC 61000-6-3, 61000-6-1, 61000-3-2 (+A1), 61000-3-3', 'Usare le edizioni citate nella GU UE'],
                   ['Sostanze', 'Dir. 2011/65/UE (RoHS) + EN IEC 63000', 'Obbligatoria per le schede elettroniche'],
                   ['Sicurezza generale', 'Reg. (UE) 2023/988 (GPSR), in vigore dal 13/12/2024', 'Ha sostituito la Dir. 2001/95/CE'],
                   ['Radio (Wi-Fi/BT/NFC)', 'Dir. 2014/53/UE (RED) e Reg. del. (UE) 2022/30', 'Servono i certificati dei moduli'],
                   ['Rifiuti', 'Dir. 2012/19/UE; D.Lgs. 49/2014', 'Nel manuale solo simbolo e testo'],
                   ['Consumatori', 'D.Lgs. 206/2005: istruzioni in italiano, garanzia legale', ''],
                   ['Ecodesign', 'Reg. (UE) 2023/826 (stand-by/modo spento) ove applicabile', 'Da valutare caso per caso']], [32 * mm, 98 * mm, cw - 130 * mm])]), Spacer(1, 4 * mm)]
    s += [Section('6. Cosa ho trovato analizzando il manuale e le sue foto'),
          tabella([['Cosa risulta', 'Nel MASTER'],
                   ['Il manuale parte dalla programmazione e mette il controllo della potenza della lavatrice solo in fondo, dopo il collegamento.', 'Il controllo della potenza viene prima del collegamento (Figura 2).'],
                   ['La foto del fronte mostra un <b>pulsante rosso “di arresto della macchina - azzera il tempo”</b> che il testo non spiega.', 'Descritto in FUNZIONAMENTO e nella Figura 1.'],
                   ['Per programmare si accende la gettoniera con la scheda estratta e scoperta, ma non c’è nessun avviso di pericolo; non si dice di rimontare tutto alla fine.', 'Avviso “scheda in tensione”, solo installatore qualificato, e passo finale di rimontaggio.'],
                   ['I tasti A e B dell’accettatore (mod. DG600F) sono segnati in foto come da non toccare, ma il testo non dice dove sono.', 'Figura 6, richiamata nell’avviso e in “Problemi e soluzioni”.'],
                   ['Lo schema alternativo riporta “max 16A” accanto alla presa volante, mentre il limite della gettoniera è 8 A: due numeri diversi nella stessa pagina.', 'Scritta tolta dalla figura (la figura originale non è stata modificata altrove).'],
                   ['La targhetta di esempio mostra <b>1600 W e 10 A</b>; con un limite di 8 A (1900 W) l’esempio risulterebbe fuori limite.', 'Domanda aperta n. 1: il limite vale per i watt o per gli ampere?'],
                   ['Due QR code identici (stesso video “Cambio parametri in Gettoniera per Lavatrice”).', 'Un solo QR in FUNZIONAMENTO.'],
                   ['I pittogrammi comprendono “non esporre al sole”, il testo no. Le foto mostrano le feritoie di aerazione sul fianco.', 'Testo allineato ai pittogrammi e alla foto (sole, aerazione).'],
                   ['“Gettoniera” indica sia il prodotto sia l’accettatore di monete; “CLR” nell’originale serve solo a uscire dalla programmazione, senza dire che salva.', 'Prodotto = gettoniera, parte che legge le monete = accettatore di monete; CLR “esce”, senza altro.'],
                   ['Dichiarazione di conformità dentro il manuale con norme superate (EN 60950-1, Dir. 2001/95/CE, 2009/125/CE), TS SRL come fabbricante e frase di esonero del venditore.', 'DoC separata di PaySolution; garanzia legale al posto dell’esonero.']], [95 * mm, cw - 95 * mm]), Spacer(1, 4 * mm)]
    s += [KeepTogether([Section('7. Punti aperti (servono a Tullio)'),
          bullets(['<b>1. Limite della lavatrice:</b> 8 A o 1900 W? Nell’esempio della targhetta 1600 W corrispondono a circa 7 A, ma la targhetta riporta anche 10 A (corrente nominale). Propongo di dare il limite in <b>watt</b>: confermi?',
                   '<b>2. Dati tecnici:</b> dimensioni, peso e temperatura di esercizio; valore di fabbrica del ritardo P6; cosa fa esattamente P5.',
                   '<b>3. Collegamento alternativo:</b> ho descritto la Figura 4 così: presa volante sul cavo della gettoniera, spina della lavatrice inserita, tutto racchiuso nella scatola di protezione. Il manuale originale lo dice in una riga: è giusto? Spina e presa devono essere dello stesso tipo della spina della lavatrice?',
                   '<b>4. Collegamento standard:</b> ho scritto di abbinare i colori (blu-blu, marrone-marrone, giallo/verde-giallo/verde) perché la foto mostra tre coppie di fili nei Mammuth: confermi i colori dei fili del cavo della gettoniera?',
                   '<b>5. Fissaggio:</b> il biadesivo regge un box metallico con le monete? Ci sono fori o staffe di fissaggio? Se sì li descriviamo.',
                   '<b>6. Vite per la programmazione:</b> il manuale dice “parte posteriore”; nella foto è sul lato con i cavi. Verifica sul prodotto.',
                   '<b>7. Glossario:</b> il glossario prevede MONTAGGIO come “solo fissaggio a parete” (qui è una mensola) e scarta “funzione d’arresto” a favore di “pausa” (ma il pulsante rosso azzera il tempo, non fa pausa). Come lo chiamiamo? Serve anche il nome ufficiale del “blocco superiore” e della “scatola in resina” (il glossario scarta “scatola”). L’intestazione del glossario riporta Via Is Mirrionis 8, qui Via Pasteur 19 (fabbricante).',
                   '<b>8. Dichiarazione di conformità:</b> il glossario la vuole come ultima pagina del manuale, il MASTER la richiama come documento separato firmato (decisione tua del 17/11): confermi?',
                   '<b>9. Foto per le prossime versioni:</b> il display mostra il credito o il tempo residuo? Una foto del display acceso aiuterebbe a scrivere FUNZIONAMENTO senza ipotesi.',
                   '<b>10. Sito (da allineare):</b> le condizioni di vendita indicano Via Mercalli 37 per le richieste di garanzia, DoC “rilasciate da Tullio Serci S.R.L.” e D.Lgs. 170/2024 al posto del 170/2021.'])])]
    build(os.path.join(OUT, '2_MASTER_regole_e_punti_aperti_rev2.pdf'), s, header_regole, footer_regole)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); master(); regole(); print('scritto in', OUT)
