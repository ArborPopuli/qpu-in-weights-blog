"""n=31+ : split float32 Re/Im state (2 x 8.6GB), avoids single 16GiB complex64 alloc."""
import numpy as np
from numba import njit, prange

@njit(parallel=True, fastmath=True)
def k_apply1_split(re, im, mask, shift, u00r,u00i,u01r,u01i,u10r,u10i,u11r,u11i):
    m1=mask-1; half=re.shape[0]>>1
    for i in prange(half):
        low=i&m1; high=i>>shift; i0=(high<<(shift+1))|low; i1=i0|mask
        a0r=re[i0]; a0i=im[i0]; a1r=re[i1]; a1i=im[i1]
        re[i0]=u00r*a0r - u00i*a0i + u01r*a1r - u01i*a1i
        im[i0]=u00r*a0i + u00i*a0r + u01r*a1i + u01i*a1r
        re[i1]=u10r*a0r - u10i*a0i + u11r*a1r - u11i*a1i
        im[i1]=u10r*a0i + u10i*a0r + u11r*a1i + u11i*a1r

if __name__ == "__main__":
    import time
    n=31; N=1<<n
    re=np.zeros(N,dtype=np.float32); im=np.zeros(N,dtype=np.float32); re[0]=1.0
    s=float(1/np.sqrt(2))
    t=time.perf_counter()
    k_apply1_split(re, im, 1, 0, s,0.0, s,0.0, s,0.0, -s,0.0)   # H on q0
    print("n=31 H(q0): re[0]=%.4f re[1]=%.4f ; %.2f s" % (re[0], re[1], time.perf_counter()-t))
