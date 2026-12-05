"""
Record sentence.wav and the three sustained vowels (used in Parts 2 to 6).
Format required by the assignment: 16 kHz, mono, 16-bit WAV, microphone about 10 cm away.

Run all four:   python part2/record_sentence_vowels.py
Run only one:   python part2/record_sentence_vowels.py vowel_u.wav
Output:         recordings/sentence.wav, vowel_a.wav, vowel_i.wav, vowel_u.wav
"""
import sys                        # reads the optional file name typed after the script name
from pathlib import Path          # builds file paths that work on any computer
import numpy as np                # arrays and maths
import sounddevice as sd          # records sound from the microphone
import soundfile as sf            # writes WAV files

SR = 16000                        # sampling rate in Hz (assignment: 16 kHz or higher)
DEVICE = 9                        # WASAPI input of the laptop microphone: no noise gate (found in Part 1)
WASAPI = sd.WasapiSettings(auto_convert=True)  # let Windows convert the microphone's 48 kHz to 16 kHz
OUT_DIR = Path(__file__).resolve().parent.parent / 'recordings'  # where the files are saved
OUT_DIR.mkdir(exist_ok=True)      # create recordings/ if it does not exist yet

RECORDINGS = [                    # (file name, length in s, what to say)
    ('sentence.wav', 8, 'Say the statement "She bought the red car." (falling at the end), '
                        'pause 1 s, then the question "She bought the red car?" (rising at the end).'),
    ('vowel_a.wav', 5, 'Wait 1 s, then hold "aaaa" (as in "father") steadily for about 3 s, comfortable pitch.'),
    ('vowel_i.wav', 5, 'Wait 1 s, then hold "iiii" (as in "see") steadily for about 3 s, comfortable pitch.'),
    ('vowel_u.wav', 5, 'Wait 1 s, then hold "uuuu" (as in "food") steadily for about 3 s, comfortable pitch.'),
]


def record(name, seconds, what):
    while True:                                                   # repeat until the take is kept
        input(f'\n{name}: {what}\nPress Enter to start.')         # instructions, wait for Enter
        print(f'Recording for {seconds} s ...')                   # tell the speaker we started
        y = sd.rec(int(seconds * SR), samplerate=SR, channels=1, dtype='int16',  # mono, 16-bit
                   device=DEVICE, extra_settings=WASAPI)          # from the input without noise gate
        sd.wait()                                                 # wait until the recording is finished
        peak = np.max(np.abs(y)) / 32767                          # loudest sample as a fraction of the 16-bit maximum
        peak_db = 20 * np.log10(peak + 1e-12)                     # the same peak in dB (0 dB = maximum)
        print(f'Peak level: {peak_db:.1f} dB (aim for about -6 dB)')  # show the level
        if peak > 0.98:                                           # almost at the maximum -> clipped
            print('WARNING: clipping (too loud). Move the microphone further away.')
        elif peak_db < -20:                                       # very weak signal
            print('WARNING: very quiet. Move closer or speak louder.')
        sd.play(y, SR)                                            # play the take back so you can check it
        sd.wait()                                                 # wait until playback is finished
        if input('Enter = keep it, r + Enter = record again: ').strip().lower() != 'r':  # keep unless 'r'
            break                                                 # leave the loop: this take is kept
    sf.write(OUT_DIR / name, y, SR, subtype='PCM_16')             # save as a 16-bit PCM WAV file
    print('Saved', OUT_DIR / name)                                # show where it was saved


for name, seconds, what in RECORDINGS:            # go through the four recordings
    if len(sys.argv) > 1 and sys.argv[1] != name:  # a file name was typed and this is not it
        continue                                   # skip this recording
    record(name, seconds, what)                    # record (and save) this file
