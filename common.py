# Starter code from SLP_Assignment_F2026.pdf, section 3 (functions copied as-is) + shared constants.
# Shared by all parts: import from here, don't change without telling your partner.
import numpy as np
import librosa, librosa.display
import matplotlib.pyplot as plt
from scipy.signal import get_window, freqz

# ---- Shared constants (added by the team, not part of the PDF starter code) ----
# Paths are relative: run every script from the project folder.
SR = 16000                                # sampling rate in Hz (from the starter code)
DB_RANGE = 70                             # dynamic range of every spectrogram in dB (PDF hint: same range to compare)
FRAME_MS = 25                             # frame length in ms for energy / ZCR (Part 2)
HOP_MS = 10                               # hop in ms between frames (Parts 2 and 4)
PITCH_FRAME_MS = 40                       # frame length in ms for pitch tracking (Part 4)
REC_DIR = "recordings/"                   # folder of the five recordings
OUT_DIR = "outputs/"                      # folder of the files exchanged between parts
F0_FILE = "outputs/f0_sentence.npy"       # F0 of sentence.wav: written by Part 4 (Rua), read by Part 3 (Aya)
VUV_FILE = "outputs/vuv_sentence.npy"     # voiced/unvoiced/silence labels: written by Part 2 (Aya), read by Part 4 (Rua)
# ---- End of shared constants ----

def load(path):
    y, _ = librosa.load(path, sr=SR)
    return y / (np.max(np.abs(y)) + 1e-12)

def frame_signal(x, frame_ms=25, hop_ms=10, window='hamming'):
    N, H = int(SR * frame_ms / 1000), int(SR * hop_ms / 1000)
    n = 1 + (len(x) - N) // H
    w = get_window(window, N)
    return np.stack([x[i * H:i * H + N] * w for i in range(n)])

def short_time_features(frames):
    ste = np.sum(frames ** 2, axis=1)                                   # short-time energy
    zcr = 0.5 * np.mean(np.abs(np.diff(np.sign(frames), axis=1)), axis=1) # zero-crossing rate
    return ste, zcr

def spectrogram_db(x, win_ms, hop_ms=2, nfft=1024):
    S = np.abs(librosa.stft(x, n_fft=nfft, hop_length=int(SR * hop_ms / 1000),
                            win_length=int(SR * win_ms / 1000), window='hamming'))
    return librosa.amplitude_to_db(S, ref=np.max)

def plot_spec(x, win_ms, title):
    D = spectrogram_db(x, win_ms)
    librosa.display.specshow(D, sr=SR, hop_length=int(SR * 0.002), x_axis='time',
                             y_axis='hz', cmap='magma')
    plt.ylim(0, 8000); plt.title(title); plt.colorbar(format='%+d dB')

def acf_pitch(frame, fmin=70, fmax=400, thresh=0.3):
    frame = frame - frame.mean()
    r = np.correlate(frame, frame, mode='full')[len(frame) - 1:]
    r = r / (r[0] + 1e-12)
    lo, hi = int(SR / fmax), int(SR / fmin)
    lag = lo + np.argmax(r[lo:hi])
    return SR / lag if r[lag] > thresh else 0.0     # 0 = unvoiced

def lpc_formants(frame, order=12):
    a = librosa.lpc(frame * np.hamming(len(frame)), order=order)
    roots = np.roots(a)
    roots = roots[np.imag(roots) > 0]
    freqs = np.angle(roots) * SR / (2 * np.pi)
    bws = -np.log(np.abs(roots)) * SR / np.pi
    idx = np.argsort(freqs)
    return [(f, b) for f, b in zip(freqs[idx], bws[idx]) if f > 90 and b < 400], a
