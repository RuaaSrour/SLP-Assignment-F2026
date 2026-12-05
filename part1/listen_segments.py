"""
Part 1 helper - check every segment of words.wav by ear.

For each segment you hear two things:
  1. "so far": the word from its start up to the END of this segment
     (the word grows piece by piece: b -> ba -> bat).
  2. "alone": only this segment, made louder; segments shorter than 100 ms are repeated 3 times.
What each segment should sound like is printed before it is played.
Run part1_words.py first (it writes part1/part1_measurements.txt), then:
  python part1/listen_segments.py
"""
from pathlib import Path          # builds file paths that work on any computer
import numpy as np                # arrays and maths
import librosa                    # reads audio files
import sounddevice as sd          # plays sound through the speakers

SR = 16000                                                # sampling rate in Hz
ROOT = Path(__file__).resolve().parent.parent             # project folder (the folder above part1/)
WAV_PATH = ROOT / 'recordings' / 'words.wav'              # the recording
TXT = ROOT / 'part1' / 'part1_measurements.txt'           # segment list written by part1_words.py
MAX_GAIN = 30                                             # make quiet segments at most 30 times louder
EXPECT = {                                                # what each segment should sound like alone
    'frication':  'a hiss: "sss" (s) or "shh" (sh)',
    'vowel':      'a clear tone with a pitch: "i", "a" or "e"',
    'closure':    'silence, or a low "mmm" hum if the vocal folds keep vibrating (voicing)',
    'closure*':   'silence (the lips are closed and nothing vibrates)',
    'burst':      'a short click or "puff" (if shorter than 100 ms it is repeated 3 times)',
    'aspiration': 'a breathy "h"',
}

y, _ = librosa.load(WAV_PATH, sr=SR)                      # read the recording at 16 kHz
y = y / (np.max(np.abs(y)) + 1e-12)                       # normalise so the biggest sample is 1
gap = np.zeros(int(0.25 * SR))                            # 250 ms of silence between repetitions

word_start = 0                                            # start sample of the current word
for line in TXT.read_text(encoding='utf-8').splitlines():  # go through the measurement file line by line
    parts = line.split()                                  # split the line into words/numbers
    if line.startswith('---'):                            # a line like "--- sip" starts a new word
        print('\n===== Word:', parts[1])                  # show which word comes next
        word_start = None                                 # its start is the start of its first segment
        continue                                          # go to the next line
    if len(parts) < 3 or not parts[1].isdigit():          # header line or VOT line: not a segment
        continue                                          # skip it
    lab = parts[0]                                        # segment name (frication, vowel, ...)
    a = int(int(parts[1]) / 1000 * SR)                    # first sample of the segment (start in ms -> samples)
    b = a + int(int(parts[2]) / 1000 * SR)                # last sample of the segment (+ duration)
    if word_start is None:                                # first segment of the word
        word_start = a                                    # the word starts here
    print(f'\n{lab} ({parts[2]} ms). Alone it should sound like: {EXPECT[lab]}')  # what to listen for

    input('  Enter = play the word SO FAR (from its start to the end of this segment)')
    sd.play(y[word_start:b], SR)                          # play the beginning of the word up to here
    sd.wait()                                             # wait until it has finished playing

    input('  Enter = play this segment ALONE (louder)')
    x = y[a:b]                                            # the samples of this segment
    gain = min(MAX_GAIN, 0.9 / (np.max(np.abs(x)) + 1e-12))  # how much louder: peak to 0.9, at most 30 times
    x = x * gain                                          # make it louder
    if len(x) < 0.1 * SR:                                 # shorter than 100 ms (a burst): hard to hear once
        x = np.concatenate([x, gap, x, gap, x])           # repeat it 3 times with silence in between
    sd.play(x, SR)                                        # play it
    sd.wait()                                             # wait until it has finished playing
