"""Inserta villa_data.json (Paso 1) en el HTML del modelo 3D."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(H, '..', '1_plano', 'villa_data.json'), encoding='utf-8'))
src = open(os.path.join(H, 'src.html'), encoding='utf-8').read()
out = src.replace('/*__DATA__*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
open(os.path.join(H, 'villa_albada_3d.html'), 'w', encoding='utf-8').write(out)
print('ok', len(out))
