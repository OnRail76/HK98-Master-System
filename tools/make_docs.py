#!/usr/bin/env python3
"""make_docs.py - genera la documentacion de HONG KONG 98 V1.0 en PDF:
  ATLAS_ILUSTRADO.pdf, MEMORIA_Y_DIRECCION.pdf, INSTRUCCIONES.pdf
Usa las capturas de build/doc (las genera tools/playtest.py) y la caratula del autor.
Uso: make_docs.py caratula.png carpeta_salida
"""
import os, sys
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image,
                                Table, TableStyle, PageBreak, NextPageTemplate, KeepTogether, CondPageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(HERE, '..', 'build', 'doc')
GEN = os.path.join(HERE, '..', 'build', 'gen')
COVER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'assets', 'caratula_v1.png')
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'build', 'docs')
os.makedirs(OUTDIR, exist_ok=True)

F = '/usr/share/fonts/truetype/google-fonts/ofl/'
pdfmetrics.registerFont(TTFont('Anton', F + 'anton/Anton-Regular.ttf'))
pdfmetrics.registerFont(TTFont('Fira', F + 'firasans/FiraSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('FiraL', F + 'firasans/FiraSans-Light.ttf'))
pdfmetrics.registerFont(TTFont('FiraB', F + 'firasans/FiraSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('FiraI', F + 'firasans/FiraSans-Italic.ttf'))
pdfmetrics.registerFont(TTFont('Mono', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Fira', normal='Fira', bold='FiraB', italic='FiraI', boldItalic='FiraB')
registerFontFamily('FiraL', normal='FiraL', bold='FiraB', italic='FiraI', boldItalic='FiraB')

NAVY = colors.HexColor('#0c0a1e')
PANEL = colors.HexColor('#17143a')
MAG = colors.HexColor('#ff2fa0')
CYAN = colors.HexColor('#3ef0ff')
GOLD = colors.HexColor('#ffc22e')
PALE = colors.HexColor('#e9e6ff')
GREY = colors.HexColor('#a9a4cc')
INK = colors.HexColor('#1b1838')

CREDIT = "Historia, guion, dirección y planificación: Tony C. Ware"


def img(path, width, height=None):
    w, h = PILImage.open(path).size
    if height is None:
        height = width * h / w
    i = Image(path, width=width, height=height)
    i.hAlign = 'CENTER'
    return i


def shot(name, width):
    return img(os.path.join(DOC, name), width)


def grid(cells, colw, pad=3, bg=None):
    t = Table(cells, colWidths=colw)
    st = [('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('LEFTPADDING', (0, 0), (-1, -1), pad), ('RIGHTPADDING', (0, 0), (-1, -1), pad),
          ('TOPPADDING', (0, 0), (-1, -1), pad), ('BOTTOMPADDING', (0, 0), (-1, -1), pad)]
    if bg:
        st.append(('BACKGROUND', (0, 0), (-1, -1), bg))
    t.setStyle(TableStyle(st))
    return t


# ====================================================================== textos comunes
STORY = [
    ("h", "Hong Kong, 1998."),
    ("p", "El mundo debería haber entrado en un nuevo año, pero algo ha salido terriblemente mal. Los calendarios se han detenido, las emisiones de televisión se repiten y nadie parece saber cuánto tiempo lleva viviendo el mismo día."),
    ("p", "Un revolucionario sistema de transmisión, concebido para emitir publicidad simultáneamente en todos los canales de televisión de la ciudad, ha comenzado a emitir algo muy diferente: realidades alternativas."),
    ("p", "Las fronteras entre la televisión y el mundo físico han desaparecido. Los anuncios comerciales cobran vida, las mascotas publicitarias recorren las calles, los electrodomésticos se rebelan contra sus propietarios y extrañas criaturas emergen de la interferencia de los televisores. La ciudad se ha convertido en una gigantesca pesadilla electrónica."),
    ("p", "En medio de este desastre se encuentra Wong, un humilde técnico de reparación de televisores que no tiene un dólar en el bolsillo. Armado únicamente con su inseparable desmagnetizador y sus conocimientos de electrónica, descubre que puede alterar la frecuencia de la realidad y cambiar de canal como si la propia ciudad fuera un gigantesco televisor."),
    ("p", "Existen tres frecuencias de emisión:"),
    ("b", "<b>CH1 — La realidad:</b> las calles y edificios del Hong Kong conocido, ahora sometido al caos."),
    ("b", "<b>CH2 — La publicidad:</b> un universo en el que los anuncios comerciales adquieren forma física y sus protagonistas cobran vida."),
    ("b", "<b>CH3 — La interferencia:</b> una dimensión espectral dominada por la estática, donde ciertas barreras pueden atravesarse y vagan inquietantes televisores fantasma."),
    ("p", "Dominar estas tres frecuencias será imprescindible para sobrevivir."),
    ("p", "Para detener las emisiones, Wong deberá recorrer las calles de Hong Kong, adentrarse en las profundidades del metro, atravesar un gigantesco centro comercial, infiltrarse en las instalaciones de la Televisión Nacional y alcanzar el transmisor que domina la ciudad."),
    ("p", "En cada zona tendrá que localizar y activar tres relés, abrirse paso entre los peligros de las diferentes frecuencias y enfrentarse a las aberraciones electrónicas que custodian la red de transmisión."),
    ("p", "No hay ejército que pueda ayudarle. No hay servicio técnico al que llamar. Y, desde luego, nadie va a pagarle las horas extraordinarias."),
    ("p", "El destino de Hong Kong está en manos de un técnico de televisores."),
    ("c", "Cinco zonas. Tres canales. Una sola realidad que recuperar."),
    ("c", "¡Cambia de canal, desmonta la red y devuelve a Hong Kong el año que nunca llegó!"),
]

ENEMIES = [
    ('spr_tv.png', 'Televisor hostil', 'CH1 · CH2', 'Patrulla la calle. Cuando te ve, su pantalla se pone en blanco (aviso) y embiste a toda velocidad.', '1 impacto · 100'),
    ('spr_mascot.png', 'Mascota publicitaria', 'CH2', 'Salta hacia Wong y, al aterrizar, lanza cupones en arco. Los disparos cortan los cupones.', '2 impactos · 200'),
    ('spr_ghost.png', 'Televisor fantasma', 'CH3', 'Flota en ondas y te persigue despacio. Atraviesa las paredes.', '1 impacto · 150'),
    ('spr_insp.png', 'Inspector del metro', 'CH1', 'Se acerca despacio y se planta con la mano en alto: bloquea los disparos de frente. Dispárale por detrás, desde arriba o cuando se gira.', '2 impactos · 300'),
    ('spr_robot.png', 'Robot de mantenimiento', 'CH1 · CH2', 'Patrulla y se detiene a "reparar": si no lo neutralizas, invoca un televisor hostil a su lado.', '3 impactos · 400'),
    ('spr_pres.png', 'Presentador portátil', 'CH1 · CH2', 'Flota cerca de Wong y dispara titulares rectangulares en horizontal. Avisa cambiando de cara.', '3 impactos · 400'),
    ('spr_ant.png', 'Antena parásita', 'Todos', 'Inmóvil. Su pulso, anunciado con chispas, cambia el canal de Wong si está cerca (nunca te deja dentro de un muro).', '4 impactos · 500'),
    ('spr_battery.png', 'Batería', 'Todos', 'Recupera una celda de energía. Con la energía llena, da 500 puntos. A veces la sueltan los enemigos.', 'Objeto'),
]

ZONES = [
    (1, 'Calle de los Mil Anuncios', '"Todo está en oferta. Incluso tú."',
     'Neón, pantallas gigantes y anuncios que cobran vida. La primera zona enseña a cambiar de canal: las plataformas de anuncio solo existen en CH2, y el tercer relé está en una sala sellada por estática que solo se cruza en CH3.',
     'Televisor hostil, mascota publicitaria, televisor fantasma'),
    (2, 'Metro de los Desaparecidos', '"La señal baja al subsuelo."',
     'Andenes de azulejos, vagones a los que subirse y vías en las que se puede caer. Los muros de estática del metro llegan del suelo al techo: sin CH3 no se pasa. Los anuncios tienden puentes sobre las vías.',
     'Inspector del metro, televisores, fantasmas, mascotas'),
    (3, 'Gran Centro Comercial', '"Las rebajas no terminan nunca."',
     'Escaparates, escaleras mecánicas y vitrinas de cristal que solo se atraviesan en CH3. Hay que alternar canales deprisa: puente de anuncio, vitrina, otro puente.',
     'Robot de mantenimiento, mascotas, televisores, fantasmas'),
    (4, 'Televisión Nacional', '"Las noticias te están mirando."',
     'Platós con muros de monitores, cámaras sobre trípode y suelos de noticias falsas que queman. Las antenas parásitas cambian tu canal cuando menos te conviene.',
     'Presentador portátil, antena parásita, robots, fantasmas'),
    (5, 'Transmisor Final', '"Sube a la tormenta."',
     'Pasarelas y celosías metálicas bajo la lluvia, en lo alto de la torre que domina la ciudad. Los tres canales colapsan: aquí se mezcla todo lo aprendido.',
     'Todos los enemigos'),
]

BOSSES = [
    (1, 'Anuncio Mecánico', 'Una valla publicitaria con brazos articulados.',
     'Brazos con garras que avisan parpadeando y golpean donde estás · lluvia de cupones · su ojo-núcleo se abre.',
     'Dispara al ojo cuando se abre, hacia arriba o desde los balcones. Un disparo a una garra extendida la obliga a retirarse.'),
    (2, 'Tren con Boca', 'El tren de la Línea 98, con hambre.',
     'Ruedas que ruedan por el andén · escupitajos de billetes en arco · boca abierta.',
     'Salta las ruedas. Su punto débil es la boca: salta y dispara cuando está abierta.'),
    (3, 'Caja Registradora', '"Todo debe ser vendido."',
     'Lluvia de monedas por toda la pantalla (la mitad cae cerca de ti) · monedas que rebotan · el cajón se abre.',
     'No hay rincón seguro: muévete y dispara de frente al cajón cuando se abra.'),
    (4, 'Presentador Eterno', 'El rostro que nunca sale del aire.',
     'Titulares rectangulares a dos alturas · orbes · la boca se abre.',
     'Salta los titulares bajos y agáchate ante los medios. Dispara a la boca desde el atril central o saltando.'),
    (5, 'Carta de Ajuste', 'La señal original.',
     'Cuatro nodos cromáticos · anillos de orbes · titulares · lluvia de orbes. Al caer los nodos, el ojo central queda expuesto y ataca más rápido.',
     'Destruye primero los nodos, disparando hacia arriba desde debajo de cada uno. Después, el ojo.'),
]


# ====================================================================== ATLAS ILUSTRADO
def atlas():
    cw, chh = PILImage.open(COVER).size
    PW = 210 * mm
    PH = PW * chh / cw
    path = os.path.join(OUTDIR, 'HK98_ATLAS_ILUSTRADO.pdf')

    def bg(c, d):
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, 0, PW, PH, stroke=0, fill=1)
        c.setFillColor(MAG)
        c.rect(0, PH - 6 * mm, PW, 1.2 * mm, stroke=0, fill=1)
        c.setFillColor(CYAN)
        c.rect(0, PH - 7.6 * mm, PW, 0.6 * mm, stroke=0, fill=1)
        c.setFont('Anton', 9)
        c.setFillColor(GREY)
        c.drawString(14 * mm, 9 * mm, 'HONG KONG 98 · EL AÑO QUE NO EXISTIÓ · ATLAS ILUSTRADO')
        c.drawRightString(PW - 14 * mm, 9 * mm, '%d' % d.page)
        c.restoreState()

    def cover(c, d):
        c.drawImage(COVER, 0, 0, PW, PH)

    doc = BaseDocTemplate(path, pagesize=(PW, PH), leftMargin=16 * mm, rightMargin=16 * mm,
                          topMargin=16 * mm, bottomMargin=16 * mm, title='Hong Kong 98 - Atlas ilustrado',
                          author='Tony C. Ware')
    fr = Frame(16 * mm, 16 * mm, PW - 32 * mm, PH - 34 * mm, id='f')
    doc.addPageTemplates([PageTemplate('cover', [Frame(0, 0, PW, PH)], onPage=cover),
                          PageTemplate('page', [fr], onPage=bg)])
    H1 = ParagraphStyle('h1', fontName='Anton', fontSize=34, leading=38, textColor=GOLD, spaceAfter=4)
    H2 = ParagraphStyle('h2', fontName='Anton', fontSize=20, leading=24, textColor=CYAN, spaceBefore=6, spaceAfter=4, keepWithNext=1)
    KICK = ParagraphStyle('k', fontName='Anton', fontSize=12, leading=15, textColor=MAG, spaceAfter=2)
    P = ParagraphStyle('p', fontName='FiraL', fontSize=11.2, leading=16, textColor=PALE, alignment=TA_JUSTIFY, spaceAfter=7)
    PB = ParagraphStyle('pb', parent=P, leftIndent=12, bulletIndent=2)
    PC = ParagraphStyle('pc', fontName='Anton', fontSize=15, leading=20, textColor=GOLD, alignment=TA_CENTER, spaceBefore=6)
    CAP = ParagraphStyle('cap', fontName='FiraI', fontSize=8.5, leading=11, textColor=GREY, alignment=TA_CENTER)
    SMALL = ParagraphStyle('s', fontName='Fira', fontSize=9.5, leading=13, textColor=PALE)
    SMALLB = ParagraphStyle('sb', fontName='FiraB', fontSize=10.5, leading=13, textColor=GOLD)
    S = []
    S += [NextPageTemplate('page'), PageBreak()]
    # --- creditos / ficha
    S += [Spacer(1, 30 * mm), shot('scr_60.png', 150 * mm), Spacer(1, 10 * mm),
          Paragraph('HONG KONG 98', ParagraphStyle('t', parent=H1, alignment=TA_CENTER, fontSize=44, leading=48)),
          Paragraph('EL AÑO QUE NO EXISTIÓ', ParagraphStyle('t2', parent=H2, alignment=TA_CENTER, textColor=MAG)),
          Paragraph('Una secuela apócrifa de <i>Hong Kong 97</i>.', ParagraphStyle('t3', parent=P, alignment=TA_CENTER, fontSize=13)),
          Spacer(1, 8 * mm),
          Paragraph(CREDIT, ParagraphStyle('t4', parent=P, alignment=TA_CENTER, textColor=GOLD, fontName='Fira')),
          Paragraph('Sega Master System · Versión 1.0 · © 2026 Tony C. Ware', ParagraphStyle('t5', parent=P, alignment=TA_CENTER)),
          PageBreak()]
    # --- la historia
    S += [Paragraph('LA HISTORIA', KICK), Paragraph('Hong Kong, 1998', H1),
          Paragraph('Historia escrita, dirigida y planificada por Tony C. Ware.', ParagraphStyle('cr', parent=CAP, alignment=TA_LEFT, spaceAfter=8))]
    for kind, txt in STORY[1:]:
        if kind == 'p':
            S.append(Paragraph(txt, P))
        elif kind == 'b':
            S.append(Paragraph(txt, PB, bulletText='•'))
        elif kind == 'c':
            S.append(Paragraph(txt, PC))
    S += [Spacer(1, 6 * mm), Paragraph('HONG KONG 98: EL AÑO QUE NO EXISTIÓ<br/>2026 Tony C. Ware®', ParagraphStyle('sig', parent=CAP, fontSize=10, textColor=GOLD)),
          PageBreak()]
    # --- intro en pantalla
    S += [Paragraph('EN PANTALLA', KICK), Paragraph('El prólogo', H1),
          Paragraph('Así cuenta el juego el principio de la historia, antes de la primera zona: el prólogo resume el texto oficial con la tipografía y los colores del propio Master System.', P),
          grid([[shot('scr_300.png', 85 * mm), shot('scr_420.png', 85 * mm)]], [89 * mm, 89 * mm]),
          Paragraph('Prólogo y tarjeta de la primera zona.', CAP), Spacer(1, 8 * mm),
          Paragraph('Las tres frecuencias', H2),
          Paragraph('El mismo lugar de la Calle de los Mil Anuncios en los tres canales. Al cambiar de frecuencia cambia la paleta entera de la ciudad, qué es sólido y qué no, y qué criaturas la habitan.', P),
          grid([[shot('l1_548.png', 57 * mm), shot('l1_590.png', 57 * mm), shot('l1_630.png', 57 * mm)],
                [Paragraph('<b>CH1 · La realidad</b>', CAP), Paragraph('<b>CH2 · La publicidad</b>: los anuncios se vuelven plataformas.', CAP),
                 Paragraph('<b>CH3 · La interferencia</b>: la estática se cruza.', CAP)]], [59 * mm] * 3),
          PageBreak()]
    # --- Wong
    S += [Paragraph('EL PROTAGONISTA', KICK), Paragraph('Wong', H1),
          Paragraph('Técnico de reparación de televisores. Sin un dólar en el bolsillo, sin ejército, sin servicio técnico al que llamar y sin nadie que le pague las horas extraordinarias. Lleva el pelo como si acabara de meter los dedos en un enchufe y no se separa de su desmagnetizador, que dispara descargas eléctricas capaces de cortar cupones y monedas en el aire.', P),
          Paragraph('Su don: <b>cambiar de canal la realidad</b> (abajo + 1 + 2). El cambio nunca le deja dentro de un muro: si fuera a quedar atrapado, el desmagnetizador zumba y no cambia.', P),
          Spacer(1, 4 * mm), shot('spr_wong.png', 165 * mm),
          Paragraph('Animaciones de Wong ampliadas: reposo, carrera, salto, disparo, disparo hacia arriba, agachado y golpe.', CAP),
          PageBreak()]
    # --- bestiario
    S += [Paragraph('LAS CRIATURAS DE LA SEÑAL', KICK), Paragraph('Bestiario', H1)]
    rows = []
    for (sp, name, ch, desc, stats) in ENEMIES:
        rows.append([img(os.path.join(DOC, sp), 24 * mm),
                     [Paragraph(name.upper(), SMALLB), Paragraph('<font color="#3ef0ff">%s</font> · %s' % (ch, stats), SMALL),
                      Spacer(1, 2), Paragraph(desc, SMALL)]])
    t = Table(rows, colWidths=[30 * mm, 146 * mm])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('BACKGROUND', (0, 0), (-1, -1), PANEL),
                           ('LINEBELOW', (0, 0), (-1, -2), 0.6, NAVY), ('TOPPADDING', (0, 0), (-1, -1), 5),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    S += [t, PageBreak()]
    # --- zonas
    for (n, name, motto, desc, foes) in ZONES:
        S += [Paragraph('ZONA %d' % n, KICK), Paragraph(name, H1),
              Paragraph(motto, ParagraphStyle('m', parent=P, fontName='FiraI', textColor=MAG, fontSize=12)),
              Paragraph(desc, P), Paragraph('<b>Habitantes:</b> ' + foes, P),
              grid([[shot('l%d_548.png' % n, 57 * mm), shot('l%d_590.png' % n, 57 * mm), shot('l%d_630.png' % n, 57 * mm)],
                    [Paragraph('CH1', CAP), Paragraph('CH2', CAP), Paragraph('CH3', CAP)]], [59 * mm] * 3),
              Spacer(1, 4 * mm), Paragraph('Mapa completo de la zona (canal 1)', H2),
              img(os.path.join(GEN, 'pv_l%d_ch1.png' % n), 176 * mm),
              Paragraph('Tres relés que activar, la puerta del transmisor y, a la derecha, la arena del guardián.', CAP),
              PageBreak()]
    # --- guardianes
    S += [Paragraph('LA RED DE TRANSMISIÓN', KICK), Paragraph('Los guardianes', H1),
          Paragraph('Cada transmisor está custodiado por una aberración electrónica. Ninguno tiene un rincón seguro: quedarse quieto en un borde no sirve. Todos avisan antes de atacar y todos tienen un punto débil que se abre.', P)]
    for (n, name, tag, atk, tip) in BOSSES:
        S += [CondPageBreak(95 * mm), Paragraph('%d · %s' % (n, name.upper()), H2),
              Paragraph(tag, ParagraphStyle('tg', parent=P, fontName='FiraI', textColor=MAG)),
              grid([[shot('b%d_900.png' % n, 57 * mm), shot('b%d_1150.png' % n, 57 * mm), shot('b%d_1400.png' % n, 57 * mm)]], [59 * mm] * 3),
              Paragraph('<b>Ataques:</b> ' + atk, P), Paragraph('<b>Cómo vencerlo:</b> ' + tip, P)]
    S += [PageBreak()]
    # --- final
    S += [Paragraph('ATENCIÓN: DESVELA EL FINAL', KICK), Paragraph('El año que nunca llegó', H1),
          Paragraph('Cuando la Carta de Ajuste se apaga, el calendario vuelve a moverse y Hong Kong entra, por fin, en 1998. Wong vuelve a casa agotado, se deja caer en el sofá y enciende la televisión...', P),
          grid([[shot('fin_1900.png', 85 * mm), shot('fin_2100.png', 85 * mm)],
                [Paragraph('1 de enero de 1998.', CAP), Paragraph('De vuelta a casa.', CAP)],
                [shot('fin_2300.png', 85 * mm), shot('fin_2560.png', 85 * mm)],
                [Paragraph('...y la tele dice: 1 de enero de 1997.', CAP), Paragraph('¡¿Otra vez 1997?!', CAP)]], [89 * mm, 89 * mm]),
          Paragraph('El final rinde homenaje a <i>Hong Kong 97</i> con una marcha original compuesta para la ocasión.', P),
          PageBreak()]
    # --- contraportada
    S += [Spacer(1, 40 * mm), shot('scr_60.png', 150 * mm), Spacer(1, 12 * mm),
          Paragraph('Cinco zonas. Tres canales. Una sola realidad que recuperar.', PC),
          Spacer(1, 10 * mm), Paragraph(CREDIT, ParagraphStyle('cc', parent=P, alignment=TA_CENTER, textColor=GOLD, fontName='Fira')),
          Paragraph('Hong Kong 98 V1.0 para Sega Master System · © 2026 Tony C. Ware', ParagraphStyle('cc2', parent=P, alignment=TA_CENTER))]
    doc.build(S)
    return path


# ====================================================================== estilo claro (memoria e instrucciones)
def light_doc(path, title, header):
    PW, PH = A4

    def bg(c, d):
        c.saveState()
        c.setFillColor(INK)
        c.rect(0, PH - 14 * mm, PW, 14 * mm, stroke=0, fill=1)
        c.setFillColor(MAG)
        c.rect(0, PH - 15.2 * mm, PW, 1.2 * mm, stroke=0, fill=1)
        c.setFont('Anton', 11)
        c.setFillColor(GOLD)
        c.drawString(18 * mm, PH - 9.5 * mm, 'HONG KONG 98')
        c.setFillColor(colors.white)
        c.drawRightString(PW - 18 * mm, PH - 9.5 * mm, header)
        c.setFont('Fira', 8)
        c.setFillColor(colors.HexColor('#777799'))
        c.drawString(18 * mm, 10 * mm, '© 2026 Tony C. Ware · V1.0')
        c.drawRightString(PW - 18 * mm, 10 * mm, '%d' % d.page)
        c.restoreState()

    def first(c, d):
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, 0, PW, PH, stroke=0, fill=1)
        c.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=22 * mm,
                          bottomMargin=18 * mm, title=title, author='Tony C. Ware')
    doc.addPageTemplates([PageTemplate('first', [Frame(18 * mm, 18 * mm, PW - 36 * mm, PH - 36 * mm)], onPage=first),
                          PageTemplate('page', [Frame(18 * mm, 16 * mm, PW - 36 * mm, PH - 38 * mm)], onPage=bg)])
    return doc


LH1 = ParagraphStyle('lh1', fontName='Anton', fontSize=24, leading=28, textColor=INK, spaceBefore=4, spaceAfter=6, keepWithNext=1)
LH2 = ParagraphStyle('lh2', fontName='Anton', fontSize=15, leading=19, textColor=MAG, spaceBefore=8, spaceAfter=3, keepWithNext=1)
LP = ParagraphStyle('lp', fontName='Fira', fontSize=10.2, leading=14.5, textColor=colors.HexColor('#222233'), alignment=TA_JUSTIFY, spaceAfter=5)
LB = ParagraphStyle('lb', parent=LP, leftIndent=12, bulletIndent=2, spaceAfter=3)
LCAP = ParagraphStyle('lcap', fontName='FiraI', fontSize=8.5, leading=11, textColor=colors.HexColor('#666688'), alignment=TA_CENTER, spaceAfter=6)
LMONO = ParagraphStyle('lm', fontName='Mono', fontSize=8.3, leading=11, textColor=colors.HexColor('#222233'))


def bullets(items, style=LB):
    return [Paragraph(t, style, bulletText='•') for t in items]


def table(rows, widths, head=True):
    t = Table([[Paragraph(str(c), ParagraphStyle('tc', parent=LP, fontSize=9, leading=12, alignment=TA_LEFT,
                                                   textColor=colors.white if (head and i == 0) else colors.HexColor('#222233'),
                                                   fontName='FiraB' if (head and i == 0) else 'Fira'))
                for c in r] for i, r in enumerate(rows)], colWidths=widths, repeatRows=1 if head else 0)
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#ccccdd')),
          ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f2f1fa')])]
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), INK))
    t.setStyle(TableStyle(st))
    return t


def front(title, sub):
    T = ParagraphStyle('ft', fontName='Anton', fontSize=40, leading=44, textColor=GOLD, alignment=TA_CENTER)
    T2 = ParagraphStyle('ft2', fontName='Anton', fontSize=20, leading=24, textColor=CYAN, alignment=TA_CENTER)
    T3 = ParagraphStyle('ft3', fontName='FiraL', fontSize=12, leading=17, textColor=PALE, alignment=TA_CENTER)
    return [Spacer(1, 25 * mm), shot('scr_60.png', 150 * mm), Spacer(1, 14 * mm), Paragraph(title, T),
            Spacer(1, 4 * mm), Paragraph(sub, T2), Spacer(1, 14 * mm),
            Paragraph('Hong Kong 98: El año que no existió · V1.0 · Sega Master System', T3),
            Paragraph(CREDIT, ParagraphStyle('ft4', parent=T3, textColor=GOLD)),
            Paragraph('© 2026 Tony C. Ware', T3), NextPageTemplate('page'), PageBreak()]


# ====================================================================== MEMORIA Y DIRECCION
def memoria():
    path = os.path.join(OUTDIR, 'HK98_MEMORIA_Y_DIRECCION.pdf')
    doc = light_doc(path, 'Hong Kong 98 - Memoria del proyecto y dirección', 'MEMORIA DEL PROYECTO Y DIRECCIÓN')
    S = front('MEMORIA DEL PROYECTO', 'Y DIRECCIÓN')
    S += [Paragraph('1. Autoría y dirección', LH1),
          Paragraph('<i>Hong Kong 98: El año que no existió</i> es una obra de <b>Tony C. Ware</b>, que firma la historia, el guion, la dirección y la planificación del proyecto. El juego nace de su paquete de preproducción: documento de diseño, atlas visual de referencia, conceptos de pantalla y carátulas. Lo presenta como una secuela apócrifa de <i>Hong Kong 97</i>.', LP),
          Paragraph('La implementación técnica (motor Z80, gráficos de 8 bits, música para el PSG y herramientas) se hizo con Claude siguiendo su dirección, en sesiones de prueba y corrección: él juega cada construcción en Kega Fusion, apunta lo que ve y decide; después se construye la siguiente.', LP),
          Paragraph('1.1 Decisiones de dirección', LH2)]
    S += bullets([
        '<b>Diseño original:</b> tres canales de realidad (CH1 realidad, CH2 publicidad, CH3 interferencia), tres relés por zona, cinco zonas y cinco guardianes, tal como estaban en su documento de diseño.',
        '<b>Prioridad de producción:</b> primero una fase completa con su jefe para probar la diversión; solo después, el resto. Tras jugar la fase 1 ("muy divertido, como esperaba por mi diseño") ordenó hacer las cuatro restantes.',
        '<b>Softlocks:</b> los considera un fallo grave. Se exige que desde cualquier punto alcanzable se pueda volver a todos los relés y a la puerta.',
        '<b>Sonido:</b> el ruido de estática molesta; solo lo justo y necesario. Se quitó la percusión de ruido de toda la música.',
        '<b>Canales obligatorios:</b> si una zona obliga a usar CH3, la estática no debe poder saltarse. Nada de obstáculos entre la estática y el relé que obliguen a saltos al milímetro.',
        '<b>Acabado:</b> carteles con letras centrados y rematados; nada que se pegue al marcador; nombres que quepan siempre.',
        '<b>Jefes:</b> sin rincones seguros desde los que ganar sin moverse.',
        '<b>Identidad:</b> pantalla de título propia, "como merece Master System", en lugar de la carátula; créditos "© 2026 Tony C. Ware".',
        '<b>Final:</b> homenaje a <i>Hong Kong 97</i> con un Wong estilo anime que descubre que ha vuelto a 1997.',
        '<b>Historia oficial:</b> redactada por él para el atlas ilustrado; el prólogo del juego se reescribió con sus frases.',
    ])
    S += [Paragraph('2. Cronología de construcciones', LH1),
          table([['Construcción', 'Contenido', 'Origen de los cambios'],
                 ['1', 'Fase 1 completa con jefe, título, prólogo, HUD, tres canales, música y efectos. Ensamblador y emulador propios.', 'Prioridad 3 del documento de diseño.'],
                 ['2', 'Escalones de vuelta en los edificios altos; comprobador automático de softlocks.', 'Tony: softlock por no poder volver atrás.'],
                 ['2b', 'Arreglo del canal de ruido descontrolado; selector de dificultad.', 'Tony: vídeo con ruido continuo; la dificultad no se podía elegir.'],
                 ['3', 'Juego completo: 5 zonas, 4 enemigos nuevos, 4 jefes nuevos, final; aviso de relés y flechas.', 'Tony: "haz todo el resto con esas mejoras".'],
                 ['3b', 'Estrellas que tapaban edificios en la fase 1.', 'Tony: fallos gráficos en la fase 1.'],
                 ['4', 'Diez puntos de su lista de prueba, título propio y final nuevo.', 'Tony: sesión de prueba anotada punto por punto.'],
                 ['V1.0', 'Versión final con créditos de autoría, prólogo oficial y documentación.', 'Tony: cierre del proyecto.']],
                [24 * mm, 88 * mm, 62 * mm]),
          Paragraph('2.1 La lista de prueba de la construcción 3', LH2)]
    S += bullets(['Estática saltable en el metro → muros de suelo a techo y comprobación de canal obligatorio.',
                  'Carteles descentrados → generador de carteles centrados que se recolocan solos.',
                  'Softlock en la sala del relé 2 del metro (caja pegada al edificio) → comprobador con el ancho real de Wong.',
                  'Plató de televisión vacío y focos pegados al marcador → decorado nuevo.',
                  'Nombre del jefe cortado → barra de vida en columnas fijas y comprobador de textos.',
                  'Cajas delante de las salas de estática → fuera todas.',
                  'Caja registradora vencible desde un borde → lluvia de monedas a toda la pantalla y prueba de bordes en los cinco jefes.',
                  'Final más bonito con homenaje → escenas nuevas y marcha original.',
                  'Título sin carátula → logotipo propio.'])
    S += [PageBreak(), Paragraph('3. Diseño técnico', LH1),
          Paragraph('3.1 Máquina y memoria', LH2),
          table([['Elemento', 'Uso'],
                 ['CPU', 'Z80 a 3,58 MHz. Uso medio en juego: 29-44 % del fotograma (NTSC), menos en PAL.'],
                 ['ROM', '256 KB con mapper Sega (16 bancos, ~145 KB ocupados). Cabecera TMR SEGA con suma de control.'],
                 ['Bancos', '0-1 código y datos fijos · 2 título · 3 Wong y escena de casa · 4-8 una zona por banco · 9-10 escenas del final.'],
                 ['VRAM', 'Tiles de zona 0-175 (123-160 usados), fuente 176-250, sprites desde 256 (113 de 192), tabla de nombres en $3800, SAT en $3F00.'],
                 ['Pantalla', 'Modo 4, 256×192. Marcador de 2 filas fijas con el bloqueo de scroll del VDP; 22 filas de juego con scroll horizontal.'],
                 ['RAM', '8 KB: estado de juego, 8 entidades, 3 balas de Wong, 8 proyectiles enemigos, colas de VBlank, sonido.']],
                [30 * mm, 144 * mm]),
          Paragraph('3.2 Motor', LH2)]
    S += bullets([
        '<b>Canales por paleta:</b> cambiar de canal reescribe 16 colores; las plataformas de anuncio y la estática se dibujan con colores que se funden con el fondo en los otros canales. La colisión de cada tipo de bloque depende del canal.',
        '<b>Niveles por bloques:</b> cada zona es un mapa de 256×22 bloques en su propio banco con disposición fija (tablas de bloques, direcciones de columna, cabecera, objetos, mapa y tiles), así el mismo código sirve para las cinco.',
        '<b>VBlank presupuestado:</b> en cada VBlank se suben los sprites, la paleta, una columna de scroll, los parches de tiles, el fotograma de Wong y, como mucho, una sección del marcador.',
        '<b>Entidades:</b> 8 huecos con apariciones según la posición de la cámara y el canal; parpadeo rotatorio para el límite de 8 sprites por línea.',
        '<b>Jefes:</b> motor genérico con listas de ataques (brazos, lluvia, ruedas, escupitajos, titulares, anillos, núcleo abierto) y nodos destruibles.',
        '<b>Sonido:</b> reproductor de 3 canales de tono con envolventes; efectos en el tercer canal; el ruido solo en explosiones cortas.'])
    S += [Paragraph('3.3 Herramientas (banco de trabajo)', LH2),
          table([['Herramienta', 'Función'],
                 ['z80asm.py', 'Ensamblador Z80 propio de dos pasadas, con bancos y relajación automática de saltos.'],
                 ['smsemu (C)', 'Emulador de pruebas: Z80 completo, VDP por línea, PSG a WAV, guiones de mando, capturas, avisos de VRAM fuera de tiempo, contador de golpes.'],
                 ['make_assets.py / levels.py / levelkit.py', 'Gráficos, sprites y las cinco zonas generados por código.'],
                 ['reach_check.py', 'Comprobador de softlocks y de canales obligatorios con el ancho real de Wong.'],
                 ['check_text.py', 'Ningún texto se sale de su sitio.'],
                 ['make_title.py / make_ending.py', 'Título propio y escenas del final.'],
                 ['make_music.py', 'Compilador MML a datos PSG.'],
                 ['playtest.py', 'Partidas guionizadas con capturas.'],
                 ['make_docs.py', 'Esta documentación.']],
                [52 * mm, 122 * mm]),
          Paragraph('4. Verificación', LH1)]
    S += bullets(['Cada construcción ejecuta el comprobador de softlocks y de canales obligatorios sobre las cinco zonas, y el de textos.',
                  'Barrido de las cinco zonas y los cinco jefes en NTSC y PAL: 0 escrituras de VRAM fuera del VBlank.',
                  'Prueba de rincones seguros: Wong quieto en el borde izquierdo, el centro y el borde derecho de cada arena recibe entre 5 y 19 golpes en 45 segundos.',
                  'Recorrido completo del final y vuelta al título.'])
    S += [Paragraph('5. Lecciones aprendidas', LH1)]
    S += bullets(['Un comprobador de alcanzabilidad solo vale si modela el tamaño real del personaje: con una columna de ancho no vio un hueco de 8 píxeles donde Wong (12) no cabía.',
                  'Comprobar que un canal es <i>obligatorio</i> es tan importante como comprobar que se puede terminar.',
                  'Las reestructuraciones grandes reintroducen fallos pequeños (las estrellas): repasar las capturas de todas las zonas tras cada cambio de generador.',
                  'El VBlank de la Master System es corto: repartir las actualizaciones del marcador entre fotogramas.',
                  'Un error de registro en el reproductor de sonido puede sonar como "ruido de estática": el registro de escrituras del PSG en el emulador lo encontró en minutos.',
                  'La mejor fuente de calidad fue la sesión de prueba de Tony con capturas y una lista numerada.'])
    doc.build(S)
    return path


# ====================================================================== INSTRUCCIONES
def instrucciones():
    path = os.path.join(OUTDIR, 'HK98_INSTRUCCIONES.pdf')
    doc = light_doc(path, 'Hong Kong 98 - Instrucciones', 'INSTRUCCIONES')
    S = front('INSTRUCCIONES', 'MANUAL DEL JUGADOR')
    S += [Paragraph('La historia', LH1)]
    for kind, txt in STORY[1:5]:
        S.append(Paragraph(txt, LP))
    S += [Paragraph('<i>La historia completa está en el Atlas ilustrado. Historia escrita, dirigida y planificada por Tony C. Ware.</i>', LCAP),
          Paragraph('Cómo empezar', LH1),
          Paragraph('Inserta el cartucho (o carga la ROM <b>hk98.sms</b> en tu emulador o flashcart) y enciende la consola. En la pantalla de título elige la dificultad con <b>izquierda/derecha</b> (Normal, Difícil o Pesadilla) y pulsa el <b>botón 1</b>. Pulsa 1 para saltar el prólogo.', LP),
          table([['Dificultad', 'Energía de Wong', 'Diferencias'],
                 ['Normal', '4 celdas', '—'],
                 ['Difícil', '3 celdas', 'Enemigos más rápidos, jefes con más vida.'],
                 ['Pesadilla', '2 celdas', 'Aún más rápidos; cupones más veloces.']],
                [32 * mm, 36 * mm, 106 * mm]),
          Paragraph('Controles', LH1),
          table([['Mando', 'Acción'],
                 ['Cruceta izquierda/derecha', 'Caminar'],
                 ['Abajo', 'Agacharse (el disparo sale más bajo)'],
                 ['Botón 2', 'Saltar (más alto cuanto más tiempo lo mantengas)'],
                 ['Botón 1', 'Disparar el desmagnetizador (mantener = ráfaga)'],
                 ['Arriba + botón 1', 'Disparar hacia arriba'],
                 ['Arriba (delante de un relé)', 'Activar el relé'],
                 ['Abajo + 1 + 2', 'Cambiar de canal: CH1 → CH2 → CH3 → CH1'],
                 ['PAUSE (consola)', 'Pausa']],
                [62 * mm, 112 * mm]),
          Paragraph('Los tres canales', LH1),
          grid([[shot('l1_548.png', 55 * mm), shot('l1_590.png', 55 * mm), shot('l1_630.png', 55 * mm)]], [58 * mm] * 3)]
    S += bullets(['<b>CH1 · La realidad.</b> La ciudad tal como es.',
                  '<b>CH2 · La publicidad.</b> Los anuncios luminosos se vuelven plataformas sólidas (en los otros canales solo se ve su contorno). Aquí viven las mascotas publicitarias.',
                  '<b>CH3 · La interferencia.</b> La estática y las vitrinas se atraviesan. Vagan los televisores fantasma.',
                  'Al cambiar, Wong queda protegido un instante. Si el cambio le dejara dentro de un muro, el desmagnetizador zumba y no cambia: cambiar de canal nunca mata.'])
    S += [CondPageBreak(80 * mm), Paragraph('El marcador', LH1),
          shot('hud.png', 174 * mm), Spacer(1, 3 * mm),
          table([['Elemento', 'Significado'],
                 ['Cara × número', 'Vidas restantes'],
                 ['Celdas', 'Energía de Wong'],
                 ['CH1 / CH2 / CH3', 'Canal actual (con el color del canal)'],
                 ['Tres cuadros', 'Relés de la zona: se llenan al activarlos'],
                 ['Seis cifras', 'Puntuación'],
                 ['Segunda fila', 'Nombre de la zona, pistas, avisos y la vida del guardián']],
                [44 * mm, 130 * mm]),
          Paragraph('Relés y transmisores', LH1),
          Paragraph('En cada zona hay <b>tres relés</b>. Ponte delante de cada uno y pulsa <b>arriba</b>. Los relés apagados llevan una flecha encima. Cuando los tres están activos, se abre la puerta del transmisor (las barras de energía). Si la tocas antes, el marcador te dice cuántos faltan. Detrás espera el guardián de la zona. Puedes volver atrás en cualquier momento a por un relé olvidado.', LP),
          Paragraph('Vida, puntos de control y continuaciones', LH1)]
    S += bullets(['Cada golpe resta una celda. Sin celdas, se pierde una vida y se vuelve al último punto de control de la zona. Los relés activados se conservan.',
                  'Caer a las vías o al vacío cuesta una vida.',
                  'Tras perder la última vida: GAME OVER con tu puntuación y, si te quedan continuaciones (3), cuenta atrás para seguir con el botón 1.',
                  'Al superar una zona: bonus por tiempo (5000 en menos de 3 minutos, 3000 en menos de 4, 1000 en menos de 5).'])
    S += [Paragraph('Puntuación', LH2),
          table([['Acción', 'Puntos'], ['Televisor hostil', '100'], ['Televisor fantasma', '150'], ['Mascota publicitaria', '200'],
                 ['Inspector del metro', '300'], ['Robot / Presentador portátil', '400'], ['Antena parásita', '500'],
                 ['Cortar un cupón o una moneda', '10'], ['Batería con la energía llena', '500'], ['Activar un relé', '1000'],
                 ['Impacto al punto débil de un guardián', '50'], ['Derrotar a un guardián', '10000']],
                [110 * mm, 64 * mm]),
          Paragraph('Enemigos', LH1)]
    rows = [['', 'Enemigo', 'Canal', 'Cómo es']]
    for (sp, name, ch, desc, stats) in ENEMIES:
        rows.append([img(os.path.join(DOC, sp), 13 * mm), name, ch, desc + ' (' + stats + ')'])
    t = Table([[r[0] if isinstance(r[0], Image) else '', Paragraph(r[1], ParagraphStyle('e', parent=LP, fontName='FiraB', fontSize=9)),
                Paragraph(r[2], ParagraphStyle('e2', parent=LP, fontSize=9)), Paragraph(r[3], ParagraphStyle('e3', parent=LP, fontSize=9, leading=12))]
               for r in rows], colWidths=[18 * mm, 36 * mm, 20 * mm, 100 * mm])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#ccccdd')),
                           ('BACKGROUND', (0, 0), (0, -1), NAVY)]))
    S += [t, Paragraph('Las zonas', LH1)]
    S += bullets(['<b>%d. %s</b> — %s' % (n, name, desc) for (n, name, motto, desc, foes) in ZONES])
    S += [Paragraph('Los guardianes', LH1)]
    S += bullets(['<b>%s</b> (zona %d). %s' % (name, n, tip) for (n, name, tag, atk, tip) in BOSSES])
    S += [Paragraph('Trucos (en la pantalla de título)', LH1),
          table([['Combinación', 'Efecto'],
                 ['Abajo, abajo, 1', 'Modo invencible (aparece "MODO INVENCIBLE")'],
                 ['Arriba ×3', 'Selector de zona: "EMPEZAR EN FASE n". Cada arriba de más avanza la zona.']],
                [50 * mm, 124 * mm]),
          Paragraph('Consejos', LH1)]
    S += bullets(['Busca las flechas doradas: marcan los relés que aún no has activado.',
                  'Los disparos cortan cupones, monedas y orbes, pero no ruedas ni titulares: a esos, sáltalos o agáchate.',
                  'El inspector del metro no puede bloquear lo que le llega por la espalda.',
                  'Ante una antena parásita, aléjate o destrúyela antes de su pulso.',
                  'Los guardianes avisan siempre: aprende la señal de cada ataque.'])
    S += [Spacer(1, 6 * mm), Paragraph(CREDIT + '<br/>© 2026 Tony C. Ware', LCAP)]
    doc.build(S)
    return path


if __name__ == '__main__':
    for fn in (atlas, memoria, instrucciones):
        print(fn())
