# The weekday job (the owner's wish of 31 December 2026)

Read tools/STANDARD.md first. Monday, Wednesday, Friday = day A, new questions. Tuesday, Thursday = day B, checking and improving.

## Day B: check and improve

### 1. Reading passages, first and with the most care
The owner's main worry: passages that are far too short, or far too easy for their level. Look at each one closely.
- 5 older items, one from each level N1 to N5, one at a time, as "Older reading items" in STANDARD.md says. `python3 tools/level_check.py` lists those with the wrong length or type; the furthest from its length first. When a level has none left, take one more from the level with the most.
- Length alone does not make a passage right. When the list is empty, go on with the items whose length is right and which are not yet in "read" of the progress file: solve each as a learner of that level would. Too easy means: the answer can be found by matching words, one sentence gives it away, an option drops out at a glance, or a learner of the level below could answer. Rewrite those; leave the good ones as they are.
- Keep id, place, lv, s, title n and subject. Renew p, q and m. 長文 at N2 becomes 主張理解, at N4 and N5 it is shortened to 内容理解.
- Questions: 短文 1, 内容理解 3 (N4, N5: 2 to 4), 長文 4, 統合理解 2 or 3, 主張理解 3 or 4, 情報検索 2. First option correct, worded differently from the passage; each wrong option uses words of the passage but changes the cause, subject, degree or condition. 情報検索: a table (array of rows in p, header first, at most 6 columns, equal length) and notes; three or more conditions together (N5, N4: two), one of them in a note or exception.
- N1R99456a and N1Rabdc7d are examples of the result.
- Then: `pip install fugashi unidic-lite`; for N5 and N4 `python3 tools/wakachi.py`, and read the result; `python3 tools/exam_words.py` until nothing is left: words worth learning go to tools/exam_gloss.json, too easy ones to tools/exam_skip.txt, notes within the level to tools/exam_notes.json (at most 4 per passage, only words above the level written in kanji). `python3 tools/level_check.py` with the ids must say 0 outside.

### 2. Mistakes in vocabulary, grammar and kanji, in the same run
After the passages, read a portion of each yourself and correct what is wrong:
- about 80 vocabulary words (meaning, example sentence and its translation, related words);
- about 40 kanji (meaning, readings, example words and their meanings; example words suit the level);
- about 10 grammar patterns (meaning, connection, examples, translation, furigana, #numbers in notes);
- about 20 older questions on them, from exam.json (s "D"), quiz.json and "auth" in the vocabulary files: solve each without the key; exactly one right answer, right reading, right explanation, not too easy for the level.
- Run `python3 tools/words_check.py` and `python3 tools/quiz_check.py`: both must report 0 problems.
If there is not room for all of it, do the passages completely and less of this, and say so.

### 2b. The readings that are heard (the owner's wish of 31 December 2026), in the same run
安い上に was heard as "yasuyuu eni" instead of やすいうえに. Look for such mistakes:
- `python3 tools/say_check.py` compares what goes to the voice with the reading shown. It must end with "to look at: 0". Judge each line: a wrong reading for the voice is corrected in TTSFIX in index.html (what is shown stays as it is); a wrong furigana in furi.json; if only the dictionary is wrong, add the id's line to tools/say_ok.txt (id, tab, the text as shown).
- The script cannot hear. So also read about 100 example sentences as they go to the voice (`python3 tools/say_check.py ID ID ...` shows them) and ask where a phone voice could go wrong: kanji with two readings (上, 方, 間, 辛い, 開く, 一日, 人気, 今日中), and two words that run together in kana (い+う is heard as ゆう; see iuFix). Kana put in place of a kanji can itself join the word before it (母は年の as 母はとしの is heard as はと): when unsure keep the kanji. Go on where the last run stopped: "say" in the progress file.
- After a new rule in TTSFIX, compare the spoken text of all items with the version before: only the intended ones may change.
On day A run the script too when words, patterns or examples were added.

How to judge:
- Change only what is really wrong, misleading, unnatural or impossible to tell from a similar word. What is fine stays exactly as it is: the owner was unhappy when many meanings were changed at once and some got worse. Few or no changes is a good result.
- Never touch a meaning the owner chose: the words in "keep" of the progress file (at least 浸る, 心強い, 好意的, 充実), and words that a commit message names as the owner's correction.
- Write new meanings yourself from the Japanese, not from a book, dictionary, website or older version. Short: verbs end in ～သည်, adjectives in ～သော; two senses separated by ၊.
- Same meaning (synp, synp2) only if one word can stand for the other; when unsure move the pair to relp.
- Never remove or reorder entries of "w" or "k", and never change ids, links or index numbers.

### 3. Progress: tools/meaning_review.json, shared with the Sunday check
Go on where the last run stopped, whichever job it was, and write down the new place. If it does not exist, create it: {"commit": last commit of this run, "part": current part of the vocabulary and kanji, "next": index to start from, "done": [finished parts], "pairs": next synonym pair, "rel": next related pair, "gram": next grammar pattern, "quiz": next older question, "affix": date of the last full check, "read": [ids of reading items judged for difficulty], "kan": next kanji, "say": next example sentence checked for its sound, "log": [{"date", what was read, what was changed}], "keep": ["浸る","心強い","好意的","充実"]}. Add "read", "kan" and "say" if they are missing. Order of parts: N1 words, N2 kanji, N2 words, N3 words, N1 kanji, N3 kanji, N4 words, N5 words, N4 and N5 kanji. "kan" is a separate place for the 40 kanji of day B, beginning with N2.

## Day A: new questions, 54 at most

The owner halved the number on 1 January 2027 (it was 108) so that the quality holds in the long run. Use the room this gives for the second check below, not for more questions. The owner wants good questions rather than many: 54 and the numbers below are upper limits, not targets. Never fill up with a weak question; 30 good ones are a good day. Report the real number.

- 語彙 18 and 漢字 18: each N1 7, N2 5, N3 4, N4 1, N5 1, all in daily items.
- 文法 18: daily items N1 3, N2 2, N3 2, N4 1, N5 1; quiz.json "fill" N1 2, N2 1, N3 1; quiz.json "star" N1 2, N2 2, N3 1.
- Second check: when all are written, go through every question once more from the start: solve it without the key, say for each wrong option why it cannot be right, and read the Burmese against the Japanese. Rewrite or drop whatever is not clearly sound.

Daily items (exam.json, compact separators, ensure_ascii=False, grouped by level N1 to N5): three per level in the order 文法, 語彙, 漢字. If items for today exist, publish nothing and say so.
- Fields: lv; s "D"; t exactly 文法, 語彙 or 漢字; d "YYYY-MM-DD"; n "M月D日"; p []; q array of {q, o, e}; m ""; id = level + "D" + YYYYMMDD, with "-2" for 語彙 and "-3" for 漢字.
- The first of 4 distinct options is correct (the app shuffles). {braces} underline a word; a gap is （　）. `e`: short Burmese, why it is right, what the key word means, what the tempting wrong option means.
- Mix the styles. 文法: form for the gap; ordering (＿＿ ＿＿ ＿★＿ ＿＿, the four pieces as options, the full sentence in `e`, only one possible order). 語彙: gap, closest meaning, usage in four sentences. 漢字: reading, and writing. Never show the reading or meaning of the tested word in the question.
- Tested points come from the app's own lists of that level (data.json, vocab*.json, kanji.json), none that a daily item of the level has tested already, until all have been. New sentences only, never the app's examples or quiz sentences.
- 漢字: every kanji of the tested word stands in kanji.json at that level or an easier one (鍵 and 封筒 are N5 words, but not N5 kanji).
- N5 and N4 text has spaces between phrases.

Grammar quiz (quiz.json), for the patterns with the fewest: `python3 tools/quiz_check.py --few N1 2`, and `--few --star N1 2`.
- fill: {"id":"N1-24","s":[["text",0],["answer",1],["text",0]],"a":"answer","my":"Burmese translation"}; two gaps: a joins them with "…".
- star: {"pre":"text before","ch":["piece1","piece2","piece3","piece4"],"post":"text after","id":"N1-24","my":"Burmese translation"}; pieces in the right order, all different, no other natural order (test every swap; adverbs and time words can move).
- Different sentences for fill, star and daily items; entries stay grouped by pattern. `python3 tools/quiz_check.py` must report 0 problems.

Difficulty: like the hardest questions of that level's real exam, never beyond the level. Wrong options are tempting (same part of speech, near in meaning, form or sound, from the same level) and still definitely wrong. The clue lies in the whole sentence, not beside the gap.

## Both days
- All writing is original, never copied or lightly reworded from past papers, textbooks, websites or news.
- Solve every new or changed question again without the key; check every reading, date, fee and sum. Correctness comes before the count: fewer is fine, say how many. Vary topics and subjects (not always 彼 / 彼女).
- Compare with the version before: only the intended entries changed (day B: apart from `w`, `f`, `j` that the script fills), ids unique, 4 distinct options.
- Raise the version by 1 in ver.txt, APPV in index.html and jlpt-vNNN in sw.js, then `python3 tools/build.py`. If a headless browser is available, open a new or changed item and answer it: no page error.
