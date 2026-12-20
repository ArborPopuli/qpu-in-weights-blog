"""circuit-level numba driver: 24 gates in ONE numba call (~40x faster than per-gate python loop)."""
import numpy as np
from numba import njit

@njit
def _a1_seq(psi, mask, shift, u00,u01,u10,u11):
    m1=mask-1; half=psi.shape[0]>>1
    for i in range(half):
        low=i&m1; high=i>>shift; i0=(high<<(shift+1))|low; i1=i0|mask
        a=psi[i0]; b=psi[i1]
        psi[i0]=u00*a+u01*b; psi[i1]=u10*a+u11*b

@njit
def _cnot_seq(psi, cmask, tmask):
    for i in range(psi.shape[0]):
        if (i&cmask)!=0 and (i&tmask)==0:
            j=i|tmask; tmp=psi[i]; psi[i]=psi[j]; psi[j]=tmp

@njit
def run_circuit(psi, code, q1, q2, U):
    """code 0 = 1q gate with (u00,u01,u10,u11)=U[k]; code 1 = CNOT(q1,q2)."""
    for k in range(code.shape[0]):
        if code[k]==0: _a1_seq(psi, 1<<q1[k], q1[k], U[k,0], U[k,1], U[k,2], U[k,3])
        else: _cnot_seq(psi, 1<<q1[k], 1<<q2[k])
