"""MPS simulator: n=100 (L=4) / n=64 L=8 chi=128."""
import numpy as np

def Ry(t):
    c,s=np.cos(t/2),np.sin(t/2); return np.array([[c,-s],[s,c]],dtype=np.complex64)

CNOT4=np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]],dtype=np.complex64)

class MPS:
    def __init__(self,n,chi=128):
        self.n=n; self.chi=chi; self.err=0.0
        self.A=[np.zeros((1,2,1),np.complex64) for _ in range(n)]
        for i in range(n): self.A[i][0,0,0]=1.0
    def g1(self,i,U): self.A[i]=np.einsum('ab,lbr->lar',U.astype(np.complex64),self.A[i])
    def g2(self,i,U4):
        A=self.A[i]; B=self.A[i+1]; l,r2=A.shape[0],B.shape[2]
        T=np.tensordot(A,B,axes=(2,0)).reshape(l,4,r2)
        M=np.einsum('ab,lbr->lar',U4,T).reshape(l*2,r2*2)
        m,n2=M.shape
        if min(m,n2)<=self.chi:
            Q,R=np.linalg.qr(M,mode='reduced'); k=min(m,n2)
            self.A[i]=Q[:,:k].reshape(l,2,k); self.A[i+1]=R[:k].reshape(k,2,r2)
        else:
            U,S,Vh=np.linalg.svd(M,full_matrices=False); k=self.chi
            self.err+=float(np.sum(S[k:]**2))
            self.A[i]=U[:,:k].reshape(l,2,k); self.A[i+1]=(S[:k,None]*Vh[:k]).reshape(k,2,r2)
    def maxchi(self): return max(a.shape[2] for a in self.A)

def brickwall(n,L,seed=0):
    rng=np.random.default_rng(seed); ops=[]
    for l in range(L):
        th=rng.uniform(0,np.pi,n)
        for i in range(n): ops.append(("1q",i,float(th[i])))
        for i in range(l%2,n-1,2): ops.append(("cnot",i))
    return ops
