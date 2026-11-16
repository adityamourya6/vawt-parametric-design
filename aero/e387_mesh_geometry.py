"""Discrete tutorial-contour audit, not a recovery of its generating CAD."""
import numpy as np


def measure_contour(points, edges):
    points, edges = np.asarray(points, float), np.asarray(edges, int)
    if edges.ndim != 2 or edges.shape[1] != 2 or len(edges) < 4:
        raise ValueError('Expected ordered closed line boundary')
    if not np.array_equal(edges[:, 1], np.roll(edges[:, 0], -1)):
        raise ValueError('Boundary must be one ordered closed cycle')
    if len(np.unique(edges[:, 0])) != len(edges):
        raise ValueError('Repeated boundary vertex')
    contour = points[edges[:, 0]]
    if contour.shape[1] != 2 or not np.all(np.isfinite(contour)):
        raise ValueError('Expected finite planar coordinates')
    delta = np.roll(contour, -1, axis=0) - contour
    lengths = np.linalg.norm(delta, axis=1)
    if np.any(lengths <= 0):
        raise ValueError('Degenerate boundary edge')
    tangent = delta / lengths[:, None]
    turns = np.degrees(np.arccos(np.clip(np.sum(tangent*np.roll(tangent, 1, axis=0), axis=1), -1, 1)))
    corners = np.flatnonzero(turns > 45)
    if len(corners) != 2:
        raise ValueError('Expected exactly two sharp cap corners; do not generalize to arbitrary sections')
    a, b = map(int, corners)
    paths = [np.arange(a, b+1), np.r_[np.arange(b, len(contour)), np.arange(a+1)]]
    cap = min(paths, key=lambda path: np.linalg.norm(np.diff(contour[path], axis=0), axis=1).sum())
    cap_points = contour[cap]
    vector = cap_points[-1] - cap_points[0]
    gap = np.linalg.norm(vector)
    deviation = np.abs((cap_points[:, 0]-cap_points[0, 0])*vector[1] -
                       (cap_points[:, 1]-cap_points[0, 1])*vector[0])/gap
    if deviation.max() > 1e-10*lengths.sum() or gap > .02*lengths.sum():
        raise ValueError('Sharp-corner path is not a short straight cap')
    te = .5*(cap_points[0]+cap_points[-1])
    nose = int(np.argmax(np.linalg.norm(contour-te, axis=1)))
    for _ in range(len(contour)):
        axis = te-contour[nose]; axis /= np.linalg.norm(axis)
        index = int(np.argmin(contour@axis))
        if index == nose:
            break
        nose = index
    else:
        raise ValueError('Sampled nose construction did not settle')
    le = contour[nose]; chord = float(np.linalg.norm(te-le))
    # SU2's boundary-vertex dual normals are adjacent half-edge normals.
    # Sign is immaterial for a closed curve: positive and negative sums agree.
    vertex_dx = .5*(delta[:, 0]+np.roll(delta[:, 0], 1))
    projected_reference = float(np.maximum(vertex_dx, 0).sum())
    return {'cap_corner_mesh_nodes': edges[cap[[0, -1]], 0].tolist(),
            'cap_corner_xy': cap_points[[0, -1]].tolist(), 'cap_segments': len(cap)-1,
            'cap_length': float(gap), 'cap_max_line_deviation': float(deviation.max()),
            'cap_midpoint_xy': te.tolist(), 'sampled_nose_mesh_node': int(edges[nose, 0]),
            'sampled_nose_xy': le.tolist(), 'sampled_chord': chord,
            'sampled_chord_angle_deg': float(np.degrees(np.arctan2(axis[1], axis[0]))),
            'cap_gap_over_sampled_chord': float(gap/chord),
            'nose_adjacent_edge_lengths': [float(lengths[(nose-1)%len(lengths)]), float(lengths[nose])],
            'dual_vertex_y_projection': projected_reference,
            'limits': 'Sampled nose-to-cap-midpoint construction. Continuous nose and original intended chord/scaling remain unproven.'}
