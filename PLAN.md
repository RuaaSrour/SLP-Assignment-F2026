# SLP Assignment – تقسيم الشغل (رُعى + آية)

التسليم: الاثنين 21/12/2026 على Moodle. خطة الشغل: 4 أيام.

## التقسيمة (50 علامة لكل وحدة)
| الجزء | العلامة | المسؤولة | الثقل |
|---|---|---|---|
| Part 1 – Speech sounds | 15 | رُعى | خفيف (معظمه جاهز) |
| Part 4 – Pitch (F0) | 20 | رُعى | دسم |
| Part 5 – Source-filter / LPC | 15 | رُعى | متوسط |
| Part 2 – Short-time analysis | 20 | آية | دسم |
| Part 3 – Spectrograms | 20 | آية | متوسط |
| Part 6 – Perception | 10 | آية | خفيف (بس بدّه مستمعين) |
| التقرير + الـ reflection | – | مع بعض | – |

## الترتيب
### اليوم 1 – مع بعض
- [x] الصوت المعتمد: **صوت رُعى** لكل التسجيلات ولكل الأجزاء
- [ ] نسجّل بـ `python record_all.py`: vowel_a/i/u.wav, words.wav, sentence.wav (16 kHz, 16-bit, mono) – جاهز: words.wav و vowel_a/i/u.wav، ناقص: إعادة sentence.wav (صوت بالخلفية)
- [ ] نرفع التسجيلات على `recordings/` – مرفوع الكل ما عدا sentence.wav
- [x] `common.py` = الـ starter code + الثوابت المشتركة، الكل بيعمل import منه (كود part1 و part2 الحالي لسا فيه نسخته الخاصة)
- [x] ثوابت بـ `common.py`: SR=16000، DB_RANGE=70، الإطارات، المجلدات، وأسماء ملفات التبادل
- [ ] نتفق على نفس شكل الرسومات
- [ ] آية تبدأ تجمع 3–5 مستمعين لـ Part 6

### اليوم 2 – بالتوازي
- رُعى: [ ] Part 1 كامل · [ ] Part 4.1 (ACF + AMDF/cepstrum) · [ ] Part 4.2 (median)
- آية: [ ] Part 2 كامل · [ ] Part 3.1 (wideband + narrowband)
- **آخر اليوم – تبادل:**
  - [ ] رُعى ← آية: `outputs/f0_sentence.npy` (للـ harmonics في Part 3)
  - [ ] آية ← رُعى: `outputs/vuv_sentence.npy` (لمقارنة الـ voicing في Part 4.3)

### اليوم 3 – بالتوازي
- رُعى: [ ] Part 4.3–4.5 · [ ] Part 5 كامل (الـ synthesis بالـ F0 من Part 4)
- آية: [ ] Part 3.2–3.3 · [ ] Part 6 A + B

### اليوم 4 – مع بعض
- [ ] كل وحدة تكتب قسمها، ندمج تقرير 2–4 صفحات PDF ومكتوب مين عمل كل جزء
- [ ] Reflection صفحة وحدة مع بعض
- [ ] الكود يشتغل من أوله لآخره بدون أخطاء
- [ ] نذكر استعمال الـ AI

## الاعتماد بين الأجزاء
1. التسجيلات و `common.py` = الأساس للكل. ما حدا يعدّلهم بدون ما يحكي للتانية.
2. Part 3 (harmonics) ⟵ F0 من Part 4.
3. Part 4.3 (voicing errors) ⟷ classifier من Part 2: لازم ما يتناقضوا.
4. Part 5.3 (synthesis) ⟵ F0 من Part 4 (نفس الشخص).

## الملفات
```
recordings/   common.py   outputs/
part1/ part4/ part5/   ← رُعى
part2/ part3/ part6/   ← آية
report/
```
كل وحدة تشتغل على branch خاص فيها وتعمل Pull Request.
