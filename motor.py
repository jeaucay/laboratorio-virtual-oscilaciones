"""Motor independiente de oscilaciones lineales, versión 0.2.0."""
import math
import numpy as np
VERSION = '0.2.0'
METHODS = ('Euler','Euler-Cromer','RK4')

def simular(modelo, metodo, q0, u0, N=320, periodos=10, m=1., k=10., L=1., g=9.81):
    if modelo not in ('masa-resorte','pendulo') or metodo not in METHODS:
        raise ValueError('Modelo o método desconocido')
    if not all(math.isfinite(v) for v in (q0,u0,m,k,L,g)) or min(m,k,L,g)<=0:
        raise ValueError('Parámetros inválidos')
    if type(N) is not int or type(periodos) is not int or N<1 or periodos<1 or N*periodos>1000000:
        raise ValueError('Malla inválida')
    w=math.sqrt(k/m if modelo=='masa-resorte' else g/L)
    T=2*math.pi/w; h=T/N
    t=np.arange(N*periodos+1)*h
    qa=q0*np.cos(w*t)+u0/w*np.sin(w*t)
    ua=-q0*w*np.sin(w*t)+u0*np.cos(w*t)
    y=np.empty((len(t),2)); y[0]=q0,u0
    def f(z): return np.array([z[1],-w*w*z[0]])
    for i in range(len(t)-1):
        q,u=y[i]
        if metodo=='Euler': y[i+1]=q+h*u,u-h*w*w*q
        elif metodo=='Euler-Cromer':
            un=u-h*w*w*q; y[i+1]=q+h*un,un
        else:
            a=f(y[i]); b=f(y[i]+h*a/2); c=f(y[i]+h*b/2); d=f(y[i]+h*c)
            y[i+1]=y[i]+h*(a+2*b+2*c+d)/6
        if not np.isfinite(y[i+1]).all(): raise FloatingPointError('Solución no finita')
    q,u=y.T; I=m if modelo=='masa-resorte' else m*L*L
    E=I/2*(u*u+w*w*q*q); Ea=I/2*(ua*ua+w*w*qa*qa)
    err=np.abs(q-qa); rmse=float(np.sqrt(np.mean(err**2))); A=math.hypot(q0,u0/w)
    return dict(t=t,q=q,u=u,a=-w*w*q,E=E,qa=qa,ua=ua,Ea=Ea,error=err,h=h,T=T,omega=w,MAE=float(err.mean()),RMSE=rmse,RMSE_pct=100*rmse/A if A else None,energia_pct=float(100*np.max(np.abs(E-E[0]))/E[0]) if E[0]>0 else None)
