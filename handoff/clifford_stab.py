"""vectorized Clifford stabilizer tableau (numpy uint64). n=5000 5000 gates ~0.2 s."""
import numpy as np

class StabVec:
    def __init__(self,n):
        self.n=n; self.W=(n+63)//64
        self.x=np.zeros((n,self.W),np.uint64); self.z=np.zeros((n,self.W),np.uint64)
        for i in range(n): self.z[i,i>>6]=np.uint64(1)<<np.uint64(i&63)
        self.r=np.zeros(n,np.uint8)
    def h(self,a):
        aw,sh=a>>6,a&63; bit=np.uint64(1)<<np.uint64(sh)
        xa=(self.x[:,aw]>>np.uint64(sh))&np.uint64(1); za=(self.z[:,aw]>>np.uint64(sh))&np.uint64(1)
        self.r^=(xa&za).astype(np.uint8); d=xa!=za; self.x[d,aw]^=bit; self.z[d,aw]^=bit
    def x(self,a):
        aw,sh=a>>6,a&63; za=(self.z[:,aw]>>np.uint64(sh))&np.uint64(1); self.r^=za.astype(np.uint8)
    def cnot(self,a,b):
        aw,ash=a>>6,a&63; bw,bsh=b>>6,b&63
        xa=(self.x[:,aw]>>np.uint64(ash))&np.uint64(1); xb=(self.x[:,bw]>>np.uint64(bsh))&np.uint64(1)
        za=(self.z[:,aw]>>np.uint64(ash))&np.uint64(1); zb=(self.z[:,bw]>>np.uint64(bsh))&np.uint64(1)
        self.r^=(xa&zb&(xb^za^np.uint64(1))).astype(np.uint8)
        self.x[:,bw]^=(xa<<np.uint64(bsh)); self.z[:,aw]^=(zb<<np.uint64(ash))
