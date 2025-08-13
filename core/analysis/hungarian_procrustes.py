"""Hungarian algorithm and Procrustes analysis for coordinate matching."""

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial import procrustes
from collections import defaultdict

def dict_to_point_list(coord_dict):
    """
    Convert {label: [ {"x": float, "y": float}, ...], ...}
    into list of (label, x, y)
    """
    pts = []
    for label, coords in coord_dict.items():
        for coord in coords:
            x, y = float(coord["x"]), float(coord["y"])
            pts.append((label, x, y))
    return pts

def match_defenses(base1_pts, base2_pts):
    """
    Match per-label using Hungarian algorithm (minimize Euclidean distance).
    Returns matched coordinate arrays.
    """
    b1 = defaultdict(list)
    b2 = defaultdict(list)
    for label, x, y in base1_pts:
        b1[label].append((x, y))
    for label, x, y in base2_pts:
        b2[label].append((x, y))

    matched1 = []
    matched2 = []

    for label in set(b1.keys()) & set(b2.keys()):
        pts1 = np.array(b1[label])
        pts2 = np.array(b2[label])

        cost = np.linalg.norm(pts1[:, None, :] - pts2[None, :, :], axis=2)
        row_ind, col_ind = linear_sum_assignment(cost)

        matched1.extend(pts1[row_ind])
        matched2.extend(pts2[col_ind])

    return np.array(matched1), np.array(matched2)

def compute_procrustes_similarity(matched1, matched2, k=10.0):
    """
    Procrustes analysis on matched points.
    Returns (disparity, similarity score in range 0..1).
    """
    if len(matched1) < 2 or len(matched2) < 2:
        return None, 0.0

    _, _, disparity = procrustes(matched1, matched2)
    similarity = float(np.exp(-k * disparity))
    return disparity, similarity
