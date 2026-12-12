"""Instala localmente Three.js r160 (MIT). Se requiere Internet la primera vez."""
from pathlib import Path
from urllib.request import urlopen, Request
import sys
path=Path(__file__).resolve().with_name('three.module.js')
if path.exists() and path.stat().st_size>500000:
    print('Three.js local disponible.');sys.exit(0)
urls=['https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','https://raw.githubusercontent.com/mrdoob/three.js/r160/build/three.module.js']
for url in urls:
    try:
        with urlopen(Request(url,headers={'User-Agent':'Laboratorio-oscilaciones/0.11.0'}),timeout=15) as r: data=r.read(4_000_000)
        if len(data)<500000 or b"REVISION = '160'" not in data: raise ValueError('Archivo Three.js inesperado')
        tmp=path.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(path);print('Three.js r160 instalado.');sys.exit(0)
    except Exception as e: print('No se pudo obtener Three.js:',e)
print('Se conserva la vista 2D. Puede ejecutar este instalador nuevamente cuando tenga Internet.');sys.exit(1)
