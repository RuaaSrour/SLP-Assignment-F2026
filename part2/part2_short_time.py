"""
Part 2 - Short-time analysis

Task 1: frame sentence.wav (25 ms frames, 10 ms hop) and plot short-time energy and
        zero-crossing rate aligned with the waveform.
Task 2: rule-based classifier: each frame = silence / unvoiced / voiced from an energy
        threshold and a ZCR threshold. Plot the decisions and find where it fails, by
        comparing with the voicing decision of a reference tool (librosa.pyin).
Task 3: one vowel frame (middle of vowel_a.wav): magnitude spectrum with rectangular,
        Hamming and Hann windows (main-lobe width, side-lobe leakage), and the effect of
        the frame length (10, 25, 50 ms).

Run:     python part2/part2_short_time.py
Outputs: figures/fig3_part2_energy_zcr.png, figures/fig4_part2_windows.png,
         figures/fig5_part2_frame_length.png, part2/part2_results.txt
"""
from pathlib import Path                          # builds file paths that work on any computer
import numpy as np                                # arrays and maths
import librosa                                    # reads audio files, pyin reference (starter code)
import matplotlib.pyplot as plt                   # plotting
from matplotlib.patches import Patch              # coloured squares for the figure legend
from scipy.signal import get_window               # window functions: rectangular, Hamming, Hann (starter code)

# ------------------------------------------------------------------------------
# Settings
# ------------------------------------------------------------------------------
SR = 16000                                        # sampling rate in Hz (starter code)
ROOT = Path(__file__).resolve().parent.parent     # project folder (the folder above part2/)
SENT_PATH = ROOT / 'recordings' / 'sentence.wav'  # the sentence (statement + question)
VOWEL_PATH = ROOT / 'recordings' / 'vowel_a.wav'  # sustained /a/: a stable vowel for Task 3
FIG_DIR = ROOT / 'figures'                        # folder where the figures are saved
FIG_DIR.mkdir(exist_ok=True)                      # create figures/ if it does not exist yet
OUT_TXT = ROOT / 'part2' / 'part2_results.txt'    # file where the numbers for the report are saved

FRAME_MS, HOP_MS = 25, 10      # frame length and hop in ms (given in the assignment)
SIL_DB = -45                   # frame energy below this (dB re loudest frame) = silence: set from my energy plot
ZCR_TH = 0.30                  # ZCR above this = unvoiced: my vowels reach 0.26, my fricatives 0.5-0.6 (Part 1)
NFFT = 4096                    # FFT length for Task 3: zero-padding gives a smooth curve (bins of 3.9 Hz)
WINDOWS = {'Rectangular': 'boxcar', 'Hamming': 'hamming', 'Hann': 'hann'}  # name in the plot -> name in scipy
COLORS = {'silence': '#9e9e9e', 'unvoiced': '#e4572e', 'voiced': '#29a35a'}  # one colour per class


# ------------------------------------------------------------------------------
# Starter code from the assignment (unchanged, comments added)
# ------------------------------------------------------------------------------
def load(path):
    y, _ = librosa.load(path, sr=SR)                 # read the file as mono at 16 kHz
    return y / (np.max(np.abs(y)) + 1e-12)            # normalise so the biggest sample is 1


def frame_signal(x, frame_ms=25, hop_ms=10, window='hamming'):
    N, H = int(SR * frame_ms / 1000), int(SR * hop_ms / 1000)    # frame length N and hop H in samples
    n = 1 + (len(x) - N) // H                                    # number of complete frames
    w = get_window(window, N)                                    # the window (Hamming by default)
    return np.stack([x[i * H:i * H + N] * w for i in range(n)])  # matrix: one windowed frame per row


def short_time_features(frames):
    ste = np.sum(frames ** 2, axis=1)                                       # short-time energy of each frame
    zcr = 0.5 * np.mean(np.abs(np.diff(np.sign(frames), axis=1)), axis=1)   # zero-crossing rate of each frame
    return ste, zcr


def acf_pitch(frame, fmin=70, fmax=400, thresh=0.3):
    frame = frame - frame.mean()                                  # remove the DC offset
    r = np.correlate(frame, frame, mode='full')[len(frame) - 1:]  # autocorrelation for lags 0, 1, 2, ...
    r = r / (r[0] + 1e-12)                                        # normalise so r[0] = 1
    lo, hi = int(SR / fmax), int(SR / fmin)                       # lag range for F0 between 70 and 400 Hz
    lag = lo + np.argmax(r[lo:hi])                                # lag of the highest peak = one period
    return SR / lag if r[lag] > thresh else 0.0                   # F0 in Hz (0 = unvoiced)


# ------------------------------------------------------------------------------
# Task 1 and 2: energy, ZCR and the silence / unvoiced / voiced rule
# ------------------------------------------------------------------------------
def classify(ste_db, zcr):
    labels = []                                       # one label per frame
    for e, z in zip(ste_db, zcr):                     # energy (dB) and ZCR of each frame
        if e < SIL_DB:                                # too quiet: nobody is speaking
            labels.append('silence')
        elif z > ZCR_TH:                              # loud enough and many sign changes: noise
            labels.append('unvoiced')
        else:                                         # loud enough and few sign changes: periodic
            labels.append('voiced')
    return np.array(labels)                           # array, so we can compare it with == later


def runs(mask, t_ms):
    out = []                                          # list of [start_ms, end_ms] where mask is True
    for i in range(len(mask)):                        # go through the frames
        if mask[i] and (i == 0 or not mask[i - 1]):   # a True run begins here
            out.append([t_ms[i] - HOP_MS / 2, None])  # remember its start (edge of this frame's 10 ms)
        if mask[i] and (i == len(mask) - 1 or not mask[i + 1]):  # a True run ends here
            out[-1][1] = t_ms[i] + HOP_MS / 2         # remember its end
    return out


def plot_energy_zcr(y, t_ms, ste_db, zcr, labels, ref_voiced, out):
    fig, ax = plt.subplots(4, 1, figsize=(14, 9), sharex=True,            # 4 rows, same time axis
                           gridspec_kw={'height_ratios': [3, 2, 2, 1]})   # the decision row is thinner
    t_wave = np.arange(len(y)) / SR * 1000                                # time of every sample in ms
    ax[0].plot(t_wave, y, lw=0.4, color='k')                              # (a) the waveform
    ax[0].set_ylabel('Amplitude\n(normalised)')
    ax[0].set_title('(a) sentence.wav: "She bought the red car." then "She bought the red car?"')
    ax[1].plot(t_ms, ste_db, color='tab:blue')                            # (b) short-time energy
    ax[1].axhline(SIL_DB, color='k', ls='--', lw=1)                       # the silence threshold
    ax[1].text(t_ms[0], SIL_DB + 2, f'silence threshold {SIL_DB} dB', fontsize=8)
    ax[1].set_ylabel('Energy (dB re\nloudest frame)')
    ax[1].set_ylim(-80, 5)                                                # same range every time
    ax[1].set_title('(b) Short-time energy (25 ms Hamming frames, 10 ms hop)')
    ax[2].plot(t_ms, zcr, color='tab:purple')                             # (c) zero-crossing rate
    ax[2].axhline(ZCR_TH, color='k', ls='--', lw=1)                       # the unvoiced threshold
    ax[2].text(t_ms[0], ZCR_TH + 0.02, f'unvoiced threshold {ZCR_TH}', fontsize=8)
    ax[2].set_ylabel('ZCR (crossings\nper sample)')
    ax[2].set_title('(c) Zero-crossing rate')
    for t, lab, ref in zip(t_ms, labels, ref_voiced):                     # (d) one coloured bar per frame
        x0, x1 = t - HOP_MS / 2, t + HOP_MS / 2                           # the 10 ms this frame stands for
        ax[3].axvspan(x0, x1, 0.55, 1.0, color=COLORS[lab], lw=0)         # top bar: my rule
        ax[3].axvspan(x0, x1, 0.0, 0.45, color=COLORS['voiced'] if ref else 'white', lw=0)  # bottom: pyin
        if (lab == 'voiced') != ref:                                      # the two disagree on voicing
            ax[0].axvspan(x0, x1, color='red', alpha=0.15, lw=0)          # mark it red on the waveform
    ax[3].set_yticks([0.225, 0.775], ['pyin voiced', 'my rule'])          # names of the two bars
    ax[3].set_ylim(0, 1)                                                  # bars fill the row
    ax[3].set_xlabel('Time (ms)')                                         # x axis in ms
    ax[3].set_title('(d) Frame decisions (red in (a) = my rule and pyin disagree on voicing)')
    ax[3].legend(handles=[Patch(color=COLORS[k], label=k) for k in COLORS],  # legend of the classes
                 loc='upper right', fontsize=8, ncol=3, bbox_to_anchor=(1, -0.6))
    fig.tight_layout()                                                    # avoid overlapping labels
    fig.savefig(out, dpi=200)                                             # save as PNG
    print('saved', out)                                                   # show where it was saved


# ------------------------------------------------------------------------------
# Task 3: spectrum of one vowel frame
# ------------------------------------------------------------------------------
def spectrum_db(frame, window):
    x = frame * get_window(window, len(frame))       # multiply the frame by the window
    X = np.abs(np.fft.rfft(x, NFFT))                  # magnitude spectrum (zero-padded to NFFT points)
    return 20 * np.log10(X / X.max() + 1e-12)         # in dB, 0 dB = highest peak


def main_lobe_and_side_lobe(W_db, freqs):
    k = np.argmax(np.diff(W_db) > 0)                  # first bin where the curve starts rising = first null
    width = 2 * freqs[k]                              # main lobe goes from -null to +null, in Hz
    side = np.max(W_db[k:])                           # highest point after the null = highest side lobe, dB
    return width, side


# ------------------------------------------------------------------------------
# Main program (runs from top to bottom)
# ------------------------------------------------------------------------------
for path in (SENT_PATH, VOWEL_PATH):                  # both recordings are needed
    if not path.exists():                             # stop with a clear message if one is missing
        raise SystemExit(f'{path} not found: record it with part2/record_sentence_vowels.py')
lines = []                                            # text lines for part2_results.txt

# ----- Task 1 -----
y = load(SENT_PATH)                                   # read and normalise the sentence (starter code)
y = y - np.mean(y)                                    # remove any DC offset before counting zero crossings
frames = frame_signal(y, FRAME_MS, HOP_MS)            # 25 ms Hamming frames every 10 ms (starter code)
ste, zcr = short_time_features(frames)                # energy and ZCR of every frame (starter code)
ste_db = 10 * np.log10(ste / ste.max() + 1e-12)       # energy in dB, 0 dB = loudest frame
t_ms = np.arange(len(ste)) * HOP_MS + FRAME_MS / 2    # time of the centre of every frame in ms

# ----- Task 2 -----
labels = classify(ste_db, zcr)                        # my rule: silence / unvoiced / voiced
N, H = int(SR * FRAME_MS / 1000), int(SR * HOP_MS / 1000)  # frame and hop in samples (400 and 160)
_, ref_flag, _ = librosa.pyin(y, fmin=70, fmax=400, sr=SR, frame_length=1024, hop_length=H)  # reference voicing
j = np.round((np.arange(len(ste)) * H + N / 2) / H).astype(int)  # pyin frame with the same centre as our frame
ref_voiced = ref_flag[np.minimum(j, len(ref_flag) - 1)]   # pyin's voiced / not voiced for each of our frames
mine_voiced = labels == 'voiced'                      # True where my rule says voiced
agree = np.mean(mine_voiced == ref_voiced) * 100      # % of frames where both agree on voiced / not voiced
lines.append(f'Task 2: {len(labels)} frames; silence {np.sum(labels == "silence")}, '
             f'unvoiced {np.sum(labels == "unvoiced")}, voiced {np.sum(labels == "voiced")}')
lines.append(f'Agreement with pyin on voiced / not voiced: {agree:.1f} %')
lines.append(f'My rule voiced, pyin not voiced: {np.sum(mine_voiced & ~ref_voiced)} frames at (ms): '
             + ', '.join(f'{a:.0f}-{b:.0f}' for a, b in runs(mine_voiced & ~ref_voiced, t_ms)))
lines.append(f'My rule NOT voiced, pyin voiced: {np.sum(~mine_voiced & ref_voiced)} frames at (ms): '
             + ', '.join(f'{a:.0f}-{b:.0f}' for a, b in runs(~mine_voiced & ref_voiced, t_ms)))
plot_energy_zcr(y, t_ms, ste_db, zcr, labels, ref_voiced, FIG_DIR / 'fig3_part2_energy_zcr.png')

# ----- Task 3 -----
v = load(VOWEL_PATH)                                  # read and normalise the sustained /a/
mid = len(v) // 2                                     # sample in the middle of the file (inside the vowel)
f0 = acf_pitch(v[mid - 320:mid + 320])                # F0 of a 40 ms frame there (starter code)
lines.append(f'Task 3: F0 of the /a/ frame = {f0:.0f} Hz (harmonics every {f0:.0f} Hz)')
freqs = np.fft.rfftfreq(NFFT, 1 / SR)                 # frequency of every FFT bin in Hz
N25 = int(SR * 0.025)                                 # 25 ms frame = 400 samples
frame25 = v[mid - N25 // 2:mid + N25 // 2]            # the 25 ms vowel frame

fig, ax = plt.subplots(1, 2, figsize=(14, 4.5))       # (a) windows alone, (b) the vowel frame
for name, win in WINDOWS.items():                     # rectangular, Hamming, Hann
    W_db = spectrum_db(np.ones(N25), win)             # spectrum of the window itself (frame of ones)
    width, side = main_lobe_and_side_lobe(W_db, freqs)  # measure main-lobe width and highest side lobe
    lines.append(f'{name:<11} window, 25 ms: main lobe {width:.0f} Hz wide, highest side lobe {side:.1f} dB')
    ax[0].plot(freqs, W_db, label=f'{name}: main lobe {width:.0f} Hz, side lobe {side:.0f} dB')
    ax[1].plot(freqs, spectrum_db(frame25, win), lw=1, label=name)  # spectrum of the windowed vowel frame
ax[0].set_xlim(0, 600)                                # only the main lobe and first side lobes
ax[0].set_ylim(-80, 3)                                # same dB range for all
ax[0].set_title('(a) Spectrum of the 25 ms windows alone')
ax[1].set_xlim(0, 2000)                               # first harmonics and the first formants
ax[1].set_ylim(-80, 3)                                # same dB range as (a)
ax[1].set_title(f'(b) 25 ms frame of /a/ (F0 = {f0:.0f} Hz) with each window')
for a in ax:                                          # both panels
    a.set_xlabel('Frequency (Hz)')                    # x axis in Hz
    a.set_ylabel('Magnitude (dB, 0 dB = peak)')       # y axis in dB
    a.legend(fontsize=8)                              # which curve is which
    a.grid(alpha=0.3)                                 # light grid
fig.tight_layout()                                    # avoid overlapping labels
fig.savefig(FIG_DIR / 'fig4_part2_windows.png', dpi=200)  # save as PNG
print('saved', FIG_DIR / 'fig4_part2_windows.png')    # show where it was saved

fig, ax = plt.subplots(3, 1, figsize=(14, 7), sharex=True)  # one row per frame length
for a, ms in zip(ax, (10, 25, 50)):                   # 10, 25 and 50 ms
    n = int(SR * ms / 1000)                           # frame length in samples
    S = spectrum_db(v[mid - n // 2:mid + n // 2], 'hamming')  # Hamming-windowed spectrum of that frame
    width, _ = main_lobe_and_side_lobe(spectrum_db(np.ones(n), 'hamming'), freqs)  # main lobe for this length
    lines.append(f'Hamming {ms} ms ({n} samples): main lobe {width:.0f} Hz vs harmonic spacing {f0:.0f} Hz')
    a.plot(freqs, S, color='k', lw=1)                 # the spectrum
    for h in np.arange(f0, 4000, f0) if f0 > 0 else []:  # expected harmonic positions k x F0
        a.axvline(h, color='tab:green', lw=0.6, alpha=0.5)  # thin green line at each harmonic
    a.set_ylim(-80, 3)                                # same dB range in all rows
    a.set_ylabel('dB')                                # y axis in dB
    a.set_title(f'{ms} ms Hamming frame: main lobe {width:.0f} Hz '
                f'{"<" if width < f0 else ">"} F0 = {f0:.0f} Hz', fontsize=10)
ax[-1].set_xlim(0, 4000)                              # 0 to 4 kHz
ax[-1].set_xlabel('Frequency (Hz)')                   # x axis in Hz
fig.suptitle('Effect of frame length on the spectrum of /a/ (green lines = multiples of F0)')
fig.tight_layout()                                    # avoid overlapping labels
fig.savefig(FIG_DIR / 'fig5_part2_frame_length.png', dpi=200)  # save as PNG
print('saved', FIG_DIR / 'fig5_part2_frame_length.png')  # show where it was saved

text = '\n'.join(lines)                               # all results as one text
print('\n' + text)                                    # show them
OUT_TXT.write_text(text, encoding='utf-8')            # and save them for the report
plt.show()                                            # show the figures on screen
