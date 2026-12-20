"""Paso 6: inserta villa_data.json (Paso 1) en la web de venta y genera un único HTML."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(H, '..', '1_plano', 'villa_data.json'), encoding='utf-8'))
src = open(os.path.join(H, 'src_web.html'), encoding='utf-8').read()
assert '/*__DATA__*/null' in src
out = src.replace('/*__DATA__*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
open(os.path.join(H, 'residencial_albada.html'), 'w', encoding='utf-8').write(out)
print('ok', len(out))
