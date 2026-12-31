#!/usr/bin/env python3
"""Check a bracket against a Text-to-Structure case with gmsh + CalculiX.

Follows the challenge's analysis conventions:
  - fixed-fastener hole faces fixed in all DOF
  - each component = point mass at its CG, tied to its load-hole faces by an RBE3
    (written out as explicit *EQUATION rows: mean motion + least-squares rotation,
    so it adds no stiffness)
  - one static load case per axis, load factor on the component AND the bracket
  - modal run with the same supports and point masses
  - second-order tets, <= 0.15 D at the fixed holes; stress within 0.15 D of a
    fixed hole face is left out

usage: fea.py part.step problem.json outdir [--size 1.5] [--recentre]
"""
import sys, json, os, subprocess, argparse, math
import numpy as np
import gmsh

INCH = 25.4
NOMINAL = {"#2": 0.086 * INCH, "#4": 0.112 * INCH, "#6": 0.138 * INCH, "#8": 0.164 * INCH,
           "#10": 0.190 * INCH, "1/4": 0.250 * INCH}
CLEAR = {"#2": 0.0960 * INCH, "#4": 0.1285 * INCH, "#6": 0.1495 * INCH, "#8": 0.1770 * INCH,
         "#10": 0.2010 * INCH, "1/4": 0.2660 * INCH}   # ASME B18.2.8 normal fit
G = 9806.65  # mm/s^2


def hole_d(f):
    size = f["bolt_spec"]["size"]
    return NOMINAL[size] if f["mount_type"] == "threaded" else CLEAR[size]


def vec(d):
    return np.array([d["x"], d["y"], d["z"]], float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step"); ap.add_argument("problem"); ap.add_argument("out")
    ap.add_argument("--size", type=float, default=1.5)
    ap.add_argument("--recentre", action="store_true",
                    help="the STEP was exported centred on a print bed: move it back onto the fixed fasteners")
    ap.add_argument("--modes", type=int, default=4)
    ap.add_argument("--noopt", action="store_true", help="curved second-order tets without the slow high-order optimiser (thin-walled tubes)")
    ap.add_argument("--straight", action="store_true", help="second-order tets with straight edges (for slender struts, where curving coarse elements fails)")
    ap.add_argument("--curv", type=float, default=12, help="elements per full circle on curved faces")
    ap.add_argument("--buckle", action="store_true", help="also run a linear buckling analysis per load case")
    ap.add_argument("--energy", action="store_true", help="map where the first mode stores strain energy")
    ap.add_argument("--zone", type=float, default=5.0)
    ap.add_argument("--modal", action="store_true", help="also run the full modal analysis (slow: dense RBE3 constraint rows)")
    ap.add_argument("--hf", type=float, default=1.0, help="multiply the hole element sizes (use >1 for quick looks only)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    prob = json.load(open(a.problem))
    geo = prob["geometry"]
    mat = prob["material"]
    fixed = geo["fixed_fasteners"]
    loads = geo["loading_interfaces"]

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 1 if os.environ.get("VERBOSE") else 0)
    gmsh.model.add("b")
    gmsh.model.occ.importShapes(a.step)
    gmsh.model.occ.synchronize()

    if a.recentre:
        # fixed-hole faces: cylinders whose bounding box is d x d across the fastener axis
        d = hole_d(fixed[0])
        axv = vec(fixed[0]["install_vector"]); k = int(np.argmax(np.abs(axv))); sgn = 1 if axv[k] > 0 else -1
        o = [i for i in range(3) if i != k]
        mine = []
        for dim, tag in gmsh.model.getEntities(2):
            if gmsh.model.getType(dim, tag) != "Cylinder":
                continue
            bb = gmsh.model.getBoundingBox(dim, tag); lo = bb[:3]; hi = bb[3:]
            if all(abs((hi[i] - lo[i]) - d) < 0.02 for i in o):
                mine.append(([(lo[i] + hi[i]) / 2 for i in range(3)], lo[k], hi[k]))
        same = [f for L in loads for f in L["load_fasteners"]
                if abs(hole_d(f) - d) < 0.02 and int(np.argmax(np.abs(vec(f["install_vector"])))) == k]
        if len(mine) == len(fixed):
            P = np.array([vec(f["location (mm)"]) for f in fixed])
        elif len(mine) == len(fixed) + len(same):
            # load holes of the same size and axis look identical: line up on all of them together
            P = np.array([vec(f["location (mm)"]) for f in fixed + same])
        else:
            sys.exit(f"recentre: found {len(mine)} hole faces of the fixed size, expected {len(fixed)} or {len(fixed) + len(same)}")
        Pf = np.array([vec(f["location (mm)"]) for f in fixed])
        shift = [0.0, 0.0, 0.0]
        for i in o:
            shift[i] = P[:, i].mean() - np.mean([m[0][i] for m in mine])
        # the fastener enters the bracket at its location and runs on along the install vector
        entry = min(m[1] for m in mine) if sgn > 0 else max(m[2] for m in mine)
        shift[k] = (Pf[:, k].min() if sgn > 0 else Pf[:, k].max()) - entry
        gmsh.model.occ.translate(gmsh.model.getEntities(3), *shift)
        gmsh.model.occ.synchronize()
        print("recentred by", [round(v, 4) for v in shift])
        gmsh.write(os.path.join(a.out, "design.step"))

    vols = gmsh.model.getEntities(3)
    volume = sum(gmsh.model.occ.getMass(3, t) for _, t in vols)
    bb = gmsh.model.getBoundingBox(-1, -1)
    print("solids", len(vols), "volume mm3", round(volume, 2), "bbox", [round(v, 3) for v in bb])

    # ---- mesh size: fine at every fastener hole, coarser away from them
    fields = []
    def near(pt, axis, d, hmin, hmax_dist):
        # a short line of points down the hole axis
        tags = []
        for s in np.linspace(-40, 40, 81):
            p = pt + axis * s
            tags.append(gmsh.model.occ.addPoint(*p))
        return tags, d, hmin
    gmsh.model.occ.synchronize()
    allf = [(f, True) for f in fixed] + [(f, False) for L in loads for f in L["load_fasteners"]]
    for f, isfixed in allf:
        d = hole_d(f)
        pt = vec(f["location (mm)"]); ax = vec(f["install_vector"]); ax /= np.linalg.norm(ax)
        dist = gmsh.model.mesh.field.add("MathEval")
        # distance from the hole axis (infinite line)
        px, py, pz = pt; ux, uy, uz = ax
        expr = (f"sqrt(((x-({px}))^2+(y-({py}))^2+(z-({pz}))^2)"
                f"-((x-({px}))*({ux})+(y-({py}))*({uy})+(z-({pz}))*({uz}))^2)")
        hmin = (0.14 * d if isfixed else 0.30 * d) * a.hf
        r = d / 2
        gmsh.model.mesh.field.setString(dist, "F",
            f"{hmin} + ({a.size}-{hmin}) * min(1, max(0, (({expr}) - {r + 0.6 * d}) / {3.0 * d}))")
        fields.append(dist)
    mn = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(mn, "FieldsList", fields)
    gmsh.model.mesh.field.setAsBackgroundMesh(mn)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", a.curv)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", a.size)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.HighOrderOptimize", 0 if (a.straight or a.noopt) else 2)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1 if a.straight else 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.option.setNumber("General.NumThreads", 8)
    gmsh.model.mesh.generate(3)

    ntags, ncoord, _ = gmsh.model.mesh.getNodes()
    xyz = np.array(ncoord).reshape(-1, 3)
    order = np.argsort(ntags); ntags = np.array(ntags)[order]; xyz = xyz[order]
    idx = {int(t): i for i, t in enumerate(ntags)}
    etypes, etags, enodes = gmsh.model.mesh.getElements(3)
    tets = None
    for t, tg, nd in zip(etypes, etags, enodes):
        if t == 11:
            tets = np.array(nd, dtype=np.int64).reshape(-1, 10)
    if tets is None:
        sys.exit("no 10-node tets")
    # cylinder faces and their nodes: a hole wall is a whole cylinder face coaxial with its fastener,
    # so a stray node of some other face that happens to sit at the hole radius is never counted
    cylfaces = []
    for dim, tag in gmsh.model.getEntities(2):
        if gmsh.model.getType(dim, tag) != "Cylinder":
            continue
        nt, _, _ = gmsh.model.mesh.getNodes(2, tag, includeBoundary=True)
        cylfaces.append(np.array([int(t) for t in nt]))

    def hole_nodes(f):
        d = hole_d(f)
        pt = vec(f["location (mm)"]); ax = vec(f["install_vector"]); ax /= np.linalg.norm(ax)
        got = set()
        for nt in cylfaces:
            if not len(nt):
                continue
            rel = xyz[[idx[t] for t in nt]] - pt
            along = rel @ ax
            radial = np.linalg.norm(rel - np.outer(along, ax), axis=1)
            # straight-sided elements put mid-side nodes slightly inside the true radius
            if np.all((radial < d / 2 + 0.012 * d + 1e-3) & (radial > d / 2 - 0.07 * d)):
                got.update(int(t) for t in nt)
        return np.array(sorted(got)), d, pt, ax

    # 6-node surface triangles, for area-consistent load weights (mid-side nodes A/3, corners 0)
    tris = []
    for t, tg, nd in zip(*gmsh.model.mesh.getElements(2)):
        if t == 9:
            tris.append(np.array(nd, dtype=np.int64).reshape(-1, 6))
    tris = np.vstack(tris)
    def face_weights(nn):
        s_ = set(int(t) for t in nn)
        w = {int(t): 0.0 for t in nn}
        for tr in tris:
            if all(int(v) in s_ for v in tr):
                p0, p1, p2 = (xyz[idx[int(v)]] for v in tr[:3])
                A = 0.5 * np.linalg.norm(np.cross(p1 - p0, p2 - p0))
                for v in tr[3:]:
                    w[int(v)] += A / 3
        return np.array([w[int(t)] for t in nn])

    used = set(int(t) for t in tets.ravel())
    print("nodes", len(used), "tets", len(tets), flush=True)

    fixed_nodes = []
    fixed_info = []
    for f in fixed:
        n, d, pt, ax = hole_nodes(f)
        if len(n) < 12:
            sys.exit(f"fixed fastener {f['name']}: no hole face found (d={d:.3f})")
        z = (xyz[[idx[t] for t in n]] - pt) @ ax
        fixed_nodes += list(n)
        fixed_info.append((pt, ax, d, z.min(), z.max()))
        print(f"  fixed {f['name']}: d {d:.3f}, {len(n)} nodes, depth {z.max() - z.min():.2f} mm ({(z.max() - z.min()) / d:.2f} D)")

    # ---- RBE3 rows per loading interface
    nmax = int(ntags.max())
    rbe = []
    for k, L in enumerate(loads):
        nn = []
        for f in L["load_fasteners"]:
            n, d, pt, ax = hole_nodes(f)
            if len(n) < 12:
                sys.exit(f"load fastener {f['name']}: no hole face found (d={d:.3f})")
            z = (xyz[[idx[t] for t in n]] - pt) @ ax
            print(f"  load {f['name']}: d {d:.3f}, {len(n)} nodes, depth {z.max() - z.min():.2f} mm")
            nn += list(n)
        nn = np.array(sorted(set(int(t) for t in nn)))
        w = face_weights(nn)
        keep = w > 0
        nn = nn[keep]; w = w[keep]
        X = xyz[[idx[t] for t in nn]]
        W = w.sum()
        xc = (w[:, None] * X).sum(0) / W
        r = X - xc
        J = np.zeros((3, 3))
        for wi, ri in zip(w, r):
            J += wi * ((ri @ ri) * np.eye(3) - np.outer(ri, ri))
        Jinv = np.linalg.inv(J)
        ref = vec(L["load_location (mm)"])
        dvec = ref - xc
        def skew(v):
            return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        Gm = np.zeros((3, len(nn), 3))
        for j, (wi, ri) in enumerate(zip(w, r)):
            Gm[:, j, :] = (wi / W) * np.eye(3) - skew(dvec) @ Jinv @ (wi * skew(ri))
        rbe.append(dict(ref_id=nmax + 1 + k, ref=ref, nodes=nn, G=Gm, mass=L["load_mass (kg)"], name=L["load_name"]))

    E = mat["modulus_of_elasticity (MPa)"]; nu = mat["poisson_ratio"]
    rho = mat["density (kg/m^3)"] * 1e-12   # tonne/mm3
    lf = prob["load_factors (g)"]

    def header(fh, with_mpc):
        taken_nodes = set()
        fh.write("*NODE, NSET=NALL\n")
        for t in sorted(used):
            p = xyz[idx[t]]
            fh.write(f"{t}, {p[0]:.9g}, {p[1]:.9g}, {p[2]:.9g}\n")
        for R in (rbe if with_mpc else []):
            fh.write(f"{R['ref_id']}, {R['ref'][0]:.9g}, {R['ref'][1]:.9g}, {R['ref'][2]:.9g}\n")
        fh.write("*ELEMENT, TYPE=C3D10, ELSET=EALL\n")
        for i, e in enumerate(tets):
            o = [e[0], e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[9], e[8]]
            fh.write(f"{i + 1}, " + ", ".join(str(int(v)) for v in o) + "\n")
        for k, R in enumerate(rbe if with_mpc else []):
            fh.write(f"*ELEMENT, TYPE=MASS, ELSET=PM{k}\n{len(tets) + 1 + k}, {R['ref_id']}\n")
            fh.write(f"*MASS, ELSET=PM{k}\n{R['mass'] * 1e-3:.9g}\n")
        fh.write("*NSET, NSET=NFIX\n")
        fn = sorted(set(int(t) for t in fixed_nodes))
        for i in range(0, len(fn), 10):
            fh.write(", ".join(str(v) for v in fn[i:i + 10]) + "\n")
        fh.write(f"*MATERIAL, NAME=M\n*ELASTIC\n{E}, {nu}\n*DENSITY\n{rho:.9g}\n*SOLID SECTION, ELSET=EALL, MATERIAL=M\n")
        fh.write("*BOUNDARY\nNFIX, 1, 3\n")
        if with_mpc:
            taken = set()
            for R in rbe:
                for i in range(3):
                    # dependent DOF = a hole-face DOF (the CG node stays free, so it can carry the mass)
                    best = None
                    for j, n in enumerate(R["nodes"]):
                        if (int(n), i) in taken or int(n) in taken_nodes:
                            continue
                        v = abs(R["G"][i, j, i])
                        if best is None or v > best[0]:
                            best = (v, j)
                    jd = best[1]; nd = int(R["nodes"][jd]); taken.add((nd, i)); taken_nodes.add(nd)
                    terms = [(nd, i + 1, -R["G"][i, jd, i])]
                    terms.append((R["ref_id"], i + 1, 1.0))
                    for j, n in enumerate(R["nodes"]):
                        for c in range(3):
                            if j == jd and c == i:
                                continue
                            v = -R["G"][i, j, c]
                            if abs(v) > 1e-14:
                                terms.append((int(n), c + 1, v))
                    fh.write(f"*EQUATION\n{len(terms)}\n")
                    for q in range(0, len(terms), 4):
                        fh.write(", ".join(f"{n}, {d}, {v:.12g}" for n, d, v in terms[q:q + 4]) + "\n")

    stat = os.path.join(a.out, "static.inp")
    axes = [(ax, lf[ax]) for ax in "xyz" if lf[ax] != 0]
    with open(stat, "w") as fh:
        header(fh, False)
        for ax, fac in axes:
            i = "xyz".index(ax)
            dirv = [0, 0, 0]; dirv[i] = 1
            fh.write("*STEP\n*STATIC\n*DLOAD\n")
            fh.write(f"EALL, GRAV, {abs(fac) * G:.9g}, {dirv[0] * math.copysign(1, fac)}, {dirv[1] * math.copysign(1, fac)}, {dirv[2] * math.copysign(1, fac)}\n")
            fh.write("*CLOAD\n")
            for R in rbe:
                F = np.zeros(3); F[i] = R['mass'] * 1e-3 * fac * G
                for j, n in enumerate(R["nodes"]):
                    fn_ = R["G"][:, j, :].T @ F
                    for c in range(3):
                        if abs(fn_[c]) > 1e-14:
                            fh.write(f"{int(n)}, {c + 1}, {fn_[c]:.9g}\n")
            fh.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
    modal = os.path.join(a.out, "modal.inp")
    with open(modal, "w") as fh:
        header(fh, True)
        fh.write(f"*STEP\n*FREQUENCY\n{a.modes}\n*NODE FILE\nU\n*END STEP\n")
    if a.buckle:
        for ax, fac in axes:
            i = "xyz".index(ax); dirv = [0, 0, 0]; dirv[i] = 1
            with open(os.path.join(a.out, f"buckle_{ax}.inp"), "w") as fh:
                header(fh, False)
                fh.write("*STEP\n*BUCKLE\n2\n*DLOAD\n")
                fh.write(f"EALL, GRAV, {abs(fac) * G:.9g}, {dirv[0] * math.copysign(1, fac)}, {dirv[1] * math.copysign(1, fac)}, {dirv[2] * math.copysign(1, fac)}\n*CLOAD\n")
                for R in rbe:
                    F = np.zeros(3); F[i] = R['mass'] * 1e-3 * fac * G
                    for j, n in enumerate(R["nodes"]):
                        fn_ = R["G"][:, j, :].T @ F
                        for c in range(3):
                            if abs(fn_[c]) > 1e-14:
                                fh.write(f"{int(n)}, {c + 1}, {fn_[c]:.9g}\n")
                fh.write("*END STEP\n")
    gmsh.write(os.path.join(a.out, "mesh.msh"))
    gmsh.finalize()

    env = dict(os.environ, OMP_NUM_THREADS="8")
    for job in (("static", "modal") if a.modal else ("static",)):
        r = subprocess.run(["ccx", job], cwd=a.out, env=env, capture_output=True, text=True)
        open(os.path.join(a.out, job + ".log"), "w").write(r.stdout + r.stderr)
        if "Job finished" not in r.stdout:
            print(r.stdout[-1500:]); sys.exit(f"ccx {job} failed")

    buck = {}
    if a.buckle:
        for ax, fac in axes:
            r = subprocess.run(["ccx", f"buckle_{ax}"], cwd=a.out, env=env, capture_output=True, text=True)
            vals = []
            on = False
            for ln in open(os.path.join(a.out, f"buckle_{ax}.dat")):
                if "B U C K L I N G" in ln: on = True; continue
                p_ = ln.split()
                if on and len(p_) == 2 and p_[0].isdigit():
                    vals.append(float(p_[1]))
            buck[ax] = vals
        print("buckling load factors (lowest, per load case):", {k: [round(v, 2) for v in vv] for k, vv in buck.items()})

    # ---- frequencies
    freqs = []
    lines = open(os.path.join(a.out, "modal.dat")).read().splitlines() if a.modal else []
    for i, ln in enumerate(lines):
        if "E I G E N V A L U E   O U T P U T" in ln:
            for l2 in lines[i + 1:]:
                p = l2.split()
                if len(p) >= 4 and p[0].isdigit():
                    freqs.append(float(p[3]))
                elif freqs and not p:
                    break
            break

    # ---- stress per static step (nodal, extrapolated) and displacement
    def read_frd(path):
        steps = []
        cur = None; kind = None
        for ln in open(path):
            if ln.startswith(" -4"):
                name = ln[5:13].strip()
                kind = name
                if name == "DISP":
                    cur = {"U": {}, "S": {}}; steps.append(cur)
                continue
            if ln.startswith(" -3"):
                kind = None; continue
            if ln.startswith(" -1") and kind in ("DISP", "STRESS") and cur is not None:
                nid = int(ln[3:13])
                vals = [float(ln[13 + 12 * i:25 + 12 * i]) for i in range((len(ln.rstrip("\n")) - 13) // 12)]
                (cur["U"] if kind == "DISP" else cur["S"])[nid] = vals
        return steps

    steps = read_frd(os.path.join(a.out, "static.frd"))
    yld = mat["yield_strength (MPa)"]; sf = prob["design_constraints"]["safety_factor"]
    res = {"volume_mm3": volume, "mass_kg": volume * rho * 1e3, "frequencies_Hz": freqs, "stress_MPa": {}, "peak_at": {}, "ref_disp_mm": {}}
    ids = np.array(sorted(used)); P = xyz[[idx[t] for t in ids]]
    excl = np.zeros(len(ids), bool)
    for pt, ax, d, z0, z1 in fixed_info:
        rel = P - pt; along = rel @ ax
        radial = np.linalg.norm(rel - np.outer(along, ax), axis=1)
        excl |= (radial <= d / 2 + 0.15 * d + 1e-6) & (along >= z0 - 0.15 * d) & (along <= z1 + 0.15 * d)
    for (ax, fac), st in zip(axes, steps):
        vm = np.zeros(len(ids)); raw = np.zeros(len(ids))
        for i, n in enumerate(ids):
            s = st["S"].get(int(n))
            if s is None: continue
            sxx, syy, szz, sxy, syz, szx = s[:6]
            v = math.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))
            raw[i] = v; vm[i] = 0 if excl[i] else v
        j = int(vm.argmax())
        res["stress_MPa"][ax] = float(vm[j]); res["peak_at"][ax] = [round(float(v), 2) for v in P[j]]
        res.setdefault("stress_incl_fixed_zone_MPa", {})[ax] = float(raw.max())
        res["ref_disp_mm"][ax] = {}
        for R in rbe:
            U = np.array([st["U"][int(n)][:3] for n in R["nodes"]])
            res["ref_disp_mm"][ax][R["name"]] = [float(v) for v in np.einsum("ijc,jc->i", R["G"], U)]
    # first frequency from the flexibility of the CG(s): exact when the bracket's own mass is negligible
    if len(axes) == 3:
        nR = len(rbe); C = np.zeros((3 * nR, 3)); 
        # only valid as a 3x3 for one component; with several, report the single-component figure of the heaviest
        R0 = max(rbe, key=lambda R: R["mass"]); mtot = sum(R["mass"] for R in rbe)
        Cm = np.array([[res["ref_disp_mm"][ax][R0["name"]][i] / (mtot * 1e-3 * lf[ax] * G) for ax in "xyz"] for i in range(3)])
        Cm = 0.5 * (Cm + Cm.T)
        lam = np.linalg.eigvalsh(Cm).max()
        res["f1_flex_Hz"] = float(1 / (2 * math.pi) / math.sqrt(R0["mass"] * 1e-3 * lam)) if nR == 1 else None
    # ---- where the first mode stores its strain energy (one more static run along the mode direction)
    if a.energy and len(axes) == 3 and len(rbe) == 1:
        wv, V = np.linalg.eigh(Cm); e = V[:, -1]
        res["mode_dir"] = [float(v) for v in e]
        with open(os.path.join(a.out, "mode.inp"), "w") as fh:
            header(fh, False)
            fh.write("*STEP\n*STATIC\n*CLOAD\n")
            R = rbe[0]
            for j, n in enumerate(R["nodes"]):
                fn_ = R["G"][:, j, :].T @ e
                for c in range(3):
                    if abs(fn_[c]) > 1e-14:
                        fh.write(f"{int(n)}, {c + 1}, {fn_[c]:.9g}\n")
            fh.write("*EL PRINT, ELSET=EALL, TOTALS=NO\nELSE\n*END STEP\n")
        r = subprocess.run(["ccx", "mode"], cwd=a.out, env=env, capture_output=True, text=True)
        en = {}
        on = False
        for ln in open(os.path.join(a.out, "mode.dat")):
            p_ = ln.split()
            if "internal energy" in ln: on = True; continue
            if on and len(p_) == 2:
                try: en[int(p_[0])] = float(p_[1])
                except ValueError: pass
        cent = np.array([xyz[[idx[int(v)] for v in e_[:4]]].mean(0) for e_ in tets])
        E_ = np.array([en.get(i + 1, 0.0) for i in range(len(tets))]); tot = E_.sum()
        print("mode direction (CG motion)", [round(float(v), 2) for v in e])
        zone = np.full(len(tets), -1)
        names = []
        for q, (f, isfixed) in enumerate(allf):
            pt = vec(f["location (mm)"]); ax_ = vec(f["install_vector"]); ax_ /= np.linalg.norm(ax_)
            rel = cent - pt; radial = np.linalg.norm(rel - np.outer(rel @ ax_, ax_), axis=1)
            zone[(radial < a.zone) & (zone < 0)] = q; names.append(f["name"])
        for q, nm in enumerate(names):
            print(f"  energy within {a.zone} mm of {nm}: {100 * E_[zone == q].sum() / tot:.1f} %")
        print(f"  energy elsewhere (webs): {100 * E_[zone < 0].sum() / tot:.1f} %")
        # top-view map, 2.5 mm cells, percent of total
        x0, y0 = cent[:, 0].min(), cent[:, 1].min(); cs = 2.5
        nx = int((cent[:, 0].max() - x0) / cs) + 1; ny = int((cent[:, 1].max() - y0) / cs) + 1
        Mg = np.zeros((ny, nx))
        for c_, v in zip(cent, E_):
            Mg[int((c_[1] - y0) / cs), int((c_[0] - x0) / cs)] += v
        print(f"  top view, percent of mode strain energy per 2.5 mm cell (x right, y up; origin {x0:.1f}, {y0:.1f}):")
        for row in Mg[::-1]:
            print("   " + " ".join(f"{100 * v / tot:4.1f}" if v > 0 else "   ." for v in row))
        # by height
        zc = cent[:, 2]; zb = np.linspace(zc.min(), zc.max() + 1e-6, 8)
        print("  by height (bottom to top):", " ".join(f"{100 * E_[(zc >= zb[i]) & (zc < zb[i + 1])].sum() / tot:.0f}%" for i in range(7)))
    res["allowable_MPa"] = yld / sf
    res["nodes"] = len(used); res["tets"] = len(tets)
    json.dump(res, open(os.path.join(a.out, "results.json"), "w"), indent=1)
    print(f"MASS {res['mass_kg'] * 1000:.2f} g | f1 from CG flexibility {res.get('f1_flex_Hz') or 0:.1f} Hz" + (f" | modal f1 {freqs[0]:.1f} Hz (modes {', '.join(f'{f:.0f}' for f in freqs)})" if freqs else ""))
    for ax in res["stress_MPa"]:
        print(f"  load {ax}: vM {res['stress_MPa'][ax]:.1f} MPa (allow {yld / sf:.0f}) at {res['peak_at'][ax]}  [incl fixed-hole zone {res['stress_incl_fixed_zone_MPa'][ax]:.0f}]")


if __name__ == "__main__":
    main()
