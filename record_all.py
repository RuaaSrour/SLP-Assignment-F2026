"""
Record the five files of section 2 of the assignment PDF into recordings/:
vowel_a.wav, vowel_i.wav, vowel_u.wav, words.wav, sentence.wav  (16 kHz, 16-bit, mono).

Run all files:   python record_all.py
Run only one:    python record_all.py vowel_a.wav
A file that already exists is kept unless you type r. Nothing is overwritten before you accept the new take.
Close other programs that use the microphone (Zoom, Teams, browser): exclusive mode needs it alone.
"""
import sys                              # reads the optional file name typed after the script name
import time                             # waits between the START and STOP messages
from pathlib import Path                # checks whether a file already exists
import numpy as np                      # arrays and maths
import librosa                          # converts the sampling rate
import sounddevice as sd                # records from the microphone and plays sound
import soundfile as sf                  # writes WAV files
from common import SR, REC_DIR          # shared constants: 16000 Hz and "recordings/"

FILES = [                               # (file name, recording length in s, what to say)
    ('vowel_a.wav', 7, 'Hold "aaaa" (father) from START until STOP, normal low voice, same pitch and loudness.'),
    ('vowel_i.wav', 7, 'Hold "iiii" (see) from START until STOP, normal low voice, same pitch and loudness.'),
    ('vowel_u.wav', 7, 'Hold "uuuu" (food) from START until STOP, normal low voice, same pitch and loudness.'),
    ('words.wav', 12, 'sip ... ship ... bat ... pat ... bad ... bed   (about 1 s pause between words)'),
    ('sentence.wav', 8, 'Statement "She bought the red car."  pause 1 s  question "She bought the red car?"'),
]


def find_microphone():
    for api in sd.query_hostapis():                           # go through the Windows sound systems
        if 'WASAPI' in api['name']:                           # WASAPI is the one that has exclusive mode
            return api['default_input_device']                # number of the default microphone there
    raise SystemExit('No WASAPI microphone found (this script needs Windows).')  # clear message, then stop


def show_start_stop():
    time.sleep(1.5)                                           # 1.5 s of silence first
    print('>>> START')                                        # the speaker begins the vowel
    time.sleep(3.5)                                           # hold it for 3.5 s
    print('>>> STOP')                                         # the speaker stops


def check_vowel(y):
    rms = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]  # level of 25 ms frames, every 10 ms
    loud = np.where(rms > 0.25 * rms.max())[0]                # frames less than 12 dB below the loudest = the vowel
    length = (loud[-1] - loud[0]) * 160 / SR                  # vowel length in s
    middle = (loud[0] + loud[-1]) // 2 * 160                  # sample in the middle of the vowel
    f0 = np.nanmedian(librosa.yin(y[max(0, middle - 8000):middle + 8000], fmin=100, fmax=500, sr=SR))  # F0 of the middle 1 s
    print(f'Vowel length: {length:.1f} s (goal: about 3 s)   F0: {f0:.0f} Hz (goal: about 230-270 Hz)')  # show both
    if length < 2.7:                                          # clearly shorter than 3 s
        print('WARNING: too short. Keep going until STOP, and type r.')
    if f0 > 285:                                              # higher than the comfortable pitch of this speaker
        print('WARNING: pitch too high. Use your normal speaking voice, and type r.')


def record_take(seconds, mic, vowel=False):
    info = sd.query_devices(mic)                              # properties of the microphone
    mic_sr = int(info['default_samplerate'])                  # its own sampling rate (48000 Hz here)
    raw = sd.rec(int(seconds * mic_sr), samplerate=mic_sr,    # record at the microphone's own rate
                 channels=info['max_input_channels'],         # with all its channels (exclusive mode requires it)
                 dtype='int16', device=mic,                   # 16-bit samples
                 extra_settings=sd.WasapiSettings(exclusive=True))  # exclusive: skip Windows noise suppression
    if vowel:                                                 # only for the three vowels
        show_start_stop()                                     # messages while the recording runs
    sd.wait()                                                 # wait until the recording is finished
    x = raw[:, 0] / 32768                                     # mono: keep channel 1 only, scale to -1..1
    clipped = int(np.sum(np.abs(x) >= 0.99))                  # number of samples at the maximum (clipping)
    y = librosa.resample(x, orig_sr=mic_sr, target_sr=SR)     # convert to 16 kHz
    return np.clip(y, -1, 1), clipped                         # the take and its number of clipped samples


def record_file(name, seconds, what, mic):
    path = Path(REC_DIR) / name                               # for example recordings/vowel_a.wav
    print(f'\n===== {name}')                                  # which file comes now
    if path.exists():                                         # already recorded before
        if name == 'words.wav':                               # Part 1 depends on this exact recording
            print('CAREFUL: part1/boundaries.txt belongs to this take. A new take means redoing Part 1.')
        if input('Already exists. Enter = keep it, r = record again: ').strip().lower() != 'r':  # ask first
            return                                            # keep the old file and go to the next one
    vowel = name.startswith('vowel')                          # True for vowel_a, vowel_i, vowel_u
    while True:                                               # repeat until a take is accepted
        input(f'{what}\nPress Enter to start.')               # instructions, then wait for Enter
        print(f'Recording for {seconds} s ...')               # tell the speaker we started
        y, clipped = record_take(seconds, mic, vowel)         # record one take
        peak_db = 20 * np.log10(np.max(np.abs(y)) + 1e-12)    # loudest sample in dB (0 dB = maximum)
        print(f'Peak level: {peak_db:.1f} dB (good: about -20 to -3 dB)')  # show the level
        if clipped > 0:                                       # the waveform was cut off
            print(f'WARNING: CLIPPING ({clipped} samples). Move away from the microphone and type r.')
        elif peak_db < -25:                                   # very weak signal
            print('WARNING: too quiet. Come closer or speak louder, and type r.')
        if vowel:                                             # length and pitch matter for the vowels
            check_vowel(y)                                    # show them and warn
        sd.play(y, SR)                                        # play the take back
        sd.wait()                                             # wait until playback is finished
        if input('Enter = save it, r = record again: ').strip().lower() != 'r':  # accept or repeat
            break                                             # accepted: leave the loop
    sf.write(path, y, SR, subtype='PCM_16')                   # save: 16 kHz, mono, 16-bit
    print('Saved', path)                                      # show where it was saved


if __name__ == '__main__':                                    # only when this file is started directly
    Path(REC_DIR).mkdir(exist_ok=True)                        # create recordings/ if it does not exist
    names = [f[0] for f in FILES]                             # the five valid file names
    if len(sys.argv) > 1 and sys.argv[1] not in names:        # a wrong name was typed
        raise SystemExit(f'Unknown file. Choose one of: {", ".join(names)}')  # clear message, then stop
    mic = find_microphone()                                   # number of the microphone
    for name, seconds, what in FILES:                         # go through the five files
        if len(sys.argv) == 1 or sys.argv[1] == name:         # no name typed, or this is the typed one
            record_file(name, seconds, what, mic)             # record (or keep) this file
