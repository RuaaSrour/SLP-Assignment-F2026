# Acoustic Anatomy of a Voice

Spoken Language Processing, Fall 2026/2027. Team of two. Rua: Parts 1, 4 and 5. Aya: Parts 2, 3 and 6 (the first version of the Part 2 code was written by Rua). Report and reflection: both. All recordings are Rua's voice.

Recordings: 16 kHz, 16-bit, mono WAV, laptop microphone about 10 cm from the mouth, quiet room (files in `recordings/`). The default Windows input applied noise suppression that deleted weak sounds such as stop bursts, so `words.wav` was re-recorded through the WASAPI input. A later test showed that this shared WASAPI mode still suppresses noise in the pauses, so very weak parts of `words.wav` (closures, final releases) may be attenuated. The pauses in the vowel files are also suppressed, but only the steady vowel (about 2.1 to 2.6 s) is analysed there. `sentence.wav` was recorded in WASAPI exclusive mode and keeps its natural room noise (about -78 dB).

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
