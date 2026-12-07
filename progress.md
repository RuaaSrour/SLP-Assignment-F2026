# Progress

Team (final): Rua (Parts 1, 4, 5) and Aya (Parts 2, 3, 6). Shared on GitHub (private repo SLP-Assignment-F2026). The split is stated in README.md and at the top of report.md.

Assignment PDF: `../SLP_Assignment_F2026.pdf.pdf` (one folder up). Deadline: Monday 21/12/2026.

## Part 1: Speech sounds and annotation (15 pts)
Done
- part1/record_words.py (records recordings/words.wav, 16 kHz, mono, 16-bit, prints peak level in dB)
- part1/part1_words.py (Fig 1 + Fig 2, automatic boundaries, measurements to part1/part1_measurements.txt); tested on a synthetic signal
- report.md Part 1 section: captions, table (lecture terms), explanation
- reflection.md started

- words.wav recorded (first take, 05/12/2026). ZCR_NOISE raised to 0.30 for this voice; Fig 2 now shows file time with a 10 ms grid.
- Findings: /b/ is prevoiced; final p/t/d have no visible burst (unreleased); auto labels wrong for bat/pat/bad/bed (notes in reflection.md)

- Second take (21:59) also had no final bursts: the default mic input has a noise gate. record_words.py then used WASAPI device 9. CORRECTION 07/12: shared WASAPI still suppresses noise; use record_all.py (exclusive mode) for all later recordings.
- part1/listen_segments.py: plays each segment alone, to check labels by ear

- Third take (22:10, WASAPI) is good: final bursts visible in bat, pat, bad; weak/absent in sip, ship, bed; /b/ prevoiced.
- part1/mark_boundaries.py: click boundaries per word -> part1/boundaries.txt (ms). part1_words.py uses it when it exists (MANUAL_SEGMENTS removed).

- Boundaries marked by the student (22:34), reviewed: bat/bad/bed corrected (prevoicing had been labelled burst; real /b/ bursts at 4217, 7272, 9012 ms; bed final burst added 9657-9700)
- Final Fig 1, Fig 2, part1_measurements.txt produced; report.md Part 1 filled with real values (no [__] left)

- listen_segments.py rewritten (05/12): plays the word 'so far' up to each segment end, then the segment alone made louder (short ones x3). First version was unclear: many segments are 30-50 dB quieter than the vowel and /b/ bursts are only 8 ms.

Left
- Student: listen again with the new listen_segments.py and report any segment that sounds wrong
- Decision: keep everything in report.md for now; shorten to 2-4 pages after all parts are done
- Student: rewrite the Part 1 explanation in own words if wanted; check the whole report stays within 4 pages at the end

## Part 1 status: DONE (student confirmed the segments by ear, 05/12/2026)

## Shared setup (07/12/2026)
- Team: Rua (Parts 1, 4, 5) and Aya (Parts 2, 3, 6), see PLAN.md. All recordings are Rua's voice.
- common.py: shared constants added. record_all.py: records the five files, warns about clipping, protects existing files.
- vowel_a/i/u.wav recorded 07/12 (17:47-17:49): 16 kHz, 16-bit, mono, no clipping, steady F0 (about 235 / 247 / 253 Hz).
  Rough F1 check: /a/ 750 Hz, /i/ 330-400 Hz, /u/ 420-500 Hz (uncertain: F0 is about 250 Hz, so harmonics are far apart). Steady part only about 2.2 / 2.6 / 2.1 s (PDF: about 3 s).
- Pauses in these files are near digital silence (-96 dB): noise suppression was active, probably because the older part2/record_sentence_vowels.py (shared mode) was used.
- sentence.wav recorded again 07/12 (17:57) and uploaded: peak -18 dB, no clipping, statement about 0.75-1.9 s, question about 2.75-3.8 s, pause about 0.85 s, natural room noise (about -78 dB, no suppression).
  Intonation (rough autocorrelation check): last word of the statement falls about 265 -> 210 Hz; last word of the question dips to about 208 Hz and then rises to about 250 Hz (short, weak rise).
- Second takes of vowel_a and vowel_u (17:58, 18:01) were NOT uploaded: shorter (1.7 / 1.85 s) and higher pitch (about 281 / 397 Hz). The first takes stay the approved ones.

## Part 2: Short-time analysis (20 pts), now Aya's part
Done
- part2/record_sentence_vowels.py: records sentence.wav + vowel_a/i/u.wav (WASAPI device 9, plays each take back, 'r' to redo; one file: add its name)
- part2/part2_short_time.py: Task 1+2 -> fig3_part2_energy_zcr.png (waveform, energy dB, ZCR, decisions vs pyin);
  Task 3 -> fig4_part2_windows.png (window spectra + vowel frame), fig5_part2_frame_length.png (10/25/50 ms); numbers -> part2/part2_results.txt
- Tested on stand-ins (words.wav as sentence, synthetic /a/): window side lobes -13.3 / -31.5 / -42.7 dB, main lobes 78 / 164 / 164 Hz match lecture 7 table
- Note: pyin marks very weak periodic sound in pauses as voiced (it has no energy gate) -> a source of disagreement to discuss

Left
- Student: record sentence.wav and vowel_a/i/u.wav
- Run part2_short_time.py; check SIL_DB (-45 dB) on the energy plot; find where the rule fails (voiced fricative /ð/ in "the", bursts, transitions, weak voicing)
- Write Part 2 section in report.md (figures, captions, numbers, discussion); add reflection notes

## Part 3 to Part 6
Not started.

## End
- Convert report.md to PDF (2 to 4 pages), submit code + recordings + report + reflection.
