"""sparse statevector (numpy idx/amp arrays). n=40, 96 gates ~8 ms (support 1.3e5)."""
import numpy as np
SQ2=np.sqrt(0.5)

class SVec:
    def __init__(self,n): self.n=n; self.idx=np.array([0],dtype=np.int64); self.amp=np.array([1],dtype=np.complex64)
    def cnot(self,c,t):
        fl=((self.idx>>c)&1).astype(bool); self.idx=np.where(fl,self.idx^(1<<t),self.idx)
    def x(self,q): self.idx^=(1<<q)
    def t(self,q):
        fl=((self.idx>>q)&1).astype(bool); self.amp=np.where(fl,self.amp*np.exp(1j*np.pi/4),self.amp).astype(np.complex64)
    def h(self,q):
        m=1<<q; i0=self.idx&~m; b=((self.idx>>q)&1).astype(bool)
        us,inv=np.unique(i0,return_inverse=True)
        a0=np.zeros(len(us),np.complex64); a1=np.zeros(len(us),np.complex64)
        a0[inv[~b]]=self.amp[~b]; a1[inv[b]]=self.amp[b]
        na0=(a0+a1)*SQ2; na1=(a0-a1)*SQ2
        ni=np.concatenate([us,us|m]); na=np.concatenate([na0,na1]).astype(np.complex64)
        k=np.abs(na)>1e-12; self.idx=ni[k]; self.amp=na[k]
