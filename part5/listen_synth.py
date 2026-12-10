"""
Part 5 Task 3 - listening helper.
For each vowel it plays: the real recording (1 s centred on the frame chosen in part5_lpc.py),
the voiced synthetic version, then the whispered one.
Run part5_lpc.py first (it writes the .wav files and part5/synth/frame_times.json), then from the
project folder:  python part5/listen_synth.py
"""
import sys                                        # lets Python find common.py in the project folder
import json                                       # reads the frame times written by part5_lpc.py
from pathlib import Path                          # builds file paths that work on any computer
import numpy as np                                # arrays
import soundfile as sf                            # reads .wav files
import sounddevice as sd                          # plays sound on the speakers

ROOT = Path(__file__).resolve().parent.parent     # project folder (the folder above part5/)
sys.path.append(str(ROOT))                        # so that "import common" works
from common import load, SR                       # starter load + sampling rate

SYNTH_DIR = ROOT / 'part5' / 'synth'              # where part5_lpc.py writes its .wav files
times = json.loads((SYNTH_DIR / 'frame_times.json').read_text(encoding='utf-8'))  # centre (s) of each chosen frame

for v in ['a', 'i', 'u']:
    y = load(ROOT / 'recordings' / f'vowel_{v}.wav')            # real vowel, peak 1
    voiced, _ = sf.read(SYNTH_DIR / f'synth_{v}_voiced.wav')     # pulse-train source
    whisper, _ = sf.read(SYNTH_DIR / f'synth_{v}_whisper.wav')   # white-noise source
    n = len(voiced)                                              # same length as the synthetic files (1 s)
    c = int(times[v] * SR)                                       # centre of the chosen frame in samples (as in part5_lpc.py)
    original = 0.5 * y[c - n // 2:c + n // 2]                    # same segment as in Fig 15, peak about 0.5
    for name, x in [('original', original), ('voiced synthetic', voiced), ('whispered synthetic', whisper)]:
        input(f'/{v}/ {name}: press Enter to play')              # wait, so each sound can be heard alone
        sd.play(np.asarray(x, dtype=np.float32), SR)             # play at 16 kHz
        sd.wait()                                                # until it has finished
