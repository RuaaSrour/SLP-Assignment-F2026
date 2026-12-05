"""
Part 1 - Record words.wav (sip, ship, bat, pat, bad, bed) from the laptop microphone.
Format required by the assignment: 16 kHz, mono, 16-bit WAV.

Install once:  pip install sounddevice soundfile numpy
Run:           python part1/record_words.py
Output:        recordings/words.wav
"""
from pathlib import Path          # builds file paths that work on any computer
import numpy as np                # arrays and maths
import sounddevice as sd          # records sound from the microphone
import soundfile as sf            # writes WAV files

SR = 16000                        # sampling rate in Hz (assignment: 16 kHz or higher)
SECONDS = 12                      # recording length in s: 6 words + about 1 s pause between them
DEVICE = 9                        # WASAPI input of the laptop microphone: no noise gate (list inputs: python -m sounddevice)
WASAPI = sd.WasapiSettings(auto_convert=True)  # let Windows convert the microphone's 48 kHz to our 16 kHz
OUT = Path(__file__).resolve().parent.parent / 'recordings' / 'words.wav'  # where the file is saved
OUT.parent.mkdir(exist_ok=True)   # create the recordings/ folder if it does not exist yet

input('Microphone about 10 cm from your mouth, quiet room.\n'               # instructions for the speaker
      'Press Enter, wait 1 s, then say:\n'
      '   sip ... ship ... bat ... pat ... bad ... bed   (about 1 s pause between words)\n'
      'Release the last consonant of every word (a small p / t / d puff).\n')
print(f'Recording for {SECONDS} s ...')                                      # tell the speaker we started
y = sd.rec(int(SECONDS * SR), samplerate=SR, channels=1, dtype='int16',      # record: mono, 16-bit integers,
           device=DEVICE, extra_settings=WASAPI)                             # from the input without noise gate
sd.wait()                                                                    # wait until the recording is finished
print('Done.')                                                               # tell the speaker we stopped

peak = np.max(np.abs(y)) / 32767                 # loudest sample as a fraction of the 16-bit maximum (32767)
peak_db = 20 * np.log10(peak + 1e-12)            # the same peak in dB (0 dB = the maximum 16-bit value)
print(f'Peak level: {peak_db:.1f} dB (aim for about -6 dB)')                 # show the level to the speaker
if peak > 0.98:                                  # almost at the maximum value -> the waveform is cut off
    print('WARNING: clipping (too loud). Move the microphone further away and record again.')
elif peak_db < -20:                              # very weak signal -> noise will be relatively strong
    print('WARNING: very quiet. Move closer or speak louder and record again.')

sf.write(OUT, y, SR, subtype='PCM_16')           # save as a 16-bit PCM WAV file
print('Saved', OUT)                              # show where the file was saved
