import unittest, math
import numpy as np
from app import calcular
from motor import METHODS

P=dict(modelo='masa-resorte',m=1,k=10,L=1,g=9.81,q0=.1,u0=.2,N=320,periodos=2)
class APITests(unittest.TestCase):
    def test_metricas_independientes(self):
        for model in ('masa-resorte','pendulo'):
            p={**P,'modelo':model};d=calcular(p)
            for n in METHODS:
                r=d[n];q=np.array(r['q']);qa=np.array(r['qa']);E=np.array(r['E']);A=math.hypot(qa[0],r['ua'][0]/r['omega']);err=q-qa
                self.assertAlmostEqual(r['MAE'],np.mean(abs(err)))
                self.assertAlmostEqual(r['RMSE'],np.sqrt(np.mean(err**2)))
                self.assertAlmostEqual(r['RMSE_pct'],100*r['RMSE']/A)
                self.assertAlmostEqual(r['energia_pct'],100*np.max(abs(E-E[0]))/E[0])
    def test_orden(self):
        for model in ('masa-resorte','pendulo'):
            d=calcular({**P,'modelo':model,'N':640})
            for n,target in [('Euler',1),('Euler-Cromer',1),('RK4',4)]:
                self.assertAlmostEqual(d[n]['orden'],target,delta=.15)
                print(model,n,'orden',round(d[n]['orden'],6),'RMSE %',d[n]['RMSE_pct'],'ΔE %',d[n]['energia_pct'])
    def test_reposo(self):
        d=calcular({**P,'q0':0,'u0':0})
        for n in METHODS:
            self.assertEqual(d[n]['RMSE'],0)
            for k in ('RMSE_pct','energia_pct','orden'):self.assertIsNone(d[n][k])
    def test_rango_angular(self):
        for p in ({'q0':11,'u0':0},{'q0':0,'u0':40},{'q0':9,'u0':20}):
            with self.assertRaises(ValueError):calcular({**P,'modelo':'pendulo',**p})
        r=calcular({**P,'modelo':'pendulo','q0':10,'u0':0})
        self.assertEqual(len(r['no_lineal']),len(r['RK4']['t']))
        self.assertAlmostEqual(r['no_lineal'][0],math.radians(10))
    def test_invalidos(self):
        for p in ({'periodos':1.5},{'m':0},{'q0':float('nan')},{'modelo':'x'},{'N':30}):
            with self.assertRaises(ValueError):calcular({**P,**p})
    def test_rk4(self):
        for model in ('masa-resorte','pendulo'):
            r=calcular({**P,'modelo':model})['RK4'];self.assertLess(r['RMSE_pct'],.1);self.assertLess(r['energia_pct'],.1)
