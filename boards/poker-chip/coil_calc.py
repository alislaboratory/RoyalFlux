"""Inductance / resonance estimate for the poker-chip NFC coil (see ANTENNA.md).
1) current-sheet (Mohan) and Wheeler formulas, 2) concentric-filament Maxwell sum,
3) Neumann double integral over the real routed loop (spiral + crossover + leads, read from the board).
Usage: python3 coil_calc.py [poker-chip.kicad_pcb]   (part 3 needs numpy)"""
import math, re, sys
mu0 = 4e-7*math.pi
W, S, T, N, R_OUT = 0.30e-3, 0.30e-3, 0.035e-3, 6.022, 18.8e-3   # track, space, copper, turns, outer copper edge
C_IC = (44e-12, 50e-12, 56e-12); C_PAR = 1.5e-12                    # NT3H2111 Ci min/typ/max; coil+pads estimate

def ellip(k):
    a, b, s, p = 1.0, math.sqrt(1-k*k), 0.5*k*k, 1.0
    c = k
    while abs(c) > 1e-15:
        a, b, c = (a+b)/2, math.sqrt(a*b), (a-b)/2; p *= 2; s += 0.5*p*c*c
    K = math.pi/(2*a); return K, K*(1-s)

def current_sheet():
    din = 2*(R_OUT - N*W - (N-1)*S); dout = 2*R_OUT
    davg, rho = (dout+din)/2, (dout-din)/(dout+din)
    return mu0*N*N*davg/2*(math.log(2.46/rho) + 0.20*rho*rho), dout, din, rho

def wheeler():   # L[uH] = a^2 N^2 / (8a + 11c), a = mean radius, c = winding width, inches
    a = (R_OUT - (N*W + (N-1)*S)/2)/0.0254; c = (N*W + (N-1)*S)/0.0254
    return a*a*N*N/(8*a + 11*c)*1e-6

def filaments():
    n = int(round(N)); radii = [R_OUT - W/2 - i*(W+S) for i in range(n)]
    L = sum(mu0*r*(math.log(8*r/(0.2235*(W+T))) - 2) for r in radii)
    for i, a in enumerate(radii):
        for j, b in enumerate(radii):
            if i != j:
                k = math.sqrt(4*a*b/(a+b)**2); K, E = ellip(k)
                L += mu0*math.sqrt(a*b)*((2/k - k)*K - 2/k*E)
    return L

def neumann(pcb):
    import numpy as np
    s = open(pcb).read()
    i = s.index('(footprint "poker-chip:NFC_Coil'); depth = 0
    for j in range(i, len(s)):
        depth += {'(': 1, ')': -1}.get(s[j], 0)
        if depth == 0: break
    fp = s[i:j]
    segs = [(float(a), float(b), float(c), float(d), 0.0) for a, b, c, d in
            re.findall(r'\(fp_line\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(stroke\s*\(width 0\.3', fp)]
    # footprint origin at chip centre (100,100) -> local coords already; tracks are absolute
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "(\w)\.Cu"\)', s):
        x0, y0, x1, y1 = (float(m.group(k)) - 100 for k in range(1, 5))
        segs.append((x0, y0, x1, y1, 1.6 if m.group(6) == "F" else 0.0))
    P, D = [], []
    for x0, y0, x1, y1, z in segs:                     # split into <=0.25 mm pieces
        n = max(1, int(math.hypot(x1-x0, y1-y0)/0.25))
        for k in range(n):
            a, b = k/n, (k+1)/n
            P.append(((x0+(x1-x0)*(a+b)/2)*1e-3, (y0+(y1-y0)*(a+b)/2)*1e-3, z*1e-3))
            D.append(((x1-x0)/n*1e-3, (y1-y0)/n*1e-3, 0.0))
    P, D = np.array(P), np.array(D)
    # orient every piece along the current: Neumann needs consistent direction; use the sign that makes
    # each spiral piece run clockwise-or-counter consistently with its neighbours (spiral pieces are already ordered),
    # tracks: orientation does not matter much for their tiny contribution; we keep their routed order.
    gmd = 0.2235*(W+T)
    L = 0.0
    np.seterr(all='ignore')  # spurious BLAS matmul warnings on macOS
    for k in range(len(P)):
        r = np.linalg.norm(P - P[k], axis=1); r = np.maximum(r, gmd)
        L += np.sum((D @ D[k]) / r)
    return mu0/(4*math.pi)*L

f0 = lambda L, C: 1/(2*math.pi*math.sqrt(L*C))
if __name__ == "__main__":
    Lcs, dout, din, rho = current_sheet()
    print(f"geometry: N={N} turns, w={W*1e3} mm, s={S*1e3} mm, dout={dout*1e3:.2f} mm, din={din*1e3:.2f} mm, fill rho={rho:.3f}")
    print(f"current-sheet (Mohan, circular): L = {Lcs*1e6:.3f} uH")
    print(f"Wheeler flat spiral:            L = {wheeler()*1e6:.3f} uH")
    print(f"concentric filaments (Maxwell): L = {filaments()*1e6:.3f} uH  (6 rings)")
    if len(sys.argv) > 1:
        Ln = neumann(sys.argv[1]); print(f"Neumann on routed copper:       L = {Ln*1e6:.3f} uH")
    for name, L in (("current-sheet", Lcs),):
        for C in C_IC:
            print(f"f0 ({name}, Ci={C*1e12:.0f} pF + {C_PAR*1e12:.1f} pF) = {f0(L, C+C_PAR)/1e6:.2f} MHz")
