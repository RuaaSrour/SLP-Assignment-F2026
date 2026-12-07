# SLP Assignment F2026: Acoustic Anatomy of a Voice

Spoken Language Processing, Fall 2026/2027 (Birzeit University). Deadline: Monday 21/12/2026, via Moodle.
The full task list is in the assignment PDF (`SLP_Assignment_F2026.pdf`, not in this repository).

## Team and parts

The assignment requires the report to say which partner did which part. Team: Rua and Aya (final).

| Part | Topic | Points | Owner | Status |
|---|---|---|---|---|
| 1 | Speech sounds and phonetic annotation | 15 | Rua | Done |
| 2 | Short-time analysis | 20 | Aya | Code started by Rua, Aya continues (needs recordings) |
| 3 | Spectrograms | 20 | Aya | Not started |
| 4 | Pitch (F0) estimation | 20 | Rua | Not started |
| 5 | Source-filter model and formants | 15 | Rua | Not started |
| 6 | Perception mini-experiment | 10 | Aya | Not started |

Detailed status, decisions and what is left: see [progress.md](progress.md). Read it before you start working and update it when you stop.

## Folder structure

```
part1/          code for Part 1 (part1_words.py, ...)
part2/          code for Part 2 (part2_short_time.py, record_sentence_vowels.py)
partN/          one folder per part, code only
recordings/     words.wav, sentence.wav, vowel_a.wav, vowel_i.wav, vowel_u.wav
figures/        every figure as PNG, named figN_partN_name.png (N = figure number in the report)
report.md       the report draft (converted to PDF at the end, 2 to 4 pages)
reflection.md   one-page reflection + notes collected while working
progress.md     what is done and what is left, per part
```

## Setup

```
pip install -r requirements.txt
```
Python 3.13 was used. Run every script from the project folder, for example `python part1/part1_words.py`.
Scripts find their files relative to their own location, so the folder name on your computer does not matter.

## How to run

| Part | Command | Output |
|---|---|---|
| 1 | `python part1/part1_words.py` | figures/fig1, fig2, part1/part1_measurements.txt |
| 1 (helpers) | `python part1/mark_boundaries.py`, `python part1/listen_segments.py` | part1/boundaries.txt (hand-marked boundaries) |
| 2 | `python part2/part2_short_time.py` | figures/fig3, fig4, fig5, part2/part2_results.txt |

## Rules we all follow (so the work looks like one report)

1. Follow the assignment PDF exactly: same table columns, every task, axes in physical units (Hz, ms, dB), every figure labelled with a caption that says what to notice.
2. Start from the starter code in the PDF and use the terms from the lecture slides (for example "palatal-alveolar", "short-time energy", "main lobe", "side lobe").
3. Code, comments, figures and report text are in English. Keep the code simple and put a comment on every line: each of us must be able to explain every line.
4. Every script runs from top to bottom without errors (`python partN/partN_....py`).
5. Use the shared settings: `SR = 16000`, normalise with the starter `load()`, `FRAME_MS`/`HOP_MS` as the PDF asks for that part.
6. Figures: `figures/figN_partN_name.png`, `dpi=200`, numbered in the order they appear in the report.
7. After finishing a task, add its section to `report.md` right away (figure, caption, numbers, explanation) and write in `reflection.md` where our estimates disagreed with the reference tool (Praat / librosa.pyin) and why.
8. Do not overwrite another person's recordings or figures. If you change a shared file (report.md, progress.md), pull first.

## Recordings

All recordings: 16 kHz, mono, 16-bit WAV, microphone about 10 cm from the mouth, quiet room.
Important (found in Part 1): the default Windows microphone input applied noise suppression that deleted weak sounds such as stop bursts.
Shared WASAPI mode (`DEVICE = 9` in the older part1/part2 recording scripts) still suppresses noise.
Use `python record_all.py`: it finds the microphone itself and records in WASAPI exclusive mode, which skips the Windows processing.
`words.wav` was recorded earlier in shared mode; `part1/boundaries.txt` belongs to that take, so do not re-record it without redoing Part 1.

## Working together with git

```
git pull                                   # get the latest work before you start
git checkout -b part3-spectrograms         # work on your part in its own branch
git add part3 figures report.md progress.md
git commit -m "Part 3: wideband and narrowband spectrograms"
git push -u origin part3-spectrograms      # then open a pull request on GitHub
```
Merge into `main` only through a pull request, so the others can review the changes to the shared report.

## AI assistance

Claude (Anthropic) was used to help structure and comment the code, explain the concepts and review the text. This is stated in the report, as the assignment requires.
