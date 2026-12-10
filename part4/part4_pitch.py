"""
Part 4 - Pitch (F0) estimation

Task 1: autocorrelation (ACF) pitch tracker over the whole sentence.wav (40 ms frames, 10 ms hop),
        built on the acf_pitch() steps of the starter code (lag range 27-160 samples, both included),
        and a second estimator: AMDF (lecture 8).
Task 2: median smoothing of both tracks (3 and 5 frames) and its effect.
        The smoothed ACF track is saved for Part 3 (outputs/f0_sentence.npy).
Task 3: comparison with the reference librosa.pyin on the same frames: mean absolute error on
        voiced frames, octave errors and voicing errors, before and after smoothing.
Task 4: F0 contour of the statement vs. the question (smoothed ACF track) and the intonation difference.
Task 5: stress test: white noise at 20, 10 and 0 dB SNR; which estimator degrades first.

Run from the project folder:  python part4/part4_pitch.py
Outputs: figures/fig8_part4_f0_tracks.png, figures/fig9_part4_median.png, figures/fig10_part4_reference.png,
         figures/fig11_part4_intonation.png, figures/fig12_part4_noise.png,
         part4/part4_results.txt, outputs/f0_sentence.npy
"""
import sys                                        # lets Python find common.py in the project folder
from pathlib import Path                          # builds file paths that work on any computer
import numpy as np                                # arrays and maths
import librosa                                    # librosa.pyin = reference F0 tracker
import matplotlib.pyplot as plt                   # plotting
from scipy.signal import medfilt                  # median filter

ROOT = Path(__file__).resolve().parent.parent     # project folder (the folder above part4/)
sys.path.append(str(ROOT))                        # so that "import common" works
from common import (load, frame_signal, short_time_features, acf_pitch, plot_spec,  # starter code
                    SR, HOP_MS, PITCH_FRAME_MS, F0_FILE)                              # shared constants

# ------------------------------------------------------------------------------
# Settings (each value is justified in the report)
# ------------------------------------------------------------------------------
SENT_PATH = ROOT / 'recordings' / 'sentence.wav'  # statement + question
FIG_PATH = ROOT / 'figures' / 'fig8_part4_f0_tracks.png'  # figure of Task 1
FIG2_PATH = ROOT / 'figures' / 'fig9_part4_median.png'    # figure of Task 2
FIG3_PATH = ROOT / 'figures' / 'fig10_part4_reference.png'  # figure of Task 3
FIG4_PATH = ROOT / 'figures' / 'fig11_part4_intonation.png'  # figure of Task 4
FIG5_PATH = ROOT / 'figures' / 'fig12_part4_noise.png'       # figure of Task 5
F0_PATH = ROOT / F0_FILE                          # outputs/f0_sentence.npy, read by Part 3
OUT_TXT = ROOT / 'part4' / 'part4_results.txt'    # numbers for the report

FMIN, FMAX = 100, 600      # F0 search range in Hz: my sentence goes from about 180 to 510 Hz
MIN_LAG = int(np.ceil(SR / FMAX))    # shortest period in samples: ceil(26.7) = 27 -> highest F0 = 16000/27 = 593 Hz
MAX_LAG = int(np.floor(SR / FMIN))   # longest period in samples: floor(160) = 160 -> lowest F0 = 100 Hz
ACF_TH = 0.3               # ACF voicing threshold: the starter-code value
AMDF_TH = 0.4              # AMDF voicing threshold: deepest null must be below 40 % of the AMDF maximum
GATE_DB = -35              # frames weaker than this (dB re loudest frame) = silence: room sounds reach about -36 dB
EXAMPLE_T = 1.60           # time in s of the voiced frame shown in panels (a) and (b)
SPEECH_SPANS = [(1.07, 2.49), (3.26, 4.50)]  # statement, question in s: start of /sh/ to end of voicing in car
                                             # (checked on the waveform and a wideband spectrogram)
MED_SIZES = (3, 5)         # median filter lengths in frames (PDF: 3 to 5)
MED_K = 5                  # the length used from now on: removes errors up to 2 frames (20 ms) long
JUMP = 0.2                 # a change of more than 20 % between two neighbouring voiced frames = a jump
OCT_HI, OCT_LO = 1.8, 0.55 # estimate / reference above 1.8 (about x2) or below 0.55 (about x1/2) = octave error
GROSS = 0.2                # other errors of more than 20 % (not octave) are counted separately
REF_FRAME = 1024           # pyin frame length in samples (64 ms): pyin needs long frames to search down to 100 Hz
ERROR_SPANS = [(3.42, 3.46)]  # known ACF error (571-593 Hz, true F0 about 390 Hz, see 4.1-4.3): left out of Task 4 numbers
WORD_GAP = 3               # a gap of more than 3 frames (30 ms) without F0 starts a new voiced stretch
SNRS = [20, 10, 0]         # noise levels in dB (PDF)
SEED = 0                   # fixed random seed: the same noise every time the script runs


# ------------------------------------------------------------------------------
# Second estimator: AMDF (lecture 8: D(k) = 1/N * sum |s[n] - s[n+k]|)
# ------------------------------------------------------------------------------
def amdf_curve(frame, max_lag):
    frame = frame - frame.mean()                  # remove the DC offset (as in acf_pitch)
    N = len(frame)                                # frame length in samples (640)
    return np.array([np.mean(np.abs(frame[:N - k] - frame[k:]))  # mean difference between the frame
                     for k in range(max_lag + 1)])                 # and itself shifted by k samples


def amdf_pitch(frame, thresh=AMDF_TH):
    d = amdf_curve(frame, MAX_LAG)                # D(k) for k = 0 ... MAX_LAG
    search = d[MIN_LAG:MAX_LAG + 1]               # lags 27 ... 160 (the + 1 keeps lag 160 in the slice)
    lag = MIN_LAG + np.argmin(search)             # lag of the deepest null = one period
    depth = d[lag] / (np.max(search) + 1e-12)     # null depth: near 0 for a periodic frame, near 1 for noise
    return SR / lag if depth < thresh else 0.0    # F0 in Hz (0 = unvoiced)


def acf_curve(frame):
    frame = frame - frame.mean()                                  # same steps as acf_pitch() in the starter code
    r = np.correlate(frame, frame, mode='full')[len(frame) - 1:]  # autocorrelation for lags 0, 1, 2, ...
    return r / (r[0] + 1e-12)                                     # normalise so r[0] = 1


def acf_pitch_lags(frame, thresh=ACF_TH):
    r = acf_curve(frame)                          # the starter acf_pitch() steps, but with exact lag bounds:
    lag = MIN_LAG + np.argmax(r[MIN_LAG:MAX_LAG + 1])  # highest peak for lags 27 ... 160 (both included)
    return SR / lag if r[lag] > thresh else 0.0   # F0 in Hz (0 = unvoiced), always between 100 and 593 Hz


def in_speech(times, margin=0.0):
    mask = np.zeros(len(times), dtype=bool)       # one value per frame
    for a, b in SPEECH_SPANS:                     # statement and question
        mask |= (times >= a - margin) & (times <= b + margin)  # frame centre inside the span (+ margin)
    return mask                                   # True = speech frame


# ------------------------------------------------------------------------------
# Task 1: track F0 over the whole sentence
# ------------------------------------------------------------------------------
def track(frames, energy_db):
    f0_acf = np.array([acf_pitch_lags(f) for f in frames])                 # ACF on every frame
    f0_amdf = np.array([amdf_pitch(f) for f in frames])                    # AMDF on every frame
    silent = energy_db < GATE_DB                                           # frames that are too weak
    f0_acf[silent] = 0.0                                                   # silence = unvoiced
    f0_amdf[silent] = 0.0                                                  # same rule for both methods
    return f0_acf, f0_amdf


def plot_task1(x, frames, times, f0_acf, f0_amdf):
    k = int(round((EXAMPLE_T - times[0]) / (HOP_MS / 1000)))   # index of the example frame
    lags_ms = np.arange(MAX_LAG + 1) / SR * 1000               # lag axis in ms (lags 0 ... 160)
    r = acf_curve(frames[k])[:MAX_LAG + 1]                     # ACF of the example frame
    d = amdf_curve(frames[k], MAX_LAG)                         # AMDF of the example frame
    d = d / d.max()                                            # scale to 0..1 to plot it like the ACF

    fig = plt.figure(figsize=(12, 8))                          # one figure, three panels
    ax1 = fig.add_subplot(2, 2, 1)                             # (a) top left
    ax1.plot(lags_ms, r, color='tab:blue')                     # ACF curve
    ax1.axvspan(MIN_LAG / SR * 1000, MAX_LAG / SR * 1000, color='0.9')  # grey band = searched lags (27-160)
    if f0_acf[k] > 0:                                          # mark the chosen period
        ax1.axvline(1000 / f0_acf[k], color='red', ls='--', label=f'peak: T0 = {1000 / f0_acf[k]:.2f} ms, F0 = {f0_acf[k]:.0f} Hz')
    ax1.axhline(ACF_TH, color='k', lw=0.8, ls=':', label=f'voicing threshold {ACF_TH}')  # threshold line
    ax1.set_xlabel('Lag (ms)'); ax1.set_ylabel('Normalised ACF r(k)')                    # axis labels
    ax1.set_title(f'(a) ACF of one frame at {times[k]:.2f} s')                           # panel title
    ax1.legend(fontsize=8)                                                               # legend

    ax2 = fig.add_subplot(2, 2, 2)                             # (b) top right
    ax2.plot(lags_ms, d, color='tab:green')                    # AMDF curve
    ax2.axvspan(MIN_LAG / SR * 1000, MAX_LAG / SR * 1000, color='0.9')  # searched lags
    if f0_amdf[k] > 0:                                         # mark the chosen period
        ax2.axvline(1000 / f0_amdf[k], color='red', ls='--', label=f'null: T0 = {1000 / f0_amdf[k]:.2f} ms, F0 = {f0_amdf[k]:.0f} Hz')
    ax2.set_xlabel('Lag (ms)'); ax2.set_ylabel('AMDF D(k) / max')                        # axis labels
    ax2.set_title(f'(b) AMDF of the same frame')                                         # panel title
    ax2.legend(fontsize=8)                                                               # legend

    ax3 = fig.add_subplot(2, 1, 2)                             # (c) bottom, full width
    plot_spec(x, PITCH_FRAME_MS, '(c) F0 tracks on the narrowband spectrogram (40 ms window)')  # starter code
    v1, v2 = f0_acf > 0, f0_amdf > 0                           # voiced frames of each method
    ax3.plot(times[v1], f0_acf[v1], 'o', ms=3, color='cyan', label='ACF')   # ACF track
    ax3.plot(times[v2], f0_amdf[v2], 'x', ms=4, color='lime', label='AMDF')                     # AMDF track
    ax3.set_ylim(0, 1000)                                      # F0 and first harmonics only
    ax3.set_xlabel('Time (s)'); ax3.set_ylabel('Frequency (Hz)')  # axis labels
    ax3.legend(loc='upper right', fontsize=8)                  # legend
    fig.tight_layout()                                         # no overlapping labels
    fig.savefig(FIG_PATH, dpi=150)                             # save as PNG
    plt.close(fig)                                             # free memory


# ------------------------------------------------------------------------------
# Task 2: median smoothing
# ------------------------------------------------------------------------------
def count_jumps(f0):
    a, b = f0[:-1], f0[1:]                        # each frame and the next one
    both = (a > 0) & (b > 0)                      # both voiced
    return int(np.sum(np.abs(b[both] / a[both] - 1) > JUMP))  # how many changes are bigger than 20 %


def plot_task2(times, tracks):
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)  # one panel per method
    for ax, letter, (name, raw, smooth) in zip(axes, 'ab', tracks):  # ACF on top, AMDF below
        v, s = raw > 0, smooth > 0                                 # voiced frames before and after
        ax.plot(times[v], raw[v], 'o', ms=5, mfc='none', color='0.5', label='raw')               # before
        ax.plot(times[s], smooth[s], '.', ms=4, color='tab:red', label=f'median, {MED_K} frames')  # after
        ax.set_ylabel('F0 (Hz)'); ax.set_ylim(100, 650)           # same scale in both panels
        ax.set_title(f'({letter}) {name}')                         # panel title
        ax.grid(alpha=0.3); ax.legend(loc='upper right', fontsize=8)  # grid and legend
    axes[1].set_xlabel('Time (s)'); axes[1].set_xlim(1.0, 4.7)     # only the speech part
    fig.tight_layout()                                             # no overlapping labels
    fig.savefig(FIG2_PATH, dpi=150)                                # save as PNG
    plt.close(fig)                                                 # free memory


# ------------------------------------------------------------------------------
# Task 3: comparison with the reference (librosa.pyin)
# ------------------------------------------------------------------------------
def reference(x, n_frames):
    hop = int(SR * HOP_MS / 1000)                                  # 160 samples = 10 ms, as in my trackers
    f0, voiced, _ = librosa.pyin(x, fmin=FMIN, fmax=FMAX, sr=SR,   # same F0 range as my trackers
                                 frame_length=REF_FRAME, hop_length=hop)
    shift = int(PITCH_FRAME_MS / 2 / HOP_MS)                       # pyin frame j is centred at j*10 ms, my frame i at
    f0, voiced = f0[shift:shift + n_frames], voiced[shift:shift + n_frames]  # 20 ms + i*10 ms: shift by 2 frames
    return np.nan_to_num(f0), voiced                               # unvoiced pyin frames: NaN -> 0


def compare(f0, ref, ref_voiced, no_speech):
    voiced = f0 > 0                                                # my voicing decision
    both = voiced & ref_voiced                                     # voiced for me and for pyin
    ratio = f0[both] / ref[both]                                   # my F0 / reference F0
    octave = (ratio > OCT_HI) | (ratio < OCT_LO)                   # octave errors
    gross = (np.abs(ratio - 1) > GROSS) & ~octave                  # other big errors
    err = np.abs(f0[both] - ref[both])                             # absolute error in Hz
    return {'compared': both.sum(),                                # frames used for the MAE
            'mae': err.mean(),                                     # MAE on all common voiced frames
            'mae_clean': err[~octave & ~gross].mean(),             # MAE without octave and other big errors
            'octave': octave.sum(), 'gross': gross.sum(),          # error counts
            'false_v': (voiced & ~ref_voiced).sum(),               # I say voiced, pyin says unvoiced
            'missed_v': (~voiced & ref_voiced).sum(),              # pyin says voiced, I say unvoiced
            'missed_nospeech': (~voiced & ref_voiced & no_speech).sum()}  # ... of which where nobody speaks


def plot_task3(times, ref, ref_voiced, tracks):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), gridspec_kw={'height_ratios': [3, 1]})  # two panels
    ax1.plot(times, np.where(ref_voiced, ref, np.nan), 'k-', lw=2, label='pyin (reference)')  # reference line
    for (name, f0), m, c in zip(tracks, ['.', 'x'], ['tab:red', 'tab:green']):                 # my two trackers
        v = f0 > 0                                                                             # voiced frames
        ax1.plot(times[v], f0[v], m, ms=4, color=c, label=f'{name}, median {MED_K}')           # my track
    ax1.set_xlim(1.0, 4.7); ax1.set_ylim(100, 650)                                             # speech part only
    ax1.set_ylabel('F0 (Hz)'); ax1.set_xlabel('Time (s)')                                      # axis labels
    ax1.set_title('(a) F0 of the smoothed trackers vs. pyin'); ax1.grid(alpha=0.3); ax1.legend(fontsize=8)
    rows = [('pyin', ref_voiced)] + [(name, f0 > 0) for name, f0 in tracks]                    # voicing of each tool
    for y, (name, v) in enumerate(rows):                                                       # one row per tool
        ax2.fill_between(times, y - 0.35, y + 0.35, where=v, color='0.3', step='mid')          # dark = voiced
    edges = [0.0] + [t for span in SPEECH_SPANS for t in span] + [times[-1]]                   # 0, start, end, ..., file end
    for a, b in zip(edges[::2], edges[1::2]):                                                  # the parts between speech
        ax2.axvspan(a, b, color='gold', alpha=0.3)                                             # yellow background
    ax2.set_yticks(range(len(rows))); ax2.set_yticklabels([r[0] for r in rows])                # tool names
    ax2.set_xlim(0, times[-1]); ax2.set_xlabel('Time (s)')                                     # whole file
    ax2.set_title('(b) Voiced frames (dark); yellow = no speech')                              # panel title
    fig.tight_layout()                                                                         # no overlapping labels
    fig.savefig(FIG3_PATH, dpi=150)                                                            # save as PNG
    plt.close(fig)                                                                             # free memory


# ------------------------------------------------------------------------------
# Task 4: statement vs. question
# ------------------------------------------------------------------------------
def split_utterances(f0):
    voiced = np.where(f0 > 0)[0]                  # indices of voiced frames
    gap = np.argmax(np.diff(voiced))              # the longest gap between two voiced frames = the pause
    return voiced[:gap + 1], voiced[gap + 1:]     # frames of the statement, frames of the question


def semitones(f_from, f_to):
    return 12 * np.log2(f_to / f_from)            # pitch change in semitones (12 semitones = double F0)


def describe(name, idx, f0, times):
    f = f0[idx]                                   # F0 values of this utterance (Hz)
    stretches = np.split(idx, np.where(np.diff(idx) > WORD_GAP)[0] + 1)  # voiced stretches (words or parts)
    last = f0[stretches[-1]]                      # F0 of the last stretch = the final word "car"
    low = np.argmin(last)                         # lowest point of the final word
    return [f'  {name}: {times[idx[0]]:.2f}-{times[idx[-1]]:.2f} s, F0 mean {f.mean():.0f} Hz, '
            f'min {f.min():.0f}, max {f.max():.0f} Hz (range {semitones(f.min(), f.max()):.1f} semitones)',
            f'    final word ({times[stretches[-1][0]]:.2f}-{times[stretches[-1][-1]]:.2f} s): start {last[0]:.0f} Hz, '
            f'lowest {last[low]:.0f} Hz, end {last[-1]:.0f} Hz; '
            f'start -> end {semitones(last[0], last[-1]):+.1f} semitones, lowest -> end {semitones(last[low], last[-1]):+.1f} semitones']


def plot_task4(times, f0, statement, question, bad):
    fig, ax = plt.subplots(figsize=(10, 5))                       # one panel
    for name, idx, c in (('statement "She bought the red car."', statement, 'tab:blue'),
                         ('question "She bought the red car?"', question, 'tab:red')):
        rng = np.arange(idx[0], idx[-1] + 1)                      # every frame from first to last voiced one
        t = times[rng] - times[idx[0]]                            # time from the start of this utterance
        good = (f0[rng] > 0) & ~bad[rng]                          # voiced and not a known error
        ax.plot(t, np.where(good, f0[rng], np.nan), 'o-', ms=3, lw=1, color=c, label=name)  # NaN = gap in the line
        err = bad[rng] & (f0[rng] > 0)                            # known error frames
        if np.any(err):                                           # shown in grey
            ax.plot(t[err], f0[rng][err], 'x', ms=6, color='0.5', label='known ACF error (true F0 about 390 Hz)')
    ax.set_xlabel('Time from the start of each utterance (s)')    # x axis
    ax.set_ylabel('F0 (Hz)'); ax.set_ylim(150, 620)               # y axis
    ax.set_title(f'F0 contours of the statement and the question (ACF, median {MED_K})')  # title
    ax.grid(alpha=0.3); ax.legend(fontsize=8, loc='upper right') # grid and legend
    fig.tight_layout()                                            # no overlapping labels
    fig.savefig(FIG4_PATH, dpi=150)                               # save as PNG
    plt.close(fig)                                                # free memory


# ------------------------------------------------------------------------------
# Task 5: white noise stress test
# ------------------------------------------------------------------------------
def add_noise(x, speech, snr_db, noise):
    p_speech = np.mean(x[speech] ** 2)             # power of the speech samples (pauses left out)
    p_noise = p_speech / 10 ** (snr_db / 10)       # noise power for this SNR: SNR = 10 log10(Ps / Pn)
    return x + noise * np.sqrt(p_noise)            # noise has power 1, so scale it by sqrt(Pn)


def run_trackers(y):
    frames = frame_signal(y, PITCH_FRAME_MS, HOP_MS, 'boxcar')  # same frames as for the clean signal
    ste, _ = short_time_features(frames)                       # short-time energy
    energy_db = 10 * np.log10(ste / ste.max() + 1e-12)         # dB re the loudest frame
    return frames, track(frames, energy_db)                    # frames, (ACF F0, AMDF F0) without smoothing


def speech_counts(f0, ref, ref_voiced, speech):
    v = f0 > 0                                                    # tracker says voiced
    err = compare(f0[speech], ref[speech], ref_voiced[speech], np.zeros(speech.sum(), dtype=bool))  # errors, speech only
    return {'voiced_speech': int(np.sum(v & speech)),             # 1. tracker voiced inside speech
            'found': int(np.sum(v & ref_voiced & speech)),        # 2. FOUND: tracker and clean pyin voiced, inside speech
            'missed': int(np.sum(~v & ref_voiced & speech)),      # 3. pyin voiced, tracker not, inside speech
            'false': int(np.sum(v & ~ref_voiced & speech)),       # 4. tracker voiced, pyin not, inside speech
            'voiced_nonspeech': int(np.sum(v & ~speech)),         # 5. tracker voiced outside speech
            'mae': err['mae'], 'mae_clean': err['mae_clean'],     # F0 errors on the FOUND frames
            'octave': err['octave'], 'gross': err['gross']}


def plot_task5(curves, results):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))            # four panels
    lags_ms = np.arange(MAX_LAG + 1) / SR * 1000               # lag axis in ms
    for label, (r, d) in curves.items():                       # one line per noise level
        axes[0, 0].plot(lags_ms, r, label=label)               # ACF of the example frame
        axes[0, 1].plot(lags_ms, d / d[MIN_LAG:].max(), label=label)  # AMDF, scaled like the voicing test
    axes[0, 0].axhline(ACF_TH, color='k', lw=0.8, ls=':')      # ACF voicing threshold (peak above = voiced)
    axes[0, 1].axhline(AMDF_TH, color='k', lw=0.8, ls=':')     # AMDF voicing threshold (null below = voiced)
    axes[0, 0].set_title(f'(a) ACF of the frame at {EXAMPLE_T:.2f} s'); axes[0, 0].set_ylabel('Normalised ACF r(k)')
    axes[0, 1].set_title(f'(b) AMDF of the same frame'); axes[0, 1].set_ylabel('AMDF D(k) / max in searched range')
    for ax in axes[0]:                                         # the two top panels
        ax.axvspan(MIN_LAG / SR * 1000, MAX_LAG / SR * 1000, color='0.9')  # searched lags
        ax.set_xlabel('Lag (ms)'); ax.legend(fontsize=8)       # axis label and legend
    labels = list(results)                                     # 'clean', '20 dB', '10 dB', '0 dB'
    for name, m, c in (('ACF', 'o-', 'tab:blue'), ('AMDF', 's-', 'tab:green')):  # one line per method
        axes[1, 0].plot(labels, [results[s][name]['found'] for s in labels], m, color=c, label=f'{name}: FOUND')
        axes[1, 0].plot(labels, [results[s][name]['voiced_speech'] for s in labels], m[0] + '--', color=c, mfc='none',
                        label=f'{name}: all voiced in speech')
        axes[1, 1].plot(labels, [results[s][name]['octave'] + results[s][name]['gross'] for s in labels], m, color=c, label=name)
    axes[1, 0].set_title('(c) FOUND = voiced for tracker and clean pyin, inside speech', fontsize=10)
    axes[1, 0].set_ylabel('Frames')                            # y label
    axes[1, 1].set_title('(d) Octave + other gross errors (> 20 %) in FOUND frames', fontsize=10)
    axes[1, 1].set_ylabel('Frames')                            # y label
    for ax in axes[1]:                                         # the two bottom panels
        ax.set_xlabel('Noise level (SNR)'); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout()                                         # no overlapping labels
    fig.savefig(FIG5_PATH, dpi=150)                            # save as PNG
    plt.close(fig)                                             # free memory


# ------------------------------------------------------------------------------
# Main
# ------------------------------------------------------------------------------
if __name__ == '__main__':
    x = load(SENT_PATH)                                        # sentence, 16 kHz, peak = 1 (starter code)
    frames = frame_signal(x, PITCH_FRAME_MS, HOP_MS, 'boxcar') # 40 ms frames every 10 ms, rectangular window
    N = frames.shape[1]                                        # samples per frame (640)
    times = (np.arange(len(frames)) * HOP_MS / 1000) + N / 2 / SR  # time of each frame centre in s
    ste, _ = short_time_features(frames)                       # short-time energy (starter code)
    energy_db = 10 * np.log10(ste / ste.max() + 1e-12)         # energy in dB re the loudest frame

    f0_acf, f0_amdf = track(frames, energy_db)                 # Task 1: both trackers
    plot_task1(x, frames, times, f0_acf, f0_amdf)              # Task 1 figure

    starter = np.array([acf_pitch(f) for f in frames])        # the starter range 70-400 Hz, for comparison
    starter[energy_db < GATE_DB] = 0.0                         # same energy gate
    both = (f0_acf > 0) & (starter > 0)                        # voiced in both versions
    changed = np.abs(starter[both] / f0_acf[both] - 1) > 0.2   # starter range gives a different F0 (more than 20 %)
    speech_frames = in_speech(times)                           # frame centre inside the statement or the question
    far = ~in_speech(times, margin=N / 2 / SR)                 # frames with no speech sample at all (40 ms frames)
    noise_db = energy_db[far].max()                            # loudest frame with no speech
    k = int(round((EXAMPLE_T - times[0]) / (HOP_MS / 1000)))   # index of the example frame
    v1, v2 = f0_acf > 0, f0_amdf > 0                           # voiced frames of each method
    vb = v1 & v2                                               # voiced for both methods
    ratio = f0_amdf[vb] / f0_acf[vb]                           # AMDF / ACF on common frames
    octave = (ratio > 1.8) | (ratio < 0.55)                    # one method jumped an octave

    lines = ['Part 4 results (sentence.wav)', '',             # text for part4_results.txt
             'Task 1: ACF and AMDF trackers (40 ms frames, 10 ms hop, rectangular window)',
             f'  frames: {len(frames)}, F0 range {FMIN}-{FMAX} Hz = lags {MIN_LAG}-{MAX_LAG} samples '
             f'(possible values {SR / MAX_LAG:.0f}-{SR / MIN_LAG:.0f} Hz), energy gate {GATE_DB} dB',
             f'  loudest frame with no speech: {noise_db:.1f} dB re loudest frame',
             f'  ACF : voiced frames {v1.sum()}, F0 {f0_acf[v1].min():.0f}-{f0_acf[v1].max():.0f} Hz, median {np.median(f0_acf[v1]):.0f} Hz',
             f'  AMDF: voiced frames {v2.sum()}, F0 {f0_amdf[v2].min():.0f}-{f0_amdf[v2].max():.0f} Hz, median {np.median(f0_amdf[v2]):.0f} Hz',
             f'  voiced in both: {vb.sum()} frames, mean |AMDF - ACF| = {np.mean(np.abs(f0_amdf[vb][~octave] - f0_acf[vb][~octave])):.1f} Hz '
             f'(without {octave.sum()} octave disagreements)',
             f'  voiced only by ACF: {(v1 & ~v2).sum()} frames, only by AMDF: {(v2 & ~v1).sum()} frames',
             f'  starter range 70-400 Hz: {changed.sum()} of {both.sum()} frames get a different F0 (> 20 %)',
             f'  example frame at {times[k]:.2f} s: ACF {f0_acf[k]:.0f} Hz, AMDF {f0_amdf[k]:.0f} Hz']

    lines += ['', f'Task 2: median smoothing (a frame and its neighbours, unvoiced frames count as 0 Hz)']
    smoothed = {}                                              # smoothed tracks, by method and length
    for name, raw in (('ACF', f0_acf), ('AMDF', f0_amdf)):     # both methods
        lines.append(f'  {name} raw     : voiced {np.sum(raw > 0)}, jumps > 20 % {count_jumps(raw)}')
        for size in MED_SIZES:                                 # 3 and 5 frames
            sm = medfilt(raw, size)                            # median of each frame and its neighbours
            smoothed[name, size] = sm                          # keep it
            lines.append(f'  {name} median {size}: voiced {np.sum(sm > 0)}, jumps > 20 % {count_jumps(sm)}, '
                         f'frames changed {np.sum(sm != raw)}')
    for t_err in (1.29, 1.30, 3.44, 3.45, 3.46):               # times of the visible errors in Figure 8
        i = int(round((t_err - times[0]) / (HOP_MS / 1000)))   # frame index
        lines.append(f'  at {times[i]:.2f} s: ACF {f0_acf[i]:.0f} -> {smoothed["ACF", MED_K][i]:.0f} Hz, '
                     f'AMDF {f0_amdf[i]:.0f} -> {smoothed["AMDF", MED_K][i]:.0f} Hz')
    plot_task2(times, [('ACF', f0_acf, smoothed['ACF', MED_K]),     # Task 2 figure
                       ('AMDF', f0_amdf, smoothed['AMDF', MED_K])])
    F0_PATH.parent.mkdir(exist_ok=True)                        # create outputs/ if needed
    np.save(F0_PATH, np.vstack([times, smoothed['ACF', MED_K]]))  # row 0: time (s), row 1: F0 (Hz, 0 = unvoiced)
    lines.append(f'  saved {F0_FILE}: 2 rows (time in s, smoothed ACF F0 in Hz, 0 = unvoiced), {len(times)} frames')

    ref, ref_voiced = reference(x, len(frames))                # Task 3: reference F0 and voicing
    no_speech = ~speech_frames                                 # True where nobody speaks
    lines += ['', f'Task 3: comparison with librosa.pyin ({FMIN}-{FMAX} Hz, {REF_FRAME}-sample frames, same 10 ms frame times)',
              f'  pyin voiced frames: {ref_voiced.sum()} (of which {np.sum(ref_voiced & no_speech)} where nobody speaks)',
              '  tracker          compared  MAE(Hz)  MAE clean(Hz)  octave  other>20%  false voiced  missed voiced (no speech)']
    for name, f0 in (('ACF raw', f0_acf), (f'ACF median {MED_K}', smoothed['ACF', MED_K]),     # four versions
                     ('AMDF raw', f0_amdf), (f'AMDF median {MED_K}', smoothed['AMDF', MED_K])):
        s = compare(f0, ref, ref_voiced, no_speech)                                           # all the numbers
        lines.append(f'  {name:15s}  {s["compared"]:8d}  {s["mae"]:7.1f}  {s["mae_clean"]:13.1f}  {s["octave"]:6d}  '
                     f'{s["gross"]:9d}  {s["false_v"]:12d}  {s["missed_v"]:6d} ({s["missed_nospeech"]})')
    plot_task3(times, ref, ref_voiced, [('ACF', smoothed['ACF', MED_K]), ('AMDF', smoothed['AMDF', MED_K])])

    f0 = smoothed['ACF', MED_K]                                # Task 4 uses the smoothed ACF track
    bad = np.zeros(len(times), dtype=bool)                     # known error frames
    for a, b in ERROR_SPANS:                                   # 3.42-3.46 s
        bad |= (times >= a - 0.001) & (times <= b + 0.001)     # mark them (0.001 s against rounding)
    statement, question = split_utterances(f0)                 # split at the pause
    lines += ['', f'Task 4: statement vs question (ACF median {MED_K}; frames {ERROR_SPANS} left out as known errors)',
              f'  pause: {times[statement[-1]]:.2f}-{times[question[0]]:.2f} s']
    lines += describe('statement', statement[~bad[statement]], f0, times)  # numbers of the statement
    lines += describe('question ', question[~bad[question]], f0, times)    # numbers of the question
    plot_task4(times, f0, statement, question, bad)            # Task 4 figure

    speech = np.zeros(len(x), dtype=bool)                      # True for samples inside speech frames
    for i in np.where(energy_db >= GATE_DB)[0]:                # frames above the gate in the clean signal
        speech[i * (N // 4):i * (N // 4) + N] = True           # hop = N/4 = 160 samples
    noise = np.random.default_rng(SEED).standard_normal(len(x))  # white noise, power 1
    results = {'clean': {'ACF': speech_counts(f0_acf, ref, ref_voiced, speech_frames),    # clean = reference row
                         'AMDF': speech_counts(f0_amdf, ref, ref_voiced, speech_frames)}}
    curves = {'clean': (acf_curve(frames[k])[:MAX_LAG + 1], amdf_curve(frames[k], MAX_LAG))}  # example frame
    for snr in SNRS:                                           # 20, 10, 0 dB
        y = add_noise(x, speech, snr, noise)                   # noisy sentence
        noisy_frames, (n_acf, n_amdf) = run_trackers(y)        # both trackers, as before (no smoothing)
        results[f'{snr} dB'] = {'ACF': speech_counts(n_acf, ref, ref_voiced, speech_frames),   # against clean pyin
                                'AMDF': speech_counts(n_amdf, ref, ref_voiced, speech_frames)}
        curves[f'{snr} dB'] = (acf_curve(noisy_frames[k])[:MAX_LAG + 1], amdf_curve(noisy_frames[k], MAX_LAG))
    lines += ['', f'Task 5: white noise (SNR over speech frames, seed {SEED}); raw trackers vs pyin on the clean sentence',
              f'  samples used for the speech power: {speech.mean() * 100:.0f} % of the file',
              f'  speech frames ({SPEECH_SPANS} s): {speech_frames.sum()}; clean pyin voiced inside speech: '
              f'{np.sum(ref_voiced & speech_frames)}, outside speech: {np.sum(ref_voiced & ~speech_frames)}',
              '  FOUND = frames inside speech that are voiced for the tracker AND for clean pyin; F0 errors are on FOUND frames',
              '  SNR     method  voiced-in-speech  FOUND  missed  false-voiced  voiced-nonspeech  MAE(Hz)  MAE clean  octave  other>20%']
    for s, res in results.items():                             # each noise level
        for name in ('ACF', 'AMDF'):                           # each method
            c = res[name]                                      # its numbers
            lines.append(f'  {s:6s}  {name:5s}  {c["voiced_speech"]:16d}  {c["found"]:5d}  {c["missed"]:6d}  {c["false"]:12d}  '
                         f'{c["voiced_nonspeech"]:16d}  {c["mae"]:7.1f}  {c["mae_clean"]:9.1f}  {c["octave"]:6d}  {c["gross"]:9d}')
    for s, (rr, dd) in curves.items():                         # example frame at each noise level
        lag_r = MIN_LAG + np.argmax(rr[MIN_LAG:])              # ACF peak lag
        lag_d = MIN_LAG + np.argmin(dd[MIN_LAG:])              # AMDF null lag
        lines.append(f'  example frame {s:6s}: ACF peak r = {rr[lag_r]:.2f} at {SR / lag_r:.0f} Hz; '
                     f'AMDF null depth = {dd[lag_d] / dd[MIN_LAG:].max():.2f} at {SR / lag_d:.0f} Hz')
    plot_task5(curves, results)                                # Task 5 figure

    OUT_TXT.write_text('\n'.join(lines) + '\n', encoding='utf-8')  # save the numbers
    print('\n'.join(lines))                                    # and show them
    print('Saved', FIG_PATH, FIG2_PATH, FIG3_PATH, FIG4_PATH, FIG5_PATH)  # where the figures are
