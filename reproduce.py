"""Regenerate the paper's checks in a temporary directory, leaving the tree clean."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "code"
RESULTS = ROOT / "results"

def run(args, cwd):
    print("Running", Path(args[0]).name, *[Path(a).name for a in args[1:]], flush=True)
    # The checkers import one another by name, so name their folder explicitly:
    # this also works where Python's safe-path mode drops the script's folder.
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(
        [str(CODE)] + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else [])))
    return subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE, env=env).stdout

def check(work, name, data):
    expected = (RESULTS / name).read_bytes()
    (work / name).write_bytes(data)
    if data.replace(b"\r\n", b"\n") != expected.replace(b"\r\n", b"\n"):
        print("Recorded output differs for", name)
        print(data.decode(errors="replace"))
        raise SystemExit(1)
    print("Matched", name, flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="run the standard-library Python checks only")
    parser.add_argument("--figure", action="store_true", help="also regenerate and compare Figure 1 (NumPy and Matplotlib)")
    args = parser.parse_args()
    python = [sys.executable, "-B"]
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        parser.error("Run with Python assertions enabled.")
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for stem, output in [("verify","verified"), ("certificate","certificate"),
                             ("switches","switches"), ("information","information")]:
            check(work, output + ".txt", run(python + [str(CODE/(stem + ".py"))], work))
        check(work, "allocations.csv", (work/"allocations.csv").read_bytes())
        if not args.quick:
            cxx = os.environ.get("CXX", "g++")
            for stem, output in [("ceiling","original"), ("dual","dual"), ("scale","scale")]:
                binary = work / stem
                run([cxx, "-std=c++17", "-O3", str(CODE/(stem + ".cpp")), "-o", str(binary)], work)
                check(work, output + ".txt", run([str(binary)], work))
            shutil.copyfile(CODE/"crosscheck.py", work/"crosscheck.py")
            print(run(python + ["crosscheck.py"], work).decode().strip())
        if args.figure:
            from PIL import Image
            run(python + [str(CODE/"figure.py")], work)
            with Image.open(work/"comparisons.png") as a, Image.open(ROOT/"paper/comparisons.png") as b:
                if a.size != b.size or a.convert("RGB").tobytes() != b.convert("RGB").tobytes():
                    raise SystemExit("Figure pixels differ. Check the Matplotlib and font versions.")
            print("Matched Figure 1 pixels.")
    print("All requested checks passed.")

if __name__ == "__main__":
    main()
