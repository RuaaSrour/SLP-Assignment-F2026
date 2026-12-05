"""
Part 1 - Speech sounds and phonetic annotation of words.wav (sip, ship, bat, pat, bad, bed)

Task 1: plot the waveform, mark the boundaries of each word and, inside it, of each
        segment (consonant closure, burst, frication, vowel).
It also measures the values used in the Task 2 table (durations in ms, levels in dB,
zero crossings per second, F0 in Hz) and saves them to part1/part1_measurements.txt.

How to use
  1. Record recordings/words.wav (python part1/record_words.py).
  2. Mark the boundaries with the mouse: python part1/mark_boundaries.py
     (writes part1/boundaries.txt, which you can also edit by hand).
  3. Run python part1/part1_words.py. If boundaries.txt exists it uses YOUR boundaries,
     otherwise it uses automatic suggestions (energy + zero-crossing rate).
"""
from pathlib import Path                          # builds file paths that work on any computer
import numpy as np                                # arrays and maths
import librosa                                    # reads audio files (starter code)
import matplotlib.pyplot as plt                   # plotting
from matplotlib.patches import Patch              # coloured squares for the figure legend
from matplotlib.ticker import MultipleLocator     # puts a tick mark every fixed number of ms
from scipy.signal import get_window               # window functions such as Hamming (starter code)

# ------------------------------------------------------------------------------
# Settings
# ------------------------------------------------------------------------------
SR = 16000                                        # sampling rate in Hz (starter code)
ROOT = Path(__file__).resolve().parent.parent     # project folder (the folder above part1/)
WAV_PATH = ROOT / 'recordings' / 'words.wav'      # the recording analysed here
FIG_DIR = ROOT / 'figures'                        # folder where the figures are saved
FIG_DIR.mkdir(exist_ok=True)                      # create figures/ if it does not exist yet
OUT_TXT = ROOT / 'part1' / 'part1_measurements.txt'   # file where the measurements are saved
WORDS = ['sip', 'ship', 'bat', 'pat', 'bad', 'bed']  # the words, in the order they were recorded

FRAME_MS = 10      # frame length in ms: short, because a burst lasts only about 5-20 ms
HOP_MS = 5         # hop in ms: a new frame every 5 ms, so boundaries are accurate to about 5 ms
WORD_DB = -35      # a frame louder than this (dB below the loudest frame of the file) is speech
MIN_GAP_MS = 250   # a silence shorter than this is a stop closure inside a word, not a pause
MIN_WORD_MS = 100  # a loud region shorter than this is a click, not a word
SIL_DB = -30       # inside a word: a frame quieter than this (dB below the word's loudest frame) is a closure
ZCR_NOISE = 0.30   # inside a word: ZCR above this = noise. Set from my voice: vowels 0.15-0.26, /s/ and /sh/ 0.5-0.6
MIN_RUN_MS = 15    # a run of equal labels shorter than this is a glitch and is merged with the previous run
FRIC_MS = 100      # noise longer than this is frication; shorter noise is a burst (+ aspiration)
CLOSURE_STAR_MS = 50  # length drawn for a word-initial closure, whose start cannot be seen

BOUND_PATH = ROOT / 'part1' / 'boundaries.txt'   # my hand-marked boundaries (made by mark_boundaries.py)

COLORS = {'frication': '#e4572e', 'burst': '#7b2cbf', 'aspiration': '#f2a541',  # one colour per segment type
          'vowel': '#29a35a', 'closure': '#9e9e9e', 'closure*': '#9e9e9e'}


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
# Step 1: find the words (loud regions separated by long pauses)
# ------------------------------------------------------------------------------
def energy_db(x):
    ste, zcr = short_time_features(frame_signal(x, FRAME_MS, HOP_MS))  # energy and ZCR of 10 ms frames
    db = 10 * np.log10(ste / ste.max() + 1e-12)                         # energy in dB (0 dB = loudest frame)
    return db, zcr


def find_words(y):
    db, _ = energy_db(y)                              # energy in dB of every frame of the whole file
    speech = db > WORD_DB                             # True for frames that are loud enough to be speech
    regions = []                                      # will hold [start_s, end_s] of each loud region
    start = None                                      # start of the region we are in (None = in a pause)
    for i in range(len(speech)):                      # go through the frames one by one
        t = i * HOP_MS / 1000                         # start time of frame i in seconds
        if speech[i] and start is None:               # pause -> speech: a region begins
            start = t                                 # remember where it begins
        elif not speech[i] and start is not None:     # speech -> pause: the region ends
            regions.append([start, t])                # save the region
            start = None                              # we are in a pause again
    if start is not None:                             # the file ended while still inside a region
        regions.append([start, len(speech) * HOP_MS / 1000])  # close the region at the end of the file
    words = []                                        # regions after joining short gaps
    for r in regions:                                 # look at each region in time order
        if words and r[0] - words[-1][1] < MIN_GAP_MS / 1000:  # short gap: a stop closure inside a word
            words[-1][1] = r[1]                       # join this region to the previous one
        else:                                         # long gap: a pause between words
            words.append(r)                           # a new word starts here
    return [w for w in words if w[1] - w[0] > MIN_WORD_MS / 1000]  # drop very short clicks


# ------------------------------------------------------------------------------
# Step 2: inside one word, label every frame and group the labels into segments
#   quiet                -> closure  (lips or tongue block the air: no sound)
#   loud, high ZCR       -> noise    (turbulence: frication, or burst + aspiration)
#   loud, low ZCR        -> vowel    (periodic glottal pulses)
# ------------------------------------------------------------------------------
def suggest_segments(y, w_start, w_end):
    a = max(0, int((w_start - 0.03) * SR))            # first sample: 30 ms before the word (so no burst is cut)
    b = min(len(y), int((w_end + 0.03) * SR))         # last sample: 30 ms after the word
    db, zcr = energy_db(y[a:b])                       # energy (dB re the word's loudest frame) and ZCR per frame
    runs = []                                         # runs of equal labels: [label, start_s, end_s]
    for i in range(len(db)):                          # go through the frames of the word
        if db[i] < SIL_DB:                            # very quiet frame
            lab = 'closure'
        elif zcr[i] > ZCR_NOISE:                      # loud and many sign changes
            lab = 'noise'
        else:                                         # loud and few sign changes
            lab = 'vowel'
        centre = a / SR + (i * HOP_MS + FRAME_MS / 2) / 1000   # time of the frame centre in seconds
        t0, t1 = centre - HOP_MS / 2000, centre + HOP_MS / 2000  # the 5 ms this frame stands for
        if runs and runs[-1][0] == lab:               # same label as the previous frame
            runs[-1][2] = t1                          # extend the current run
        else:                                         # label changed
            runs.append([lab, t0, t1])                # start a new run
    clean = []                                        # runs after removing glitches
    for lab, t0, t1 in runs:                          # look at each run in time order
        short = (t1 - t0) * 1000 < MIN_RUN_MS         # is the run too short to be a real segment?
        burst = lab == 'noise' and clean and clean[-1][0] == 'closure'  # short noise after a closure = a burst: keep it
        if clean and short and not burst:             # a glitch
            clean[-1][2] = t1                         # add it to the previous run
        elif clean and clean[-1][0] == lab:           # same label as the previous run (after a merge)
            clean[-1][2] = t1                         # join them
        else:                                         # a real new segment
            clean.append([lab, t0, t1])               # keep it
    while clean and clean[0][0] == 'closure':         # silence at the start is the pause, not the word
        clean.pop(0)                                  # remove it
    while clean and clean[-1][0] == 'closure':        # silence at the end is the pause, not the word
        clean.pop()                                   # remove it
    for seg in clean:                                 # give every noise run its phonetic name
        if seg[0] == 'noise':                         # noise run
            seg[0] = 'frication' if (seg[2] - seg[1]) * 1000 > FRIC_MS else 'burst'  # long = fricative, short = burst
    if clean and clean[0][0] == 'burst':              # the word starts with a stop (b or p)
        b0 = clean[0][1]                              # time of the burst
        clean.insert(0, ['closure*', b0 - CLOSURE_STAR_MS / 1000, b0])  # silent initial closure, start not visible
    return [(lab, round(t0, 3), round(t1, 3)) for lab, t0, t1 in clean]  # times rounded to 1 ms


def read_boundaries(path):
    segments = {}                                     # word -> list of (name, start_s, end_s)
    for line in path.read_text(encoding='utf-8').splitlines():  # go through the file line by line
        parts = line.split()                          # e.g. ['bat', 'burst', '4180', '4192']
        if not parts or parts[0].startswith('#'):     # empty line or comment line
            continue                                  # skip it
        word, name = parts[0], parts[1]               # which word, which segment
        start, end = float(parts[2]) / 1000, float(parts[3]) / 1000  # ms -> seconds
        segments.setdefault(word, []).append((name, start, end))  # add it to the list of this word
    return segments


# ------------------------------------------------------------------------------
# Measurements for the table (Task 2)
# ------------------------------------------------------------------------------
def measure(y, segments):
    lines = ['segment     start(ms)  dur(ms)  level(dB)  zero crossings/s']  # table header
    for word in WORDS:                                # one block per word
        segs = segments[word]                         # the segments of this word
        lines.append(f'--- {word}')                   # word name
        for lab, t0, t1 in segs:                      # every segment of the word
            x = y[int(t0 * SR):int(t1 * SR)]          # the samples of this segment
            dur = (t1 - t0) * 1000                    # duration in ms
            level = 10 * np.log10(np.mean(x ** 2) + 1e-12)        # mean power in dB (0 dB = a constant signal at the file peak)
            zc = np.sum(np.diff(np.sign(x)) != 0) / (t1 - t0)     # number of sign changes per second
            line = f'{lab:<11} {t0 * 1000:8.0f} {dur:8.0f} {level:10.1f} {zc:12.0f}'  # one row of numbers
            if lab == 'vowel':                        # for a vowel also measure the pitch period
                mid = int((t0 + t1) / 2 * SR)         # sample in the middle of the vowel
                f0 = acf_pitch(y[mid - 320:mid + 320])  # F0 of a 40 ms frame (640 samples) there
                if f0 > 0:                            # a period was found
                    line += f'   F0 = {f0:.0f} Hz, T0 = {1000 / f0:.1f} ms'  # T0 = 1/F0, in ms
            lines.append(line)                        # add the row
        bursts = [s for s in segs if s[0] == 'burst']  # all bursts of the word
        vowels = [s for s in segs if s[0] == 'vowel']  # all vowels of the word
        if bursts and vowels and bursts[0][1] < vowels[0][1]:  # the word starts with a stop
            vot = (vowels[0][1] - bursts[0][1]) * 1000  # delay from burst to start of voicing, in ms
            lines.append(f'  burst-to-voicing delay (VOT) = {vot:.0f} ms')  # key cue for /b/ vs /p/
    return '\n'.join(lines)                           # one text with all rows


# ------------------------------------------------------------------------------
# Figures
# ------------------------------------------------------------------------------
def shade(ax, lab, xs, xe, y_text):
    hatch = '//' if lab == 'closure*' else None       # hatching = start of this closure is not visible
    ax.axvspan(xs, xe, facecolor=COLORS[lab], alpha=0.25, hatch=hatch, edgecolor=COLORS[lab])  # coloured box
    ax.axvline(xs, color=COLORS[lab], lw=0.8)         # thin line at the segment start (the boundary)
    if y_text is not None:                            # in the zoomed plots also write the name
        ax.text((xs + xe) / 2, y_text, lab, ha='center', fontsize=7, color=COLORS[lab])


def plot_full(y, segments, out):
    t_ms = np.arange(len(y)) / SR * 1000              # time of every sample in ms
    fig, ax = plt.subplots(figsize=(14, 4))           # one wide plot
    ax.plot(t_ms, y, lw=0.4, color='k')               # the waveform
    for word in WORDS:                                # mark every word
        segs = segments[word]                         # its segments
        s, e = segs[0][1] * 1000, segs[-1][2] * 1000  # word start and end in ms
        ax.axvline(s, color='tab:blue', lw=1.2)       # word start: solid blue line
        ax.axvline(e, color='tab:blue', lw=1.2, ls='--')  # word end: dashed blue line
        ax.text((s + e) / 2, 1.25, word, ha='center', fontsize=11, fontweight='bold')  # word name above
        for lab, ss, se in segs:                      # every segment inside the word
            shade(ax, lab, ss * 1000, se * 1000, None)  # coloured box (no text: too narrow here)
    used = sorted({lab for w in WORDS for lab, _, _ in segments[w]})  # segment types that appear
    ax.legend(handles=[Patch(facecolor=COLORS[k], alpha=0.4, hatch='//' if k == 'closure*' else None, label=k)
                       for k in used], loc='lower right', fontsize=8, ncol=len(used))  # legend of colours
    ax.set_ylim(-1.55, 1.45)                          # room for the word names (top) and the legend (bottom)
    ax.set_xlim(0, t_ms[-1])                          # whole file
    ax.set_xlabel('Time (ms)')                        # x axis in physical units
    ax.set_ylabel('Amplitude (normalised)')           # y axis: waveform scaled to peak 1
    ax.set_title('words.wav: word boundaries (blue) and segments inside each word (coloured)')
    fig.tight_layout()                                # avoid overlapping labels
    fig.savefig(out, dpi=200)                         # save as PNG
    print('saved', out)                               # show where it was saved


def plot_words(y, segments, out):
    fig, axes = plt.subplots(2, 3, figsize=(15, 7))   # 6 small plots, one per word
    for ax, word in zip(axes.flat, WORDS):            # fill them one by one
        segs = segments[word]                         # segments of this word
        a = max(0, int((segs[0][1] - 0.05) * SR))     # first sample: 50 ms before the word
        b = min(len(y), int((segs[-1][2] + 0.05) * SR))  # last sample: 50 ms after the word
        t_ms = np.arange(a, b) / SR * 1000            # time in ms from the start of the file
        ax.plot(t_ms, y[a:b], lw=0.5, color='k')      # the waveform of this word
        for k, (lab, s, e) in enumerate(segs):        # every segment of the word (k = its number)
            y_text = 1.08 if k % 2 == 0 else -1.05    # names alternate top/bottom so narrow ones do not overlap
            shade(ax, lab, s * 1000, e * 1000, y_text)  # coloured box + name
        ax.xaxis.set_minor_locator(MultipleLocator(10))  # small tick every 10 ms
        ax.grid(which='minor', axis='x', alpha=0.15)  # faint line every 10 ms, to read boundary times
        ax.grid(which='major', axis='x', alpha=0.5)   # stronger line at every labelled tick
        ax.set_title(f'"{word}"', fontsize=12, pad=14)  # word as title
        ax.set_ylim(-1.15, 1.2)                       # same amplitude scale in all panels
        ax.set_xlabel('Time in file (ms)')            # x axis in ms (same times as in boundaries.txt)
        ax.set_ylabel('Amplitude (normalised)')       # y axis
    fig.suptitle('Segment boundaries inside each word', fontsize=13)  # title of the whole figure
    fig.tight_layout()                                # avoid overlapping labels
    fig.savefig(out, dpi=200)                         # save as PNG
    print('saved', out)                               # show where it was saved


# ------------------------------------------------------------------------------
# Main program. "if __name__ == '__main__'" means: run this part only when this file is
# started directly, not when mark_boundaries.py borrows its functions with "import".
# ------------------------------------------------------------------------------
if __name__ == '__main__':
    if not WAV_PATH.exists():                         # stop with a clear message if not recorded yet
        raise SystemExit(f'{WAV_PATH} not found: record it first with part1/record_words.py')
    y = load(WAV_PATH)                                # read and normalise words.wav

    if BOUND_PATH.exists():                           # I marked the boundaries by hand
        segments = read_boundaries(BOUND_PATH)        # use my boundaries
        print('using my boundaries from', BOUND_PATH)  # say which ones are used
    else:                                             # not marked yet: let the computer suggest boundaries
        words = find_words(y)                         # [start, end] of each word in seconds
        print(f'found {len(words)} words (expected {len(WORDS)})')  # should be 6
        if len(words) != len(WORDS):                  # wrong number: the thresholds need changing
            raise SystemExit('Change WORD_DB or MIN_GAP_MS, or record again with longer pauses.')
        segments = {w: suggest_segments(y, s, e) for w, (s, e) in zip(WORDS, words)}  # segments of every word
        print('using AUTOMATIC boundaries (run mark_boundaries.py to mark your own)')

    text = measure(y, segments)                       # durations, levels, zero crossings, F0, VOT
    print('\n' + text)                                # show the measurements
    OUT_TXT.write_text(text, encoding='utf-8')        # and save them for the table
    plot_full(y, segments, FIG_DIR / 'fig1_part1_waveform.png')   # Figure 1: the whole file
    plot_words(y, segments, FIG_DIR / 'fig2_part1_words.png')     # Figure 2: one zoomed panel per word
    plt.show()                                        # show both figures on screen
