"""
Part 1 helper - mark the segment boundaries of words.wav with the mouse.

For each word a window opens and the word is played once. Click the boundaries
IN ORDER from left to right (the window title says which ones), then press Enter.
    left click = add a boundary    right click = undo the last click    Enter = done
If the final burst of a word is not visible, click one boundary less (end of the closure).
The result is saved to part1/boundaries.txt (one line per segment, times in ms);
you can also open that file and change a number by hand.
Then run: python part1/part1_words.py
"""
import numpy as np                                # arrays and maths
import matplotlib.pyplot as plt                   # plotting and mouse clicks (ginput)
from matplotlib.ticker import MultipleLocator     # puts a tick mark every fixed number of ms
import sounddevice as sd                          # plays the word through the speakers
from part1_words import SR, WORDS, ROOT, WAV_PATH, CLOSURE_STAR_MS, load, find_words  # borrowed from part1_words.py

OUT = ROOT / 'part1' / 'boundaries.txt'          # where the boundaries are saved
ORDER = {                                         # segments of each word, in time order
    'sip':  ['frication', 'vowel', 'closure', 'burst'],             # s-i-p
    'ship': ['frication', 'vowel', 'closure', 'burst'],             # sh-i-p
    'bat':  ['closure', 'burst', 'vowel', 'closure', 'burst'],      # b (closure with prevoicing, burst) - a - t
    'pat':  ['burst', 'aspiration', 'vowel', 'closure', 'burst'],   # p (silent closure: start not visible) - a - t
    'bad':  ['closure', 'burst', 'vowel', 'closure', 'burst'],      # b - a - d
    'bed':  ['closure', 'burst', 'vowel', 'closure', 'burst'],      # b - e - d
}

y = load(WAV_PATH)                                # read and normalise words.wav (starter code)
words = find_words(y)                             # [start, end] of each word in seconds (automatic)
lines = ['# word  segment     start_ms end_ms   (made with mark_boundaries.py; numbers can be edited)']

for word, (w0, w1) in zip(WORDS, words):          # one word at a time
    names = ORDER[word]                           # the segments to mark in this word
    a = max(0, int((w0 - 0.1) * SR))              # first sample shown: 100 ms before the word
    b = min(len(y), int((w1 + 0.1) * SR))         # last sample shown: 100 ms after the word
    t_ms = np.arange(a, b) / SR * 1000            # time of every sample in ms from the file start
    while True:                                   # repeat until the number of clicks is right
        fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(16, 8))  # two plots, same time axis
        ax1.plot(t_ms, y[a:b], lw=0.5, color='k')  # top: the waveform at normal size
        ax2.plot(t_ms, y[a:b], lw=0.5, color='k')  # bottom: the same waveform...
        ax2.set_ylim(-0.1, 0.1)                   # ...magnified 10 times, to see weak bursts and voicing
        for ax in (ax1, ax2):                     # in both plots
            ax.xaxis.set_minor_locator(MultipleLocator(10))   # small tick every 10 ms
            ax.grid(which='both', axis='x', alpha=0.3)        # vertical grid lines to read times
        ax1.set_title(f'"{word}": click {len(names) + 1} boundaries, left to right: start of '
                      + ', start of '.join(names) + ', end of the last ' + names[-1] + '. Then press Enter.\n'
                      '(left click = add, right click = undo; final burst not visible -> click one less)',
                      fontsize=10)                # instructions in the window
        ax2.set_xlabel('Time in file (ms)')       # x axis in ms
        ax1.set_ylabel('Amplitude')               # top y axis
        ax2.set_ylabel('Amplitude x10')           # bottom y axis (magnified)
        sd.play(y[a:b], SR)                       # play the word once
        clicks = plt.ginput(n=-1, timeout=0)      # wait for clicks until Enter; each click = (x, y)
        plt.close(fig)                            # close the window
        times = sorted(x for x, _ in clicks)      # keep only the times (x) of the clicks, left to right
        if len(times) == len(names) + 1:          # all boundaries were clicked
            used = names                          # all segments
            break                                 # this word is done
        if len(times) == len(names):              # one click less: the final burst was not visible
            used = names[:-1]                     # all segments except the final burst
            print(f'{word}: final burst not marked (not visible)')  # remember to say so in the caption
            break                                 # this word is done
        print(f'{word}: {len(times)} clicks, expected {len(names) + 1} (or {len(names)}). Try again.')
    if used[0] == 'burst':                        # word starts with a stop whose closure is silent (pat)
        lines.append(f'{word:<5} {"closure*":<11} {times[0] - CLOSURE_STAR_MS:6.0f} {times[0]:6.0f}')  # last 50 ms before the burst
    for name, start, end in zip(used, times[:-1], times[1:]):  # each segment goes from one click to the next
        lines.append(f'{word:<5} {name:<11} {start:6.0f} {end:6.0f}')  # one line: word, segment, start, end (ms)
    print(f'{word}: done')                        # progress message

OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')  # save all lines to boundaries.txt
print('saved', OUT, '- now run: python part1/part1_words.py')  # next step
