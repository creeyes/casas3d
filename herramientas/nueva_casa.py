#!/usr/bin/env python3
"""Crea la carpeta de una casa nueva a partir de plantilla/.

Uso:
  python3 herramientas/nueva_casa.py casa-del-pinar
  python3 herramientas/nueva_casa.py casa-del-pinar --video ~/Downloads/dron.mp4 [--video2 ...]

Crea casas/<slug>/ con casa.json (de la plantilla), media/ y, si se pasa,
copia el vídeo como media/video.mp4 (y los siguientes como video2.mp4...).
"""
import json
import os
import re
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(args):
    if not args or args[0].startswith('-'):
        print(__doc__)
        sys.exit(1)
    slug = re.sub(r'[^a-z0-9-]+', '-', args[0].lower()).strip('-')
    destino = os.path.join(RAIZ, 'casas', slug)
    if os.path.exists(destino):
        sys.exit('Ya existe casas/%s. Elige otro nombre o trabaja sobre esa carpeta.' % slug)

    videos = [os.path.expanduser(args[i + 1]) for i, a in enumerate(args[:-1]) if a.startswith('--video')]
    for v in videos:
        if not os.path.isfile(v):
            sys.exit('No encuentro el vídeo: %s' % v)

    os.makedirs(os.path.join(destino, 'media'))
    with open(os.path.join(RAIZ, 'plantilla', 'casa.json'), encoding='utf-8') as f:
        casa = json.load(f)
    casa['slug'] = slug
    with open(os.path.join(destino, 'casa.json'), 'w', encoding='utf-8') as f:
        json.dump(casa, f, ensure_ascii=False, indent=2)
        f.write('\n')

    for i, v in enumerate(videos):
        nombre = 'video.mp4' if i == 0 else 'video%d.mp4' % (i + 1)
        shutil.copy2(v, os.path.join(destino, 'media', nombre))
        print('Copiado:', os.path.basename(v), '→ media/' + nombre)

    print('Casa creada: casas/%s' % slug)
    print('Siguiente: python3 herramientas/preparar_video.py --hoja casas/%s/media/video.mp4' % slug)


if __name__ == '__main__':
    main(sys.argv[1:])
