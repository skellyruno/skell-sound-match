import unittest
import numpy as np
from native_stereo_guard import compare


class StereoGuardTests(unittest.TestCase):
    def setUp(self):
        self.rate=48000
        t=np.arange(self.rate)/self.rate
        self.lo=.1*np.sin(2*np.pi*200*t)
        self.hi=.1*np.sin(2*np.pi*3000*t)
        self.ref=np.column_stack((self.lo+self.hi,self.lo-self.hi))
        self.swap=np.column_stack((self.lo+self.hi,-self.lo+self.hi))

    def test_same_global_width_different_bands(self):
        def width(x):
            return np.sum((x[:,0]-x[:,1])**2)/np.sum((x[:,0]+x[:,1])**2)
        self.assertAlmostEqual(width(self.ref),width(self.swap))
        r=compare(self.ref,self.ref,self.swap,self.rate)
        self.assertFalse(r['passes'])
        self.assertIn(160,r['regression_bands_hz'])
        self.assertIn(2500,r['regression_bands_hz'])

    def test_identical_and_gain_invariance(self):
        self.assertTrue(compare(self.ref,self.ref,self.ref,self.rate)['passes'])
        self.assertTrue(compare(self.ref,self.ref,self.ref*.5,self.rate)['passes'])
        self.assertTrue(compare(self.ref,self.swap,self.ref,self.rate)['passes'])

    def test_quadrature_and_balance(self):
        t=np.arange(self.rate)/self.rate
        r=np.column_stack((self.lo,.1*np.cos(2*np.pi*200*t)))
        self.assertFalse(compare(r,r,r[:,::-1],self.rate)['passes'])
        self.assertFalse(compare(r,r,r*np.array([1,.1]),self.rate)['passes'])

    def test_silence_dropout_leakage(self):
        z=np.zeros_like(self.ref)
        self.assertFalse(compare(z,z,z,self.rate)['passes'])
        self.assertGreater(compare(self.ref,self.ref,z,self.rate)['dropout_frames'],0)
        t=np.arange(self.rate)/self.rate
        new=.1*np.sin(2*np.pi*9000*t)
        self.assertGreater(compare(self.ref,self.ref,self.ref+new[:,None],self.rate)['new_leakage_frames'],0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError): compare(self.ref,self.ref,self.ref[:-1],self.rate)
        with self.assertRaises(ValueError): compare(self.ref,self.ref,self.ref,0)
        x=self.ref.copy(); x[0,0]=np.nan
        with self.assertRaises(ValueError): compare(self.ref,self.ref,x,self.rate)

    def test_multirate(self):
        for rate in (32000,44100,48000,96000,192000):
            t=np.arange(rate//2)/rate
            x=np.stack((.1*np.sin(2*np.pi*200*t),.1*np.cos(2*np.pi*200*t)),axis=1)
            self.assertTrue(compare(x,x,x,rate)['passes'])
            self.assertFalse(compare(x,x,x[:,::-1],rate)['passes'])

if __name__=='__main__': unittest.main()
