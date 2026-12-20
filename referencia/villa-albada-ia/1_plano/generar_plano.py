"""Villa Albada - generador del plano (Paso 1).
Una sola fuente de verdad: los datos geométricos se exportan a villa_data.json
para que el modelo 3D (Paso 2) use exactamente las mismas medidas.
Coordenadas en metros: x hacia el ESTE, y hacia el SUR (norte arriba en el plano).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
S = 40  # px por metro (escala gráfica)

# ---------------------------------------------------------------- DATOS
FLOOR_TO_FLOOR = 3.15
SLAB = 0.30

def W(x1, y1, x2, y2): return [x1, y1, x2, y2]

# openings: o = 'h' (muro horizontal, tramo a..b en x) | 'v' (muro vertical, tramo a..b en y)
# c1..c2 = espesor del muro en la otra coordenada. swing +1/-1 = hacia +y/+x o -y/-x. hinge 'a'|'b'
def D(o, a, b, c1, c2, swing, hinge='a', head=2.10, kind='door'):
    return dict(type=kind, o=o, a=a, b=b, c1=c1, c2=c2, swing=swing, hinge=hinge, sill=0.0, head=head)
def Wn(o, a, b, c1, c2, sill=0.90, head=2.20, kind='window'):
    return dict(type=kind, o=o, a=a, b=b, c1=c1, c2=c2, sill=sill, head=head)
def G(o, a, b, c1, c2, head=2.40):
    return dict(type='gap', o=o, a=a, b=b, c1=c1, c2=c2, sill=0.0, head=head)

PB = dict(
    id='PB', title='PLANTA BAJA', level=0.00, footprint=[0, 0, 16, 10],
    walls=[
        W(0, 0, 16, 0.30), W(0, 9.70, 16, 10), W(0, 0, 0.30, 10), W(15.70, 0, 16, 10),   # exteriores 30 cm
        W(11.70, 0.30, 12.00, 9.70),                                                    # muro de carga 30 cm
        W(0.30, 4.70, 11.70, 4.82), W(12.00, 4.70, 15.70, 4.82),                        # tabiques 12 cm
        W(5.00, 0.30, 5.12, 4.70), W(7.00, 0.30, 7.12, 4.70),
        W(5.12, 2.40, 7.00, 2.52), W(12.00, 2.40, 15.70, 2.52),
    ],
    openings=[
        # fachada norte (y 0..0.30)
        D('h', 8.20, 9.40, 0, 0.30, +1, 'a', head=2.60, kind='door_main'),
        Wn('h', 1.40, 3.90, 0, 0.30, 1.05, 2.15),
        Wn('h', 5.60, 6.50, 0, 0.30, 1.50, 2.15),
        # fachada sur (y 9.70..10)
        Wn('h', 1.00, 5.00, 9.70, 10, 0.0, 2.60, 'sliding'),
        Wn('h', 6.00, 11.00, 9.70, 10, 0.0, 2.60, 'sliding'),
        Wn('h', 12.80, 14.90, 9.70, 10, 0.0, 2.60, 'sliding'),
        # fachada oeste (x 0..0.30)
        Wn('v', 1.50, 3.50, 0, 0.30, 1.05, 2.15),
        Wn('v', 6.00, 8.50, 0, 0.30, 0.0, 2.60),
        # fachada este (x 15.70..16)
        D('v', 0.90, 1.80, 15.70, 16, +1, 'a', head=2.10),
        Wn('v', 3.00, 4.00, 15.70, 16, 1.50, 2.15),
        Wn('v', 6.20, 8.20, 15.70, 16, 0.90, 2.40),
        # interiores
        G('h', 1.30, 3.70, 4.70, 4.82),
        G('h', 7.60, 9.60, 4.70, 4.82),
        D('v', 0.90, 1.72, 5.00, 5.12, -1),
        D('v', 3.40, 4.22, 7.00, 7.12, +1, 'b'),
        D('h', 14.40, 15.22, 4.70, 4.82, -1, 'b'),
        D('v', 5.30, 6.12, 11.70, 12.00, +1),
    ],
    rooms=[
        dict(name='Cocina', r=[0.30, 0.30, 5.00, 4.70]),
        dict(name='Lavadero', r=[5.12, 0.30, 7.00, 2.40], wet=1),
        dict(name='Aseo', r=[5.12, 2.52, 7.00, 4.70], wet=1),
        dict(name='Vestíbulo', r=[7.12, 0.30, 10.50, 4.70]),
        dict(name='Escalera', r=[10.50, 0.30, 11.70, 4.70], hide=1),
        dict(name='Salón-comedor', r=[0.30, 4.82, 11.70, 9.70]),
        dict(name='Instalaciones', r=[12.00, 0.30, 15.70, 2.40], wet=1),
        dict(name='Baño 2', r=[12.00, 2.52, 15.70, 4.70], wet=1),
        dict(name='Dormitorio 4', r=[12.00, 4.82, 15.70, 9.70]),
    ],
    stair=dict(r=[10.50, 0.30, 11.70, 4.70], risers=18, dir='S', label='SUBE'),
    extras=[dict(kind='porch', r=[0, 10, 12, 13], name='Porche con pérgola de madera  12,00 × 3,00')],
)

P1 = dict(
    id='P1', title='PLANTA PRIMERA', level=FLOOR_TO_FLOOR, footprint=[0, 0, 12, 10],
    walls=[
        W(0, 0, 12, 0.30), W(0, 9.70, 12, 10), W(0, 0, 0.30, 10), W(11.70, 0, 12, 10),
        W(3.00, 0.30, 3.12, 4.70), W(5.00, 0.30, 5.12, 9.70), W(7.00, 0.30, 7.12, 4.70),
        W(10.38, 0.30, 10.50, 4.70),
        W(0.30, 4.70, 5.00, 4.82), W(5.12, 4.70, 10.50, 4.82),
        W(5.12, 6.02, 11.70, 6.14), W(8.35, 6.14, 8.47, 9.70),
    ],
    openings=[
        Wn('h', 0.90, 2.40, 0, 0.30, 1.50, 2.15),
        Wn('h', 5.60, 6.50, 0, 0.30, 1.50, 2.15),
        Wn('h', 7.80, 9.80, 0, 0.30, 0.90, 2.20),
        Wn('h', 10.70, 11.50, 0, 0.30, 0.30, 2.60),
        Wn('h', 1.00, 4.30, 9.70, 10, 0.0, 2.60, 'sliding'),
        Wn('h', 5.80, 7.70, 9.70, 10, 0.0, 2.60, 'sliding'),
        Wn('h', 9.10, 11.00, 9.70, 10, 0.0, 2.60, 'sliding'),
        Wn('v', 6.00, 8.50, 0, 0.30, 0.90, 2.40),
        Wn('v', 7.00, 8.60, 11.70, 12, 0.90, 2.40),
        D('v', 5.00, 5.82, 11.70, 12.00, +1, 'a', head=2.30, kind='door_glass'),
        D('h', 1.40, 2.22, 4.70, 4.82, -1),
        D('h', 3.60, 4.42, 4.70, 4.82, -1, 'b'),
        D('v', 5.10, 5.92, 5.00, 5.12, -1),
        D('h', 5.60, 6.42, 4.70, 4.82, -1),
        D('h', 7.60, 8.42, 4.70, 4.82, -1),
        D('h', 7.30, 8.12, 6.02, 6.14, +1, 'b'),
        D('h', 9.40, 10.22, 6.02, 6.14, +1),
    ],
    rooms=[
        dict(name='Baño principal', r=[0.30, 0.30, 3.00, 4.70], wet=1),
        dict(name='Vestidor', r=[3.12, 0.30, 5.00, 4.70]),
        dict(name='Dormitorio principal', r=[0.30, 4.82, 5.00, 9.70]),
        dict(name='Baño 3', r=[5.12, 0.30, 7.00, 4.70], wet=1),
        dict(name='Estudio', r=[7.12, 0.30, 10.38, 4.70]),
        dict(name='Escalera', r=[10.50, 0.30, 11.70, 4.70], hide=1),
        dict(name='Distribuidor', r=[5.12, 4.82, 11.70, 6.02]),
        dict(name='Dormitorio 2', r=[5.12, 6.14, 8.35, 9.70]),
        dict(name='Dormitorio 3', r=[8.47, 6.14, 11.70, 9.70]),
    ],
    stair=dict(r=[10.50, 0.30, 11.70, 4.70], risers=18, dir='N', label='BAJA'),
    extras=[
        dict(kind='terrace', r=[12.00, 0, 16, 10], name='Terraza transitable', sub='sobre Dormitorio 4 · 3,85 × 9,70'),
        dict(kind='pergola_below', r=[0, 10, 12, 13], name='Pérgola del porche (en PB)'),
    ],
)

PROJECT = dict(
    name='Villa Albada', location='Altea (Alicante) · Costa Blanca',
    style='Mediterráneo contemporáneo',
    plot=dict(w=30, d=34, note='Parcela 30 × 34 m; villa a 8 m del lindero norte (calle); jardín y piscina al sur, hacia el mar'),
    pool=dict(r=[2, 14.5, 14, 18.5], depth=1.5),
    floor_to_floor=FLOOR_TO_FLOOR, slab=SLAB, parapet=0.50, terrace_parapet=1.00,
    materials=dict(
        render='Revoco de cal blanco roto (#F2EEE6)',
        stone='Zócalo y muro de mampostería en piedra caliza local (#CDBFA6)',
        wood='Pérgola y lamas de madera de iroko (#8A5A3B)',
        frames='Carpintería de aluminio bronce oscuro (#3A332C)',
        floor='Pavimento de travertino claro (#E6DCCB)',
        roof='Cubierta plana invertida con grava blanca',
    ),
    floors=[PB, P1],
)

# ---------------------------------------------------------------- SVG
out = []
def add(s): out.append(s)
def f2(v): return f"{v:.2f}".replace('.', ',')

COL_WALL = '#2a2724'; COL_FLOOR = '#f7f2ea'; COL_WET = '#e6edf0'; COL_LINE = '#5a534c'
COL_DIM = '#8a3b2e'; COL_BG = '#fbf9f5'

def T(x, y, txt, size=12, weight='normal', anchor='middle', fill='#2a2724', extra=''):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" {extra}>{txt}</text>')

def draw_floor(F, ox, oy):
    X = lambda x: ox + x * S
    Y = lambda y: oy + y * S
    def rect(r, fill, stroke='none', sw=0, extra=''):
        add(f'<rect x="{X(r[0]):.1f}" y="{Y(r[1]):.1f}" width="{(r[2]-r[0])*S:.1f}" height="{(r[3]-r[1])*S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def line(x1, y1, x2, y2, stroke=COL_LINE, sw=1, extra=''):
        add(f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    # extras (bajo el edificio)
    for e in F['extras']:
        r = e['r']
        if e['kind'] == 'porch':
            rect(r, 'url(#deck)', COL_LINE, 1, 'stroke-dasharray="6 4"')
            for i in range(1, 12):
                line(i, r[1], i, r[3], '#b59a7e', 0.8)
            T(X((r[0]+r[2])/2), Y(r[3]) - 10, e['name'], 11, 'normal', fill='#6b5a48')
        if e['kind'] == 'terrace':
            rect(r, 'url(#tiles)', COL_LINE, 1)
            rect([r[2]-0.15, r[1], r[2], r[3]], COL_WALL)
            rect([r[0], r[1], r[2], r[1]+0.15], COL_WALL)
            rect([r[0], r[3]-0.15, r[2], r[3]], COL_WALL)
            cx_t = X((r[0]+r[2])/2) - 3
            T(cx_t, Y(7.2), 'Terraza', 13, 'bold')
            T(cx_t, Y(7.2)+16, 'transitable', 13, 'bold')
            T(cx_t, Y(7.2)+33, '37,35 m²', 11, fill='#5a534c')
            T(cx_t, Y(7.2)+48, '3,85 × 9,70', 10, fill='#8d857c')
            T(cx_t, Y(7.2)+63, '(sobre Dormitorio 4)', 9.5, fill='#8d857c')
        if e['kind'] == 'pergola_below':
            rect(r, 'none', '#9c8b78', 1, 'stroke-dasharray="3 4"')
            for i in range(1, 12):
                line(i, r[1], i, r[3], '#cdbfae', 0.6, 'stroke-dasharray="3 4"')
            T(X((r[0]+r[2])/2), Y(r[3]) - 10, e['name'], 11, fill='#8a7a68')

    # suelos de estancias
    for rm in F['rooms']:
        rect(rm['r'], COL_WET if rm.get('wet') else COL_FLOOR)

    # escalera
    st = F['stair']; r = st['r']; n = st['risers']; tread = (r[3]-r[1]) / (n-1)
    for i in range(1, n-1):
        y = r[1] + i * tread
        line(r[0], y, r[2], y, '#7c746b', 0.8)
    line(r[0], r[1], r[0], r[3], '#7c746b', 0.8); line(r[2], r[1], r[2], r[3], '#7c746b', 0.8)
    cx = (r[0]+r[2])/2
    if st['dir'] == 'S':   # sube hacia el sur (arranque al norte)
        add(f'<circle cx="{X(cx):.1f}" cy="{Y(r[1]+0.25):.1f}" r="3.5" fill="{COL_DIM}"/>')
        line(cx, r[1]+0.25, cx, r[3]-0.15, COL_DIM, 1.3, 'marker-end="url(#arrow)"')
        # línea de corte
        line(r[0], 2.9, r[2], 2.5, '#2a2724', 1.2)
    else:
        add(f'<circle cx="{X(cx):.1f}" cy="{Y(r[3]-0.25):.1f}" r="3.5" fill="{COL_DIM}"/>')
        line(cx, r[3]-0.25, cx, r[1]+0.2, COL_DIM, 1.3, 'marker-end="url(#arrow)"')
    T(X(cx), Y(2.2), st['label'], 9.5, 'bold', fill=COL_DIM, extra=f'transform="rotate(-90 {X(cx):.1f} {Y(2.2):.1f})" dy="-6"')
    T(X(cx) + 20, Y(r[3]) - 6, '', 9)

    # muros
    for w in F['walls']:
        rect(w, COL_WALL)

    # huecos
    for op in F['openings']:
        o, a, b, c1, c2 = op['o'], op['a'], op['b'], op['c1'], op['c2']
        rr = [a, c1, b, c2] if o == 'h' else [c1, a, c2, b]
        exterior = (c2 - c1) >= 0.29
        if op['type'] == 'gap':
            rect(rr, COL_FLOOR); continue
        rect(rr, '#ffffff' if exterior else COL_FLOOR)
        if op['type'] in ('window', 'sliding'):
            # jambas + vidrio
            if o == 'h':
                line(a, c1, b, c1, COL_LINE, 0.8); line(a, c2, b, c2, COL_LINE, 0.8)
                m = (c1+c2)/2
                if op['type'] == 'sliding':
                    mid = (a+b)/2
                    line(a, m-0.04, mid+0.15, m-0.04, '#2f6f8f', 2); line(mid-0.15, m+0.04, b, m+0.04, '#2f6f8f', 2)
                else:
                    line(a, m, b, m, '#2f6f8f', 2)
                line(a, c1, a, c2, COL_WALL, 1.2); line(b, c1, b, c2, COL_WALL, 1.2)
            else:
                line(c1, a, c1, b, COL_LINE, 0.8); line(c2, a, c2, b, COL_LINE, 0.8)
                m = (c1+c2)/2
                line(m, a, m, b, '#2f6f8f', 2)
                line(c1, a, c2, a, COL_WALL, 1.2); line(c1, b, c2, b, COL_WALL, 1.2)
            if op['sill'] == 0 and op['type'] == 'window':
                pass
        else:  # puertas
            w = b - a; sw = op['swing']
            hinge = a if op['hinge'] == 'a' else b
            other = b if op['hinge'] == 'a' else a
            face = c2 if sw > 0 else c1
            pts = []
            for k in range(0, 19):
                t = math.radians(90 * k / 18)
                along = hinge + (other - hinge) * math.cos(t) / abs(other - hinge) * w if False else hinge + math.copysign(w, other - hinge) * math.cos(t)
                perp = face + sw * w * math.sin(t)
                pts.append((along, perp) if o == 'h' else (perp, along))
            leaf_end = pts[-1]
            hp = (hinge, face) if o == 'h' else (face, hinge)
            col = '#2f6f8f' if op['type'] == 'door_glass' else COL_WALL
            line(hp[0], hp[1], leaf_end[0], leaf_end[1], col, 2 if op['type'] == 'door_main' else 1.4)
            d = 'M ' + ' L '.join(f'{X(px):.1f} {Y(py):.1f}' for px, py in pts)
            add(f'<path d="{d}" fill="none" stroke="#8d857c" stroke-width="0.8" stroke-dasharray="3 2"/>')

    # nombres y superficies
    for rm in F['rooms']:
        if rm.get('hide'): continue
        r = rm['r']; w = r[2]-r[0]; h = r[3]-r[1]; area = w*h
        rm['area'] = round(area, 2)
        cx, cy = X((r[0]+r[2])/2), Y((r[1]+r[3])/2)
        small = w < 2.2
        nm = rm['name']
        if rm['name'] == 'Dormitorio principal': cy -= 8
        if rm['name'] in ('Cocina',): cy += 18
        if rm['name'] == 'Vestíbulo': cy -= 22; cx -= 6
        if rm['name'] == 'Distribuidor': cy -= 2; cx -= 50
        fs = 11 if small else 13
        if rm['name'] == 'Distribuidor':
            T(cx, cy+4, f'{nm} · {f2(area)} m²', 11, 'bold'); continue
        T(cx, cy - 4, nm, fs, 'bold')
        T(cx, cy + 11, f'{f2(area)} m²', fs - 2, fill='#5a534c')
        T(cx, cy + 24, f'{f2(w)} × {f2(h)}', fs - 3, fill='#8d857c')

    # norte pequeño en cada planta no; cota de nivel
    T(X(F['footprint'][0]) + 6, Y(F['footprint'][3]) + 0, '', 10)

def dim_h(ox, oy, xs, y, ref_y, big=False):
    X = lambda x: ox + x * S; Y = lambda yy: oy + yy * S
    add(f'<line x1="{X(xs[0]):.1f}" y1="{Y(y):.1f}" x2="{X(xs[-1]):.1f}" y2="{Y(y):.1f}" stroke="{COL_DIM}" stroke-width="0.8"/>')
    for x in xs:
        add(f'<line x1="{X(x):.1f}" y1="{Y(ref_y):.1f}" x2="{X(x):.1f}" y2="{Y(y) + (4 if y<ref_y else -4):.1f}" stroke="{COL_DIM}" stroke-width="0.5" stroke-dasharray="2 2"/>')
        add(f'<line x1="{X(x)-4:.1f}" y1="{Y(y)+4:.1f}" x2="{X(x)+4:.1f}" y2="{Y(y)-4:.1f}" stroke="{COL_DIM}" stroke-width="1.4"/>')
    for x1, x2 in zip(xs, xs[1:]):
        T((X(x1)+X(x2))/2, Y(y) - 4, f2(x2-x1), 11 if big else 9.5, 'bold' if big else 'normal', fill=COL_DIM)

def dim_v(ox, oy, ys, x, ref_x, big=False):
    X = lambda xx: ox + xx * S; Y = lambda y: oy + y * S
    add(f'<line x1="{X(x):.1f}" y1="{Y(ys[0]):.1f}" x2="{X(x):.1f}" y2="{Y(ys[-1]):.1f}" stroke="{COL_DIM}" stroke-width="0.8"/>')
    for y in ys:
        add(f'<line x1="{X(ref_x):.1f}" y1="{Y(y):.1f}" x2="{X(x) + (4 if x<ref_x else -4):.1f}" y2="{Y(y):.1f}" stroke="{COL_DIM}" stroke-width="0.5" stroke-dasharray="2 2"/>')
        add(f'<line x1="{X(x)-4:.1f}" y1="{Y(y)+4:.1f}" x2="{X(x)+4:.1f}" y2="{Y(y)-4:.1f}" stroke="{COL_DIM}" stroke-width="1.4"/>')
    for y1, y2 in zip(ys, ys[1:]):
        cx, cy = X(x) - 4, (Y(y1)+Y(y2))/2
        T(cx, cy, f2(y2-y1), 11 if big else 9.5, 'bold' if big else 'normal', fill=COL_DIM, extra=f'transform="rotate(-90 {cx:.1f} {cy:.1f})"')

WIDTH, HEIGHT = 1660, 1120
O_PB = (100, 230); O_P1 = (900, 230)

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" font-family="Helvetica Neue, Helvetica, Arial, sans-serif">')
add('''<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#8a3b2e"/></marker>
<pattern id="tiles" width="24" height="24" patternUnits="userSpaceOnUse"><rect width="24" height="24" fill="#efe6d6"/><path d="M24 0 V24 H0" fill="none" stroke="#d9ccb6" stroke-width="1"/></pattern>
<pattern id="deck" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f4ece0"/></pattern>
</defs>''')
add(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{COL_BG}"/>')

# cabecera
T(60, 62, 'VILLA ALBADA', 30, 'bold', 'start', extra='letter-spacing="4"')
T(60, 90, 'Vivienda unifamiliar aislada · Altea (Alicante) · Estilo mediterráneo contemporáneo', 14, anchor='start', fill='#5a534c')
T(WIDTH - 60, 62, 'PLANO DE DISTRIBUCIÓN Y COTAS', 15, 'bold', 'end', fill='#5a534c', extra='letter-spacing="2"')
T(WIDTH - 60, 86, 'Escala gráfica · cotas en metros', 12, anchor='end', fill='#8d857c')
add(f'<line x1="60" y1="108" x2="{WIDTH-60}" y2="108" stroke="#2a2724" stroke-width="1.5"/>')

for F, (ox, oy) in ((PB, O_PB), (P1, O_P1)):
    T(ox, oy - 92, F['title'], 17, 'bold', 'start', extra='letter-spacing="2"')
    T(ox + (210 if F['id']=='PB' else 250), oy - 92, f"NPT {'+' if F['level']>0 else '±'}{f2(F['level'])} m", 13, anchor='start', fill=COL_DIM)
    draw_floor(F, ox, oy)

# cotas PB
ox, oy = O_PB
dim_h(ox, oy, [0, 1.40, 3.90, 5.60, 6.50, 8.20, 9.40, 16], -0.55, 0)
dim_h(ox, oy, [0, 16], -1.25, 0, True)
dim_v(ox, oy, [0, 1.50, 3.50, 6.00, 8.50, 10], -0.55, 0)
dim_v(ox, oy, [0, 10], -1.25, 0, True)
dim_v(ox, oy, [0, 0.90, 1.80, 3.00, 4.00, 6.20, 8.20, 10], 16.55, 16)
dim_h(ox, oy, [0, 1.00, 5.00, 6.00, 11.00, 12.80, 14.90, 16], 13.55, 10)
# cotas P1
ox, oy = O_P1
dim_h(ox, oy, [0, 0.90, 2.40, 5.60, 6.50, 7.80, 9.80, 10.70, 11.50, 12], -0.55, 0)
dim_h(ox, oy, [0, 12, 16], -1.25, 0, True)
dim_v(ox, oy, [0, 6.00, 8.50, 10], -0.55, 0)
dim_v(ox, oy, [0, 10], -1.25, 0, True)
dim_h(ox, oy, [0, 1.00, 4.30, 5.80, 7.70, 9.10, 11.00, 12], 13.55, 10)

# norte
nx, ny = 830, 200
add(f'<g transform="translate({nx},{ny})"><circle r="30" fill="none" stroke="#2a2724" stroke-width="1.2"/>'
    f'<path d="M0 -26 L9 14 L0 7 L-9 14 Z" fill="#2a2724"/><path d="M0 -26 L0 7 L-9 14 Z" fill="#8a3b2e"/>'
    f'<text y="-36" font-size="15" font-weight="bold" text-anchor="middle">N</text></g>')
T(nx, ny + 52, 'Mar ↓ Sur', 10, fill='#8d857c')

# pie: leyenda + datos
top = 830
add(f'<line x1="60" y1="{top}" x2="{WIDTH-60}" y2="{top}" stroke="#2a2724" stroke-width="1"/>')
# barra de escala
bx, by = 60, top + 40
T(bx, by - 12, 'ESCALA GRÁFICA', 11, 'bold', 'start', fill='#5a534c')
for i in range(5):
    add(f'<rect x="{bx + i*S}" y="{by}" width="{S}" height="8" fill="{"#2a2724" if i%2==0 else "#fff"}" stroke="#2a2724" stroke-width="1"/>')
for i in (0, 1, 2, 3, 4, 5):
    T(bx + i*S, by + 24, str(i), 10, fill='#5a534c')
T(bx + 5*S + 14, by + 24, 'm', 10, anchor='start', fill='#5a534c')

# leyenda
lx, ly = 60, top + 100
items = [('wall', 'Muro exterior 30 cm / tabique 12 cm'), ('win', 'Ventana (vidrio)'), ('slide', 'Corredera de suelo a techo'),
         ('door', 'Puerta y sentido de apertura'), ('wet', 'Zonas húmedas'), ('stair', 'Escalera: 18 tabicas × 17,5 cm')]
for i, (k, txt) in enumerate(items):
    yy = ly + i * 24
    if k == 'wall': add(f'<rect x="{lx}" y="{yy-9}" width="28" height="10" fill="{COL_WALL}"/>')
    if k == 'win': add(f'<line x1="{lx}" y1="{yy-4}" x2="{lx+28}" y2="{yy-4}" stroke="#2f6f8f" stroke-width="2"/>')
    if k == 'slide': add(f'<line x1="{lx}" y1="{yy-6}" x2="{lx+18}" y2="{yy-6}" stroke="#2f6f8f" stroke-width="2"/><line x1="{lx+10}" y1="{yy-2}" x2="{lx+28}" y2="{yy-2}" stroke="#2f6f8f" stroke-width="2"/>')
    if k == 'door': add(f'<line x1="{lx}" y1="{yy+1}" x2="{lx}" y2="{yy-17}" stroke="{COL_WALL}" stroke-width="1.4"/><path d="M{lx} {yy-17} A18 18 0 0 1 {lx+18} {yy+1}" fill="none" stroke="#8d857c" stroke-dasharray="3 2"/>')
    if k == 'wet': add(f'<rect x="{lx}" y="{yy-10}" width="28" height="12" fill="{COL_WET}" stroke="#bbb" stroke-width="0.5"/>')
    if k == 'stair':
        add(f'<rect x="{lx}" y="{yy-10}" width="28" height="12" fill="none" stroke="#7c746b"/>')
        for j in range(1, 5): add(f'<line x1="{lx + j*5.6:.1f}" y1="{yy-10}" x2="{lx + j*5.6:.1f}" y2="{yy+2}" stroke="#7c746b" stroke-width="0.8"/>')
    T(lx + 40, yy, txt, 11.5, anchor='start')

# superficies
def area(F): return sum(round((r['r'][2]-r['r'][0])*(r['r'][3]-r['r'][1]), 2) for r in F['rooms'])
u_pb, u_p1 = area(PB), area(P1)
c_pb = 16*10; c_p1 = 12*10
sx = 520
T(sx, top + 30, 'CUADRO DE SUPERFICIES', 12, 'bold', 'start', extra='letter-spacing="1"')
rows = [('', 'Útil', 'Construida'), ('Planta baja', f'{f2(u_pb)} m²', f'{f2(c_pb)} m²'), ('Planta primera', f'{f2(u_p1)} m²', f'{f2(c_p1)} m²'),
        ('Total vivienda', f'{f2(u_pb+u_p1)} m²', f'{f2(c_pb+c_p1)} m²'), ('Terraza P1', '37,35 m²', '—'), ('Porche PB', '36,00 m²', '—'), ('Piscina', '12,00 × 4,00', '—')]
for i, (a, b, c) in enumerate(rows):
    yy = top + 56 + i * 22
    w = 'bold' if i in (0, 3) else 'normal'
    T(sx, yy, a, 11.5, w, 'start'); T(sx + 220, yy, b, 11.5, w, 'end'); T(sx + 330, yy, c, 11.5, w, 'end')
    if i in (0, 2): add(f'<line x1="{sx}" y1="{yy+7}" x2="{sx+330}" y2="{yy+7}" stroke="#bbb" stroke-width="0.6"/>')

# memoria / materiales
mx = 960
T(mx, top + 30, 'DATOS DEL PROYECTO', 12, 'bold', 'start', extra='letter-spacing="1"')
memo = [
    'Parcela 30 × 34 m, orientación sur hacia la bahía de Altea.',
    'Altura libre 2,85 m · forjado 30 cm · planta a planta 3,15 m.',
    'Cubierta plana con peto; terraza sobre el ala este de PB.',
    'Revoco de cal blanco roto · zócalo de piedra caliza local.',
    'Pérgola y lamas de iroko · carpintería aluminio bronce.',
    'Pavimento de travertino; porche de tarima de madera.',
    'Programa: 4 dormitorios, 3 baños + aseo, estudio, salón 55 m².',
]
for i, m in enumerate(memo):
    T(mx, top + 56 + i * 22, '· ' + m, 11.5, anchor='start')

add('</svg>')

with open(os.path.join(HERE, 'villa_albada_plano.svg'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(out))

for F in PROJECT['floors']:
    for rm in F['rooms']:
        r = rm['r']; rm['area'] = round((r[2]-r[0])*(r[3]-r[1]), 2)
with open(os.path.join(HERE, 'villa_data.json'), 'w', encoding='utf-8') as fh:
    json.dump(PROJECT, fh, ensure_ascii=False, indent=1)
print('útil PB', round(u_pb, 2), 'útil P1', round(u_p1, 2))
