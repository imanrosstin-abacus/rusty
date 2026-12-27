"""Prints the training as one piece of code for a Kaggle notebook. python3 kaggle.py voices|train [word]

Kaggle can cancel a run, and then nothing of it is kept. So the first run only makes the voices, and saves them.
The second one needs the output of the first as its input. Both need a GPU and internet.
"""

import json
import sys
from pathlib import Path

part, word = sys.argv[1], (sys.argv[2:] or ["wait_wait_wait"])[0]
notebook = json.loads(Path(__file__).with_name("wake_word.ipynb").read_text())
steps = ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]
steps[3] = steps[3].replace('NAME = "hey_rusty"', f'NAME = "{word}"')
assert f'NAME = "{word}"' in steps[3]
if part == "voices":
    steps = [*steps[:2], steps[3], """
for folder in ("rooms", "noise"):
    Path(folder).mkdir(exist_ok=True)  # the script wants them, but does not use them yet
run(f"{TRAIN} --generate_clips 2>&1 | grep --line-buffered -v DEBUG; exit ${{PIPESTATUS[0]}}")
for kind in ("positive_train", "positive_test", "negative_train", "negative_test"):
    print(kind, len(list((CLIPS / kind).glob("*.wav"))))
run(f"tar -cf {RESULTS}/voices.tar {CLIPS} && ls -lh {RESULTS}")
"""]
else:
    assert part == "train", __doc__
sys.stdout.write("\n\n".join(steps))
