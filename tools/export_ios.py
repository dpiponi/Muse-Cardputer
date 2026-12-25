"""Refresh the generated C sources in the iOS target."""
from export_macos import ROOT, export_engine

if __name__ == "__main__":
    engine = ROOT / "experiments/ios/Engine"
    names = export_engine(engine)
    for path in engine.glob("*"):
        if path.suffix in (".c", ".h") and path.name not in names:
            path.unlink()
