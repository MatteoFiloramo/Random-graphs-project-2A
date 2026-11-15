"""Piece 1: degree distributions p_k of Matteo's Part 1 graphs."""
import json, glob
import numpy as np

from pathlib import Path
DATA = str(Path(__file__).resolve().parent.parent / "final_experiment_architeture " / "experiment_material_2026")

def load_degrees(role):
    """Return a list with one degree array per graph."""
    files = sorted(f for f in glob.glob(f"{DATA}/generated_graphs/{role}/graph_*.json")
                   if not f.endswith("_components.json"))
    return [np.array([len(nb) for nb in json.load(open(f))["adjacency"]]) for f in files]

def degree_distribution(deg):
    """k values present in the graph and the fraction p_k of vertices with that degree."""
    ks, counts = np.unique(deg, return_counts=True)
    return ks, counts / counts.sum()

if __name__ == "__main__":
  for role, tau in [("pivot", 3.5), ("other", 2.5)]:
      graphs = load_degrees(role)
      k1 = np.array([d.mean() for d in graphs])                 # <k>
      k2 = np.array([(d**2).mean() for d in graphs])            # <k^2>
      kmax = np.array([d.max() for d in graphs])
      ncls = np.array([len(np.unique(d)) for d in graphs])
      print(f"tau={tau}: {len(graphs)} graphs, n={len(graphs[0])}")
      print(f"   mean degree <k>      : {k1.mean():.2f}  (range {k1.min():.2f}-{k1.max():.2f})")
      print(f"   max degree           : median {np.median(kmax):.0f}  (range {kmax.min()}-{kmax.max()})")
      print(f"   degree classes K     : median {np.median(ncls):.0f}")
      print(f"   <k^2>/<k>            : median {np.median(k2/k1):.1f}  (range {(k2/k1).min():.1f}-{(k2/k1).max():.1f})")
      ks, pk = degree_distribution(graphs[0])
      print(f"   graph 1, first entries: " + ", ".join(f"p_{k}={p:.3f}" for k, p in zip(ks[:5], pk[:5])))
