#!/usr/bin/env python3
"""
Construye la web de una casa a partir de su casa.json.

    python3 herramientas/construir.py casas/mi-casa

Resultado: casas/mi-casa/web/  (index.html + frames/ + media/)
Esa carpeta «web» es lo que se sube al hosting. Antes hay que haber ejecutado
preparar_video.py para que existan los fotogramas.

Estilo: usa casas/mi-casa/estilo.css si existe; si no, estilos/<diseno.estilo>.css
"""
import html, json, math, os, re, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Textos:
    """Gestiona los textos traducibles: «texto» o {"es": "...", "en": "..."}."""
    def __init__(self, principal, idiomas):
        self.p, self.idiomas, self.n, self.dic = principal, idiomas, 0, {l: {} for l in idiomas if l != principal}

    def __call__(self, v, prefijo=''):
        """Devuelve (texto_principal, clave) y registra las traducciones."""
        if v is None:
            return '', None
        self.n += 1
        k = '%s%d' % (prefijo, self.n)
        if isinstance(v, dict):
            for l, s in v.items():
                if l != self.p and l in self.dic:
                    self.dic[l][k] = s
            return v.get(self.p) or next(iter(v.values())), k
        return v, k

    def el(self, tag, v, cls='', extra=''):
        if v in (None, ''):
            return ''
        txt, k = self(v)
        c = ' class="%s"' % cls if cls else ''
        return '<%s%s data-t="%s"%s>%s</%s>' % (tag, c, k, extra, txt, tag)


def attr(s):
    return html.escape(str(s), quote=True)


def km(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def construir(carpeta):
    casa = json.load(open(os.path.join(carpeta, 'casa.json'), encoding='utf-8'))
    web = os.path.join(carpeta, 'web')
    os.makedirs(web, exist_ok=True)
    man_path = os.path.join(web, 'frames', 'manifest.json')
    manifest = json.load(open(man_path)) if os.path.exists(man_path) else {}

    idioma = casa.get('idioma', 'es')
    idiomas = casa.get('idiomas', [idioma])
    T = Textos(idioma, idiomas)
    dis = casa.get('diseno', {})
    media = set()

    def m(ruta):
        """Registra un archivo de media para copiarlo a web/."""
        if ruta and not ruta.startswith(('http://', 'https://')):
            media.add(ruta)
        return ruta

    # ---------------- secciones ----------------
    partes, aviso = [], []
    datos_mapa = None
    for s in casa['secciones']:
        tipo = s['tipo']

        if tipo == 'video':
            tid = s['tramo']
            if tid not in manifest:
                aviso.append('El tramo "%s" no tiene fotogramas: ejecuta preparar_video.py' % tid)
            caps = []
            for c in s.get('textos', []):
                lado = 'der' if c.get('lado') in ('der', 'derecha', 'r') else 'izq'
                caps.append('<div class="cap %s" data-desde="%s" data-hasta="%s">%s%s%s</div>' % (
                    lado, c['desde'], c['hasta'], T.el('div', c.get('ante'), 'ante'), T.el('h2', c.get('titulo')), T.el('p', c.get('texto'))))
            por = ''
            if s.get('portada'):
                P = s['portada']
                por = '<div class="portada" data-hasta="%s">%s%s%s</div>' % (
                    P.get('hasta', 0.12), T.el('div', P.get('ante'), 'ante'), T.el('h1', P.get('titulo')), T.el('p', P.get('texto')))
                if P.get('pista'):
                    por += T.el('div', P['pista'], 'pista')
            partes.append('''
<section class="scrub" data-tramo="%s" data-alto="%s"%s>
  <div class="escena">
    <canvas></canvas>
    <div class="velo"></div><div class="velo lado"></div><div class="velo lado r"></div>
    %s
    %s
    <div class="progreso"><i></i></div>
  </div>
</section>''' % (attr(tid), s.get('alto', 450), ' id="inicio"' if not partes else '', por, '\n    '.join(caps)))

        elif tipo == 'cifras':
            items = ''.join('<div class="rv"><b>%s%s</b>%s</div>' % (
                html.escape(str(i['valor'])), '<sup>%s</sup>' % i['unidad'] if i.get('unidad') else '', T.el('span', i.get('etiqueta')))
                for i in s['items'])
            partes.append('<section class="cifras" style="--n:%d">%s</section>' % (len(s['items']), items))

        elif tipo == 'pausa':
            partes.append('<section class="pausa">%s%s%s%s</section>' % (
                T.el('div', s.get('ante'), 'ante rv'), T.el('h2', s.get('titulo'), 'rv'), T.el('p', s.get('texto'), 'rv'),
                '<div class="flecha">↓</div>' if s.get('flecha', True) else ''))

        elif tipo == 'planos':
            fichas = []
            for p in s['plantas']:
                lis = ''.join('<li>%s<em>%s</em></li>' % (T.el('span', e[0]), html.escape(str(e[1]))) for e in p.get('estancias', []))
                fichas.append('''<article class="plano rv">
  <div class="pic" data-visor="%s"><img src="%s" alt="" loading="lazy"></div>
  <div class="cuerpo">%s%s<ul>%s</ul></div>
</article>''' % (attr(m(p['imagen'])), attr(p['imagen']), T.el('h3', p.get('titulo')), T.el('div', p.get('meta'), 'meta'), lis))
            partes.append('''<section class="claro" id="planos"><div class="marco">
  <div class="cab rv">%s%s%s</div>
  <div class="planos">%s</div>
</div></section>''' % (T.el('div', s.get('ante'), 'ante'), T.el('h2', s.get('titulo')), T.el('p', s.get('texto')), ''.join(fichas)))

        elif tipo == 'detalle':
            lis = ''.join('<li>%s%s</li>' % (T.el('span', d[0]), T.el('b', d[1])) for d in s.get('datos', []))
            partes.append('''<section class="detalle claro%s">
  <div class="img"><img src="%s" alt="" loading="lazy" data-par></div>
  <div class="txt rv">%s%s%s%s</div>
</section>''' % (' der' if s.get('lado') in ('der', 'derecha') else '', attr(m(s['imagen'])),
                 T.el('div', s.get('ante'), 'ante'), T.el('h2', s.get('titulo')), T.el('p', s.get('texto')), '<ul>%s</ul>' % lis if lis else ''))

        elif tipo == 'galeria':
            ds = []
            for i, im in enumerate(s['imagenes']):
                ds.append('<figure class="diapo%s"><img src="%s" alt=""%s>%s</figure>' % (
                    ' contener' if im.get('ajuste') == 'contener' else '', attr(m(im['src'])), '' if i == 0 else ' loading="lazy"',
                    T.el('figcaption', im.get('pie'))))
            partes.append('''<section class="galeria" id="galeria">
  <div class="cab rv">%s%s</div>
  <div class="slider rv">
    <button class="flechag ant" aria-label="Anterior">←</button>
    <div class="diapos">%s</div>
    <button class="flechag sig" aria-label="Siguiente">→</button>
    <div class="puntos"></div>
  </div>
</section>''' % (T.el('div', s.get('ante'), 'ante'), T.el('h2', s.get('titulo')), ''.join(ds)))

        elif tipo == 'mapa':
            centro = s['centro']
            puntos = s.get('puntos', [])
            lis = []
            for i, p in enumerate(puntos):
                d = p.get('distancia') or ('%.1f km' % km(centro, (p['lat'], p['lon']))).replace('.', ',')
                lis.append('<li data-i="%d">%s<em>%s</em></li>' % (i, T.el('span', p['nombre']), html.escape(d)))
            nota = s.get('nota', {'es': 'Distancias en línea recta, aproximadas.', 'en': 'Straight-line distances, approximate.'})
            datos_mapa = {'centro': centro, 'zoom': s.get('zoom', 12), 'exacto': s.get('exacto', False), 'radio': s.get('radio', 500),
                          'puntos': [{'nombre': T(p['nombre'])[0], 'lat': p['lat'], 'lon': p['lon']} for p in puntos]}
            partes.append('''<section class="claro mapa-sec" id="ubicacion"><div class="marco">
  <div class="cab rv">%s%s%s</div>
  <div class="mapa-caja rv"><div id="mapa"></div><ul class="dist">%s%s</ul></div>
</div></section>''' % (T.el('div', s.get('ante'), 'ante'), T.el('h2', s.get('titulo')), T.el('p', s.get('texto')),
                       ''.join(lis), T.el('li', nota, 'nota')))

        elif tipo == 'contacto':
            F = casa.get('formulario', {'tipo': 'demo'})
            ph = s.get('campos', {})
            def campo(nombre, defecto, tipo_in='text', req=True, cls=''):
                txt, k = T(ph.get(nombre, defecto))
                return '<input name="%s" type="%s"%s placeholder="%s" data-tp="%s"%s>' % (
                    nombre, tipo_in, ' required' if req else '', attr(txt), k, ' class="%s"' % cls if cls else '')
            msg_txt, msg_k = T(ph.get('mensaje', {'es': 'Mensaje (opcional)', 'en': 'Message (optional)'}))
            ok = s.get('ok') or ({'es': 'Gracias. Es una demo: el formulario no envía datos.', 'en': 'Thank you. This is a demo: the form sends nothing.'}
                                 if F.get('tipo', 'demo') == 'demo' else {'es': 'Gracias. Te contactaremos muy pronto.', 'en': 'Thank you. We will be in touch shortly.'})
            img = s.get('imagen')
            precio = ''
            if s.get('precio'):
                precio = '<div class="precio rv">%s%s</div>' % (html.escape(s['precio']), T.el('small', s.get('nota')))
            partes.append('''<section class="contacto" id="contacto">
  %s
  <div class="in">
    %s%s%s
    <form id="form" class="rv">
      %s%s%s
      <textarea name="mensaje" rows="3" class="ancho" placeholder="%s" data-tp="%s"></textarea>
      <input class="hp" name="web" tabindex="-1" autocomplete="off">
      %s
      %s
    </form>
    %s%s
  </div>
</section>''' % ('<img src="%s" alt="" loading="lazy">' % attr(m(img)) if img else '',
                 T.el('div', s.get('ante'), 'ante rv'), T.el('h2', s.get('titulo'), 'rv'), precio,
                 campo('nombre', {'es': 'Nombre', 'en': 'Name'}), campo('telefono', {'es': 'Teléfono', 'en': 'Phone'}, 'tel'),
                 campo('email', {'es': 'Email', 'en': 'Email'}, 'email', False, 'ancho'),
                 attr(msg_txt), msg_k,
                 T.el('button', s.get('boton', {'es': 'Solicitar visita', 'en': 'Book a viewing'}), 'boton', ' type="submit"'),
                 T.el('p', s.get('legal'), 'legal'),
                 T.el('div', ok, extra=' id="ok"'),
                 T.el('div', s.get('error', {'es': 'No se ha podido enviar. Inténtalo de nuevo o llámanos.', 'en': 'Could not send. Please try again or call us.'}), extra=' id="error"')))
        else:
            aviso.append('Tipo de sección desconocido: %s' % tipo)

    # ---------------- cabecera y pie ----------------
    marca = casa.get('marca', {})
    logo = marca.get('logo')
    marca_html = '<img src="%s" alt="%s">' % (attr(m(logo)), attr(marca.get('nombre', ''))) if logo else html.escape(marca.get('nombre', ''))
    sel_idioma = ''
    if len(idiomas) > 1:
        sel_idioma = '<div class="idiomas">%s</div>' % ''.join(
            '<button data-l="%s"%s>%s</button>' % (l, ' class="on"' if l == idioma else '', l.upper()) for l in idiomas)
    nav = '''<nav id="nav">
  <a href="#inicio" class="marca">%s</a>
  <div class="navd">%s%s%s</div>
</nav>''' % (marca_html, T.el('span', marca.get('subtitulo'), 'sub'), sel_idioma,
             T.el('a', marca.get('boton', {'es': 'Solicitar visita', 'en': 'Book a viewing'}), 'boton', ' href="#contacto"') if marca.get('boton', True) else '')
    pie = casa.get('pie', {})
    footer = '<footer><span class="marca">%s</span>%s</footer>' % (html.escape(marca.get('nombre', '')), T.el('div', pie.get('texto')))

    # ---------------- estilo ----------------
    propio = os.path.join(carpeta, 'estilo.css')
    estilo_path = propio if os.path.exists(propio) else os.path.join(RAIZ, 'estilos', dis.get('estilo', 'piedra') + '.css')
    if not os.path.exists(estilo_path):
        sys.exit('Falta el estilo: crea %s/estilo.css o pon en diseno.estilo uno de estilos/ (%s).' % (
            carpeta, ', '.join(sorted(f[:-4] for f in os.listdir(os.path.join(RAIZ, 'estilos')) if f.endswith('.css')))))
    estilo = open(estilo_path, encoding='utf-8').read()
    pat = r'^@import\s+(?:url\([^)]*\)|"[^"]*"|\'[^\']*\')[^;\n]*;'   # la URL de Google Fonts lleva «;» dentro
    imports = '\n'.join(re.findall(pat, estilo, flags=re.M))
    estilo = re.sub(pat, '', estilo, flags=re.M)
    base = open(os.path.join(RAIZ, 'motor', 'base.css'), encoding='utf-8').read()
    motor = open(os.path.join(RAIZ, 'motor', 'motor.js'), encoding='utf-8').read()

    meta = casa.get('meta', {})
    titulo = T(meta.get('titulo', marca.get('nombre', '')))[0]
    desc = T(meta.get('descripcion', ''))[0]
    imagen_og = meta.get('imagen')
    if imagen_og:
        m(imagen_og)
    elif manifest:
        imagen_og = 'frames/%s/d_001.jpg' % next(iter(manifest))

    cfg = {'slug': casa.get('slug', os.path.basename(carpeta)), 'idioma': idioma, 'idiomas': idiomas,
           'tramos': manifest, 'i18n': T.dic, 'formulario': casa.get('formulario', {'tipo': 'demo'}), 'mapa': datos_mapa}
    clases = 'portada-%s textos-%s %s' % (dis.get('portada', 'centro'), dis.get('textos', 'lados'), dis.get('clases', ''))

    pagina = '''<!DOCTYPE html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(titulo)s</title>
<meta name="description" content="%(desc)s">
<meta property="og:title" content="%(titulo)s">
<meta property="og:description" content="%(desc)s">
%(og)s
<style>
%(imports)s
%(base)s
/* ===== estilo: %(estilo_nombre)s ===== */
%(estilo)s
</style>
</head>
<body class="%(clases)s">
<div id="cargador"><div><div class="t">%(nombre)s</div><div class="barra"><i></i></div></div></div>
%(nav)s
%(secciones)s
%(footer)s
<div id="visor"><img alt=""></div>
<script>window.CASA = %(cfg)s;</script>
<script>
%(motor)s
</script>
</body>
</html>
''' % {'lang': idioma, 'titulo': attr(re.sub('<[^>]+>', ' ', titulo)), 'desc': attr(desc),
       'og': '<meta property="og:image" content="%s">' % attr(imagen_og) if imagen_og else '',
       'imports': imports, 'base': base, 'estilo_nombre': os.path.relpath(estilo_path, RAIZ), 'estilo': estilo,
       'clases': clases.strip(), 'nombre': html.escape(marca.get('nombre', '')), 'nav': nav, 'secciones': '\n'.join(partes),
       'footer': footer, 'cfg': json.dumps(cfg, ensure_ascii=False), 'motor': motor}

    open(os.path.join(web, 'index.html'), 'w', encoding='utf-8').write(pagina)

    # ---------------- copiar media ----------------
    for ruta in sorted(media):
        org = os.path.join(carpeta, ruta)
        if not os.path.exists(org):
            aviso.append('No existe: %s' % ruta)
            continue
        dst = os.path.join(web, ruta)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(org, dst)

    # faltan traducciones
    for l, d in T.dic.items():
        falta = T.n - len(d)
        if falta > 0:
            aviso.append('Idioma "%s": hay textos sin traducir (se verán en %s).' % (l, idioma))

    peso = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(web) for f in fs) / 1e6
    print('Web lista: %s/index.html  (%.1f MB en total)' % (web, peso))
    for a in aviso:
        print('  ⚠', a)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    construir(sys.argv[1].rstrip('/'))
