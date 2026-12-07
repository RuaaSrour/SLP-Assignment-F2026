# Starter code from SLP_Assignment_F2026.pdf, section 3 (copied as-is).
# Shared by all parts: import from here, don't change without telling your partner.
import numpy as np
import librosa, librosa.display
import matplotlib.pyplot as plt
from scipy.signal import get_window, freqz

SR = 16000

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
