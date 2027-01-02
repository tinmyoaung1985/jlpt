# Before every push: python3 tools/build.py

After any change to a .json file, and after raising the version in its three places, run `python3 tools/build.py` as the last step and commit what it changes: the files in `exam/` and the line with HV and HH in index.html. This belongs to raising the version, so it is part of every job, also where the job says to change only certain files. exam.json stays the file to edit; the files in `exam/` are made from it and are never edited by hand. Thanks to this step people load about 0.1 MB after a new version, without it about 2.5 MB. After the push `python3 tools/build.py --check` must say "build up to date".

# The game (folder game/, since v323)

The button ゲーム opens game/index.html over the app. It has no words of its own: it asks window.GAME in index.html, which makes the questions from vocab, kanji and grammar with the quiz's own code, and every answer goes into the same records. So a corrected meaning is corrected in the game too. 意味, 混同語, 同音異義語, 漢字の意味 and 漢字の読み方 were moved there from the quiz page (the owner's wish of 2 January 2027): do not put their buttons back.
One thing a file: story.js sentences, people.js characters, house.js house, colors.js colours, life.js his life, scene.js landscape, sound.js and voices/ sounds, music.js tunes, questions.js which kind at which step, game.js rules, style.css look. Change only the file concerned; tools/build.py writes the fingerprints.

# Furigana in passages and questions (the owner's wish of 31 December 2026)

Show a reading only where it is really needed, because one reading can make a question easy. tools/exam_furi.py does this by itself: only words with a kanji beyond the level, once per item. Never add readings by hand, in brackets either, and never for a word that a question asks about.

# Notes under a passage (the owner's wish of 2 January 2027)

A word far above the level of its passage gets a note: a short explanation in easy Japanese in tools/exam_notes.json, which exam_words.py puts under the passage. This belongs to every job that adds or changes passages, the weekly reading job too, also where the job says to change only certain files. "Far above" = not understandable from its kanji or the sentence, or not in the N1 list and needed to follow the text. Words only slightly above the level get null. So do words whose meaning can be guessed from their kanji or the sentence (当社, 国際交流): the owner leaves these without a note on purpose, because guessing is part of the exercise. Explain every word the script names as "needs a note" or set it to null, so that none is left open. There is no fixed number: judge by what the passage needs. About five or six is fine, fewer when fewer words need one, more when it really helps; never add notes just to reach a number.

# Question standard

The model for every question in the app: new ones, and older ones when they are reviewed.
N1 is taken from the official sample paper the owner chose (studied 30 December 2026). The finished example of it in this repo is `mock.json` (set N1M1, 71 questions): read the items of the same 問題 there before writing.
Take over the format, length, difficulty and way of thinking. Never copy or lightly reword any text, sentence, option set or topic from the sample, from past papers or from `mock.json`.

## All question types
- The four options have the same shape: same part of speech, similar length and ending. The right one must not stand out by being longest, most careful or the only one with a certain ending.
- A wrong option fails for one reason that can be named (collocation, connection, nuance, a changed cause / subject / degree / condition). It is definitely wrong, never merely weaker.
- Try every option in the sentence, thinking of rare but correct uses too (実を挙げる is a real expression, so 挙げる cannot be a wrong option for 実を結ぶ).
- Sentences sound like newspapers, business, essays and real speech; subjects and situations vary.
- Explanations in Burmese: why the answer is right, then what each tempting option means or goes with.

## N1, by type
- 問題1 reading: one short sentence, one word underlined. Options are all believable readings: long / short vowel, voiced / unvoiced, another reading of the same kanji; for verbs and adjectives, readings of other words with the same ending (赴く: おもむく・あざむく・かたむく・そむく).
- 問題2 word in context: the collocation decides. In a set of 7: about one noun set whose kanji look or mean alike, one prefix or suffix item, the rest verbs, adverbs, な-adjectives and set phrases.
- 問題3 closest meaning: the other options also fit the sentence, but mean something else.
- 問題4 usage: the word in four full sentences. The three wrong ones are natural sentences in which a different word belongs (one from the literal kanji meaning, one from a near-synonym).
- 問題5 grammar form: formal, written and spoken lines mixed. The wrong forms are N1 / N2 patterns that fail on connection or on what may follow. At least one item turns on the ending of the sentence, one on a conversation, one on polite language.
- 問題6 ordering: four pieces, ★ in the third place, one natural order only (test all orders); the pattern is split over two pieces.
- 問題7 text with 5 gaps, about 500-700 characters: a connective, sentence endings that carry the writer's attitude, a form that depends on an earlier paragraph. The text as a whole decides, not the one sentence.
- 問題8 short text, about 200 characters, 1 question: what the writer most wants to say, or what fits the content. One in four is a business letter or notice.
- 問題9 medium text, about 500 characters, 3 questions.
- 問題10 long text, about 1000 characters, 4 questions.
- 問題11 A and B, about 200-300 characters each on one matter: what both say, how each sees one point, the stand of each.
- 問題12 argument, about 900-1000 characters, 4 questions; the last asks for the main claim.
- 問題13 table or notice with about 8 lines and notes under it, 2 questions: a named person with a situation; one asks to count or combine, one to calculate or compare. The line that looks best at a glance fails on a condition in the notes.

Wording of reading questions at N3, N2 and N1: plain style, as in the official N3 sample (2018): 「…とあるが、なぜか／何か／どういうことか」「…はどれか」, never 「…とありますが、…ですか」, also when the passage itself is in です・ます.

Reading texts at N1: a concrete scene or common view first, then a turn, then the writer's view, often implied. Questions point at an underlined phrase: ①「…」とあるが、なぜか / どのようなことか / 何を指しているか. In the data, wrap the phrase in {braces} with its number, `{①考えが変わった}`; the app underlines it. The right option says it in other words. Notes under a text: as many as the passage needs (no fixed limit), only words above the level that stand in kanji.

## N2, N3, N4, N5
Full model sets of every level are in `mock.json` (N2M1, N3M1, N4M1, N5M1, written 31 December 2026): number and order of the 問題 as in the real paper. `k` 1 = reading, 2 = writing (no furigana on the options).
Models in this repo, written after the official sample papers of each level (commit 0a05de3): the last entries of `auth` in vocab_n2.json to vocab_n5.json (reading `yomi`, writing `hyouki`, compounds `gokei` at N2, gap `bunmyaku`, closest meaning `iikae`, usage `yoho`), the last cloze texts in vocab.json `auth.passages` (field lv), and in exam.json N2R929833 and N2R5ffccd (A and B), N3Re24305 (short), N3Rab56da (medium), N3R0b3a38 (information), N4Ra04750 (short), N4R2d504e (information). Read those of the level and type before writing, and match format and length.
- The sentence is short and concrete at N5 and N4, with spaces between phrases and simple kanji; longer and closer to N1 in manner at N2. Words, grammar and kanji stay within the level.
- When two people speak in a question, each stands on a line of its own (\n in `q`) with the speaker in front of the 「: `A「…」\nB「…」`, or 社員 / 部長 where the role matters (the owner's wish, 2 January 2027).
- N5 and N4 are written with a space between phrases, everywhere: questions, options, passages, tables, ordering pieces (「きのう、友だちと 海へ 行って、しゃしんを とりました。」). After adding or changing N5 or N4 text in exam.json, quiz.json or the vocabulary files run `pip install fugashi unidic-lite`, then `python3 tools/wakachi.py`: it puts the spaces into text that has none. Then read the new sentences: a word in kana can be cut in the wrong place. N3, N2 and N1 have no spaces.
- N5 and N4 closest meaning: the whole sentence is underlined and the options are whole sentences.
- Writing questions: the wrong spellings use look-alike kanji or kanji with the same reading, all of that level or easier.
- The rules under "All question types" hold for every level.

## Underlined phrases in reading passages (the owner's wish of 2 January 2027), N1 to N4, N5 where it fits
- A question about a sentence or phrase of the passage underlines it there, as the real exam does: the same {braces} in the passage and in the question, without 「」 around it: `{①意外な答え}` and `{①意外な答え}とありますが、…`. Numbers ①②③ in the order of the passage, only when there are two or more. A phrase that stands in 「」 in the passage keeps them inside the braces. Not for a word that occurs several times, and not for tables.
- 内容理解 has at least one such question, 長文 and 主張理解 at least two.
- The right option never repeats the words of the underlined phrase or of the sentence that gives the answer: it says the same in other words. The wrong options borrow words of the passage and change the cause, subject or degree.
- Older items get this when their turn comes in the review of older items.

## Level check before publishing (the owner's wish of 31 December 2026: check against the real level, publish the hard ones)
Every new question or passage goes through this check after it is written. Only what passes is published.
1. Type: only types the real exam of that level has. Reading, with the length of the passage in characters (jlpt.jp, 大問のねらい):
   - N1: 短文 200, 内容理解 500, 長文 1000, 統合理解 600 (A and B together), 主張理解 1000, 情報検索 700
   - N2: 短文 200, 内容理解 500, 統合理解 600, 主張理解 900, 情報検索 700 (no 長文: 主張理解 is the long one)
   - N3: 短文 150-200, 内容理解 350, 長文 550, 情報検索 600 (no 統合理解, no 主張理解)
   - N4: 短文 100-200, 内容理解 450, 情報検索 400
   - N5: 短文 80, 内容理解 250, 情報検索 250
   `python3 tools/level_check.py ID ID ...` with the new ids must say 0 outside.
2. Not above the level: the tested word, pattern or kanji is of that level, and everything needed to find the answer is of that level or easier.
3. Not below the level: a learner who has only passed the level below must not be able to answer it. If the tested point is of a lower level, or the answer can be found by matching words, it is too easy: rewrite it.
4. Beside the real thing: put the question next to the model of the same type and level (named above). It must be at least as hard in the thinking it asks for. For each wrong option name the reason a learner of that level would choose it; an option nobody would choose is replaced.
5. A question that fails is rewritten once or twice, then dropped. Fewer good questions are better than the full number. If too few pass on a day, publish nothing that day and say so.

## Older questions
When older questions are reviewed, bring those that fall short up to this standard: an option that drops out at a glance, a right answer that stands out, a clue beside the gap, a second possible answer, an unnatural sentence. Keep the tested point, the id and the place in the file; change the sentence, the options or the explanation. A question that already meets the standard stays as it is.

### Older reading items: a few at a time (the owner's wish of 31 December 2026)
Many older 読解 items are shorter or easier than the real exam. They are brought up to it little by little, one by one, never all at once.
- Done on Tuesday and Thursday by the weekday job, and on Sunday by the weekly check of the whole app: 5 items each time, one from each level N1 to N5. The right length is not enough: judge also whether each is too easy for its level (tools/WEEKDAY.md, day B). Take them from `python3 tools/level_check.py` (it lists every item still outside), the furthest from its length first; when a level has none left, take one more from the level with the most. No other job changes older items.
- Keep the id, the place, the title and the subject. Write the passage up to the real length, add the conditions or the turn in thought that make it hard, renew the questions and explanations to fit, and put it through the level check above. Solve it again without the key.
- 長文 does not exist in the exam at N2, N4 and N5. At N2 turn it into 主張理解 (t "主張理解": the writer's argument, last question on the main claim). At N4 and N5 shorten it to 内容理解.
- Then run exam_words.py, raise the version, build and push. Report only the numbers: how many were improved at each level and how many are left.
- In new items too, this list of types and lengths goes before what an older job text says: no new 長文 at N2, N4 or N5; the long passage at N2 is 主張理解.
