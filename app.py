from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json, math, os, webbrowser, threading
from motor import simular, METHODS
from scipy.integrate import solve_ivp
import numpy as np

ROOT = Path(__file__).resolve().parent
VERSION = '0.11.0'

def calcular(p):
    model = p['modelo']
    N, periods = float(p['N']), float(p['periodos'])
    m,k,L,g = [float(p[a]) for a in ('m','k','L','g')]
    q0,u0 = float(p['q0']),float(p['u0'])
    if model not in ('masa-resorte','pendulo') or N not in (20,40,80,160,320,640) or not periods.is_integer() or not 1<=periods<=50:
        raise ValueError('Malla o modelo inválidos: use 1–50 períodos enteros.')
    if not all(math.isfinite(v) for v in (m,k,L,g,q0,u0)) or not all(.01<=v<=100 for v in (m,k,L,g)):
        raise ValueError('Parámetros físicos: valores finitos; m, k, L y g entre 0.01 y 100.')
    N,periods=int(N),int(periods)
    if model=='pendulo': q0,u0=math.radians(q0),math.radians(u0)
    w=math.sqrt(k/m if model=='masa-resorte' else g/L)
    A=math.hypot(q0,u0/w)
    if model=='pendulo' and A>math.radians(10)+1e-12:
        raise ValueError('Ángulo pequeño: amplitud angular efectiva (incluida la velocidad inicial) ≤ 10°.')
    if model=='masa-resorte' and A>10:
        raise ValueError('Amplitud máxima admitida por la escala gráfica: 10 m.')
    out={}
    for method in METHODS:
        r=simular(model,method,q0,u0,N,periods,m,k,L,g)
        coarse=simular(model,method,q0,u0,N//2,periods,m,k,L,g)
        # Compare both errors at identical physical times, not unequal sample grids.
        fine_rmse=float(np.sqrt(np.mean(r['error'][::2]**2)))
        coarse_rmse=coarse['RMSE']
        threshold=64*np.finfo(float).eps*A
        order=math.log2(coarse_rmse/fine_rmse) if A and min(coarse_rmse,fine_rmse)>threshold else None
        r['orden']=order
        out[method]={a:(v.tolist() if isinstance(v,np.ndarray) else v) for a,v in r.items()}
    if model=='pendulo':
        t=r['t']; sol=solve_ivp(lambda t,y:[y[1],-g/L*np.sin(y[0])],(0,t[-1]),[q0,u0],t_eval=t,method='DOP853',rtol=1e-12,atol=1e-14)
        if not sol.success: raise ValueError(sol.message)
        out['no_lineal']=sol.y[0].tolist()
    return out

LIMIT = threading.BoundedSemaphore(2)

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(20)

    def do_GET(self):
        routes={'/':('index.html','text/html; charset=utf-8'),'/three.module.js':('three.module.js','text/javascript'),'/fisica.js':('fisica.js','text/javascript')}
        if self.path not in routes: self.send_error(404); return
        name,mime=routes[self.path]; path=ROOT/name
        if not path.is_file(): self.send_error(404); return
        b=path.read_bytes(); self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        try:
            if self.path!='/calcular': raise ValueError('Ruta inválida')
            n=int(self.headers['Content-Length'])
            if not 0<n<10000: raise ValueError('Solicitud inválida')
            payload=json.loads(self.rfile.read(n))
            if not LIMIT.acquire(blocking=False):
                b=json.dumps({'error':'Servidor ocupado. Intenta nuevamente.'}).encode(); status=503
            else:
                try:
                    b=json.dumps(calcular(payload),allow_nan=False).encode(); status=200
                finally:
                    LIMIT.release()
        except (ValueError,KeyError,TypeError,OverflowError,FloatingPointError, OSError) as e:
            b=json.dumps({'error':str(e)}).encode(); status=400
        self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
if __name__=='__main__':
    port=int(os.environ.get('PORT','8765'))
    host='0.0.0.0' if 'PORT' in os.environ else '127.0.0.1'
    server=ThreadingHTTPServer((host,port),Handler)
    print('Laboratorio v'+VERSION+' — http://localhost:8765',flush=True)
    if '--abrir' in os.sys.argv: threading.Timer(.5,lambda:webbrowser.open('http://localhost:8765')).start()
    server.serve_forever()
