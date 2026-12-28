"""Build a parametric mesh-mode creature: python mesh_build.py <name> <out_dir>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from load import design  # noqa: E402


def main():
    name, out_dir = sys.argv[1], sys.argv[2]
    spec = design(name)
    spec.build(out_dir)


if __name__ == '__main__':
    main()
