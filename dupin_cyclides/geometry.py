# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Geometria della ciclide di Dupin (solo NumPy, nessun accesso ai dati di Blender).
#
# Parametrizzazione classica, con b^2 = a^2 - c^2:
#
#   D = a - c cos u cos v
#   x = [mu (c - a cos u cos v) + b^2 cos u] / D
#   y =  b sin u (a - mu cos v) / D
#   z =  b sin v (c cos u - mu) / D
#
#   anello (RING)     c < mu < a     nessun punto singolare
#   corno  (HORN)     0 <= mu < c    i cerchi v si riducono a un punto per cos u = mu / c
#   fuso   (SPINDLE)  mu > a         i cerchi u si riducono a un punto per cos v = a / mu
#
# Nel piano di simmetria y = 0 la ciclide e' formata da due cerchi:
#   raggio R1 = mu + c, centro (-a, 0, 0)   (lato grosso)
#   raggio R2 = |mu - c|, centro (a, 0, 0)   (lato sottile)
#
# I cursori dell'interfaccia (Thickness e Asymmetry, da 0 a 1) vengono trasformati
# qui in (a, c, mu) restando sempre dentro l'intervallo valido del tipo scelto.

import math

import numpy as np

TAU = 2.0 * math.pi

# margini dai casi degeneri (i bordi esatti degli intervalli)
T_MIN, T_MAX = 0.05, 0.97          # anello e corno: mu/a oppure c/a
SP_MIN, SP_MAX = 1.03, 3.0          # fuso: mu/a
RATIO_MIN = 0.03                    # rapporto minimo R2/R1 (Asymmetry = 1)
SP_C_MAX = 0.95                     # fuso: c/a massimo


def _lerp(lo, hi, t):
    return lo + (hi - lo) * t


def _clamp01(t):
    return min(max(float(t), 0.0), 1.0)


def shape_params(kind, size, thickness, asymmetry):
    """Dai cursori ai parametri matematici. Restituisce (a, b, c, mu)."""
    a = max(float(size), 1e-6)
    t = _clamp01(thickness)
    s = _clamp01(asymmetry)
    ratio = 1.0 - (1.0 - RATIO_MIN) * s            # R2 / R1
    k = (1.0 - ratio) / (1.0 + ratio)               # 0 .. 0.94
    if kind == 'RING':
        mu = a * _lerp(T_MIN, T_MAX, t)
        c = mu * k
    elif kind == 'HORN':
        c = a * _lerp(T_MIN, T_MAX, t)
        mu = c * k
    else:                                           # SPINDLE
        mu = a * _lerp(SP_MIN, SP_MAX, t)
        c = a * SP_C_MAX * s
    b = math.sqrt(max(a * a - c * c, 0.0))
    return a, b, c, mu


def circle_radii(a, c, mu):
    """Raggi dei due cerchi della sezione di simmetria (lato grosso, lato sottile)."""
    return mu + c, abs(mu - c)


def points(a, b, c, mu, u, v):
    """Punti della ciclide; u e v array della stessa forma. Restituisce (..., 3)."""
    cu, su = np.cos(u), np.sin(u)
    cv, sv = np.cos(v), np.sin(v)
    den = a - c * cu * cv
    x = (mu * (c - a * cu * cv) + b * b * cu) / den
    y = b * su * (a - mu * cv) / den
    z = b * sv * (c * cu - mu) / den
    return np.stack((x, y, z), axis=-1)


# ---------------------------------------------------------------------------
# Campionamento dei parametri
# ---------------------------------------------------------------------------

def _mean_length(f, lo, hi, other, dense=1025):
    """Lunghezza media delle curve f(p, q) per p in [lo, hi], mediata sui valori q."""
    p = np.linspace(lo, hi, dense)
    P = f(p[:, None], other[None, :])
    return float(np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(axis=0).mean())


def _samples(f, lo, hi, n, closed, even, other):
    """Valori del parametro tra lo e hi.

    closed: n valori su [lo, hi) (direzione che si chiude su se stessa);
    altrimenti n + 1 valori, estremi compresi.
    even:   passi uguali di lunghezza invece che di angolo; f(p, q) da' i punti per il
            parametro p e l'altro parametro q; la lunghezza e' mediata sui valori 'other'.
    """
    if not even:
        if closed:
            return lo + (hi - lo) * np.arange(n) / n
        return np.linspace(lo, hi, n + 1)
    dense = np.linspace(lo, hi, 2049)
    P = f(dense[:, None], other[None, :])                  # (2049, m, 3)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(axis=1)
    cum = np.concatenate(([0.0], np.cumsum(seg)))
    total = cum[-1]
    if total <= 0.0:
        return _samples(f, lo, hi, n, closed, False, other)
    if closed:
        target = total * np.arange(n) / n
    else:
        target = np.linspace(0.0, total, n + 1)
    return np.interp(target, cum, dense)


# ---------------------------------------------------------------------------
# Costruzione dei gusci
# ---------------------------------------------------------------------------

class Shell:
    """Un guscio chiuso: vertici, quadrilateri e triangoli con le UV per angolo."""

    def __init__(self, verts, quads, quad_uv, tris, tri_uv, name):
        self.verts = verts          # (N, 3)
        self.quads = quads          # (Q, 4) indici
        self.quad_uv = quad_uv      # (Q, 4, 2)
        self.tris = tris            # (T, 3) indici
        self.tri_uv = tri_uv        # (T, 3, 2)
        self.name = name
        self.flat_quads = np.zeros(len(quads), bool)   # facce piane (tappi del taglio)
        self.flat_tris = np.zeros(len(tris), bool)


def _grid_quads(rows, cols, i_lo, i_hi, n_rows_uv, n_cols_uv):
    """Quadrilateri tra le righe i e i+1 (i_lo <= i < i_hi) di una griglia con 'cols'
    colonne che si chiude lungo le colonne. rows(i, j) -> indice del vertice."""
    i = np.arange(i_lo, i_hi)[:, None]
    j = np.arange(cols)[None, :]
    j2 = (j + 1) % cols
    q = np.stack((rows(i, j), rows(i + 1, j), rows(i + 1, j2), rows(i, j2)), axis=-1)
    s0 = i / n_rows_uv + 0.0 * j
    s1 = (i + 1) / n_rows_uv + 0.0 * j
    t0 = j / n_cols_uv + 0.0 * i
    t1 = (j + 1) / n_cols_uv + 0.0 * i
    uv = np.stack((np.stack((s0, t0), -1), np.stack((s1, t0), -1),
                   np.stack((s1, t1), -1), np.stack((s0, t1), -1)), axis=-2)
    return q.reshape(-1, 4), uv.reshape(-1, 4, 2)


def _torus_shell(P, nu, nv):
    """Griglia chiusa nelle due direzioni (anello)."""
    def rows(i, j):
        return (i % nu) * nv + j
    quads, quv = _grid_quads(rows, nv, 0, nu, nu, nv)
    return Shell(P.reshape(-1, 3), quads, quv,
                 np.zeros((0, 3), np.int64), np.zeros((0, 3, 2)), "ring")


def _tube_shell(P, swap_uv, name):
    """Tubo aperto lungo s con le due estremita' ridotte a un punto (punte).

    P: (n + 1, nt, 3); le righe 0 e n sono le punte (tutti i punti coincidono).
    """
    n1, nt = P.shape[0], P.shape[1]
    n = n1 - 1
    apex0 = P[0].mean(axis=0)
    apex1 = P[n].mean(axis=0)
    verts = np.vstack((apex0[None], P[1:n].reshape(-1, 3), apex1[None]))
    A, B = 0, 1 + (n - 1) * nt

    def rows(i, j):                 # i = 1 .. n-1
        return 1 + (i - 1) * nt + j

    quads, quv = _grid_quads(rows, nt, 1, n - 1, n, nt)
    j = np.arange(nt)
    j2 = (j + 1) % nt
    t0, t1, tm = j / nt, (j + 1) / nt, (j + 0.5) / nt
    one = np.ones(nt)
    tris0 = np.stack((np.full(nt, A), rows(1, j), rows(1, j2)), -1)
    uv0 = np.stack((np.stack((0.0 * one, tm), -1),
                    np.stack((one / n, t0), -1),
                    np.stack((one / n, t1), -1)), -2)
    tris1 = np.stack((rows(n - 1, j), np.full(nt, B), rows(n - 1, j2)), -1)
    s0 = (n - 1) / n * one
    uv1 = np.stack((np.stack((s0, t0), -1),
                    np.stack((one, tm), -1),
                    np.stack((s0, t1), -1)), -2)
    tris = np.vstack((tris0, tris1))
    tuv = np.concatenate((uv0, uv1))
    if swap_uv:
        quv = quv[..., ::-1]
        tuv = tuv[..., ::-1]
    return Shell(verts, quads, quv, tris, tuv, name)


def _all_triangles(shell):
    q = shell.quads
    return np.vstack((shell.tris, q[:, [0, 1, 2]], q[:, [0, 2, 3]]))


def signed_volume(verts, tris):
    p0, p1, p2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    return float(np.einsum('ij,ij->i', p0, np.cross(p1, p2)).sum() / 6.0)


def _orient_outward(shell):
    """Normali verso l'esterno: volume con segno positivo."""
    if signed_volume(shell.verts, _all_triangles(shell)) < 0.0:
        shell.quads = shell.quads[:, ::-1]
        shell.quad_uv = shell.quad_uv[:, ::-1]
        shell.tris = shell.tris[:, ::-1]
        shell.tri_uv = shell.tri_uv[:, ::-1]
    return shell


def singular_angle(kind, a, c, mu):
    """Angolo dei punti singolari (u0 per il corno, v0 per il fuso), None per l'anello."""
    if kind == 'HORN':
        return math.acos(min(max(mu / c, -1.0), 1.0))
    if kind == 'SPINDLE':
        return math.acos(min(max(a / mu, -1.0), 1.0))
    return None


def build_shells(kind, size, thickness, asymmetry, parts, seg_u, seg_v, even=True,
                 cut_angle=0.0, cut_rotation=0.0):
    """Gusci chiusi della ciclide.

    kind:  'RING', 'HORN', 'SPINDLE'
    parts: 'MAIN', 'SECOND', 'BOTH' (ignorato per l'anello e per il fuso tagliato)
    seg_u: segmenti lungo il giro grande; seg_v: segmenti attorno al tubo.
    cut_angle, cut_rotation (radianti): taglio a spicchio del fuso (0 = nessun taglio).
    """
    a, b, c, mu = shape_params(kind, size, thickness, asymmetry)
    seg_u = max(int(seg_u), 6)
    seg_v = max(int(seg_v), 4)
    if kind == 'SPINDLE' and cut_angle > CUT_MIN:
        shell = _spindle_cut_shell(a, b, c, mu, seg_u, seg_v, even,
                                   min(cut_angle, CUT_MAX), cut_rotation)
        return [_orient_outward(shell)], (a, b, c, mu)
    other_u = np.linspace(0.0, TAU, 24, endpoint=False)

    def f_u(u, v):                  # parametro principale u
        return points(a, b, c, mu, u, v)

    def f_v(v, u):                  # parametro principale v
        return points(a, b, c, mu, u, v)

    shells = []
    if kind == 'RING':
        us = _samples(f_u, 0.0, TAU, seg_u, True, even, other_u)
        vs = _samples(f_v, 0.0, TAU, seg_v, True, even, other_u)
        U, V = np.meshgrid(us, vs, indexing='ij')
        shells.append(_torus_shell(points(a, b, c, mu, U, V), seg_u, seg_v))
        return [_orient_outward(s) for s in shells], (a, b, c, mu)

    t0 = singular_angle(kind, a, c, mu)
    # archi: 'SECOND' = [-t0, t0], 'MAIN' = [t0, 2pi - t0]
    arcs = {'SECOND': (-t0, t0), 'MAIN': (t0, TAU - t0)}
    wanted = ('MAIN', 'SECOND') if parts == 'BOTH' else (parts,)
    open_seg = seg_u if kind == 'HORN' else seg_v
    f_open = f_u if kind == 'HORN' else f_v
    if parts == 'BOTH':
        # segmenti divisi tra le due parti in proporzione alla lunghezza
        lengths = {k: _mean_length(f_open, arcs[k][0], arcs[k][1], other_u) for k in arcs}
        total = sum(lengths.values()) or 1.0
    for part in wanted:
        lo, hi = arcs[part]
        if parts == 'BOTH':
            n = max(6, int(round(open_seg * lengths[part] / total)))
        else:
            n = max(6, open_seg)
        if kind == 'HORN':
            # tubo lungo u, attorno v
            ss = _samples(f_u, lo, hi, n, False, even, other_u)
            ts = _samples(f_v, 0.0, TAU, seg_v, True, even,
                          np.linspace(lo, hi, 16))
            S, T = np.meshgrid(ss, ts, indexing='ij')
            P = points(a, b, c, mu, S, T)
            shell = _tube_shell(P, False, part.lower())
        else:
            # fuso: tubo lungo v, attorno u
            ss = _samples(f_v, lo, hi, n, False, even, other_u)
            ts = _samples(f_u, 0.0, TAU, seg_u, True, even,
                          np.linspace(lo, hi, 16))
            S, T = np.meshgrid(ss, ts, indexing='ij')
            P = points(a, b, c, mu, T, S)
            shell = _tube_shell(P, True, part.lower())
        shells.append(_orient_outward(shell))
    return shells, (a, b, c, mu)


# ---------------------------------------------------------------------------
# Fuso tagliato a spicchio
# ---------------------------------------------------------------------------
#
# Ogni cerchio v (u fissato) del fuso passa per le due punte A e B: la retta AB lo divide
# nell'arco della mela (|v| > v0) e in quello del limone (|v| < v0), ciascuno in un
# semipiano che ha per bordo la retta AB. Il taglio toglie uno spicchio di semipiani
# (angolo attorno ad AB) dal solido "mela": nello spicchio resta visibile il limone.
# Il solido risultante e' (mela senza spicchio) unito al limone; il suo bordo e':
#   - la mela fuori dallo spicchio,
#   - il limone dentro lo spicchio,
#   - due facce piane (tappi) tra l'arco della mela e l'arco del limone che stanno nello
#     stesso semipiano, ai due lati dello spicchio.
# Un solo guscio chiuso e manifold, di genere 0 (le punte sono vertici regolari).

CUT_MIN = math.radians(0.5)
CUT_MAX = math.radians(300.0)


def _axis_frame(A, B, ref):
    ax = B - A
    ax = ax / np.linalg.norm(ax)
    e1 = ref - A
    e1 = e1 - ax * np.dot(e1, ax)
    e1 = e1 / np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    return e1, e2


def _half_plane_angle(P, A, e1, e2):
    d = P - A
    return np.arctan2(d @ e2, d @ e1)


def _inverse_angle(us, ang, targets):
    """u per cui l'angolo (crescente, srotolato) vale 'targets' (anche oltre 2 pi)."""
    uu = np.concatenate((us - TAU, us, us + TAU))
    aa = np.concatenate((ang - TAU, ang, ang + TAU))
    return np.interp(targets, aa, uu)


def _spindle_cut_shell(a, b, c, mu, seg_u, seg_v, even, cut_angle, cut_rotation):
    v0 = math.acos(min(max(a / mu, -1.0), 1.0))
    A = points(a, b, c, mu, 0.0, v0)
    B = points(a, b, c, mu, 0.0, -v0)
    e1, e2 = _axis_frame(A, B, points(a, b, c, mu, 0.0, math.pi))
    ud = np.linspace(0.0, TAU, 4097)
    phi = np.unwrap(_half_plane_angle(points(a, b, c, mu, ud, math.pi), A, e1, e2))
    psi = np.unwrap(_half_plane_angle(points(a, b, c, mu, ud, 0.0), A, e1, e2))
    if phi[-1] < phi[0]:                      # verso crescente
        e2 = -e2
        phi, psi = -phi, -psi
    psi = psi - TAU * math.floor((psi[0] - phi[0]) / TAU)
    ud, phi, psi = ud[:-1], phi[:-1], psi[:-1]

    w = cut_angle
    centre = phi[0] + cut_rotation
    lo, hi = centre + w / 2.0, centre + TAU - w / 2.0
    u_a, u_b = _inverse_angle(ud, phi, np.array([lo, hi]))       # mela fuori dallo spicchio
    l_s, l_e = _inverse_angle(ud, psi, np.array([centre - w / 2.0, centre + w / 2.0]))
    # l_e: limone nel semipiano 'lo' (con u_a); l_s: nel semipiano 'hi' (con u_b)

    def f_u(u, v):
        return points(a, b, c, mu, u, v)

    def f_v(v, u):
        return points(a, b, c, mu, u, v)

    other = np.linspace(0.0, TAU, 24, endpoint=False)
    n = seg_v                                                     # segmenti da A a B
    na = max(4, int(round(seg_u * (TAU - w) / TAU)))
    nl = max(3, int(round(seg_u * w / TAU)))
    ua = _samples(f_u, u_a, u_b, na, False, even, np.linspace(v0, TAU - v0, 16))
    ul = _samples(f_u, l_s, l_e, nl, False, even, np.linspace(-v0, v0, 16))
    va = _samples(f_v, v0, TAU - v0, n, False, even, ua)          # da A a B
    vl = _samples(f_v, v0, -v0, n, False, even, ul)               # da A a B
    Pa = points(a, b, c, mu, ua[:, None], va[None, :])            # (na+1, n+1, 3)
    Pl = points(a, b, c, mu, ul[:, None], vl[None, :])            # (nl+1, n+1, 3)

    # vertici: 0 = A, 1 = B, poi l'interno della mela e del limone (senza le punte)
    inner_a = Pa[:, 1:n].reshape(-1, 3)
    inner_l = Pl[:, 1:n].reshape(-1, 3)
    verts = np.vstack((A[None], B[None], inner_a, inner_l))
    base_a, base_l = 2, 2 + len(inner_a)

    def ida(i, j):
        if j == 0:
            return 0
        if j == n:
            return 1
        return base_a + i * (n - 1) + (j - 1)

    def idl(i, j):
        if j == 0:
            return 0
        if j == n:
            return 1
        return base_l + i * (n - 1) + (j - 1)

    def patch(idf, rows, uv_s0, uv_s1):
        polys, uvs = [], []
        for i in range(rows):
            s0 = uv_s0 + (uv_s1 - uv_s0) * i / rows
            s1 = uv_s0 + (uv_s1 - uv_s0) * (i + 1) / rows
            for j in range(n):
                t0, t1 = j / n, (j + 1) / n
                q = [idf(i, j), idf(i + 1, j), idf(i + 1, j + 1), idf(i, j + 1)]
                quv = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
                if j == 0:
                    q, quv = [0, q[2], q[3]], [(0.5 * (s0 + s1), 0.0), quv[2], quv[3]]
                elif j == n - 1:
                    q, quv = [q[0], q[1], 1], [quv[0], quv[1], (0.5 * (s0 + s1), 1.0)]
                polys.append(q)
                uvs.append(quv)
        return polys, uvs

    def cap(ia, il, uv_x):
        """Tappo tra la colonna ia della mela e la colonna il del limone."""
        polys, uvs = [], []
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n
            q = [ida(ia, j), idl(il, j), idl(il, j + 1), ida(ia, j + 1)]
            quv = [(uv_x, t0), (uv_x + 0.05, t0), (uv_x + 0.05, t1), (uv_x, t1)]
            if j == 0:
                q, quv = [0, q[2], q[3]], [quv[0], quv[2], quv[3]]
            elif j == n - 1:
                q, quv = [q[0], q[1], 1], [quv[0], quv[1], quv[2]]
            polys.append(q)
            uvs.append(quv)
        return polys, uvs

    groups = [patch(ida, na, 0.0, 0.75), patch(idl, nl, 0.8, 0.95),
              cap(0, nl, 0.75), cap(na, 0, 0.95)]
    groups = [[list(p) for p in g[0]] for g in groups], [g[1] for g in groups]
    polys_g, uvs_g = groups

    # orientamento coerente tra i gruppi: ogni spigolo condiviso percorso in versi opposti
    def directed(polys):
        return {(p[k], p[(k + 1) % len(p)]) for p in polys for k in range(len(p))}

    done = directed(polys_g[0])
    pending = [1, 2, 3]
    while pending:
        progressed = False
        for g in list(pending):
            dg = directed(polys_g[g])
            same = any(e in done for e in dg)
            opposite = any((e[1], e[0]) in done for e in dg)
            if not (same or opposite):
                continue
            if same:
                polys_g[g] = [p[::-1] for p in polys_g[g]]
                uvs_g[g] = [q[::-1] for q in uvs_g[g]]
                dg = directed(polys_g[g])
            done |= dg
            pending.remove(g)
            progressed = True
        if not progressed:
            break

    quads, quv, tris, tuv, fq, ft = [], [], [], [], [], []
    for gi, (pg, ug) in enumerate(zip(polys_g, uvs_g)):
        for p, q in zip(pg, ug):
            if len(p) == 4:
                quads.append(p), quv.append(q), fq.append(gi >= 2)
            else:
                tris.append(p), tuv.append(q), ft.append(gi >= 2)
    shell = Shell(verts, np.array(quads, dtype=np.int64).reshape(-1, 4),
                  np.array(quv, dtype=float).reshape(-1, 4, 2),
                  np.array(tris, dtype=np.int64).reshape(-1, 3),
                  np.array(tuv, dtype=float).reshape(-1, 3, 2), "cut")
    shell.flat_quads = np.array(fq, bool)
    shell.flat_tris = np.array(ft, bool)
    return shell


def merge_shells(shells):
    """Unisce i gusci in array piatti pronti per la mesh di Blender.

    Restituisce (verts (N,3) float32, loop_verts int32, loop_uvs (L,2) float32,
    loop_starts int32, loop_totals int32, flat bool per poligono).
    """
    verts, loops, luv, totals, flat = [], [], [], [], []
    offset = 0
    for sh in shells:
        verts.append(sh.verts)
        loops.append(sh.quads.ravel() + offset)
        luv.append(sh.quad_uv.reshape(-1, 2))
        totals.append(np.full(len(sh.quads), 4))
        loops.append(sh.tris.ravel() + offset)
        luv.append(sh.tri_uv.reshape(-1, 2))
        totals.append(np.full(len(sh.tris), 3))
        flat.append(sh.flat_quads)
        flat.append(sh.flat_tris)
        offset += len(sh.verts)
    totals = np.concatenate(totals).astype(np.int32)
    starts = np.concatenate(([0], np.cumsum(totals)[:-1])).astype(np.int32)
    return (np.vstack(verts).astype(np.float32),
            np.concatenate(loops).astype(np.int32),
            np.concatenate(luv).astype(np.float32),
            starts, totals, np.concatenate(flat).astype(bool))
