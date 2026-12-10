"""
Part 5 - Source-filter model and formants

Task 1: a stable 30 ms frame from the middle of each vowel /a/, /i/, /u/: its FFT spectrum with the
        LPC envelope for orders 8, 12 and 16 (each envelope normalized to overlay the spectrum).
        Check of each F1 / F2 estimate (orders 12 and 16): all LPC poles and bandwidths, the harmonics of the
        FFT spectrum, and neighbouring frames (does the estimate move with F0, like a harmonic would?).
Task 2: F1 and F2 of each vowel (order 16) on an F1-F2 vowel chart with inverted axes, compared with the
        textbook averages of Peterson & Barney (1952); vocal tract length from F3 and F4.
Task 3: synthesis: the order-16 all-pole filter 1/A(z) of each vowel driven by a pulse train at the measured
        F0 (voiced) and by white noise (whispered); both saved as .wav files to listen to.

Run from the project folder:  python part5/part5_lpc.py
Outputs: figures/fig13_part5_lpc.png, figures/fig14_part5_vowel_chart.png, figures/fig15_part5_synthesis.png,
         part5/synth/synth_<vowel>_voiced.wav, part5/synth/synth_<vowel>_whisper.wav, part5/part5_results.txt
"""
import sys                                        # lets Python find common.py in the project folder
from pathlib import Path                          # builds file paths that work on any computer
import numpy as np                                # arrays and maths
import matplotlib.pyplot as plt                   # plotting
from scipy.signal import freqz, lfilter, welch    # filter response, filtering, average spectrum
import soundfile as sf                            # writes .wav files (installed with librosa)
import json                                       # saves the chosen frame times for listen_synth.py

ROOT = Path(__file__).resolve().parent.parent     # project folder (the folder above part5/)
sys.path.append(str(ROOT))                        # so that "import common" works
from common import load, frame_signal, acf_pitch, lpc_formants, SR, HOP_MS  # starter code + constants

# ------------------------------------------------------------------------------
# Settings (each value is justified in the report)
# ------------------------------------------------------------------------------
VOWELS = ['a', 'i', 'u']                          # the three recorded vowels
FIG1_PATH = ROOT / 'figures' / 'fig13_part5_lpc.png'  # figure of Task 1
FIG2_PATH = ROOT / 'figures' / 'fig14_part5_vowel_chart.png'  # figure of Task 2
FIG3_PATH = ROOT / 'figures' / 'fig15_part5_synthesis.png'  # figure of Task 3
SYNTH_DIR = ROOT / 'part5' / 'synth'              # synthetic vowels (.wav)
TIMES_PATH = SYNTH_DIR / 'frame_times.json'       # centre time (s) of each chosen frame, read by listen_synth.py
OUT_TXT = ROOT / 'part5' / 'part5_results.txt'    # numbers for the report

FRAME_MS = 30            # analysis frame in ms (asked in the PDF)
N = int(SR * FRAME_MS / 1000)  # frame length in samples: 480
NFFT = 1024              # FFT size: the 480 samples are zero-padded to 1024 for a smoother plot (15.6 Hz per bin)
ORDERS = [8, 12, 16]     # LPC orders asked in the PDF
COLORS = {8: 'tab:green', 12: 'tab:orange', 16: 'tab:red'}  # one colour per LPC order
ON_DB = -20              # a frame belongs to the vowel if its energy is within 20 dB of the loudest frame
FMIN, FMAX = 100, 600    # F0 search range in Hz, same as Part 4
CHECK_S = 0.25           # stability check: look at frames up to 0.25 s before and after the chosen frame
CHECK_STEP = 5           # ... every 5 hops = every 50 ms
MIN_LAG = int(np.ceil(SR / FMAX))    # 27 samples, as in Part 4
MAX_LAG = int(np.floor(SR / FMIN))   # 160 samples
TRACK_S, TRACK_STEP = 1.0, 0.02      # harmonic check: frames every 20 ms over +-1 s around the chosen frame
FOLLOW_CORR = 0.7        # an estimate "follows" a harmonic if its correlation with F0 is above 0.7 ...
FOLLOW_STD = 0.02        # ... and its ratio to F0 stays constant (std below 0.02 harmonic numbers)
MATCH_HZ = 150           # in a neighbouring frame, the same formant must be within 150 Hz of the chosen frame's value
PITCH_MS = 40            # frame length for the periodicity check of Task 3, as in Part 4
REPORT_ORDER = 16        # order used for the reported F1 / F2: closest to the hint 2 + 16 kHz = 18, and it resolves F3 / F4
# Textbook averages (Hz): Peterson & Barney (1952), American English; their /ɑ/ ("hod") stands for my /a/.
# Format: vowel -> (F1, F2, F3)
TEXTBOOK = {'women': {'a': (850, 1220, 2810), 'i': (310, 2790, 3310), 'u': (370, 950, 2670)},
            'men':   {'a': (730, 1090, 2440), 'i': (270, 2290, 3010), 'u': (300, 870, 2240)}}
C_SOUND = 35000          # speed of sound in the warm, moist vocal tract: about 350 m/s = 35000 cm/s
SYN_S = 1.0              # length of each synthetic vowel in s
FADE_S = 0.02            # 20 ms fade in / out, so that the start and end do not click
SEED = 0                 # random seed of the white noise (same noise every run)
NEAR_H = 0.1           # an estimate is "near" harmonic k if F / F0 is within 0.1 of k (about 25 Hz here)

# ------------------------------------------------------------------------------
# Functions
# ------------------------------------------------------------------------------
def middle_frame(y):
    """Return (start sample, frames, energy in dB, index of the middle frame of the vowel)."""
    frames = frame_signal(y, FRAME_MS, HOP_MS, 'boxcar')  # 30 ms frames every 10 ms, no window yet
    energy = np.sum(frames ** 2, axis=1)                  # short-time energy of each frame
    energy_db = 10 * np.log10(energy / energy.max() + 1e-12)  # in dB relative to the loudest frame
    on = np.where(energy_db > ON_DB)[0]                   # frames that belong to the vowel
    k = (on[0] + on[-1]) // 2                             # the frame in the middle of the vowel
    start = k * int(SR * HOP_MS / 1000)                   # its first sample in the file
    return start, frames, energy_db, k, on


def fft_db(frame):
    """FFT magnitude in dB of one frame (Hamming window, zero-padded to NFFT)."""
    X = np.fft.rfft(frame * np.hamming(len(frame)), NFFT)  # Hamming window lowers leakage between harmonics
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)                  # frequency of each bin in Hz (0 to 8000)
    return freqs, 20 * np.log10(np.abs(X) + 1e-12)         # magnitude in dB


def lpc_envelope_db(a, freqs):
    """Magnitude in dB of the all-pole filter 1/A(z) at the given frequencies (Hz)."""
    _, H = freqz(1, a, worN=freqs, fs=SR)                  # H(f) = 1 / A(e^{j 2 pi f / SR})
    return 20 * np.log10(np.abs(H) + 1e-12)                # magnitude in dB


def stability(frames, k):
    """F0 and LPC-16 F1/F2 of frames around frame k, to check that the chosen frame is stable."""
    hop = int(CHECK_S * 1000 / HOP_MS)                     # 0.25 s = 25 hops
    rows = []                                              # one row (F0, F1, F2) per checked frame
    for j in range(k - hop, k + hop + 1, CHECK_STEP):      # every 50 ms from -0.25 s to +0.25 s
        f0 = acf_pitch(frames[j], FMIN, FMAX)              # starter ACF pitch of this frame
        formants, _ = lpc_formants(frames[j], 16)          # starter LPC formants, order 16
        rows.append([f0, formants[0][0], formants[1][0]])  # F0, F1, F2 in Hz
    return np.array(rows)


def fine_f0(frame):
    """F0 in Hz with a fraction of a sample: ACF peak (lags 27-160) + parabola through the peak and its 2 neighbours."""
    frame = frame - frame.mean()                           # same steps as the starter acf_pitch
    r = np.correlate(frame, frame, mode='full')[len(frame) - 1:]
    r = r / (r[0] + 1e-12)                                 # normalized ACF
    lag = MIN_LAG + np.argmax(r[MIN_LAG:MAX_LAG + 1])      # best whole-sample lag
    a, b, c = r[lag - 1], r[lag], r[lag + 1]               # the peak and its two neighbours
    shift = 0.5 * (a - c) / (a - 2 * b + c)                # top of the parabola, between -0.5 and +0.5 samples
    return SR / (lag + shift)                              # whole-sample lags give steps of about 4 Hz at 267 Hz; this does not


def all_poles(a):
    """Frequency and bandwidth (Hz) of every pole of 1/A(z) with positive frequency, before the starter's filter."""
    roots = np.roots(a)                                    # poles of the all-pole filter
    roots = roots[np.imag(roots) > 0]                      # one of each complex pair
    freqs = np.angle(roots) * SR / (2 * np.pi)             # same formulas as the starter lpc_formants
    bws = -np.log(np.abs(roots)) * SR / np.pi
    idx = np.argsort(freqs)
    return freqs[idx], bws[idx]


def harmonic_levels(freqs, spec_db, f0, n=12):
    """Level in dB of the first n harmonics: highest FFT bin within a quarter of F0 of k*F0."""
    out = []
    for k in range(1, n + 1):
        near = np.abs(freqs - k * f0) < f0 / 4             # bins around harmonic k
        j = np.argmax(np.where(near, spec_db, -np.inf))    # the highest of them
        out.append((freqs[j], spec_db[j]))                 # (frequency in Hz, level in dB)
    return out


def harmonic_check(y, t_mid, ref):
    """Frames every 20 ms over +-1 s around t_mid: fine F0 and LPC F1/F2 (orders 12 and 16).
    ref = F1/F2 of the chosen frame; in each frame the pole nearest to it is taken (so that a pole that is
    missing in one frame does not make F3 count as F2). If a formant estimate is really a harmonic,
    it moves with F0 (high correlation, constant ratio F/F0)."""
    keys = [(12, 1), (12, 2), (16, 1), (16, 2)]            # (order, formant number)
    rows = []                                              # one row per frame: F0, then the 4 estimates
    for t in np.arange(t_mid - TRACK_S, t_mid + TRACK_S + 1e-9, TRACK_STEP):
        s = int(round((t - FRAME_MS / 2000) * SR))         # first sample of the 30 ms frame centred at t
        g = y[s:s + N]
        row = [fine_f0(g)]
        for p, i in keys:
            fm = np.array([f for f, _ in lpc_formants(g, p)[0]])  # starter formants (f > 90 Hz, bandwidth < 400 Hz)
            j = np.argmin(np.abs(fm - ref[(p, i)]))        # the one nearest to the chosen frame's value
            row.append(fm[j] if abs(fm[j] - ref[(p, i)]) < MATCH_HZ else np.nan)  # NaN if nothing close
        rows.append(row)
    rows = np.array(rows)
    stats = {}                                             # (order, formant number) -> (ratio std, correlation, std in Hz)
    for col, key in zip(range(1, 5), keys):
        ok = ~np.isnan(rows[:, col])                       # frames where this formant was found
        ratio = rows[ok, col] / rows[ok, 0]                # formant / F0
        corr = np.corrcoef(rows[ok, col], rows[ok, 0])[0, 1]  # does it move with F0?
        stats[key] = (ratio.std(), corr, rows[ok, col].std(), (~ok).sum())
    return rows[:, 0], stats


def classify(f, f0, ratio_std, corr):
    """Label a formant estimate: follows a harmonic / near a harmonic / between harmonics."""
    k = int(round(f / f0))                                 # nearest harmonic number
    if corr > FOLLOW_CORR and ratio_std < FOLLOW_STD:      # moves together with F0
        return f'follows harmonic {k} ({k * f0:.0f} Hz): possible harmonic fit', f'on h{k}?'
    if abs(f / f0 - k) < NEAR_H:                           # sits on a harmonic but does not clearly move with it
        return f'near harmonic {k} ({k * f0:.0f} Hz): uncertain', f'near h{k}'
    return 'between harmonics: not tied to a harmonic', ''


def plot_task1(results):
    """Fig 13: FFT spectrum and LPC envelopes of the three vowel frames."""
    fig, axes = plt.subplots(3, 1, figsize=(10, 11))
    for ax, (v, r) in zip(axes, results.items()):
        ax.plot(r['freqs'], r['spec_db'], color='0.55', lw=0.9, label='FFT spectrum (Hamming, 30 ms)')
        for p in ORDERS:                                   # one envelope per LPC order
            ax.plot(r['freqs'], r['env_db'][p], color=COLORS[p], lw=1.6, label=f'LPC order {p}')
        for i, (f, _) in enumerate(r['formants'][16][:2]):  # mark F1 and F2 of order 16
            ax.axvline(f, color='tab:red', ls=':', lw=1)
            tag = r['tags'][i]                             # e.g. 'on h1?' if the estimate follows a harmonic
            ax.text(f + 40, r['spec_db'].max() + 5 - 7 * i,  # F2 label lower, so labels don't overlap
                    f'F{i + 1} = {f:.0f} Hz' + (f' ({tag})' if tag else ''), color='tab:red', fontsize=9)
        for h, _ in r['harmonics']:                        # small ticks at the harmonics k*F0
            ax.plot(h, r['spec_db'].max() - 68, '|', color='k', ms=6)
        f0 = r['f0']
        ax.set_title(f'/{v}/: 30 ms frame at {r["t"]:.2f} s (F0 = {f0:.0f} Hz, harmonics every {f0:.0f} Hz, ticks at the bottom)')
        ax.set_xlim(0, SR / 2)                             # 0 to 8000 Hz
        ax.set_ylim(r['spec_db'].max() - 70, r['spec_db'].max() + 10)  # 70 dB range, like the spectrograms
        ax.set_ylabel('Magnitude (dB)')
        ax.grid(alpha=0.3)
        ax.legend(loc='upper right', fontsize=8)
    axes[-1].set_xlabel('Frequency (Hz)')
    fig.tight_layout()
    fig.savefig(FIG1_PATH, dpi=150)
    plt.close(fig)


def tube_length(f, n):
    """Length (cm) of a uniform tube closed at the glottis, open at the lips, whose n-th resonance is f Hz:
    Fn = (2n - 1) c / (4 L)  ->  L = (2n - 1) c / (4 Fn)."""
    return (2 * n - 1) * C_SOUND / (4 * f)


def plot_task2(results):
    """Fig 14: F1-F2 vowel chart (inverted axes) of my vowels and the textbook averages."""
    fig, ax = plt.subplots(figsize=(8, 6.5))
    styles = {'women': ('^', 'tab:purple'), 'men': ('s', 'tab:gray')}  # marker and colour per textbook group
    for group, (mk, col) in styles.items():
        pts = [TEXTBOOK[group][v] for v in VOWELS + [VOWELS[0]]]  # closed triangle a-i-u-a
        ax.plot([p[1] for p in pts], [p[0] for p in pts], ls='--', marker=mk, color=col, lw=1, ms=7,
                label=f'Peterson & Barney (1952), {group}')
    mine = []                                              # my order-16 (F2, F1) points, for the triangle
    for v, r in results.items():
        f1, f2 = r['formants'][REPORT_ORDER][0][0], r['formants'][REPORT_ORDER][1][0]  # order-16 F1 and F2
        mine.append((f2, f1))
        half = r['f0_fine'] / 2                            # half a harmonic spacing in Hz
        ok1 = r['status'][(REPORT_ORDER, 1)][0].startswith('between')  # True if F1 is not tied to a harmonic
        ok2 = r['status'][(REPORT_ORDER, 2)][0].startswith('between')
        ax.errorbar(f2, f1, xerr=0 if ok2 else half, yerr=0 if ok1 else half,  # bar = +-half spacing if suspect
                    fmt='o', ms=9, color='tab:red', capsize=4,
                    mfc='tab:red' if (ok1 and ok2) else 'white', mew=2, zorder=3)
        o1, o2 = r['formants'][12][0][0], r['formants'][12][1][0]  # order-12 values
        ax.plot([o2, f2], [o1, f1], color='tab:orange', lw=1.5, zorder=2)  # line: order 12 -> order 16
        ax.plot(o2, o1, 'x', color='tab:orange', ms=7, zorder=2)
        ax.annotate(f'/{v}/', (f2, f1), xytext=(10, 8), textcoords='offset points', fontsize=13, color='tab:red')
    mine.append(mine[0])                                   # close my triangle
    ax.plot([p[0] for p in mine], [p[1] for p in mine], color='tab:red', lw=1.5, label='my vowels (LPC order 16)')
    ax.plot([], [], 'x-', color='tab:orange', label='same vowel, LPC order 12')  # legend entries only
    ax.errorbar([], [], xerr=[], fmt='o', mfc='white', mew=2, color='tab:red', capsize=4,
                label='possible harmonic fit / uncertain: bar = ±F0/2')
    ax.invert_xaxis()                                      # vowel chart: high F2 (front) on the left
    ax.invert_yaxis()                                      # low F1 (close) at the top
    ax.set_xlabel('F2 (Hz)')
    ax.set_ylabel('F1 (Hz)')
    ax.set_title('F1-F2 vowel chart (front vowels left, close vowels top)')
    ax.grid(alpha=0.3)
    ax.legend(loc='lower left', fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG2_PATH, dpi=150)
    plt.close(fig)


def pulse_train(f0, n):
    """n samples of zeros with a 1 at every glottal pulse: pulse k at sample round(k * SR / f0).
    Rounding each pulse (not the period) keeps the mean F0 exact even if SR / f0 is not a whole number."""
    e = np.zeros(n)
    e[np.round(np.arange(0, n * f0 / SR) * SR / f0).astype(int)] = 1.0  # pulse times in samples
    return e


def synthesize(a, excitation):
    """Source-filter synthesis: excitation -> all-pole filter 1/A(z), then fade in/out and peak 0.5."""
    y = lfilter([1.0], a, excitation)                      # y[n] = e[n] - a1 y[n-1] - ... - ap y[n-p]
    fade = int(FADE_S * SR)                                # fade length in samples
    ramp = np.linspace(0, 1, fade)
    y[:fade] *= ramp                                       # fade in
    y[-fade:] *= ramp[::-1]                                # fade out
    return 0.5 * y / np.max(np.abs(y))                     # same peak level for every file (no clipping)


def avg_spectrum_db(x):
    """Average spectrum in dB of a whole signal: 30 ms Hamming frames, mean power (Welch), max = 0 dB."""
    f, P = welch(x, fs=SR, window='hamming', nperseg=N, noverlap=N // 2, nfft=NFFT)
    P_db = 10 * np.log10(P + 1e-20)                        # power in dB
    return f, P_db - P_db.max()                            # 0 dB at the strongest frequency


def acf_stats(x):
    """ACF of 40 ms frames (as in Part 4): median peak height, share of frames with r > 0.3, median best lag."""
    frames = frame_signal(x, PITCH_MS, HOP_MS, 'boxcar')   # 40 ms frames every 10 ms
    peaks, lags = [], []
    for fr in frames:
        fr = fr - fr.mean()
        rr = np.correlate(fr, fr, mode='full')[len(fr) - 1:]
        rr = rr / (rr[0] + 1e-12)                          # normalized ACF, as in acf_pitch
        lag = MIN_LAG + np.argmax(rr[MIN_LAG:MAX_LAG + 1])  # best lag in 27-160 samples
        peaks.append(rr[lag])                              # height of the best ACF peak
        lags.append(lag)
    peaks = np.array(peaks)
    return np.median(peaks), np.mean(peaks > 0.3), np.median(lags)


def flatness(x):
    """Spectral flatness (0-1) of the average spectrum: 1 = perfectly flat (white), near 0 = peaky."""
    _, P = welch(x, fs=SR, window='hamming', nperseg=N, noverlap=N // 2, nfft=NFFT)
    P = P[1:-1]                                            # leave out 0 Hz and 8000 Hz
    return np.exp(np.mean(np.log(P))) / np.mean(P)         # geometric mean / arithmetic mean


def plot_task3(results):
    """Fig 15: waveforms and average spectra of the original, voiced synthetic and whispered synthetic vowels."""
    fig, axes = plt.subplots(3, 2, figsize=(12, 10), gridspec_kw={'width_ratios': [1, 1.6]})
    for row, (v, r) in zip(axes, results.items()):
        s = r['syn']                                       # dict of signals: original, voiced, whisper
        t_ms = np.arange(int(0.03 * SR)) / SR * 1000       # 30 ms of time axis in ms
        mid = len(s['voiced']) // 2                        # take the 30 ms from the middle of each signal
        for off, (name, col) in zip([2, 0, -2], [('original', 'k'), ('voiced', 'tab:red'), ('whisper', 'tab:blue')]):
            x = s[name][mid:mid + len(t_ms)]
            row[0].plot(t_ms, x / np.max(np.abs(x)) * 0.9 + off, color=col, lw=0.8)  # each scaled to fit its lane
            row[0].text(30.5, off, name, color=col, fontsize=9, va='center')
        row[0].set_yticks([])
        row[0].set_xlim(0, 36)
        row[0].set_title(f'/{v}/: 30 ms of each signal (period of the pulses = {1000 / r["f0_fine"]:.2f} ms)', fontsize=10)
        for name, col, lw in [('voiced', 'tab:red', 0.9), ('whisper', 'tab:blue', 0.9)]:
            f, P = avg_spectrum_db(s[name])
            row[1].plot(f, P, color=col, lw=lw, label=f'synthetic, {"pulse train" if name == "voiced" else "white noise"} source')
        env = r['env16']                                   # order-16 envelope 1/A in dB (max 0 dB)
        row[1].plot(r['freqs'], env, 'k--', lw=1.3, label='LPC order-16 filter |1/A| (the same in both)')
        row[1].set_xlim(0, SR / 2)
        row[1].set_ylim(-70, 5)                            # 70 dB range, as in the other figures
        row[1].set_ylabel('Level (dB re max)')
        row[1].grid(alpha=0.3)
        row[1].legend(loc='upper right', fontsize=8)
        row[1].set_title(f'/{v}/: average spectrum (30 ms Hamming frames); harmonics every {r["f0_fine"]:.0f} Hz in the voiced version', fontsize=10)
    axes[-1][0].set_xlabel('Time (ms)')
    axes[-1][1].set_xlabel('Frequency (Hz)')
    fig.tight_layout()
    fig.savefig(FIG3_PATH, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------------------
# Main
# ------------------------------------------------------------------------------
lines = []                                                 # text written to part5_results.txt
results = {}                                               # everything the figures need, per vowel

lines.append('Task 1: 30 ms frame from the middle of each vowel, FFT spectrum + LPC envelopes')
for v in VOWELS:
    y = load(ROOT / 'recordings' / f'vowel_{v}.wav')       # starter load: 16 kHz, peak normalized to 1
    start, frames, energy_db, k, on = middle_frame(y)      # middle of the vowel
    frame = y[start:start + N]                             # the chosen 30 ms frame (480 samples)
    freqs, spec_db = fft_db(frame)                         # its FFT spectrum
    f0 = acf_pitch(frame, FMIN, FMAX)                      # its F0 (starter ACF), for the title
    env_db, formants = {}, {}                              # envelope and formants per order
    for p in ORDERS:
        formants[p], a = lpc_formants(frame, p)            # starter: Hamming + librosa.lpc + roots of A(z)
        env = lpc_envelope_db(a, freqs)                    # envelope of 1/A(z) in dB
        env_db[p] = env - env.max() + spec_db.max()        # normalize: envelope peak = spectrum peak
    t = (start + N / 2) / SR                               # time of the frame centre in s
    f0_fine = fine_f0(frame)                               # F0 with sub-sample precision, for the harmonic check
    harmonics = harmonic_levels(freqs, spec_db, f0_fine)   # where the harmonics are and how strong
    ref = {(p, i): formants[p][i - 1][0] for p in (12, 16) for i in (1, 2)}  # F1, F2 of the chosen frame
    f0_track, stats = harmonic_check(y, t, ref)            # neighbouring frames: does F1 / F2 move with F0?
    status = {}                                            # labels of each estimate
    for p in (12, 16):
        for i in (1, 2):
            f = formants[p][i - 1][0]                      # F1 or F2 of this order in the chosen frame
            status[(p, i)] = classify(f, f0_fine, stats[(p, i)][0], stats[(p, i)][1])
    tags = [status[(16, 1)][1], status[(16, 2)][1]]        # the figure marks order-16 F1 and F2
    a16 = lpc_formants(frame, REPORT_ORDER)[1]             # A(z) of order 16, used for the synthesis
    env16 = lpc_envelope_db(a16, freqs)                    # its envelope in dB ...
    env16 = env16 - env16.max()                            # ... with max 0 dB, for Fig 15
    results[v] = dict(freqs=freqs, spec_db=spec_db, env_db=env_db, formants=formants, f0=f0, t=t,
                      harmonics=harmonics, tags=tags, status=status, f0_fine=f0_fine,
                      a16=a16, env16=env16)

    check = stability(frames, k)                           # F0, F1, F2 every 50 ms around the frame
    lines.append(f'/{v}/: vowel from {on[0] * HOP_MS / 1000:.2f} to {(on[-1] * HOP_MS + FRAME_MS) / 1000:.2f} s, '
                 f'frame centre {t:.3f} s, energy {energy_db[k]:.1f} dB re loudest frame, F0 = {f0:.0f} Hz')
    lines.append(f'  stability (+-{CHECK_S} s, every 50 ms, LPC 16): F0 {check[:, 0].mean():.0f} +- {check[:, 0].std():.1f} Hz, '
                 f'F1 {check[:, 1].mean():.0f} +- {check[:, 1].std():.1f} Hz, F2 {check[:, 2].mean():.0f} +- {check[:, 2].std():.1f} Hz')
    for p in ORDERS:                                       # formants (frequency, bandwidth) for each order
        txt = ', '.join(f'{f:.0f} ({b:.0f})' for f, b in formants[p][:4])
        lines.append(f'  order {p:2d}: formants Hz (bandwidth Hz): {txt}')
        pf, pb = all_poles(lpc_formants(frame, p)[1])      # every pole, also those the starter drops
        txt = ', '.join(f'{f:.0f} ({b:.0f}, h{f / f0_fine:.2f})' for f, b in zip(pf, pb) if f < 4000)
        lines.append(f'           all poles below 4 kHz: Hz (bandwidth Hz, position in harmonics): {txt}')
    lines.append(f'  fine F0 (ACF + parabola) = {f0_fine:.1f} Hz; harmonics Hz (dB): '
                 + ', '.join(f'{h:.0f} ({d:.0f})' for h, d in harmonics))
    lines.append(f'  harmonic check over +-{TRACK_S} s, every {TRACK_STEP * 1000:.0f} ms: F0 {f0_track.min():.1f}-{f0_track.max():.1f} Hz '
                 f'(std {f0_track.std():.1f} Hz)')
    for (p, i), (rstd, corr, fstd, miss) in stats.items():
        f = formants[p][i - 1][0]
        lines.append(f'    order {p} F{i} = {f:.0f} Hz (bandwidth {formants[p][i - 1][1]:.0f} Hz) = {f / f0_fine:.2f} x F0; '
                     f'over frames: std {fstd:.0f} Hz, ratio std {rstd:.3f}, corr with F0 {corr:.2f}, '
                     f'not found in {miss} of {len(f0_track)} frames -> {status[(p, i)][0]}')

plot_task1(results)                                        # Fig 13

lines.append('')
lines.append(f'Task 2: F1 / F2 (LPC order {REPORT_ORDER}) vs Peterson & Barney (1952)')
for v, r in results.items():
    fm = r['formants'][REPORT_ORDER]                       # (frequency, bandwidth) list of order 16
    for i in (1, 2):
        f = fm[i - 1][0]
        w, m = TEXTBOOK['women'][v][i - 1], TEXTBOOK['men'][v][i - 1]
        lines.append(f'  /{v}/ F{i} = {f:.0f} Hz ({r["status"][(REPORT_ORDER, i)][0]}); order 12: {r["formants"][12][i - 1][0]:.0f} Hz; '
                     f'textbook women {w}, men {m} Hz; mine / women = {f / w:.2f}, mine / men = {f / m:.2f}')
f3 = np.mean([r['formants'][REPORT_ORDER][2][0] for r in results.values()])  # mean F3 over the 3 vowels
f4 = np.mean([r['formants'][REPORT_ORDER][3][0] for r in results.values()])  # mean F4 over the 3 vowels
lines.append('  vocal tract length from the mean F3 / F4 over /a/, /i/, /u/ (uniform tube, c = 350 m/s):')
lines.append('    F3 per vowel: ' + ', '.join(f'/{v}/ {r["formants"][REPORT_ORDER][2][0]:.0f}' for v, r in results.items())
             + f' Hz; mean F3 = {f3:.0f} Hz -> L = {tube_length(f3, 3):.1f} cm')
lines.append('    F4 per vowel: ' + ', '.join(f'/{v}/ {r["formants"][REPORT_ORDER][3][0]:.0f}' for v, r in results.items())
             + f' Hz; mean F4 = {f4:.0f} Hz -> L = {tube_length(f4, 4):.1f} cm')
for group in ('women', 'men'):                             # same F3 method on the textbook values
    g3 = np.mean([TEXTBOOK[group][v][2] for v in VOWELS])
    lines.append(f'    textbook {group}: mean F3 = {g3:.0f} Hz -> L = {tube_length(g3, 3):.1f} cm')

plot_task2(results)                                        # Fig 14

lines.append('')
lines.append(f'Task 3: synthesis with the order-{REPORT_ORDER} filter, {SYN_S} s per vowel')
SYNTH_DIR.mkdir(exist_ok=True)                             # folder for the .wav files
rng = np.random.default_rng(SEED)                          # random numbers for the white noise
n_syn = int(SYN_S * SR)                                    # samples per synthetic vowel
for v, r in results.items():
    a = r['a16']                                           # A(z) of the chosen frame, order 16
    voiced = synthesize(a, pulse_train(r['f0_fine'], n_syn))   # source = glottal pulses at my F0
    whisper = synthesize(a, rng.standard_normal(n_syn))    # source = white noise (no vocal fold vibration)
    whisper *= np.sqrt(np.mean(voiced ** 2) / np.mean(whisper ** 2))  # same power (RMS) as the voiced version
    whisper *= min(1.0, 0.99 / np.max(np.abs(whisper)))    # but never above full scale
    sf.write(SYNTH_DIR / f'synth_{v}_voiced.wav', voiced, SR, subtype='PCM_16')    # 16 kHz, 16-bit, like the recordings
    sf.write(SYNTH_DIR / f'synth_{v}_whisper.wav', whisper, SR, subtype='PCM_16')
    y = load(ROOT / 'recordings' / f'vowel_{v}.wav')       # 1 s of the real vowel around the chosen frame
    c = int(r['t'] * SR)                                   # centre of the chosen frame in samples
    original = y[c - n_syn // 2:c + n_syn // 2]
    r['syn'] = dict(original=original, voiced=voiced, whisper=whisper)
    lines.append(f'  /{v}/: F0 used = {r["f0_fine"]:.1f} Hz (pulse every {SR / r["f0_fine"]:.2f} samples); '
                 f'original segment {(c - n_syn // 2) / SR:.3f}-{(c + n_syn // 2) / SR:.3f} s')

    # Check 1: the .wav files as written (rate, channels, format, clipping)
    for name in ('voiced', 'whisper'):
        path = SYNTH_DIR / f'synth_{v}_{name}.wav'
        info = sf.info(path)                               # header of the file
        x, _ = sf.read(path)                               # samples as written (16-bit)
        full = np.sum(np.abs(x) >= 32767 / 32768)          # samples at full scale = clipped
        lines.append(f'    file {path.name}: {info.samplerate} Hz, {info.channels} channel, {info.subtype}, '
                     f'{len(x) / SR:.2f} s, peak {np.max(np.abs(x)):.3f}, samples at full scale {full}')
        r['syn'][name + '_file'] = x

    # Check 2: inverse filter with the same A(z): this gives back the source of each file.
    # If both files were made with the same filter, both residuals are clean: pulses for the voiced one, white noise for the other.
    fade = int(FADE_S * SR)
    res_v = lfilter(a, [1.0], r['syn']['voiced_file'])[fade:-fade]   # source of the voiced file (fades cut off)
    res_w = lfilter(a, [1.0], r['syn']['whisper_file'])[fade:-fade]  # source of the whispered file
    pulses = np.where(res_v > 0.5 * res_v.max())[0]        # positions of the recovered pulses
    f0_back = SR / np.mean(np.diff(pulses))                # F0 from the mean pulse spacing
    lines.append(f'    inverse filter, voiced: {len(pulses)} pulses, mean spacing {np.mean(np.diff(pulses)):.2f} samples '
                 f'-> F0 {f0_back:.1f} Hz (intended {r["f0_fine"]:.1f} Hz); spacing only {sorted(int(d) for d in set(np.diff(pulses)))} samples')
    m, share, lag = acf_stats(res_w)
    lines.append(f'    inverse filter, whisper: flatness {flatness(res_w):.2f} (1 = white), ACF peak median {m:.2f}, '
                 f'r > 0.3 in {100 * share:.0f} % of frames -> the source is aperiodic')

    # Check 3: periodicity and formants of each signal (ACF as in Part 4, LPC re-analysis of the middle 30 ms)
    for name, x in [('original', original), ('voiced', voiced), ('whisper', whisper)]:
        m, share, lag = acf_stats(x)
        mid = len(x) // 2
        fm, _ = lpc_formants(x[mid - N // 2:mid + N // 2], REPORT_ORDER)  # re-analyse the middle 30 ms
        lines.append(f'    {name:8s}: ACF peak median {m:.2f}, r > 0.3 in {100 * share:.0f} % '
                     f'of 40 ms frames, median best lag {lag:.0f} samples ({SR / lag:.0f} Hz); LPC-16 re-analysis F1-F3: '
                     + ', '.join(f'{f:.0f} ({b:.0f})' for f, b in fm[:3]))
    bw = {f'{f:.0f} Hz': f'B = {b:.0f} Hz, rings about {1000 / (np.pi * b):.1f} ms'
          for f, b in r['formants'][REPORT_ORDER][:2]}     # ringing time 1 / (pi B) of the F1 / F2 poles
    lines.append(f'    filter F1 / F2 poles: {bw}')

TIMES_PATH.write_text(json.dumps({v: r['t'] for v, r in results.items()}, indent=1), encoding='utf-8')  # for listen_synth.py

plot_task3(results)                                        # Fig 15

OUT_TXT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
