"""Battery plus breaks for cup_example.py; prints the SHA-256 of the input files, one result line per run and a final summary."""
import hashlib
import os
import runpy
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
# the one list of breaks, read from the source file itself and not from a cached import
EXPECTED = runpy.run_path(str(HERE / 'cup_example.py'))['EXPECTED']
CHECKS, BREAKS = 14, 13   # the numbers stated in Section 7 of the work

# The bytes of the inputs as read before the runs start, one line per file.
for f in (Path(__file__).resolve(), HERE / 'cup_example.py', HERE / 'deltae-124d9c1' / 'relational.py'):
    print(f'input {f.relative_to(HERE).as_posix()} sha256 {hashlib.sha256(f.read_bytes()).hexdigest()}')
runs = [[]] + [['--break', str(n)] for n in sorted(EXPECTED)]
env = dict(os.environ, PYTHONIOENCODING='utf-8')
bad = 0
for extra in runs:
    p = subprocess.run([sys.executable, '-B', str(HERE / 'cup_example.py')] + extra, capture_output=True, encoding='utf-8', env=env)
    lines = (p.stdout.strip() or p.stderr.strip()).splitlines()
    print(lines[-1] if lines else f'{" ".join(extra) or "battery"}: no output, exit code {p.returncode}')
    # a run counts only with exit code 0 and its own result line, so a silent child is a failure
    wanted = f'break {extra[1]}: ' if extra else 'cup_example: '
    bad += not (p.returncode == 0 and lines and lines[-1].startswith(wanted)
                and lines[-1].endswith('-> BITES' if extra else f': {CHECKS}/{CHECKS} checks hold'))
if len(EXPECTED) != BREAKS:
    bad += 1
    print(f'{len(EXPECTED)} breaks are declared in cup_example.py, the work states {BREAKS}')
print(f'SUMMARY: {len(runs) - bad}/{len(runs)} ok ' + ('(battery green, every break bites first)' if not bad else '(FAILED)'))
sys.exit(1 if bad else 0)
