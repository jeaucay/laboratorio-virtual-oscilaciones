import unittest, math
import numpy as np
from motor import simular, METHODS
class MotorTests(unittest.TestCase):
    def test_referencia(self):
        for modelo in ('masa-resorte','pendulo'):
            r=simular(modelo,'RK4',.1,.2)
            self.assertAlmostEqual(r['qa'][0],.1); self.assertAlmostEqual(r['ua'][0],.2)
            self.assertAlmostEqual(r['qa'][-1],.1); self.assertAlmostEqual(r['ua'][-1],.2)
            self.assertEqual(len(r['t']),3201)
    def test_paso(self):
        for metodo in METHODS:
            r=simular('masa-resorte',metodo,1.,0.,N=20,periodos=1,m=1,k=4)
            h=r['h']; z=2*h
            esperado={'Euler':(1,-4*h),'Euler-Cromer':(1-4*h*h,-4*h),'RK4':(1-z*z/2+z**4/24,-2*(z-z**3/6))}[metodo]
            np.testing.assert_allclose([r['q'][1],r['u'][1]],esperado,atol=1e-14)
    def test_reposo(self):
        for metodo in METHODS:
            r=simular('pendulo',metodo,0,0,N=20)
            self.assertEqual(r['RMSE'],0); self.assertIsNone(r['RMSE_pct']); self.assertIsNone(r['energia_pct'])
    def test_invalidos(self):
        for kwargs in ({'m':0},{'N':0},{'L':-1},{'k':float('nan')}):
            with self.assertRaises(ValueError): simular('masa-resorte','RK4',.1,0,**kwargs)
    def test_rk4(self):
        for modelo in ('masa-resorte','pendulo'):
            r=simular(modelo,'RK4',.1,.2)
            self.assertLessEqual(r['RMSE_pct'],.1); self.assertLessEqual(r['energia_pct'],.1)
    def test_energia_euler(self):
        r=simular('masa-resorte','Euler',.1,0,N=20)
        self.assertTrue(np.all(np.diff(r['E'])>0))
if __name__=='__main__': unittest.main(verbosity=2)
