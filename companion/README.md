# The finite example of The Full Cup of Attention

This folder holds the program behind §7 of [the work](../the-full-cup-of-attention.md). It enumerates small declared models and checks the fourteen statements of the table in that section.

## Run

```sh
python -B run_all.py
```

The program needs Python 3 and no other package, and it writes no files. It runs the checks once on the models as declared and once more for each of the thirteen planted faults. A complete run ends with the line `SUMMARY: 14/14 ok (battery green, every break bites first)` and exit code 0. Its output should match [run-log.txt](run-log.txt).

## Files

| File | Contents |
|---|---|
| `cup_example.py` | The models, the checks and the planted faults |
| `run_all.py` | The runner that prints the SHA-256 of its inputs and one result line per run |
| `run-log.txt` | The recorded output |
| `deltae-124d9c1/relational.py` | The relational module of ΔE, unchanged, from commit `124d9c1f1cec07e720e69a85a4abeb35b832514b` |
| `REPRODUCE.json` | The interpreter version of the recorded run and its command |

In the log a line that starts with `break N` belongs to planted fault N. It lists the checks that turned red, the check that had to be the first of them, and the later checks that the same fault reaches.

## Licence

The program is supplied under the [MIT licence](LICENSE-MIT.txt). The module of ΔE keeps [its own copy](deltae-124d9c1/LICENSE) of the same licence.
