"""Execute Day 1 and Day 2 notebooks in place and verify outputs."""
import os
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

base = r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship"
nb_dir = os.path.join(base, "notebooks")

for name in ["visualisations.ipynb", "advanced_pandas.ipynb"]:
    p = os.path.join(nb_dir, name)
    with open(p, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)
    ep = ExecutePreprocessor(timeout=120, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": nb_dir}})
    with open(p, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)
    errs = [o for c in nb.cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
    imgs = sum(1 for c in nb.cells for o in c.get("outputs", []) if "image/png" in o.get("data", {}))
    print(f"{name}: OK | errors={len(errs)} | embedded_charts={imgs} | size={os.path.getsize(p):,} bytes")
