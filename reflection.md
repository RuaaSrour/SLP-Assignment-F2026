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
