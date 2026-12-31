#!/usr/bin/env python3
"""Quick sizing model for the A68 frame: beam elements (pipe sections) in CalculiX.
For choosing strut sizes only; the entry itself is checked with the solid-mesh script.
usage: beam68.py outdir legOD legWall braceOD braceWall ringOD ringWall [noring] [nox]"""
import sys, os, math, subprocess, numpy as np
out = sys.argv[1]; lo, lw, bo, bw, ro, rw = map(float, sys.argv[2:8]); flags = sys.argv[8:]
os.makedirs(out, exist_ok=True)
E, nu, rho, G0, FAC, MASS = 68900.0, 0.33, 2.7e-9, 9806.65, 10.2, 1.0e-3
BX, BZ, TX, TZ, TOP, CAP = 104.775, 173.038, 90.236, 79.228, 406.4, 10.0
B = lambda sx, sz: np.array([sx * BX, CAP, sz * BZ]); T = lambda sx, sz: np.array([sx * TX, TOP - CAP, sz * TZ])
M = lambda sx, sz: (B(sx, sz) + T(sx, sz)) / 2
S = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
segs = []   # (p, q, kind)
for sx, sz in S:
    segs += [(B(sx, sz), M(sx, sz), "leg"), (M(sx, sz), T(sx, sz), "leg")]
for sz in (1, -1):
    c = (B(1, sz) + T(-1, sz)) / 2
    for sx in (1, -1):
        segs += [(B(sx, sz), c, "brace"), (c, T(-sx, sz), "brace")]
    segs += [(T(1, sz), T(-1, sz), "brace")]
    if "noring" not in flags: segs += [(M(1, sz), c, "ring"), (c, M(-1, sz), "ring")]
for sx in (1, -1):
    c = (B(sx, 1) + T(sx, -1)) / 2
    if "nox" not in flags:
        for sz in (1, -1):
            segs += [(B(sx, sz), c, "brace"), (c, T(sx, -sz), "brace")]
    if "noring" not in flags: segs += [(M(sx, 1), c, "ring"), (c, M(sx, -1), "ring")]
sec = {"leg": (lo, lw), "brace": (bo, bw), "ring": (ro, rw)}
nodes = {}; coords = []
def nid(p):
    k = tuple(np.round(p, 4))
    if k not in nodes: nodes[k] = len(coords) + 1; coords.append(p)
    return nodes[k]
els = []; NE = 4; length = {"leg": 0, "brace": 0, "ring": 0}
for si, (p, q, kind) in enumerate(segs):
    length[kind] += np.linalg.norm(q - p)
    pts = [p + (q - p) * i / (2 * NE) for i in range(2 * NE + 1)]
    ids = [nid(x) for x in pts]
    for e in range(NE):
        els.append((si, kind, ids[2 * e], ids[2 * e + 1], ids[2 * e + 2]))
area = lambda o, w: math.pi * (o * o - (o - 2 * w) ** 2) / 4
mass = sum(length[k] * area(*sec[k]) for k in sec) * rho * 1e6   # g
tn = [nid(T(sx, sz)) for sx, sz in S]; bn = [nid(B(sx, sz)) for sx, sz in S]
X = np.array([T(sx, sz) for sx, sz in S]); xc = X.mean(0); r = X - xc
J = sum((ri @ ri) * np.eye(3) - np.outer(ri, ri) for ri in r); Ji = np.linalg.inv(J)
ref = np.array([0, 410.0, 0]); dv = ref - xc
sk = lambda v: np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
Gm = [np.eye(3) / 4 - sk(dv) @ Ji @ sk(ri) for ri in r]
def deck(name, step):
    with open(os.path.join(out, name + ".inp"), "w") as f:
        f.write("*NODE, NSET=NALL\n" + "".join(f"{i + 1}, {c[0]:.6f}, {c[1]:.6f}, {c[2]:.6f}\n" for i, c in enumerate(coords)))
        for si in range(len(segs)):
            f.write(f"*ELEMENT, TYPE=B32R, ELSET=S{si}\n")
            for j, e in enumerate(els):
                if e[0] == si: f.write(f"{j + 1}, {e[2]}, {e[3]}, {e[4]}\n")
        f.write("*ELSET, ELSET=EALL, GENERATE\n1, %d\n" % len(els))
        f.write(f"*MATERIAL, NAME=M\n*ELASTIC\n{E}, {nu}\n*DENSITY\n{rho}\n")
        for si, (p, q, kind) in enumerate(segs):
            u = (q - p) / np.linalg.norm(q - p); n = np.cross(u, [0.31, 0.17, 0.93]); n /= np.linalg.norm(n)
            o, w = sec[kind]
            f.write(f"*BEAM SECTION, ELSET=S{si}, MATERIAL=M, SECTION=PIPE\n{o / 2}, {w}\n{n[0]:.6f}, {n[1]:.6f}, {n[2]:.6f}\n")
        f.write("*BOUNDARY\n" + "".join(f"{b}, 1, 6\n" for b in bn))
        f.write(step)
res = {}
for i, ax in enumerate("xyz"):
    F = np.zeros(3); F[i] = MASS * FAC * G0
    d = [0, 0, 0]; d[i] = 1
    load = f"*DLOAD\nEALL, GRAV, {FAC * G0}, {d[0]}, {d[1]}, {d[2]}\n*CLOAD\n"
    for n, g in zip(tn, Gm):
        fn = g.T @ F
        load += "".join(f"{n}, {c + 1}, {fn[c]:.6f}\n" for c in range(3))
    deck("s" + ax, "*STEP\n*STATIC\n" + load + "*EL PRINT, ELSET=EALL\nS\n*END STEP\n")
    deck("b" + ax, "*STEP\n*BUCKLE\n1\n" + load + "*END STEP\n")
    for j in ("s" + ax, "b" + ax):
        subprocess.run(["ccx", j], cwd=out, capture_output=True, text=True)
    vm = 0
    for ln in open(os.path.join(out, "s" + ax + ".dat")):
        p = ln.split()
        if len(p) == 8:
            try: s = [float(v) for v in p[2:]]
            except ValueError: continue
            vm = max(vm, math.sqrt(0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2) + 3 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)))
    bf = None; on = False
    for ln in open(os.path.join(out, "b" + ax + ".dat")):
        if "B U C K L I N G" in ln: on = True; continue
        p = ln.split()
        if on and len(p) == 2 and p[0].isdigit(): bf = float(p[1]); break
    res[ax] = (vm, bf)
print(f"leg {lo}x{lw} brace {bo}x{bw} ring {ro}x{rw} {' '.join(flags)} | struts {mass:.1f} g | " + " | ".join(f"{ax}: vM {res[ax][0]:.0f} MPa, buckle x{res[ax][1]:.2f}" if res[ax][1] else f"{ax}: vM {res[ax][0]:.0f}, buckle ?" for ax in "xyz"))
