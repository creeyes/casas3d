#!/usr/bin/env python3
"""
Prepara los vídeos de una casa para la web.

  Ver un vídeo antes de decidir los cortes (hoja de contacto + cortes detectados):
      python3 herramientas/preparar_video.py --hoja casas/mi-casa/media/video.mp4

  Sacar los fotogramas de todos los tramos definidos en casa.json:
      python3 herramientas/preparar_video.py casas/mi-casa

Cada tramo de casa.json es {"video": "media/x.mp4", "inicio": 0, "fin": 6.5}.
Se generan dos juegos: d_ (escritorio, hasta 1920 px) y m_ (móvil, 960 px) en
casas/mi-casa/web/frames/<tramo>/, y un frames/manifest.json con el recuento.
Requiere ffmpeg y ffprobe.
"""
import json, os, re, shutil, subprocess, sys

MAX_FOTOGRAMAS = 170      # por tramo; más fotogramas = más suave pero más peso
CALIDAD_D, CALIDAD_M = 9, 10  # calidad JPEG de ffmpeg (2 = máxima, 31 = mínima)
ANCHO_D, ANCHO_M = 1920, 960
FUENTE = '/System/Library/Fonts/Supplemental/Arial.ttf'


def sondear(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate:format=duration', '-of', 'json', video],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out); s = d['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    return {'w': s['width'], 'h': s['height'], 'fps': float(num) / float(den), 'dur': float(d['format']['duration'])}


def hoja(video):
    """Hoja de contacto con marcas de tiempo y lista de cortes/fundidos detectados."""
    info = sondear(video)
    dur = info['dur']
    n = 24
    paso = dur / n
    salida = os.path.splitext(video)[0] + '_hoja.jpg'
    texto = ''
    filtros = subprocess.run(['ffmpeg', '-v', 'error', '-filters'], capture_output=True, text=True).stdout
    if os.path.exists(FUENTE) and ' drawtext ' in filtros:
        texto = (",drawtext=fontfile=%s:text='%%{pts\\:hms}':x=8:y=8:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6"
                 % FUENTE)
    vf = 'fps=1/%.4f,scale=480:-2%s,tile=6x4:padding=4' % (paso, texto)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', vf, '-frames:v', '1', '-q:v', '4', salida], check=True)
    # detección de cambios bruscos (cortes) y fundidos
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', video, '-vf', "select='gt(scene,0.18)',showinfo", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True)
    cortes = [float(m) for m in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    print('Vídeo: %dx%d · %.2f fps · %.2f s' % (info['w'], info['h'], info['fps'], dur))
    print('Hoja de contacto:', salida)
    if not texto:
        print('  (6 columnas × 4 filas, de izquierda a derecha y de arriba abajo; cada miniatura avanza %.2f s:' % paso)
        print('   ' + ' · '.join('%.1f' % (i * paso) for i in range(n)) + ')')
    if cortes:
        print('Cambios bruscos detectados en (s):', ', '.join('%.2f' % c for c in cortes))
        print('  -> buen sitio para partir tramos o poner una sección «pausa» entre medias.')
    else:
        print('Sin cortes bruscos: el vídeo es un plano continuo.')


def tramos(carpeta):
    casa = json.load(open(os.path.join(carpeta, 'casa.json'), encoding='utf-8'))
    destino = os.path.join(carpeta, 'web', 'frames')
    os.makedirs(destino, exist_ok=True)
    manifest = {}
    for tid, t in casa.get('tramos', {}).items():
        video = os.path.join(carpeta, t['video'])
        if not os.path.exists(video):
            sys.exit('Falta el vídeo del tramo "%s": %s' % (tid, video))
        info = sondear(video)
        ini = float(t.get('inicio', 0)); fin = float(t.get('fin', info['dur']))
        fin = min(fin, info['dur']); dur = max(0.1, fin - ini)
        fps = min(info['fps'], MAX_FOTOGRAMAS / dur)
        out = os.path.join(destino, tid)
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        juegos = [('d', min(ANCHO_D, info['w']), CALIDAD_D)]
        movil = info['w'] > ANCHO_M
        if movil:
            juegos.append(('m', ANCHO_M, CALIDAD_M))
        for pref, ancho, q in juegos:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % ini, '-t', '%.3f' % dur, '-i', video,
                            '-vf', 'fps=%.4f,hqdn3d=1.5:1.5:4:4,scale=%d:-2:flags=lanczos' % (fps, ancho), '-q:v', str(q),
                            os.path.join(out, pref + '_%03d.jpg')], check=True)
        n = len([f for f in os.listdir(out) if f.startswith('d_')])
        peso = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)) / 1e6
        manifest[tid] = {'n': n, 'movil': movil}
        print('Tramo %-12s %5.2f–%5.2f s · %3d fotogramas · %.1f MB' % (tid, ini, fin, n, peso))
    # borrar tramos que ya no existen
    for d in os.listdir(destino):
        if os.path.isdir(os.path.join(destino, d)) and d not in manifest:
            shutil.rmtree(os.path.join(destino, d))
    json.dump(manifest, open(os.path.join(destino, 'manifest.json'), 'w'), indent=1)
    print('Listo. Ahora: python3 herramientas/construir.py', carpeta)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--hoja':
        hoja(sys.argv[2])
    elif len(sys.argv) == 2:
        tramos(sys.argv[1].rstrip('/'))
    else:
        print(__doc__)
