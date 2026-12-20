#!/usr/bin/env python3
"""Sirve la web de una casa en http://localhost:8800 y la abre en el navegador.

Uso:
  python3 herramientas/ver.py casas/villa-albada            (Ctrl+C para parar)
  python3 herramientas/ver.py casas/villa-albada --sin-abrir --puerto 8801
"""
import functools
import http.server
import os
import sys
import webbrowser


def main(args):
    if not args:
        print(__doc__)
        sys.exit(1)
    web = os.path.join(args[0].rstrip('/'), 'web')
    if not os.path.isfile(os.path.join(web, 'index.html')):
        sys.exit('No existe %s/index.html: ejecuta antes construir.py' % web)
    puerto = int(args[args.index('--puerto') + 1]) if '--puerto' in args else 8800
    Manejador = functools.partial(http.server.SimpleHTTPRequestHandler, directory=web)
    Manejador.log_message = lambda *a: None
    servidor = http.server.ThreadingHTTPServer(('127.0.0.1', puerto), Manejador)
    url = 'http://localhost:%d/' % puerto
    print('Sirviendo %s en %s  (Ctrl+C para parar)' % (web, url), flush=True)
    if '--sin-abrir' not in args:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main(sys.argv[1:])
