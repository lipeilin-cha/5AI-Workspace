# -*- coding: utf-8 -*-
"""Calculate Kendall's W coefficient for expert scoring consistency."""
import json, sys
from pathlib import Path

def kendall_w(scores_matrix):
    """Calculate Kendall's coefficient of concordance.
    scores_matrix: list of lists, each inner list is one expert's scores.
    Returns W between 0 (no agreement) and 1 (perfect agreement).
    """
    import numpy as np
    from scipy.stats import kendalltau
    
    if len(scores_matrix) < 2:
        return 1.0
    
    data = np.array(scores_matrix, dtype=float)
    n_experts, n_items = data.shape
    
    # Rank each expert's scores
    ranks = np.zeros_like(data)
    for i in range(n_experts):
        ranks[i] = n_items - np.argsort(np.argsort(data[i]))
    
    # Sum of ranks per item
    R = np.sum(ranks, axis=0)
    R_mean = R.mean()
    
    # Kendall's W
    S = np.sum((R - R_mean) ** 2)
    W = 12 * S / (n_experts ** 2 * (n_items ** 3 - n_items))
    
    return round(W, 4)

def main():
    """Read scores from JSON file and calculate W."""
    data_path = sys.argv[1] if len(sys.argv) > 1 else None
    if not data_path:
        # Example data
        scores = [
            [85, 90, 78, 92],
            [82, 88, 80, 90],
            [87, 91, 76, 93],
        ]
    else:
        with open(data_path) as f:
            data = json.load(f)
            scores = data.get("scores", [[]])
    
    w = kendall_w(scores)
    print(f"[calc_consistency] Kendall's W = {w}")
    if w >= 0.8:
        print("  Result: PASS (high consistency)")
    elif w >= 0.6:
        print("  Result: WARN (moderate consistency, suggest review)")
    else:
        print("  Result: FAIL (low consistency, re-scoring required)")

if __name__ == "__main__":
    main()
