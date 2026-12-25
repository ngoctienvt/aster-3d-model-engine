"""One command from a character folder to a judged Godot model: python props/make.py jade_tiger [dusk_wolf ...]

Fit, build, Godot pictures, defect cards, comparison with other characters. The result waits in props/out/<name>/next;
a delivered model is never replaced here. Use --accept after a person has looked at the before/after picture.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'fit', 'judge')]
OUT = ROOT / 'props' / 'out'
BASH = next((p for p in (r'C:\Program Files\Git\bin\bash.exe',) if Path(p).is_file()), 'bash')
KEPT = ('_color.png', '_normal.png', '_orm.png', '_eye.png', '_eye_orm.png', '.glb')


from load import design                         # noqa: E402


def step(name, label, command, log, **env):
    start = time.time()
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf8', errors='replace', env={**os.environ, 'PYTHONIOENCODING': 'utf8', **env})
    log.write_text(done.stdout + done.stderr, encoding='utf8')
    print(f'{name}: {label} {"done" if done.returncode == 0 else "FAILED"} in {time.time() - start:.0f}s', flush=True)
    if done.returncode:
        raise SystemExit(f'{name}: {label} failed, last lines of {log}:\n' + '\n'.join((done.stdout + done.stderr).strip().splitlines()[-8:]))


def build(name, refit, threads):
    folder = OUT / name / 'next'
    folder.mkdir(parents=True, exist_ok=True)
    env = {'NUMBA_NUM_THREADS': str(threads), 'OPENBLAS_NUM_THREADS': str(threads)}
    if refit and (ROOT / 'characters' / name / 'sheet.json').is_file():
        step(name, 'fit', [sys.executable, 'props/fit/solve.py', name], folder / 'fit.log', **env)
    step(name, 'model', [BASH, 'props/creature/make.sh', name, folder.as_posix(), str(getattr(design(name), 'TRIANGLES', 11000))], folder / 'model.log', STAGE='model', **env)


def finish(name, look=False):
    import compare
    import judge
    import review
    folder = OUT / name / 'next'
    step(name, 'pictures', [BASH, 'props/creature/make.sh', name, folder.as_posix()], folder / 'view.log', STAGE='view')
    r = judge.report(name, folder / f'{name}.glb')
    r['own_design'] = compare.compare(name, folder / f'{name}.glb')
    (folder / 'report.json').write_text(json.dumps(r, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
    print('JUDGE', name, json.dumps(r['verdict']), 'outline', r['facts']['outline'], 'own design', r['own_design']['own_design'])
    for c in r['cards']:
        print(f'  {c["severity"]:5} {c["id"]}: expect {c["expect"]}, seen {c["seen"]}')
    good = r['verdict']['passed'] and r['own_design']['own_design']
    if look and good:                          # Pictures cost AI quota, so measured faults come first.
        seen, pictures = review.creature(name, folder / 'shots')
        review.evidence(seen, pictures, folder / 'review')
        (folder / 'review' / 'review.json').write_text(json.dumps(seen, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
        print('REVIEW', name, json.dumps(seen['verdict']), 'agreement', seen['agreement'])
        for c in seen['cards']:
            print(f'  {c["severity"]:5} {c["id"]}: {c["seen"]}')
        good = seen['verdict']['passed']
    return good


def accept(name):
    """Move the waiting build into the delivered place. Git keeps the former one."""
    folder = OUT / name
    report = json.loads((folder / 'next' / 'report.json').read_text(encoding='utf8'))
    if not report['verdict']['passed']:
        raise SystemExit(f'{name}: {report["verdict"]["block"]} blocking cards, not accepted')
    for tail in KEPT:
        shutil.copy2(folder / 'next' / f'{name}{tail}', folder / f'{name}{tail}')
    for file in ('rig.json', 'sheet.jpg', 'report.json'):
        shutil.copy2(folder / 'next' / file, folder / file)
    shutil.copytree(folder / 'next' / 'shots', folder / 'shots', dirs_exist_ok=True)
    print(f'{name}: accepted')


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('names', nargs='+')
    args.add_argument('--keep-fit', action='store_true', help='skip fitting and use the saved fit.json')
    args.add_argument('--review', action='store_true', help='also let a separate AI look at the pictures (two short calls per character)')
    args.add_argument('--accept', action='store_true', help='deliver the build that is waiting in next/')
    a = args.parse_args()
    if a.accept:
        for name in a.names:
            accept(name)
        return
    with ThreadPoolExecutor(2) as pool:        # Two at once: more would run out of memory during remeshing.
        list(pool.map(lambda n: build(n, not a.keep_fit, 5 if len(a.names) > 1 else 10), a.names))
    results = [finish(n, a.review) for n in a.names]     # Godot shares one viewer project, so pictures go one by one.
    sys.exit(0 if all(results) else 1)


if __name__ == '__main__':
    main()
