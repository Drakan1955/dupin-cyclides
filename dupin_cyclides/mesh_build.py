# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Scrittura della ciclide in una mesh di Blender. La mesh viene svuotata e riempita di
# nuovo nello stesso datablock: materiali (slot della mesh), modificatori e oggetto
# restano quelli di prima.

import bpy
import numpy as np

from . import geometry

UV_NAME = "UVMap"


def write_mesh(mesh, kind, size, thickness, asymmetry, parts, seg_u, seg_v,
               even=True, smooth=True, cut_angle=0.0, cut_rotation=0.0):
    """Ricostruisce 'mesh' con la ciclide. Restituisce (a, b, c, mu)."""
    shells, abcm = geometry.build_shells(kind, size, thickness, asymmetry, parts,
                                         seg_u, seg_v, even, cut_angle, cut_rotation)
    verts, loop_verts, loop_uvs, starts, totals, flat = geometry.merge_shells(shells)

    mesh.clear_geometry()
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(loop_verts))
    mesh.polygons.add(len(starts))
    mesh.polygons.foreach_set("loop_start", starts)
    mesh.polygons.foreach_set("vertices", loop_verts)
    mesh.update(calc_edges=True)

    uv = mesh.uv_layers.get(UV_NAME) or mesh.uv_layers.new(name=UV_NAME)
    uv.data.foreach_set("uv", loop_uvs.ravel())
    smooth_flags = np.full(len(starts), bool(smooth))
    smooth_flags[flat] = False                  # tappi del taglio: sempre piani
    mesh.polygons.foreach_set("use_smooth", smooth_flags)
    if flat.any():
        # spigoli dei tappi marcati "sharp": la mela non si sfuma nei tappi piani
        cap_edges = set()
        for st, tot in zip(starts[flat], totals[flat]):
            ring = loop_verts[st:st + tot]
            for k in range(tot):
                i, j = int(ring[k]), int(ring[(k + 1) % tot])
                cap_edges.add((i, j) if i < j else (j, i))
        ev = np.empty(len(mesh.edges) * 2, dtype=np.int32)
        mesh.edges.foreach_get("vertices", ev)
        ev = ev.reshape(-1, 2)
        sharp = [(min(a, b), max(a, b)) in cap_edges for a, b in ev]
        mesh.edges.foreach_set("use_edge_sharp", sharp)
    mesh.update()
    return abcm


def write_from_props(mesh, p):
    """Come write_mesh, leggendo i valori da un gruppo di proprieta' (o operatore)."""
    return write_mesh(mesh, p.kind, p.size, p.thickness, p.asymmetry, p.parts,
                      p.segments_u, p.segments_v, p.even_spacing, p.smooth,
                      p.cut_angle, p.cut_rotation)


def is_cyclide(obj):
    return (obj is not None and obj.type == 'MESH'
            and getattr(obj, "dupin_cyclide", None) is not None
            and obj.dupin_cyclide.is_cyclide)


def rebuild(obj):
    """Rigenera la mesh dell'oggetto dai suoi parametri (non in Edit Mode)."""
    if not is_cyclide(obj) or obj.mode == 'EDIT':
        return False
    write_from_props(obj.data, obj.dupin_cyclide)
    return True


def new_mesh(name="Dupin Cyclide"):
    return bpy.data.meshes.new(name)
