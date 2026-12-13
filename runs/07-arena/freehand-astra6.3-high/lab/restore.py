"""Materialize standalone old opponents from the archived source files."""

from pathlib import Path

LAB = Path(__file__).resolve().parent
# Columns: main, opening, policy, search. Identical modules are archived once.
VERSIONS = {
    "flow": ("flow",),
    "first": ("first", "first"),
    "field": ("field", "first", "field"),
    "tree": ("tree", "first", "field", "tree"),
    "plain": ("plain", "first", "field", "tree"),
    "wide": ("tree", "first", "wide", "wide"),
    "early": ("early", "early", "wide", "early"),
    "multi": ("multi", "first", "wide", "multi"),
    "response": ("multi", "first", "wide", "response"),
}
MODULES = ["main", "opening", "policy", "search"]

if __name__ == "__main__":
    for version, sources in VERSIONS.items():
        folder = LAB / version
        folder.mkdir(exist_ok=True)
        for name, source in zip(MODULES, sources):
            data = (LAB / "archive" / f"{source}_{name}.py").read_bytes()
            path = folder / f"{name}.py"
            if path.exists() and path.read_bytes() != data:
                raise SystemExit(f"Local changes in {path}; not overwriting")
            path.write_bytes(data)
    print("Restored:", ", ".join(VERSIONS))
