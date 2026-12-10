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
- FINAL recordings (07/12, record_all.py, exclusive mode, 16 kHz, 16-bit, mono, no clipping, natural room noise about -75 to -80 dB); they replace all earlier takes:
  vowel_a 3.2 s, F0 about 236 Hz; vowel_i 3.3 s, about 267 Hz; vowel_u 3.3 s, about 267 Hz.
  Rough F1 / F2 (LPC order 16, to be measured properly in Part 5): /a/ 786 / 1230, /i/ 301 / 2660, /u/ 410 / 805 Hz.
  sentence.wav (take of 19:17): peak -20 dB, statement about 1.1-2.5 s, question about 3.3-4.5 s, pause about 0.8 s.
  Intonation: last word of the statement falls about 260 -> 181 Hz, last word of the question rises about 183 -> 340 Hz.
- words.wav is unchanged (05/12, shared mode); part1/boundaries.txt still fits it.
- record_all.py: the vowels now have START / STOP messages and a check of length and F0 after each take.

## Part 2: Short-time analysis (20 pts), now Aya's part
Done
- part2/record_sentence_vowels.py: records sentence.wav + vowel_a/i/u.wav (WASAPI device 9, plays each take back, 'r' to redo; one file: add its name)
- part2/part2_short_time.py: Task 1+2 -> fig3_part2_energy_zcr.png (waveform, energy dB, ZCR, decisions vs pyin);
  Task 3 -> fig4_part2_windows.png (window spectra + vowel frame), fig5_part2_frame_length.png (10/25/50 ms); numbers -> part2/part2_results.txt
- Tested on stand-ins (words.wav as sentence, synthetic /a/): window side lobes -13.3 / -31.5 / -42.7 dB, main lobes 78 / 164 / 164 Hz match lecture 7 table
- Note: pyin marks very weak periodic sound in pauses as voiced (it has no energy gate) -> a source of disagreement to discuss

Left
- Run part2_short_time.py; check SIL_DB (-45 dB) on the energy plot; find where the rule fails (voiced fricative /ð/ in "the", bursts, transitions, weak voicing)
- Write Part 2 section in report.md (figures, captions, numbers, discussion); add reflection notes

## Part 4: Pitch (F0) estimation (20 pts), Rua, branch rua
Done (09/12/2026)
- part4/part4_pitch.py Task 1: ACF (starter acf_pitch steps, range 100-600 Hz = lags 27-160 inclusive, so 100-593 Hz, th 0.3) + AMDF (lecture 8, th 0.4), 40 ms rectangular frames, 10 ms hop,
  energy gate -35 dB re loudest frame (loudest frame without speech: -36.0 dB, click at 2.52 s). -> figures/fig8_part4_f0_tracks.png, part4/part4_results.txt
- Results: ACF 199 voiced frames, AMDF 166; on common frames mean difference 0.6 Hz, 2 octave disagreements. Report section 4.1 + reflection notes written.
- Task 2: medfilt 3 and 5 frames (zeros included); 5 used. ACF jumps > 20 %: 9 -> 3; AMDF octave pair at 1.29-1.30 s fixed (5 only);
  ACF error run at 3.42-3.46 s (about 571 Hz) stays. -> figures/fig9_part4_median.png, report 4.2, reflection note.
- outputs/f0_sentence.npy saved: array of shape (2, 797); row 0 = frame centre time in s, row 1 = smoothed ACF F0 in Hz (0 = unvoiced).
- Task 3 (vs librosa.pyin, 100-600 Hz, 1024-sample frames, shifted 2 frames): MAE ACF 7.1 -> 5.2 Hz (median), AMDF 6.7 -> 3.2 Hz;
  octave errors ACF 0 (but 3 other gross errors: 2 at ratio 1.5-1.6 at 3.45-3.46 s, 1 at 3.53 s), AMDF 2 -> 0; pyin calls 52 no-speech frames voiced (room sounds).
  -> figures/fig10_part4_reference.png, report 4.3 + Table 2, reflection notes.
- Task 4: split at the longest unvoiced gap (pause 2.45-3.42 s); known ACF error 3.42-3.46 s left out (ERROR_SPANS).
  Statement mean 247 Hz, car 262 -> 182 Hz (-6.3 st); question mean 254 Hz, car 213 -> 184 -> 340 Hz (+10.7 st from lowest).
  -> figures/fig11_part4_intonation.png, report 4.4 + Table 3, reflection note.
- Task 5: white noise (seed 0), SNR over speech frames (34 % of file), raw trackers vs clean pyin.
  Speech spans checked by hand: 1.07-2.49 s, 3.26-4.50 s (SPEECH_SPANS, replaces NOISE_SPANS everywhere; gate check now -36.0 dB at 2.52 s).
  FOUND = voiced for tracker and clean pyin inside speech: ACF 174/170/154/99, AMDF 157/144/92/12 (clean/20/10/0 dB); 0 tracker-voiced frames outside speech.
  AMDF degrades first (noise fills the null).
  -> figures/fig12_part4_noise.png, report 4.5 + Table 4, reflection note.
- Figure numbers 8+ for Part 4 are provisional (Part 3 may need 6-7): renumber when the report is merged.

Left
- Task 3 still to add: compare my voicing with Aya's outputs/vuv_sentence.npy (Part 2 classifier) when she delivers it (PLAN dependency 3)

## Part 3, 5, 6
Not started.

## End
- Convert report.md to PDF (2 to 4 pages), submit code + recordings + report + reflection.

## Part 5: Source-filter model and formants (15 pts), Rua, branch rua
Done (10/12/2026)
- part5/part5_lpc.py Task 1: middle 30 ms frame of each vowel (vowel = frames within 20 dB of the loudest; stability checked over +-0.25 s), FFT (Hamming, NFFT 1024) + LPC envelopes order 8/12/16 from the starter lpc_formants, envelope shifted so its max = spectrum max -> figures/fig13_part5_lpc.png, part5/part5_results.txt
- Order 16: /a/ 775/1249, /i/ 271/2673, /u/ 324/796 Hz. Order 8 merges F1+F2 of /a/ and /u/. Orders 12/16 fit single harmonics (/i/ F1 = 1st harmonic, /u/ F2 = 3rd harmonic, bandwidths 17-25 Hz)
- report.md 5.1 and reflection notes written
- Review (10/12): harmonic check added to part5_lpc.py (all poles, F/F0, harmonic levels, 101 frames over +-1 s, does the pole move with F0). Table 5 in report.md: reliable = /a/ F1, F2 and /u/ F1; possible harmonic fit = /i/ F1 (h1) and /u/ F2 (h3); uncertain = /i/ F2 (on h10). Values kept, not replaced. Fig 13 tags F1/F2 (on hN? / near hN) and has harmonic ticks

Left
- Task 2 done (10/12): fig14_part5_vowel_chart.png (order 16, open markers + bars of +-F0/2 for suspect values, order 12 shown, Peterson & Barney 1952 women/men); Table 6 in report.md; vocal tract length from mean F3 = 14.7 cm (F4: 15.4 cm), P&B women 14.9, men 17.1 cm
- Task 3 done (10/12): order-16 filter, pulse train at fine F0 (round(k*SR/F0)) and white noise (seed 0, same RMS), 1 s, part5/synth/*.wav, fig15_part5_synthesis.png, Table 7 (ACF periodicity + LPC re-analysis). Whispered /i/ and /u/ are 95 % / 92 % "voiced" by ACF: the narrow poles (B 17-18 Hz, ring ~18-19 ms) act as tuning forks; supports the harmonic-fit doubt of 5.1
- part5/listen_synth.py plays real / voiced / whispered vowel
- Listening done (10/12): voiced = same as original but louder (RMS 4-16 dB higher, same peak); whisper = a lot of noise. Written in report.md 5.3. Part 5 DONE
