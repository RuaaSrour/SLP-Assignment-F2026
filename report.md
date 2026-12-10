# Acoustic Anatomy of a Voice

Spoken Language Processing, Fall 2026/2027. Team of two. Rua: Parts 1, 4 and 5. Aya: Parts 2, 3 and 6 (the first version of the Part 2 code was written by Rua). Report and reflection: both. All recordings are Rua's voice.

Recordings: 16 kHz, 16-bit, mono WAV, laptop microphone about 10 cm from the mouth, quiet room (files in `recordings/`). The default Windows input applied noise suppression that deleted weak sounds such as stop bursts, so `words.wav` was re-recorded through the WASAPI input. A later test showed that this shared WASAPI mode still suppresses noise in the pauses, so very weak parts of `words.wav` (closures, final releases) may be attenuated. The three vowels (each held for about 3.2 s) and `sentence.wav` were recorded in WASAPI exclusive mode and keep their natural room noise (about -75 to -80 dB).

AI assistance: Claude (Anthropic) was used to help structure and comment the code and to review the text and Rua's segment boundaries. The recordings and boundary marking are Rua's, and the final interpretation is our own.

## Part 1: Speech sounds and phonetic annotation

![Figure 1](figures/fig1_part1_waveform.png)

**Figure 1.** Waveform of `words.wav` (sip, ship, bat, pat, bad, bed). Blue lines mark word starts (solid) and ends (dashed); coloured boxes mark the segments inside each word. Notice the long noisy frication at the start of *sip* and *ship*, the large periodic vowels, and the closure followed by a short burst at the end of every word. Only *pat* has a hatched *closure\**: its initial closure is silent like the pause, so its start cannot be seen (drawn as the last 50 ms before the burst). The /b/ closures are visible because they carry voicing.

![Figure 2](figures/fig2_part1_words.png)

**Figure 2.** Zoomed waveform of each word (time in ms from the start of the file). Notice: in *bat*, *bad* and *bed* a weak periodic wave (voicing) fills the /b/ closure and the vowel starts 8 ms after the burst, while in *pat* the burst is followed by 77 ms of noisy aspiration (97 ms from burst to voicing); the /d/ closures of *bad* and *bed* keep a fading voicing bar; the vowel of *bad* (396 ms) is longer than that of *bat* (335 ms).

Boundaries were marked by hand on the waveform (clicking tool, 10 ms grid), checked by listening to each segment alone, and the /b/ releases were located from the sudden rise of the level above 3 kHz. A first automatic labelling (energy + zero-crossing rate) failed on my voice and was used only as a starting point (see reflection).

**Table 1.** Sounds in `words.wav`. Durations in ms; levels are mean power in dB relative to the file peak; zc/s = zero crossings per second; F0 from the starter autocorrelation on a 40 ms frame in the middle of the vowel.

| Sound | Manner | Place | Voiced? | Acoustic evidence in the waveform |
|---|---|---|---|---|
| /s/ (sip) | Fricative | Alveolar | No | 266 ms of dense irregular noise with no repeating pattern; most zero crossings of all segments (13 579 zc/s); weak (-35.8 dB vs -17.5 dB for the vowel). |
| /ʃ/ (ship) | Fricative | Palatal-alveolar | No | 209 ms of irregular noise, louder than /s/ (-22.4 dB) with fewer zero crossings (10 914 zc/s): its noise is lower in frequency. |
| /b/ (bat, bad, bed) | Stop | Bilabial | Yes | Closure filled with weak periodic voicing for 88-143 ms (prevoicing, about -30 dB), then a very short burst (8 ms); the vowel starts 8 ms after the burst. |
| /p/ (pat; end of sip, ship) | Stop | Bilabial | No | Initial: silent closure, 20 ms burst, 77 ms of noisy aspiration; voicing starts 97 ms after the burst. Final: closure (343-352 ms), then a weak noisy release (-47 to -51 dB). |
| /t/ (end of bat, pat) | Stop | Alveolar | No | Closure (261-287 ms) that becomes flat silence (about -42.5 dB), then a sharp noisy burst (53 ms in bat, 168 ms in pat; 5 500-8 600 zc/s). |
| /d/ (end of bad, bed) | Stop | Alveolar | Yes | Closure (319-479 ms) with a fading periodic voicing bar (about -34 dB, louder than the /t/ closures); weak burst (85 ms in bad; only 43 ms at -51.7 dB in bed). Vowel before /d/ is longer: bad 396 ms vs bat 335 ms. |
| /æ/ (bat, pat, bad) | Vowel | Front, low, unrounded | Yes | Large periodic wave (-14.4 to -16.4 dB); the same shape repeats every T0 = 4.2-4.4 ms (F0 = 225-235 Hz); longest vowel (295-396 ms). |
| /ɛ/ (bed) | Vowel | Front, mid, unrounded | Yes | Periodic, T0 = 4.1 ms (F0 = 242 Hz), 158 ms, -15.8 dB; shorter than /æ/, with a different shape inside each period. |
| /ɪ/ (sip, ship) | Vowel | Front, high, unrounded | Yes | Periodic, shortest vowel (139-145 ms), slightly weaker (-16.8 to -17.5 dB); T0 = 3.9-4.0 ms (F0 = 250-254 Hz). |

**From production to waveform.** Every pattern comes from one of three excitation sources. (1) *Periodic glottal source:* lung pressure forces the vocal folds apart and they close again, so air enters the vocal tract in puffs at F0 (about 230-250 Hz here); each puff makes the tract ring at its formants. The vowels therefore repeat the same wave shape every T0 = 1/F0 (about 4 ms), with large amplitude and few zero crossings. Tongue and jaw position change the formants, so /æ/, /ɛ/ and /ɪ/ have different shapes inside each period; the open jaw of /æ/ makes it the loudest and longest. The same source explains the voicing inside the /b/ and /d/ closures: the folds keep vibrating while the mouth is closed, but the sound must pass through the closed tract, so it is weak and contains almost only low frequencies. (2) *Turbulence noise:* for /s/ and /ʃ/ the folds stay open and air is forced through a narrow constriction, which makes it turbulent. The noise is random, so there is no repeating pattern and the sign changes constantly (high zero-crossing rate), with less energy than a vowel. The small cavity in front of the alveolar /s/ gives higher-frequency noise (more zero crossings) than the larger cavity of the palatal-alveolar /ʃ/. Aspiration after /p/ is the same noise produced at the still-open glottis. (3) *Burst after closure:* for stops the lips (/p/, /b/) or tongue tip (/t/, /d/) close the tract completely, so the waveform is silent, or carries only weak voicing; pressure builds up behind the closure and its release gives a short, sharp, broadband burst. For /b/ the folds are already vibrating at the release, so the vowel follows after 8 ms; for /p/ they are still open, so 77 ms of aspiration come first. In my recording /b/ and /p/ differ in both cues: voicing during the closure and the burst-to-voicing delay (8 vs 97 ms). The vowel before the voiced /d/ is also longer (bad vs bat). Limits: the silent initial closure of /p/ cannot be seen; coarticulation blurs boundaries by a few ms; final releases are weak; and the waveform alone cannot reliably separate /æ/ from /ɛ/, which needs the spectrum (Part 3).

## Part 4: Pitch (F0) estimation

### 4.1 Autocorrelation and AMDF trackers

![Figure 8](figures/fig8_part4_f0_tracks.png)

**Figure 8.** (a) Normalised autocorrelation and (b) AMDF of one voiced frame of `sentence.wav` (1.60 s, vowel of *bought*); the grey band is the searched lag range (27-160 samples, 100-593 Hz). Notice that the ACF peak and the AMDF null fall at the same lag, T0 = 4.75 ms (F0 = 211 Hz), and repeat at 2T0 = 9.5 ms. (c) Both F0 tracks on the narrowband spectrogram (40 ms window): notice that the points follow the lowest harmonic, the falling end of the statement (about 2.3-2.5 s) and the rising end of the question (about 4.2-4.5 s), and the few errors at the start of the question (3.42-3.46 s, ACF points at 571-593 Hz) and at 1.3 s (AMDF point near 120 Hz).

**Method.** `sentence.wav` (peak-normalised) is cut into 40 ms frames with a 10 ms hop (`frame_signal`, 797 frames). The ACF tracker follows the steps of the starter function `acf_pitch` on every frame: remove the mean, compute r(k), normalise by r(0), take the highest peak in the lag range, and call the frame voiced if that peak is above 0.3. Only the lag bounds are computed differently (see Parameters). The second estimator is the AMDF from lecture 8, D(k) = 1/N Σ|s[n] − s[n+k]|: for a periodic frame D(k) has deep nulls at k = T0, 2T0, …, so the period is the lag of the deepest null, and the frame is voiced if that null is below 40 % of the AMDF maximum.

**Parameters.** 40 ms / 10 ms: as required; at 100 Hz a 40 ms frame still holds 4 periods. Rectangular window: the ACF and AMDF formulas in lecture 8 use the raw samples; a Hamming window shrinks the peaks at the period lag; in a test against the reference of 4.3 it gave a larger error without gross errors for both methods (ACF 5.6 vs 3.9 Hz, AMDF 4.8 vs 3.7 Hz); for the AMDF it removed the 2 octave errors but missed 9 more voiced frames. F0 range 100-600 Hz instead of the starter 70-400 Hz. Lags are whole samples, so the range is turned into lags 27-160 with min lag = ceil(16000/600) = 27 and max lag = floor(16000/100) = 160, both included; every estimate then lies between 100 and 593 Hz (16000/27). The starter rule `int(SR / fmax)` would round the shortest lag down to 26, which allows 615 Hz, above the stated maximum, and its slice `r[lo:hi]` leaves out the longest lag. Reason for the range: my sentence goes from about 180 Hz (end of the statement) to about 510 Hz (start of the question), and 600 Hz is still below the 600-700 Hz limit for pitch given in lecture 8. Energy gate -35 dB: neither the ACF nor the AMDF looks at loudness, so weak periodic room sounds (a faint hum and whistle in the pauses) were called voiced; the loudest 40 ms frame that contains no speech at all is at -36.0 dB re the loudest frame (a small click just after the statement, 2.52 s; the click at the start of the recording, 0.42 s, reaches -36.3 dB), so frames below -35 dB are set to unvoiced; the margin is small (1.0 dB). Speech is located by hand on the waveform and a wideband spectrogram: statement 1.07-2.49 s and question 3.26-4.50 s, from the start of the /ʃ/ of *She* to the end of voicing in *car*. Voicing thresholds: 0.3 is the starter value; a stricter 0.5 removes some false voiced frames but misses more weak voiced ones, so it is a trade-off (counted in 4.3). For the AMDF, 0.4 lies between 0.3 (misses many voiced frames) and 0.5 (more octave errors).

**Result.** The ACF finds 199 voiced frames (F0 137-593 Hz, median 225 Hz) and the AMDF 166 (122-390 Hz, median 221 Hz). On the 166 frames voiced for both, the two estimates differ by only 0.6 Hz on average, apart from 2 octave disagreements. The AMDF is stricter: 33 frames are voiced only for the ACF, mostly where F0 changes fast (start of the question, where the ACF also makes its errors at 571-593 Hz), at the end of *car* in the statement, and at the end of the question. Both methods only use whole-sample lags, so F0 moves in steps of about F0²/16000: 3 Hz at 211 Hz, 10 Hz at 400 Hz.

### 4.2 Median smoothing

![Figure 9](figures/fig9_part4_median.png)

**Figure 9.** F0 tracks of `sentence.wav` before (grey circles) and after (red dots) a 5-frame median filter: (a) ACF, (b) AMDF. Notice that single wrong frames disappear (ACF at 3.53, 3.54, 3.91 and 4.38-4.42 s; the AMDF octave-down pair near 120 Hz at 1.29-1.30 s), while the run of five wrong ACF frames at 3.42-3.46 s (571-593 Hz) stays, and the real slow movements (fall of the statement, rise of the question) keep their shape.

**Method.** Each F0 value is replaced by the median of itself and its neighbours (`scipy.signal.medfilt`, 3 or 5 frames = 30 or 50 ms); unvoiced frames take part as 0 Hz, so the filter also removes single voiced frames inside silence and fills single unvoiced holes inside voiced stretches. The 5-frame filter is used from here on, and its ACF track is saved for Part 3 (`outputs/f0_sentence.npy`).

**Effect.** A median ignores values that are far from the others, so an isolated error is replaced by the value of its neighbours, while a mean would mix the wrong value into them. Jumps of more than 20 % between neighbouring voiced frames go from 9 to 3 for the ACF (with 3 or 5 frames) and stay at 3 for the AMDF, whose raw track was already clean. With 5 frames the filter removes errors up to 2 frames long (it needs 3 correct values out of 5): this fixes the AMDF pair at 1.29-1.30 s (122 → 364 Hz), which the 3-frame filter cannot fix. It cannot remove the 5-frame ACF error at the start of the question (571 Hz stays), because there the wrong values are the majority. The voicing decisions change little: the ACF keeps its 199 voiced frames, and the AMDF goes from 166 to 170 because 4 single unvoiced holes are filled. The cost is small: of the 42 ACF frames that change, about half move by only one lag step (a few Hz); the filter can also cut real changes that last less than about 30 ms.

### 4.3 Comparison with a reference (librosa.pyin)

![Figure 10](figures/fig10_part4_reference.png)

**Figure 10.** (a) Smoothed ACF (red) and AMDF (green) F0 against `librosa.pyin` (black). Notice that all three agree within a few Hz on most of the sentence; the clear exception is the ACF run near 571 Hz at 3.42-3.46 s (start of the question), and pyin's line at about 385 Hz in the pause (2.6-2.9 s) is room sound, not speech. (b) Voiced frames of each tool over the whole file; yellow = no speech. Notice that pyin marks some frames voiced in the no-speech parts (0-0.2 s and 2.6-2.9 s), and leaves gaps inside words (for example 2.31-2.37 s in *car*) where both of my trackers stay voiced.

**Method.** pyin is run with the same F0 range (100-600 Hz) and the same 10 ms hop, with 64 ms frames (1024 samples, so that its search reaches down to 100 Hz). pyin frame j is centred at j·10 ms and my frame i at 20 ms + i·10 ms, so pyin is shifted by 2 frames to compare the same instants. The MAE is computed on frames that both tools call voiced. "No-speech parts" are all frames whose centre lies outside the speech spans of 4.1. An *octave error* is a ratio estimate/reference above 1.8 or below 0.55; other errors above 20 % are counted separately; "MAE clean" leaves out both kinds. A *voicing error* is a frame where the tool and pyin disagree on voiced/unvoiced.

**Table 2.** Errors against pyin (pyin: 242 voiced frames, 52 of them in parts with no speech). Frames of 10 ms.

| Tracker | Frames compared | MAE (Hz) | MAE clean (Hz) | Octave errors | Other errors > 20 % | False voiced | Missed voiced (in no-speech parts) |
|---|---|---|---|---|---|---|---|
| ACF raw | 174 | 7.1 | 3.9 | 0 | 3 | 25 | 68 (52) |
| ACF median 5 | 174 | 5.2 | 3.0 | 0 | 2 | 25 | 68 (52) |
| AMDF raw | 157 | 6.7 | 3.7 | 2 | 0 | 9 | 85 (52) |
| AMDF median 5 | 157 | 3.2 | 3.2 | 0 | 0 | 13 | 85 (52) |

**Discussion.** Where all tools call a frame voiced, both trackers are close to pyin: about 3-4 Hz without gross errors, which is near the lag step of my trackers (3-10 Hz, see 4.1). Gross errors dominate the MAE: the ACF has no octave errors but 3 other gross errors: 2 frames at the start of the question at a ratio of about 1.5-1.6 (593 Hz instead of about 381 Hz), which median smoothing cannot remove, and one single frame at 3.53 s (258 instead of 393 Hz), which it removes; the AMDF has 2 octave-down errors (122 Hz instead of about 364 Hz) and smoothing removes both, giving the lowest MAE (3.2 Hz). Most voicing errors are not errors of my trackers: 52 of the "missed" frames are pyin calling weak periodic room sounds (the start of the recording and a whistle in the pause) voiced, which my energy gate removes. The 25 ACF "false voiced" frames are all inside speech (-2 to -16 dB re the loudest frame), at places where F0 moves fast: the end of *car* in the statement (2.32-2.37 s), the passage from *She* to *bought* (1.40-1.42 s), the start of the question (3.42-3.44 s) and the rising end of the question (4.33-4.42 s). The narrowband spectrogram (Figure 8c) shows harmonics at most of these places, so many are probably voiced frames that pyin drops; at 3.42-3.44 s my ACF value (571 Hz) is wrong anyway. The AMDF is stricter: it misses 33 voiced frames inside speech (85 − 52), mainly weak onsets and the fast-changing start of the question, against 16 for the ACF.

### 4.4 Statement vs. question

![Figure 11](figures/fig11_part4_intonation.png)

**Figure 11.** F0 contours (smoothed ACF) of the statement (blue) and the question (red), each drawn from its own first voiced frame; gaps are unvoiced sounds and closures. Notice that the two contours are similar until the last word, *car*: in the statement F0 falls from 262 to 182 Hz and stays low, while in the question it dips to 184 Hz and then rises to 340 Hz. The grey crosses are the known ACF error at the start of the question (3.42-3.46 s), left out of all numbers.

**Method.** The smoothed ACF track is split at the longest gap between voiced frames (the pause, 2.45-3.42 s). The final word is the last voiced stretch of each utterance (a gap of more than 30 ms starts a new stretch; the gap before it is the /k/ closure of *car*). Pitch changes are also given in semitones, 12·log2(f2/f1), because perceived pitch follows ratios, not differences in Hz (12 semitones = one octave).

**Table 3.** F0 of the two utterances (Hz; known error frames left out).

| Utterance | Mean F0 | Min-max F0 | Final word *car*: start → lowest → end | Change in *car* |
|---|---|---|---|---|
| Statement | 247 | 182-364 | 262 → 182 → 182 | −6.3 semitones (fall) |
| Question | 254 | 184-390 | 213 → 184 → 340 | +10.7 semitones from the lowest point (rise) |

**Discussion.** The mean F0 and the range are almost the same (247 vs 254 Hz, about 12-13 semitones), so the difference is not the overall pitch level but the shape at the end. Both utterances start high on *She* (364 and about 390 Hz) and then go down, but the statement ends with a fall on *car* to the lowest F0 of the utterance, the usual falling final pitch of an English statement. The question has a low point at the start of *car* and then a large rise (+10.7 semitones, close to an octave), the rising final pitch of a yes/no question; just before *car* the question is also lower than the statement (median about 211 Hz at 3.72-4.02 s vs 235 Hz at 1.82-2.12 s), which prepares the low-then-rise. In production, F0 is raised by stretching the vocal folds (more tension) and a little more subglottal pressure, and lowered by relaxing them; at the end of a statement the folds relax and the pressure falls, while at the end of the question the speaker tightens them. The steps in the question rise (296 and 340 Hz plateaus) come from the whole-sample lags and the median filter, not from the voice.

### 4.5 Stress test with white noise

![Figure 12](figures/fig12_part4_noise.png)

**Figure 12.** (a) ACF and (b) AMDF of the same voiced frame (1.60 s, F0 = 211 Hz) for the clean sentence and with white noise at 20, 10 and 0 dB SNR; dotted lines = voicing thresholds. Notice that noise lowers the ACF peak (0.87 → 0.40) but leaves it at the same lag, while it fills the AMDF null (depth 0.05 → 0.65), which then no longer passes the 0.4 test. (c) FOUND frames (solid: inside speech, voiced for the tracker and for pyin on the clean sentence) and all tracker-voiced frames inside speech (dashed), and (d) octave and other gross errors in the FOUND frames, against noise level: notice that the AMDF falls away much earlier than the ACF.

**Method.** White Gaussian noise (fixed random seed) is added to `sentence.wav` at 20, 10 and 0 dB SNR, with SNR = 10·log10(P_speech / P_noise), where P_speech is the mean power of the samples in speech frames (frames above the energy gate, 34 % of the file); the pauses are left out because they would make the SNR depend on how long I paused. Both trackers run unchanged (no smoothing, so that the estimators themselves are compared) and are scored against pyin on the clean sentence, as in 4.3. Counts use the speech spans of 4.1 (268 frames; clean pyin calls 190 of them voiced, and 52 frames outside speech, which are left out). **FOUND** = frames inside speech that are voiced for the tracker **and** for clean pyin; the F0 errors (MAE, octave and other gross errors) are computed on the FOUND frames.

**Table 4.** Effect of noise, inside speech (frames of 10 ms; clean pyin: 190 voiced frames inside speech). Tracker-voiced = all frames the tracker calls voiced inside speech = FOUND + false voiced.

| SNR | Method | Tracker-voiced in speech | FOUND | Missed (pyin voiced, tracker not) | False voiced (tracker voiced, pyin not) | Tracker-voiced outside speech | MAE (Hz) | MAE clean (Hz) | Octave errors | Other errors > 20 % |
|---|---|---|---|---|---|---|---|---|---|---|
| clean | ACF | 199 | 174 | 16 | 25 | 0 | 7.1 | 3.9 | 0 | 3 |
| clean | AMDF | 166 | 157 | 33 | 9 | 0 | 6.7 | 3.7 | 2 | 0 |
| 20 dB | ACF | 195 | 170 | 20 | 25 | 0 | 8.0 | 4.0 | 1 | 2 |
| 20 dB | AMDF | 152 | 144 | 46 | 8 | 0 | 6.7 | 3.4 | 2 | 0 |
| 10 dB | ACF | 175 | 154 | 36 | 21 | 0 | 6.3 | 3.6 | 0 | 2 |
| 10 dB | AMDF | 94 | 92 | 98 | 2 | 0 | 10.2 | 2.5 | 4 | 0 |
| 0 dB | ACF | 113 | 99 | 91 | 14 | 0 | 4.7 | 2.6 | 0 | 1 |
| 0 dB | AMDF | 12 | 12 | 178 | 0 | 0 | 42.2 | 2.1 | 2 | 0 |

**Which degrades first, and why.** The AMDF degrades first. At 10 dB its FOUND frames already drop by about 40 % (157 → 92) and it makes 4 octave errors, and at 0 dB it finds only 12 frames, 2 of them an octave off; the ACF still has 154 and 99 FOUND frames, with no octave errors. Neither tracker calls any frame outside speech voiced at any SNR. The reason is how each method treats noise. In the ACF the noise in s[n] and s[n+k] is uncorrelated for k ≠ 0, so its products average to about zero at the period lag and the noise only adds to r(0); after normalisation the peak becomes lower (about S/(S+N)) but stays at the same lag, so F0 is still right and only weak frames drop below the 0.3 threshold. In the AMDF the noise enters through |s[n] − s[n+k]|, and an absolute value never averages to zero: noise adds about the same amount at every lag, so the null at T0 fills up, becomes shallow compared with the rest of the curve, and fails the voicing test; in the few frames that remain, the nulls at T0 and 2T0 are almost equally shallow, so the deepest one can be the wrong one (octave errors). The ACF errors at all SNRs are mainly voicing misses. Its MAE even goes down with noise because only the strongest, steadiest frames stay voiced, so the MAE must be read together with the number of frames found. The energy gate does not help here: white noise lifts every pause above -35 dB, but the ACF and the AMDF still call those frames unvoiced (0 tracker-voiced frames outside speech) because noise is not periodic.

## Part 5: Source-filter model and formants

### 5.1 FFT spectrum and LPC envelope

![Figure 13](figures/fig13_part5_lpc.png)

**Figure 13.** FFT spectrum (grey) of a 30 ms frame from the middle of /a/, /i/ and /u/, with the LPC envelope of order 8 (green), 12 (orange) and 16 (red); ticks at the bottom = harmonics (multiples of F0); dotted lines = F1 and F2 from order 16, tagged "on hN?" when the estimate moves with harmonic N in the neighbouring frames and "near hN" when it only sits on it. Notice that the spectrum is a row of harmonics (the source) and the envelope follows their tops (the filter): order 8 merges F1 and F2 of /a/ and /u/ into one peak, order 12 separates them, and order 16 also shows F3 and F4 but puts very sharp peaks on single harmonics (/i/ at 271 Hz, /u/ at 796 Hz).

**Method.** Each vowel (`load` from the starter code, peak-normalised) is cut into 30 ms frames with a 10 ms hop; the vowel is the part within 20 dB of its loudest frame (about 3.3 s per vowel), and the frame in its middle is used (/a/ 3.75 s, /i/ 3.87 s, /u/ 3.94 s). The frame is stable: over ±0.25 s around it F0 changes by at most 3 Hz (standard deviation) and F1 / F2 by at most 11 / 15 Hz. The spectrum is the FFT of the frame with a Hamming window (to lower the leakage between harmonics), zero-padded to 1024 points. The LPC coefficients come from the starter `lpc_formants` (Hamming window, `librosa.lpc`, roots of A(z), poles kept if f > 90 Hz and bandwidth < 400 Hz); the envelope is |1/A(f)| in dB, computed with `freqz`. LPC gives the shape of the filter but not its gain, so each envelope is shifted so that its maximum equals the maximum of the spectrum.

**Effect of the order.** Each formant needs one pair of poles, so order p can show at most p/2 peaks; the hint "order ≈ 2 + 16 = 18" allows about 8 formants up to 8 kHz plus the source slope. With order 8 (4 pole pairs) the envelope is too smooth: F1 and F2 of /a/ become one peak at 916 Hz, F1 and F2 of /u/ one peak at 757 Hz, and the F2 region of /i/ moves to about 3000 Hz (merged with F3). Order 12 separates F1 and F2 in all three vowels, and order 16 also resolves F3 and F4 (/a/ 2978 and 3918 Hz). But my F0 is high (239–267 Hz): the spectrum has energy only at the harmonics, every 240–270 Hz, so the envelope between them is not measured, and with more poles LPC can fit a single strong harmonic instead of the formant around it.

**Which F1 / F2 estimates can be trusted.** For every estimate of orders 12 and 16 I checked (all numbers in `part5/part5_results.txt`): its bandwidth (real formants are about 50–150 Hz wide; a peak only 20 Hz wide is suspicious), its position in harmonic numbers (F / F0, with F0 refined to 0.1 Hz by a parabola through the ACF peak), the levels of the harmonics around it, and the same pole in 101 frames every 20 ms over ±1 s. In those frames F0 drifts by a few Hz; a formant is fixed by the mouth shape and should not follow this drift, while a pole sitting on harmonic N moves with it (ratio F / F0 constant, high correlation with F0).

**Table 5.** F1 and F2 of the chosen frames (Hz; bandwidth in brackets) and how far each can be trusted. h N = harmonic N.

| Vowel | | Order 12 | Order 16 | F / F0 | Neighbouring frames | Verdict |
|---|---|---|---|---|---|---|
| /a/ (F0 239) | F1 | 683 (191) | 775 (224) | 2.86 / 3.25 | does not follow F0 (corr −0.52 / 0.23) | **reliable** (between h3 and h4, which are the two strongest harmonics, 30 and 28 dB); depends on the order by about 90 Hz |
| | F2 | 1111 (214) | 1249 (297) | 4.65 / 5.23 | does not follow F0 (corr −0.48 / −0.42) | **reliable** (between harmonics, wide normal peak); depends on the order by about 140 Hz |
| /i/ (F0 267) | F1 | 275 (25) | 271 (17) | 1.03 / 1.02 | **follows F0**: ratio std 0.004, corr 0.81 | **possibly aligned with h1** (267 Hz): not a confirmed formant |
| | F2 | 2677 (234) | 2673 (67) | 10.03 / 10.01 | does not clearly follow F0 (corr 0.47 / 0.17) | **uncertain**: on h10 (2669 Hz), which stands 11–13 dB above h9 and h11 |
| /u/ (F0 267) | F1 | 319 (248) | 324 (95) | 1.20 / 1.21 | does not follow F0 (corr −0.61 / 0.41) | **reliable** (between h1 and h2; both orders agree within 5 Hz) |
| | F2 | 796 (53) | 796 (18) | 2.98 / 2.98 | **follows F0**: ratio std 0.007–0.010, corr 0.92 | **possibly aligned with h3** (800 Hz): not a confirmed formant |

**Interpretation.** Three estimates are not tied to a harmonic: F1 and F2 of /a/ and F1 of /u/ (for /a/ the exact value depends on the order, so it is known to about ±100 Hz). Two are suspected harmonic fits: F1 of /i/ and F2 of /u/ have the narrow peaks, sit at 1.02–1.03 and 2.98 times F0, and move with F0 from frame to frame, so LPC has probably modelled the strongest harmonic rather than the resonance. They are kept as they are, because the recording does not show where the true peak is: the harmonics only tell that F1 of /i/ is low and close to h1 (h1 is 23 dB above h2) and that F2 of /u/ is near h3 (h3 is 5 dB above h2 and 25 dB above h4), so each true value could be anywhere within about half a harmonic spacing (about ±130 Hz) of that harmonic. F2 of /i/ also sits on a harmonic (h10), but it does not clearly move with it and the wider order-12 pole is at the same place, so there is a formant region near 2.67 kHz whose exact frequency is uncertain by up to ±130 Hz. **Limitation:** F0 changed by only 6–8 Hz in each vowel (about 263–270 Hz), so the "follows F0" test is weak: h1 then moves by at most 8 Hz and h3 by at most 24 Hz. A decisive test would need a vowel with a slow pitch glide, or a lower voice; the 30 ms middle frames used here cannot separate the formant from the harmonic.

### 5.2 F1-F2 vowel chart

![Figure 14](figures/fig14_part5_vowel_chart.png)

**Figure 14.** F1-F2 vowel chart with inverted axes (front vowels left, close vowels top). Red: my vowels (LPC order 16); filled = not tied to a harmonic, open with a bar of ±F0/2 = possible harmonic fit or uncertain (Table 5); orange cross and line = the same vowel with order 12. Dashed: textbook averages of Peterson & Barney (1952) for women (purple) and men (grey). Notice that my three vowels form the same triangle as the textbook ones, closest to the women's values, and that my /u/ lies further back (lower F2) than both.

**Values.** I report order 16 (closest to the hint order 18, and it resolves F3 and F4); the order-12 values are given to show how much the result depends on the order. The textbook values are the averages of Peterson & Barney (1952) for American English; their /ɑ/ (*hod*) is used for my /a/.

**Table 6.** F1 and F2 (Hz) of my vowels and the textbook averages.

| Vowel | | Mine (order 16) | Order 12 | Women (P&B) | Men (P&B) | Mine / women |
|---|---|---|---|---|---|---|
| /a/ | F1 | 775 | 683 | 850 | 730 | 0.91 |
| | F2 | 1249 | 1111 | 1220 | 1090 | 1.02 |
| /i/ | F1 | 271 (possible fit on h1) | 275 | 310 | 270 | 0.88 |
| | F2 | 2673 (uncertain, on h10) | 2677 | 2790 | 2290 | 0.96 |
| /u/ | F1 | 324 | 319 | 370 | 300 | 0.87 |
| | F2 | 796 (possible fit on h3) | 796 | 950 | 870 | 0.84 |

**Comparison and theory.** The chart shows the articulation of each vowel. F1 goes up when the jaw and tongue go down: /a/ (open) has the highest F1, /i/ and /u/ (close) the lowest. F2 goes up when the tongue moves forward: /i/ (front) has the highest F2, /u/ (back, with rounded lips, which lengthen the tube and lower F2 further) the lowest. All my values are within about 15 % of the women's averages. F2 of /a/ and /i/ is within 4 % of them, and my F1 values are 9–13 % lower. F1 of /u/ (324 Hz) is that of a close vowel: an open-mid back vowel such as /ɔ/ has F1 near 600 Hz for women, so my /u/ is a real /u/ and not an /o/. Its F2 (796 Hz, possibly on h3) is lower than both textbook values, so my /u/ is more back or more rounded than the American one. Two of the six values are possible harmonic fits, so the chart is exact only for /a/ and for F1 of /u/; the bars show how far the other points may move.

**Speaker differences: vocal tract length.** A vocal tract is roughly a tube closed at the glottis and open at the lips, with resonances Fn = (2n − 1)·c / (4L) (c = 350 m/s). A longer tract therefore gives lower formants. F1 and F2 depend mostly on the vowel, so I used the higher formants and averaged them over the three vowels (the average of the corner vowels is close to the neutral tube).
- Mean F3 = 2970 Hz gives L = 14.7 cm, and mean F4 = 3975 Hz gives L = 15.4 cm.
- With the same F3 method, the textbook averages give 14.9 cm for women and 17.1 cm for men.

My tract (about 15 cm) is the length of an average adult female tract, about 2 cm shorter than an average male tract, and this is why all formants of women lie about 15 % above those of men in the chart.

Length does not explain everything. It would raise or lower all formants by the same factor, but my F1 is lower than the women's average while F2 is not. Other causes:
- **Language and articulation:** my vowels are Arabic /a i u/, while the textbook vowels are American English, and my own mouth opening differs from theirs.
- **Harmonic sampling (5.1):** with F0 at 240–270 Hz, low F1 values can only be measured on the harmonics.
- **Small sample:** one speaker and one take per vowel, compared with an average over many speakers.

### 5.3 Synthesis: pulse train and whisper

![Figure 15](figures/fig15_part5_synthesis.png)

**Figure 15.** Left: 30 ms of the real vowel (black), the synthetic vowel with a pulse-train source (red) and with a white-noise source (blue). Right: average spectra of the two synthetic vowels (each with its maximum at 0 dB) and the order-16 filter |1/A| (dashed). Notice that both sources give the same LPC spectral envelope (the same resonances), but only the pulse train gives harmonics every F0 Hz and a waveform that repeats every period. The whispered /i/ and /u/ still look like a slow, almost regular wave, although their source is random noise. This is ringing of the very narrow filter peaks at 271 Hz and 796 Hz (see below), not a periodic source.

**Method.** For each vowel the order-16 coefficients A(z) of the 30 ms frame of 5.1 define the all-pole filter 1/A(z), applied with `scipy.signal.lfilter`; the same A(z) is used for both sources of a vowel.
- **Voiced version:** the source is a train of unit pulses at my measured F0 (from the ACF of that frame with a parabola through the peak: /a/ 238.9 Hz, /i/ 266.9 Hz, /u/ 266.8 Hz), one pulse at round(k·SR/F0) so that the mean F0 is exact. The output is scaled to a peak of 0.50.
- **Whispered version:** the source is white Gaussian noise (seed 0). The output is scaled to the same RMS level as the voiced version of the same vowel, with a peak limit of 0.99 (not reached). Noise has a different waveform shape, so the peaks differ: 0.738 (/a/), 0.850 (/i/) and 0.973 (/u/), against 0.50 for the voiced files.

Each file is 1 s long, with 20 ms fades, saved as 16 kHz, mono, 16-bit .wav in `part5/synth/`. `listen_synth.py` plays the real vowel, the voiced version and the whispered version one after the other. The real vowel is the 1 s segment centred on the same selected frame as the filter: `part5_lpc.py` writes the frame times to `part5/synth/frame_times.json`, and `listen_synth.py` reads them. Both sources have a flat spectrum, which is right here because LPC was fitted to the whole speech spectrum: 1/A(z) already contains the falling slope of the glottal pulse and the lip radiation, not only the vocal tract.

**Checks** (all in `part5/part5_results.txt`).
- **Files:** all six files are 16000 Hz, 1 channel, 16-bit, 1.00 s long, with peaks between 0.50 and 0.97 of full scale and no clipped sample.
- **Same filter and intended F0:** the output of each file was inverse filtered with its vowel's A(z), which should give back the source.
  - Voiced files: the result is a clean pulse train with a spacing of 66–67 samples (/a/) or 59–60 samples (/i/, /u/). The mean spacing gives exactly the intended F0: 238.9, 266.9 and 266.8 Hz.
  - Whispered files: the result is white noise (spectral flatness 0.99, where 1 = perfectly flat). The ACF of this recovered source is 0.09 (median) and never above 0.3, so the excitation itself is aperiodic.

**Table 7.** Periodicity and LPC peaks of the signals (ACF of 40 ms frames with the Part 4 lag range 27–160 samples; LPC-16 re-analysis of the middle 30 ms). For the noise-excited versions the "best lag" is not an F0, since their source has none.

| Vowel | Signal | ACF peak (median) | Frames with r > 0.3 | Best lag (Hz) | F1, F2 (Hz) |
|---|---|---|---|---|---|
| /a/ | original | 0.89 | 100 % | 239 | 775, 1249 |
| | pulse train | 0.89 | 100 % | 239 | 733, 1221 |
| | white noise | 0.24 | 15 % | (250) | 752, (F2 not found) |
| /i/ | original | 0.89 | 100 % | 267 | 271, 2673 |
| | pulse train | 0.91 | 100 % | 267 | 267, 2665 |
| | white noise | 0.60 | 95 % | (267) | 278, 2668 |
| /u/ | original | 0.90 | 100 % | 267 | 324, 796 |
| | pulse train | 0.91 | 100 % | 267 | 312, 802 |
| | white noise | 0.47 | 92 % | (381) | 309, 792 |

**What changed and why.** In the source-filter model the source gives the pitch and the filter gives the vowel, and the two can be changed independently.
- **Pulse train:** the source is periodic, so the output repeats every T0 (4.19 ms for /a/, 3.75 ms for /i/ and /u/). Its spectrum is a row of harmonics at k·F0 whose tops follow |1/A|, and its F0 is the same as in the real vowel (Table 7).
- **White noise:** the source has no period, so the spectrum is continuous, with no harmonics.

What both versions keep is the same LPC spectral envelope, that is, the same resonances of 1/A(z). Re-analysis gives the F1 and F2 peaks back within about 40 Hz, except F2 of the noisy /a/, which was not found.

These resonances are the LPC estimates of 5.1, not all confirmed vocal-tract formants. The /i/ peak at 271 Hz and the /u/ peak at 796 Hz may be fits to a harmonic of my voice (Table 5). So the synthesis keeps whatever the filter models, including these two peaks.

This is close to what happens in real whispering: the vocal folds do not vibrate, turbulent air at the open glottis is the source, and the vowel can still be recognised from the vocal-tract resonances, while voicing and intonation are lost. The model is simpler than real whispering, because a real whisper has its own noise spectrum and slightly different formants (the open glottis changes the tube). It is also not free of pitch-like sound, as the next paragraph shows.

**Limitation: pitch-like ringing of the narrow resonances.** The ACF calls 95 % (/i/) and 92 % (/u/) of the whispered frames voiced, against 15 % for /a/. This does not mean that their source is periodic: the inverse-filter check shows that the excitation is white noise in all three files. It is an effect of the filter: the filtered output itself contains pitch-like ringing. A resonance of bandwidth B rings for about τ = 1/(π·B) after each input:
- /i/ at 271 Hz (B = 17 Hz): τ = 18.6 ms.
- /u/ at 796 Hz (B = 18 Hz): τ = 18.1 ms.
- F1 of /a/ (B = 224 Hz): τ = 1.4 ms.

The two narrow resonances therefore turn the noise into a narrow band of noise that looks like a slowly changing sine wave over 20 ms or more. The ACF then finds a strong peak at the period of that sine wave:
- /i/: lag 60 samples, which is 267 Hz.
- /u/: lag 42 samples (381 Hz). This is close to two periods of 796 Hz (40 samples), because one period (20 samples) is shorter than the 27-sample minimum lag. The exact lag also depends on the other resonances.

So the 95 % and 92 % describe the filtered output, not the source. These are the two poles that 5.1 flagged as possible harmonic fits (bandwidths of 17–18 Hz, much narrower than the 50–150 Hz of real formants). The ringing is a further sign that they describe a harmonic of my voice more than a resonance of my vocal tract. The excitation was not changed to hide this; with more time I would compare a filter with these poles widened to a realistic bandwidth.

**Listening** (by me, with `listen_synth.py`).

*Voiced versions.* They sounded the same as my real vowels, only louder. Louder is a level effect, not a change of the vowel. `listen_synth.py` plays the real segment at its recorded level: the recording is scaled so that the loudest sample of the whole take is 0.5, so the selected segment peaks at only 0.27 (/a/), 0.20 (/i/) and 0.10 (/u/). The synthetic files were scaled on their own: the voiced version to a peak of 0.50, and the whispered version to the same RMS. Both synthetic versions are therefore 4–18 dB above the real segment in RMS level (/a/ −14 vs −18 dB, /u/ −12 vs −30 dB). That the voiced versions sound the same as my vowels shows that one F0 and one order-16 filter keep the pitch and vowel quality of a steady vowel.

*Whispered versions.* They sounded like a lot of noise ("hiss") on top of the vowel. The periodic voice is gone, and what is left is the noise of the source shaped by the LPC envelope, which is the continuous spectrum in Figure 15. I could still recognise each vowel when it was whispered, as expected, because the envelope is the same. When I listened again for a tone in the whispered /i/ and /u/, I heard the sound of each vowel with a lot of noise, not a clear separate tone. So the ringing that the ACF measures was not obvious to me as a pitch, but this does not show that the output has no pitch-like component.

**Limits of the listening test.** It is one listener (myself) who knew which vowel was played, so it is not a real test of how well whispered vowels can be recognised.
