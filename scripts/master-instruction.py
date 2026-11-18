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
REV, DATA = 'Rev. 0', '17/11/2026'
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
def master():
    s = []
    RED, REDBG = colors.Color(.8, .1, .1), colors.Color(1, .95, .95)
    s += [title_box('Gettoniera per lavatrice domestica', 'Cod. BGMLAV4000', cw), Spacer(1, 4 * mm)]
    s += [tiles([('ALIMENTAZIONE', '230V', 'dalla linea della lavatrice'), ('CORRENTE MASSIMA', '8 A', '1900 W - non superare'), ('IMPOSTAZIONI DI DEFAULT', '0,50 € / 15 minuti', 'prezzo / tempo'), ('DIMENSIONI', '—', 'L × A × P')], cw), Spacer(1, 4 * mm)]
    s += [Section('SPECIFICHE TECNICHE'),
          tabella([['Dato', 'Valore'], ['Alimentazione', '230V'], ['Corrente massima', '8 A (1900 W)'], ['Impostazioni di default', '0,50 € / 15 minuti'], ['Monete accettate', TODO], ['Dimensioni e peso', TODO],
                   ['Temperatura e grado di protezione (IP)', TODO]], [62 * mm, cw - 62 * mm]), Spacer(1, 2 * mm),
          P('Nella confezione:', ST['h3']), bullets(['1 gettoniera con contenitore portamonete e chiave', '1 box in resina con i morsetti Mammuth per i collegamenti', '1 foglio istruzioni']), Spacer(1, 4 * mm)]
    pic = Image(os.path.join(IMG, 'pittogrammi.jpg'), width=44 * mm, height=44 * mm * 124 / 417)
    av = [P('<b>PERICOLO - TENSIONE ELETTRICA 230V</b>', B), Spacer(1, 1.5 * mm),
          P('<b>Montaggio, collegamento elettrico e programmazione sono riservati all’installatore qualificato</b> (abilitato ai sensi del D.M. 37/2008). Durante la programmazione la scheda è in tensione: non toccate le parti metalliche e i collegamenti.', S_), Spacer(1, 1 * mm),
          P('Prima di aprire il box o di eseguire i collegamenti <b>scollegate la gettoniera dalla corrente</b>, togliendo tensione a monte. L’impianto deve avere interruttore differenziale, protezione magnetotermica adeguata e messa a terra efficiente: il cavo di terra della lavatrice non va mai interrotto.', S_), Spacer(1, 1 * mm),
          P('<b>Non superate 8 A (1900 W).</b> Usate la gettoniera solo al chiuso, in ambiente asciutto e ventilato: non esponetela ad acqua, liquidi o agenti chimici, non appoggiate capi sopra la gettoniera e <b>non montatela sulla lavatrice</b> (le vibrazioni la danneggiano).', S_)]
    box = Table([[av, pic]], colWidths=[cw - 4 * mm - 48 * mm, 46 * mm]); box.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 2 * mm)]))
    s += [Section('AVVERTENZE'), callout(box, cw, RED, REDBG), Spacer(1, 2 * mm),
          P('<b>Uso corretto.</b> La gettoniera comanda <b>una sola lavatrice domestica</b>, per il tempo e al prezzo programmati. Non usatela per comandare altro.', B), Spacer(1, 4 * mm)]
    # montaggio
    s += [Section('MONTAGGIO'),
          bullets(['Posizionate la gettoniera vicino alla lavatrice, su una mensola, e fissatela con viti o staffa adatte al suo peso. <b>Non montatela sulla lavatrice.</b>', 'Lasciate una buona ventilazione e non appoggiate capi sopra la gettoniera.']), Spacer(1, 4 * mm)]
    # collegamento elettrico
    s += [Section('COLLEGAMENTO ELETTRICO'),
          callout([P('<b>Prima del collegamento controllate la potenza della lavatrice</b> (targhetta): non deve superare 8 A (1900 W). Con potenze superiori non usate questo collegamento: contattate l’assistenza.', S_)], cw), Spacer(1, 3 * mm),
          Placeholder(12 * mm, 'Figura 1 - targhetta della lavatrice con la potenza'), Spacer(1, 2 * mm)]
    s += [KeepTogether([P('Collegamento standard', ST['h3']),
          Step(1, 'Scollegate la lavatrice dalla corrente.'), Step(2, '<b>Tagliate la spina</b> della lavatrice e spelate il cavo.'),
          Step(3, 'Collegate il cavo della lavatrice alla gettoniera con i morsetti Mammuth del box in resina, seguendo lo schema di Figura 2. <b>Il cavo di terra (giallo/verde) deve restare collegato e continuo.</b> Controllate che i cavi siano integri e i morsetti ben stretti.'),
          Step(4, 'Richiudete il box e ricollegate la corrente solo a collegamenti ultimati.'),
          Placeholder(20 * mm, 'Figura 2 - schema di collegamento standard (da sostituire con la foto/schema definitivo)')])]
    s += [Spacer(1, 2 * mm), KeepTogether([P('Collegamento alternativo (senza tagliare la spina)', ST['h3']), P('Se non volete tagliare la spina, realizzate il collegamento indicato in Figura 3.', B), Placeholder(18 * mm, 'Figura 3 - collegamento senza taglio della spina')]), Spacer(1, 4 * mm)]
    # funzionamento
    s += [Section('FUNZIONAMENTO'),
          bullets(['Collegate la gettoniera alla corrente: è pronta con le impostazioni di default (0,50 € / 15 minuti).', 'Inserendo le monete, la gettoniera alimenta la lavatrice per il tempo acquistato.', 'Prezzo e tempo si cambiano dalla scheda elettronica (vedi PROGRAMMAZIONE).']), Spacer(1, 2 * mm),
          KeepTogether([P('Svuotamento e pulizia', ST['h3']),
          bullets(['Svuotate periodicamente il contenitore portamonete: girate la chiave ed estraetelo.', 'Pulite con un panno asciutto, <b>sempre a gettoniera scollegata dalla corrente</b>. Non usate acqua o detergenti.'])]), Spacer(1, 2 * mm),
          KeepTogether([P('Problemi e soluzioni', ST['h3']), tabella([['Problema', 'Verifica'], ['Il display non si accende', 'Controllate alimentazione e protezioni (installatore).'], ['Le monete non vengono accettate', TODO], ['La lavatrice non parte', TODO]], [60 * mm, cw - 60 * mm])]), Spacer(1, 4 * mm)]
    # programmazione
    s += [KeepTogether([Section('PROGRAMMAZIONE'),
          callout([P('<b>ATTENZIONE - SCHEDA IN TENSIONE.</b> Operazione riservata all’installatore qualificato. <b>Non toccate mai i tasti “A” e “B”</b> dell’accettatore di monete.', S_)], cw, RED, REDBG), Spacer(1, 2 * mm)]),
          P('Accesso alla scheda', ST['h3']),
          Step(1, 'Scollegate la gettoniera dalla corrente.'), Step(2, 'Svitate la vitina sul retro del box (Figura 4).'), Step(3, 'Girate la chiave e rimuovete il contenitore portamonete.'),
          Step(4, 'Sfilate il blocco superiore che supporta la gettoniera: la scheda elettronica ha 4 tasti neri, <b>SET</b>, <b>+</b>, <b>-</b> e <b>CLR</b> (Figura 5).'),
          Step(5, 'Ricollegate la gettoniera alla corrente solo per programmare, senza toccare le parti in tensione.'), Spacer(1, 1 * mm),
          Placeholder(18 * mm, 'Figura 4 e 5 - vitina sul retro / scheda con i 4 tasti'), Spacer(1, 3 * mm)]
    par = tabella([['Par.', 'Funzione', 'Valori', 'Default'],
                   ['P1', 'Secondi di funzionamento', 'da 0 a 60', '0000'], ['P2', 'Minuti di funzionamento', 'da 0 a 120', '0015'],
                   ['P3', 'Prezzo che avvia il timer, in decimi di euro (1 unità = 0,10 €)', 'da 0 a 200', '0005'], ['P4', 'Visualizza il credito accumulato', 'sola lettura', '—'],
                   ['P5', 'Azzera il credito accumulato', TODO, '—'], ['P6', 'Ritardo di attivazione dell’uscita', 'da 0 a 30 secondi', TODO],
                   ['P7', 'Prezzo fisso (non si somma) oppure cumulabile (più credito = più tempo)', '0001 = prezzo fisso<br/>0000 = cumulabile', '0000'], ['P8', 'Riservato: non modificate', '—', '—']],
                  [12 * mm, 78 * mm, 50 * mm, cw - 140 * mm])
    s += [KeepTogether([P('Parametri', ST['h3']), par, Spacer(1, 2 * mm),
          P('Premete <b>SET</b> per passare da un parametro al successivo, <b>+</b> e <b>-</b> per cambiare il valore, <b>CLR</b> per uscire e salvare.', B)]), Spacer(1, 2 * mm)]
    ex = tabella([['Valore di P3', '0005', '0010', '0015', '0020'], ['Prezzo', '0,50 €', '1,00 €', '1,50 €', '2,00 €']], [30 * mm, 28 * mm, 28 * mm, 28 * mm, 28 * mm])
    s += [KeepTogether([P('Esempi', ST['h3']), ex, Spacer(1, 1.5 * mm), P('Con P1 = 0030 e P2 = 0015 il timer è di 15 minuti e 30 secondi.', B)])]
    s += [PageBreak()]
    # parte legale (sempre ultima pagina)
    s += [Section('DICHIARAZIONE DI CONFORMITÀ')]
    ident = tabella([['Identificazione', ''], ['Prodotto', 'Gettoniera per lavatrice domestica - modello BGMLAV4000'], ['Fabbricante', 'PaySolution S.R.L.S. - P.IVA 04206000921<br/>Via Pasteur 19, 09047 Selargius (CA) - Italia - commerciale@gettoniere-shop.it'],
                     ['Marchio', 'Gettoniere-Shop di Tullio Serci srl'], ['Lotto / n. di serie', 'riportato sulla targhetta del prodotto'], ['Documento', 'Istruzioni %s del %s' % (REV.lower(), DATA)]], [38 * mm, cw - 38 * mm])
    s += [ident, Spacer(1, 2 * mm),
          P('La Dichiarazione UE di conformità, emessa da PaySolution S.R.L.S. e firmata dal Direttore tecnico, è un documento separato e disponibile nella scheda prodotto su www.gettoniere-shop.it.', G), Spacer(1, 4 * mm)]
    raee = Image(os.path.join(IMG, 'raee.png'), width=17 * mm, height=17 * mm)
    sm = Table([[raee, P('Il prodotto non va smaltito con i rifiuti urbani. A fine vita va conferito presso i centri di raccolta dei rifiuti di apparecchiature elettriche ed elettroniche (RAEE), come previsto dalla Direttiva 2012/19/UE e dal D.Lgs. 49/2014.', S_)]], colWidths=[22 * mm, cw - 22 * mm])
    sm.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    s += [P('Smaltimento', ST['h3']), sm, Spacer(1, 3 * mm)]
    s += [P('Garanzia e assistenza', ST['h3']),
          P('<b>Garanzia.</b> Il prodotto è coperto dalla garanzia legale di conformità: <b>2 anni</b> dalla consegna per i consumatori, <b>12 mesi</b> per i clienti con partita IVA, come previsto dalle Condizioni generali di vendita (www.gettoniere-shop.it/it/legal). Per le installazioni integrate con altri impianti (lavatrici, elettrovalvole, controllo accessi) la garanzia decorre dalla data in cui il cliente trasmette la copia della dichiarazione di conformità dell’impianto.', B), Spacer(1, 1.5 * mm),
          P('La garanzia copre i difetti originari e di conformità. <b>Non copre</b> guasti derivanti da installazione eseguita da un installatore non qualificato o non conforme a queste istruzioni, collegamenti elettrici non conformi, manomissioni o modifiche, normale usura, ambienti non idonei (umidità, vapore, cloro, agenti corrosivi).', B), Spacer(1, 1.5 * mm),
          P('Il montaggio, le protezioni del circuito e la messa in sicurezza dell’impianto sono a carico dell’installatore, che deve rispettare le norme vigenti sulla sicurezza e sugli impianti elettrici.', B), Spacer(1, 1.5 * mm),
          P('<b>Assistenza.</b> Scrivete a <b>commerciale@gettoniere-shop.it</b> o telefonate al <b>375 669 1938</b> (%s), indicando codice prodotto, numero d’ordine, descrizione del problema ed eventuali foto o video e, per gli impianti, lo schema di collegamento e la dichiarazione di conformità dell’impianto.' % TODO, B)]
    build(os.path.join(OUT, '1_MASTER_INSTRUCTION_rev0_BOZZA.pdf'), s, header_istr, footer_istr)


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
    s += [title_box('Come si compila un foglio istruzioni', 'Regole del MASTER INSTRUCTION - rev. 0 in discussione', cw), Spacer(1, 4 * mm)]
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
                   'Mai dati inventati: se manca un valore, resta <font color="#b45309"><b>[DA COMPLETARE]</b></font> e il documento non esce.', 'Ogni avvertenza che riguarda tensione 230 V usa il testo fisso della pagina 1 (nessuna variante).',
                   'Revisione e data sempre in intestazione e nel piè di pagina; ogni modifica incrementa il numero e non sovrascrive il file precedente.', '<b>Lingue:</b> IT, EN, FR, ES. Il MASTER si valida in italiano; i testi fissi si traducono una volta sola e si riusano, la parte variabile si traduce per prodotto con rilettura.', 'L’avvertenza “solo personale qualificato” è sempre presente per l’installazione elettrica; per la <b>programmazione</b> solo dove la scheda è a vista e in tensione (altrimenti la programmazione è dell’utilizzatore).', 'La dichiarazione di conformità <b>non</b> è dentro il manuale: è il documento di famiglia (F1…F7), richiamato con una riga.']), Spacer(1, 4 * mm)]
    s += [Section('3-bis. Glossario obbligatorio (Matteo Serci, 13/11/2026)'),
          bullets(['<b>Titolo:</b> ISTRUZIONI PER L’INSTALLAZIONE E L’USO, sotto il nome del prodotto. <b>Sezioni nell’ordine:</b> SPECIFICHE TECNICHE, AVVERTENZE, MONTAGGIO, COLLEGAMENTO ELETTRICO (IDRAULICO se docce; ALLA RETE se WiFi/LAN), FUNZIONAMENTO, PROGRAMMAZIONE, DICHIARAZIONE DI CONFORMITÀ (parte legale, sempre ultima pagina).',
                   '<b>Forma “voi”</b> (“Collegate”), vi/vostro minuscoli. Termini fissi: box, contenitore portamonete, accettatore di monete, morsettiera, tessera, elettrovalvola, installatore, cavo (installatore) / cavetto (interni), pulsante (frontale) / tasto (scheda), scheda elettronica poi “scheda”.',
                   '<b>Formati:</b> 230V, 12Vcc, 1 mm², 0,50 € (simbolo dopo, due decimali), “5 kg circa”, “da 5 a 50 °C”, minuti e secondi per esteso, “impostazioni di default”.']), Spacer(1, 4 * mm)]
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
    s += [KeepTogether([Section('6. Punti aperti per il manuale di esempio (BGMLAV4000)'),
          bullets(['Monete accettate, dimensioni, peso, grado IP, temperatura di esercizio: dati da confermare.', 'Schema di collegamento: confermare che il conduttore di terra (PE) resti continuo e come passa nella scatola in resina.',
                   'P5 (azzeramento credito) e P6 (valore di fabbrica del ritardo): descrivere cosa fa esattamente e il valore standard.', 'Ripristino ai valori di fabbrica: esiste? Come si esegue?',
                   'Problemi e soluzioni: aggiungere i casi più frequenti dall’assistenza.', 'Orari dell’assistenza (il numero 375 669 1938 è già inserito).', 'Figure 1-5: sostituire i riquadri con le foto definitive (potenza, collegamento standard, alternativo, vitina, scheda).',
                   'Confermare dove si pubblica la DoC (scheda prodotto sul sito) ed eventualmente un QR code in manuale.', '<b>Glossario vs decisioni:</b> il glossario indica come intestazione Via Is Mirrionis 8 e prevede la DICHIARAZIONE DI CONFORMITÀ come ultima pagina del manuale; il MASTER usa Via Pasteur 19 e richiama la DoC come documento separato (decisioni del 06/11 e del 17/11). Da confermare. Inoltre il glossario scarta “personale qualificato” a favore di “installatore”: nelle avvertenze si usa “installatore qualificato (D.M. 37/2008)”. Il nome del pezzo che sostiene la gettoniera (“blocco superiore”) va verificato.', '<b>Condizioni di vendita sul sito (da allineare):</b> indicano Via Mercalli 37, Cagliari per le richieste di garanzia; dicono che le DoC sono rilasciate da Tullio Serci S.R.L.; citano il D.Lgs. 170/2024 al posto del 170/2021.'])])]
    build(os.path.join(OUT, '2_MASTER_regole_e_punti_aperti_rev0.pdf'), s, header_regole, footer_regole)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); master(); regole(); print('scritto in', OUT)
