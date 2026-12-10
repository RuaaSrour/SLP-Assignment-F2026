# Reflection (one page)

## Where did my estimates disagree with the reference tool, and what caused it?

(Written at the end from the notes below.)

## What would I change with more time?

(Written at the end from the notes below.)

---

## Notes collected while working (to be turned into the text above)

### Part 1
- First run (ZCR threshold 0.15) failed on my voice: every vowel was labelled "frication". My vowels have ZCR 0.15-0.26 (F0 about 195 Hz and strong energy at 2-5 kHz), so the threshold had to be raised to 0.30, between my vowels and my fricatives (/s/ 0.62, /ʃ/ 0.50). A fixed ZCR threshold depends on the speaker.
- With 0.30, sip and ship are correct, but bat, bad and bed come out as one long "vowel": my /b/ is prevoiced (weak periodic voicing, about 100-150 ms, below 500 Hz, before the burst), so the closure is not silent and energy cannot find it. The rule assumes a silent closure.
- Final /p/, /t/, /d/ showed no release burst in two takes, even when released on purpose: the level above 2 kHz only fades smoothly, with no transient. Cause: the default Windows input of the laptop microphone applies noise suppression. In 1 s of room noise 74% of its samples were exactly zero (gating), while the same microphone through WASAPI seemed to give natural noise. The third take, through WASAPI, did show final bursts, but a longer test on 07/12 corrected this: shared WASAPI also drops to -93 to -110 dB in quiet moments (still suppressed), while exclusive mode never fell below about -76 dB. So the suppression is a likely cause of the missing bursts, not a proven one (I may also have released the stops more clearly in the third take), and weak levels in words.wav may be too low. Lesson: check the recording chain before analysing; "clean" processed audio can delete exactly the weak cues (bursts, aspiration) we want to measure.
- My first hand-marking (mark_boundaries.py): sip, ship and pat were right. In bad and bed I labelled the prevoicing (the weak periodic wave before the release) as "burst", and in bat I put the burst and the vowel onset in one click and called the fading voicing after the vowel "vowel". Checking the level above 3 kHz showed the real /b/ release: a jump of about 10-15 dB lasting only about 8 ms (bat 4217 ms, bad 7272 ms, bed 9012 ms). Lesson: a burst is a short, sharp, broadband event; a slow, regular low wave is voicing, not a burst.
- Automatic boundaries vs my final boundaries: with the ZCR threshold at 0.30 the automatic rule found /s/ and /ʃ/ within about 10-25 ms of my marks, but it labelled each of bat, bad and bed as one long "vowel" (the voiced closure and the 8 ms burst were missed) and it never found the weak final releases of sip, ship and bed. Energy + ZCR works for fricative vs vowel, but not for voiced closures or short bursts; a detector of sudden high-frequency rises would be needed.
- Expected weak points of the energy/ZCR rule: weak final bursts are labelled as silence, the voicing bar in the /d/ closure can be labelled as vowel, and the aspiration after /p/ is one "burst" segment unless split by hand.
- Boundaries are only accurate to about 5 ms (5 ms hop, 10 ms frames).

### Part 4
- Task 1: the starter range 70-400 Hz cannot follow my question onset (about 510 Hz), so I used 100-600 Hz. At the start of the question (3.45 s) the ACF jumps to 571-593 Hz instead of about 390 Hz (ratio about 1.5, not an octave), at or near the shortest allowed lag (27 samples = 593 Hz); and at 1.3 s the AMDF picks a null near 120 Hz (3 periods of about 360 Hz). Both happen where F0 changes fast inside the 40 ms frame, so the periods in the frame are not equal and the true peak / null is weakened. The exact cause of these values is not certain; a guess is a strong short-lag ACF peak from the vocal-tract ringing (formants).
- Room sounds in the pauses (a faint hum at about 60 Hz and a whistle at about 795 Hz, about -70 dBFS) are periodic, so ACF and AMDF call them voiced unless an energy gate is used; librosa.pyin also labels some of them voiced. This will count as voicing errors in Task 3.
- Task 2: the 5-frame median removes single wrong frames but not the run of 5 wrong ACF frames at the start of the question (3.42-3.46 s). A median filter only helps when errors are rare and short; this error would need a better tracker (e.g. a continuity rule or a lower-pass filter before the ACF), not more smoothing.
- Task 3: the reference is not perfect. pyin labels weak periodic room sounds as voiced (52 frames, incl. a whistle in the pause that it tracks at about 385 Hz) and drops loud frames with fast pitch change (end of *car*), where the narrowband spectrogram shows harmonics. So "voicing errors" against pyin mix my errors and pyin's; with more time I would check them against hand labels or Praat.
- Errors of my trackers: ACF 571-593 Hz at the question start (ratio about 1.5, not an octave) and one frame at 3.53 s (ratio 0.66), AMDF 122 Hz at 1.29-1.30 s (one third). Without gross errors both are within about 3-4 Hz of pyin, close to the lag step of whole-sample lags; parabolic interpolation of the peak / null would reduce that.
- Lag bounds: my first version used the starter rule int(SR / fmax), which gave lag 26 = 615 Hz, above my stated 600 Hz maximum. Fixed with min lag = ceil(SR / FMAX) = 27 and max lag = floor(SR / FMIN) = 160, both included in the search. Lesson: a range in Hz must be converted to whole-sample lags with care at both ends.
- Task 4: the intonation difference is clear only in the last word; mean F0 hardly differs (247 vs 254 Hz). The known ACF error at the start of the question had to be left out by hand (ERROR_SPANS); a tracker with a continuity rule would not need that. The rise in the question looks like steps (296, 340 Hz) because of whole-sample lags and the median filter.
- Task 5: the AMDF breaks down first (157 → 92 → 12 FOUND frames inside speech at clean / 10 / 0 dB) because noise fills its nulls, while the ACF peak only gets lower and keeps its position. The ACF MAE falls with noise (7.1 → 4.7 Hz) only because weak frames are dropped: an error measure must always be read with the number of frames it is based on. One noise realisation (seed 0) was used; with more time I would average several seeds and also test the median-smoothed tracks.
