"""Run all the code cells of a notebook without Jupyter, with some of its settings changed.

    python3 run_notebook.py VBF/inference_VBF.ipynb EPOCHS=5000 RUN_OPTIMIZATION=True OPTIMIZE=learning_rate,n_layers

Each setting replaces the value given in the notebook, right after the cell that defines it.
Lists of names are written with commas. The notebook file is not modified.
"""
import ast
import json
import os
import sys
import time
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"


def parse(text):
    name, value = text.split("=", 1)
    try:
        return name, ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return name, value  # plain text, e.g. a path


def assigned_names(tree):
    return {t.id for node in tree.body if isinstance(node, ast.Assign) for t in node.targets if isinstance(t, ast.Name)}


notebook = Path(sys.argv[1]).resolve()
settings = dict(parse(a) for a in sys.argv[2:])
cells = [(i, "".join(c["source"])) for i, c in enumerate(json.loads(notebook.read_text())["cells"])
         if c["cell_type"] == "code"]

unknown = set(settings) - set().union(*(assigned_names(ast.parse(code)) for _, code in cells))
if unknown:
    sys.exit(f"Not defined in {notebook.name}: {', '.join(sorted(unknown))}")

os.chdir(notebook.parent)  # the notebooks look for inference_aware_utils.py in the parent folder
namespace = {"__name__": "__main__"}
pending = dict(settings)
start = time.time()
for i, code in cells:
    exec(compile(code, f"{notebook.name}, cell {i}", "exec"), namespace)
    for name in assigned_names(ast.parse(code)) & set(pending):
        value = pending.pop(name)
        if isinstance(namespace[name], list) and isinstance(value, str):
            value = value.split(",")
        namespace[name] = value
        print(f"[batch] {name} = {namespace[name]!r}")
    print(f"[batch] cell {i} done, {time.time() - start:.0f} s", flush=True)
print("[batch] finished")
