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

**Figure 8.** (a) Normalised autocorrelation and (b) AMDF of one voiced frame of `sentence.wav` (1.60 s, vowel of *bought*); the grey band is the searched lag range (100-600 Hz). Notice that the ACF peak and the AMDF null fall at the same lag, T0 = 4.75 ms (F0 = 211 Hz), and repeat at 2T0 = 9.5 ms. (c) Both F0 tracks on the narrowband spectrogram (40 ms window): notice that the points follow the lowest harmonic, the falling end of the statement (about 2.3-2.5 s) and the rising end of the question (about 4.2-4.5 s), and the few errors at the start of the question (3.45 s, ACF points near 600 Hz) and at 1.3 s (AMDF point near 120 Hz).

**Method.** `sentence.wav` (peak-normalised) is cut into 40 ms frames with a 10 ms hop (`frame_signal`, 797 frames). The ACF tracker applies the starter function `acf_pitch` to every frame: remove the mean, compute r(k), normalise by r(0), take the highest peak in the lag range, and call the frame voiced if that peak is above 0.3. The second estimator is the AMDF from lecture 8, D(k) = 1/N Σ|s[n] − s[n+k]|: for a periodic frame D(k) has deep nulls at k = T0, 2T0, …, so the period is the lag of the deepest null, and the frame is voiced if that null is below 40 % of the AMDF maximum.

**Parameters.** 40 ms / 10 ms: as required; at 100 Hz a 40 ms frame still holds 4 periods. Rectangular window: the ACF and AMDF formulas in lecture 8 use the raw samples; a Hamming window shrinks the peaks at the period lag; in a test against the reference of 4.3 it gave a larger mean error for both methods (ACF 8.5 vs 7.2 Hz, AMDF 4.8 vs 3.7 Hz), although the AMDF then had no octave errors. F0 range 100-600 Hz instead of the starter 70-400 Hz (lags 26-159 samples; because `acf_pitch` rounds the shortest lag down, the highest possible value is 615 Hz): my sentence goes from about 180 Hz (end of the statement) to about 510 Hz (start of the question), and 600 Hz is still below the 600-700 Hz limit for pitch given in lecture 8. Energy gate -35 dB: neither `acf_pitch` nor the AMDF looks at loudness, so weak periodic room sounds (a faint hum and whistle in the pauses) were called voiced; the loudest frame with no speech (a click at 0.42 s when the recording starts) is at -36.3 dB re the loudest frame, so frames below -35 dB are set to unvoiced; the margin is small (1.3 dB). Voicing thresholds: 0.3 is the starter value; a stricter 0.5 removes some false voiced frames but misses more weak voiced ones, so it is a trade-off (counted in 4.3). For the AMDF, 0.4 lies between 0.3 (misses many voiced frames) and 0.5 (more octave errors).

**Result.** The ACF finds 199 voiced frames (F0 137-615 Hz, median 225 Hz) and the AMDF 166 (122-390 Hz, median 221 Hz). On the 166 frames voiced for both, the two estimates differ by only 0.6 Hz on average, apart from 2 octave disagreements. The AMDF is stricter: 33 frames are voiced only for the ACF, mostly where F0 changes fast (start of the question, where the ACF also makes its errors near 600 Hz), at the end of *car* in the statement, and at the end of the question. Both methods only use whole-sample lags, so F0 moves in steps of about F0²/16000: 3 Hz at 211 Hz, 10 Hz at 400 Hz.

### 4.2 Median smoothing

![Figure 9](figures/fig9_part4_median.png)

**Figure 9.** F0 tracks of `sentence.wav` before (grey circles) and after (red dots) a 5-frame median filter: (a) ACF, (b) AMDF. Notice that single wrong frames disappear (ACF at 3.53, 3.54, 3.91 and 4.38-4.42 s; the AMDF octave-down pair near 120 Hz at 1.29-1.30 s), while the run of five wrong ACF frames at 3.42-3.46 s (about 570-615 Hz) stays, and the real slow movements (fall of the statement, rise of the question) keep their shape.

**Method.** Each F0 value is replaced by the median of itself and its neighbours (`scipy.signal.medfilt`, 3 or 5 frames = 30 or 50 ms); unvoiced frames take part as 0 Hz, so the filter also removes single voiced frames inside silence and fills single unvoiced holes inside voiced stretches. The 5-frame filter is used from here on, and its ACF track is saved for Part 3 (`outputs/f0_sentence.npy`).

**Effect.** A median ignores values that are far from the others, so an isolated error is replaced by the value of its neighbours, while a mean would mix the wrong value into them. Jumps of more than 20 % between neighbouring voiced frames go from 9 to 3 for the ACF (with 3 or 5 frames) and stay at 3 for the AMDF, whose raw track was already clean. With 5 frames the filter removes errors up to 2 frames long (it needs 3 correct values out of 5): this fixes the AMDF pair at 1.29-1.30 s (122 → 364 Hz), which the 3-frame filter cannot fix. It cannot remove the 5-frame ACF error at the start of the question (571 Hz stays), because there the wrong values are the majority. The voicing decisions change little: the ACF keeps its 199 voiced frames, and the AMDF goes from 166 to 170 because 4 single unvoiced holes are filled. The cost is small: of the 42 ACF frames that change, about half move by only one lag step (a few Hz); the filter can also cut real changes that last less than about 30 ms.

### 4.3 Comparison with a reference (librosa.pyin)

![Figure 10](figures/fig10_part4_reference.png)

**Figure 10.** (a) Smoothed ACF (red) and AMDF (green) F0 against `librosa.pyin` (black). Notice that all three agree within a few Hz on most of the sentence; the clear exception is the ACF run near 571 Hz at 3.42-3.46 s (start of the question), and pyin's line at about 385 Hz in the pause (2.6-2.9 s) is room sound, not speech. (b) Voiced frames of each tool over the whole file; yellow = no speech. Notice that pyin marks some frames voiced in the no-speech parts (0-0.2 s and 2.6-2.9 s), and leaves gaps inside words (for example 2.31-2.37 s in *car*) where both of my trackers stay voiced.

**Method.** pyin is run with the same F0 range (100-600 Hz) and the same 10 ms hop, with 64 ms frames (1024 samples, so that its search reaches down to 100 Hz). pyin frame j is centred at j·10 ms and my frame i at 20 ms + i·10 ms, so pyin is shifted by 2 frames to compare the same instants. The MAE is computed on frames that both tools call voiced. An *octave error* is a ratio estimate/reference above 1.8 or below 0.55; other errors above 20 % are counted separately; "MAE clean" leaves out both kinds. A *voicing error* is a frame where the tool and pyin disagree on voiced/unvoiced.

**Table 2.** Errors against pyin (pyin: 242 voiced frames, 52 of them in parts with no speech). Frames of 10 ms.

| Tracker | Frames compared | MAE (Hz) | MAE clean (Hz) | Octave errors | Other errors > 20 % | False voiced | Missed voiced (in no-speech parts) |
|---|---|---|---|---|---|---|---|
| ACF raw | 174 | 7.2 | 3.9 | 0 | 3 | 25 | 68 (52) |
| ACF median 5 | 174 | 5.2 | 3.0 | 0 | 2 | 25 | 68 (52) |
| AMDF raw | 157 | 6.7 | 3.7 | 2 | 0 | 9 | 85 (52) |
| AMDF median 5 | 157 | 3.2 | 3.2 | 0 | 0 | 13 | 85 (52) |

**Discussion.** Where all tools call a frame voiced, both trackers are close to pyin: about 3-4 Hz without gross errors, which is near the lag step of my trackers (3-10 Hz, see 4.1). Gross errors dominate the MAE: the ACF has no octave errors but 3 other gross errors: 2 frames at the start of the question at a ratio of about 1.5-1.6 (592-615 Hz instead of about 381 Hz), which median smoothing cannot remove, and one single frame at 3.53 s (258 instead of 393 Hz), which it removes; the AMDF has 2 octave-down errors (122 Hz instead of about 364 Hz) and smoothing removes both, giving the lowest MAE (3.2 Hz). Most voicing errors are not errors of my trackers: 52 of the "missed" frames are pyin calling weak periodic room sounds (the start of the recording and a whistle in the pause) voiced, which my energy gate removes. The 25 ACF "false voiced" frames are all inside speech (-2 to -16 dB re the loudest frame), at places where F0 moves fast: the end of *car* in the statement (2.32-2.37 s), the passage from *She* to *bought* (1.40-1.42 s), the start of the question (3.42-3.44 s) and the rising end of the question (4.33-4.42 s). The narrowband spectrogram (Figure 8c) shows harmonics at most of these places, so many are probably voiced frames that pyin drops; at 3.42-3.44 s my ACF value (571 Hz) is wrong anyway. The AMDF is stricter: it misses 33 voiced frames inside speech (85 − 52), mainly weak onsets and the fast-changing start of the question, against 16 for the ACF.
