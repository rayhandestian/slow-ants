"""Exact Ising quantities for comparison with the gate walk (t = tanh K = 1/s)."""
import numpy as np
from scipy.special import ellipk, ellipe


def kappa_sq(s):  return (s * s + 1) ** 2 / (s * (s * s - 1))            # 2 cosh2K coth2K
def kappa_tri(s): return ((s * s + 1) ** 3 + 8 * s ** 3) / (s * (s * s - 1) ** 2)   # 2 (C^3+S^3)/S
def kappa_hex(s): return np.sqrt(3 + (s ** 4 + 3) / (s * s - 1))          # kappa^2-3 = 2 (C^3+1)/S^2


def onsager_nn(t):
    """<s0 s1> for nearest neighbours on the infinite square lattice (Onsager energy), T>Tc or T<Tc."""
    K = np.arctanh(t); c, sh = np.cosh(2 * K), np.sinh(2 * K)
    k1 = 2 * sh / c ** 2
    return (c / sh) / 2 * (1 + (2 / np.pi) * (2 * (sh / c) ** 2 - 1) * ellipk(k1 ** 2))


def diag11(t):
    """<s00 s11> for T>Tc: (2/(pi k)) [E(k) + (k^2-1) K(k)], k = sinh^2 2K < 1."""
    K = np.arctanh(t); k = np.sinh(2 * K) ** 2
    return 2 / (np.pi * k) * (ellipe(k * k) + (k * k - 1) * ellipk(k * k))


def cylinder_corr(t, L=14, rmax=4, iters=200):
    """Correlations <s(0,0) s(x,y)> on an infinitely long cylinder of circumference L (x around, y along)."""
    K = np.arctanh(t)
    N = 1 << L
    idx = np.arange(N)
    spins = [1 - 2 * ((idx >> i) & 1) for i in range(L)]
    Eh = sum(spins[i] * spins[(i + 1) % L] for i in range(L))
    Dh = np.exp(0.5 * K * Eh)
    a, b = np.exp(K), np.exp(-K)
    def applyT(v):
        v = (Dh * v).reshape((2,) * L)
        for ax in range(L):
            v = a * v + b * np.flip(v, axis=ax)
        return Dh * v.reshape(N)
    v = np.ones(N)
    lam = 1.0
    for _ in range(iters):
        w = applyT(v); lam = np.linalg.norm(w); v = w / lam
    out = {}
    s0 = spins[L - 1]          # bit L-1 is axis 0 after reshape; any site works by symmetry
    u = s0 * v
    for y in range(rmax + 1):
        for x in range(rmax + 1):
            out[(x, y)] = float((v * spins[(L - 1 - x) % L]) @ u)
        u = applyT(u) / lam
    return out


if __name__ == "__main__":
    # validate the closed forms against the cylinder at high temperature
    for t in (0.1, 0.2):
        c = cylinder_corr(t, L=12, rmax=2)
        print('t=%.2f  cyl nn %.10f  onsager %.10f | cyl (1,1) %.10f closed %.10f | series nn t+2t^3: %.6f' % (
            t, c[(1, 0)], onsager_nn(t), c[(1, 1)], diag11(t), t + 2 * t ** 3))
    for s in (4, 3, 2.5):
        print('s=%.1f nn=%.7f diag=%.7f kappa_sq=%.6f' % (s, onsager_nn(1 / s), diag11(1 / s), kappa_sq(s)))


def row_corr(t, N, M=4096):
    """<s(0,0) s(0,N)> on the infinite isotropic square lattice for T>Tc via the N x N Toeplitz determinant
    (McCoy-Wu symbol, written with the winding factor e^{-i theta} pulled out)."""
    a1 = t * (1 - t) / (1 + t); a2 = (1 - t) / (t * (1 + t))
    assert a2 > 1, "T<Tc"
    b = 1 / a2
    th = 2 * np.pi * (np.arange(M) + 0.5) / M
    z = np.exp(1j * th)
    br = np.sqrt((1 - a1 * z) * (1 - b * z) / ((1 - a1 / z) * (1 - b / z)))
    phi = br / z
    a = {n: (phi * np.exp(-1j * n * th)).mean().real for n in range(-N, N + 1)}
    A = np.array([[a[i - j] for j in range(N)] for i in range(N)])
    return float(np.linalg.det(A)), a


def diag_corr(t, N, M=4096):
    """<s(0,0) s(N,N)> for T>Tc: Toeplitz with symbol e^{-i th} sqrt((1-k e^{i th})/(1-k e^{-i th})), k=sinh^2 2K."""
    K = np.arctanh(t); k = np.sinh(2 * K) ** 2
    assert k < 1
    th = 2 * np.pi * (np.arange(M) + 0.5) / M
    z = np.exp(1j * th)
    phi = np.sqrt((1 - k * z) / (1 - k / z)) / z
    a = {n: (phi * np.exp(-1j * n * th)).mean().real for n in range(-N, N + 1)}
    A = np.array([[a[i - j] for j in range(N)] for i in range(N)])
    return float(np.linalg.det(A))
