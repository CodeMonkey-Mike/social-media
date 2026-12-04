# longform-presentation / script: the cold read (a first-time listener checks the script before Mike does)

**What this is:** the step that catches a line Mike would have to decipher. The writer of a script already knows the
system, so the writer cannot tell which lines need explaining. A fresh reader with no context can. The cold read runs
after `lint_script.py` passes and BEFORE the script goes to Mike's gate, and again after any rewrite of more than a line
or two. Rules for writing the lines: `script.md`, "Written for the ear".

**Why (Mike, 2026-12-04, Architecture-decisions):** he recorded CH6 from the first script, then stopped: "it is overload
with data and lacking an explanation", "a blurb without prior context", "if I'm explaining this to somebody in person,
are they going to be wondering what the hell I'm talking about?", and "A lot of times, I'm trying to decipher your
phrasing. How can we stop this from happening going forward?" Every one of those lines had passed the lint. The rule to
write it the way he talks was already in `persona/persona.json` (`write_it_the_way_mike_talks`); nothing checked the
half of it that code cannot see.

## Procedure

1. **Make the listener's transcript** (only the words he says, numbered with the script's own line numbers):
   `python skills/script/spoken_text.py "media/standard/<p>/SCRIPT.md" --out "media/standard/<p>/_qa/cold-read/transcript.txt"`
   (`--from CH<n>` when only the chapters from there on are under review; the earlier ones are printed as context).
2. **Spawn ONE fresh agent** (general-purpose, no conversation context: never a fork, never the session that wrote the
   script) with the brief below, the transcript's absolute path and the report's path
   (`media/standard/<p>/_qa/cold-read/report-<n>.md`).
3. **Fix every LOST line and every STUMBLE** in `SCRIPT.md`, facts and numbers unchanged. A flag that is wrong (the
   script did explain the term) is answered in one line under `## NOTES`, "Cold read", so Mike can see what was left.
   Check section C: if the reader's retelling of a chapter is not the chapter's point, the chapter is rewritten, not
   the line.
4. **Lint again, then read again** with a NEW agent (a reader who has seen the script once is no longer cold). Stop
   when a round comes back with nothing LOST. Three rounds without getting there: tell Mike which lines, don't hide it.
5. The reports stay in `_qa/cold-read/`. The hand-off to Mike says the cold read ran and what the last round found.
6. **A long script can be split between 2 readers to halve the wait** (one read of 14 chapters took 15 minutes): give
   each its own transcript (`--from CH<n>`), so everything before its part is ALREADY HEARD, and tell the first where
   to stop. Never more readers than that, and never split a chapter.
7. **Mike may be waiting to record.** Tell him the script is not final until the fixes are in, hand it over when they
   are, and if a later round finds something, report the line: never change a line under him while he may be reading
   it (`script.md`, "Rewording a chapter he has ALREADY RECORDED").

## The brief (send it as written, with the two paths filled in)

```
You are the first-time listener for a video script. You hear it once, in order, at speaking speed. You can't pause,
look anything up, or see the system it describes.

Who you are: a working software engineer who is curious about AI engineering. You know Python and what an API is. You
have not used LangGraph, LangChain, Claude Code, RAG tools or MCP. You have never seen this channel. You know nothing
about the creator's system beyond what the script itself tells you.

Important: you, the model, do know these fields. The listener does not. Your own knowledge never counts as an
explanation. A term is explained only if the script itself said what it is, in plain words, at or before the moment
it is used.

Read this file: <TRANSCRIPT PATH>
It holds only the spoken words, by chapter. Each line starts with its line number in the script. If the file has an
"ALREADY HEARD" part, that is what the listener heard earlier: read it for context and do not report on it. Report only
on the part marked "UNDER REVIEW" (the whole file when there is no such mark).

Go line by line. For each line, silently say back what it means in your own plain words, using only what the script
has said so far. If you can't, or you had to read it twice, or you had to guess, it is a flag.

Write your report to <REPORT PATH> and also return it as your answer. Plain Markdown, no preamble:

A. LOST (the listener can't follow). For each one: the line number, the words quoted, what is unclear in one sentence,
   and the cause as ONE of:
   - TERM: a word or name used before the script explained it (say which word)
   - SETUP: a result, a number or a decision arrives before the listener knows what it is about
   - SHAPE: the sentence is built for the eye (a fragment, a definition packed between commas, the point saved for the
     end, too many ideas in one sentence)
   - VAGUE: "it", "that", "this", "a file", "the record": the listener can't tell what it points to
   - JARGON: an insider word a plain word could replace
   - NUMBER: a figure whose meaning is not said (what it counts, out of what, why it matters)
   Then a plain-spoken rewrite of that line. Keep every fact and every number exactly. Add no facts.
B. STUMBLES (followable, but it took effort): the same format, shorter.
C. PER CHAPTER: one sentence saying the chapter's point, the way the listener would retell it to a friend. If you
   can't retell it, say so.
D. SAME THING, TWO NAMES: anything the script calls by more than one name.
E. THE POINT: for each chapter about something the creator HAS or USES, quote the line that says straight out what he has
   and how many ("I have one eval, on one of my 7 agents"), and say how many lines in it comes. If no line says it, or it
   comes after the explanation, write "never says it" or "says it late".

Rules: be blunt and do not praise. Do not report typos or matters of taste. Before you flag a term, check that the
script did not explain it earlier. A clear line gets no mention. A chapter with nothing lost gets "nothing lost".
```

## Reading the report

- **TERM, SETUP and NUMBER flags are the ones Mike raised himself** ("what is points?", "what is meant by batch graph?",
  "what file can I open?", "what are we referring to as the prompt?"). Fix them by adding the plain sentence, never by
  cutting the fact.
- **Section E is Mike's second complaint** (2026-12-04: "it seems we like to beat around the bush without getting straight to
  the point ever"): a chapter that explains how a thing works and never says what he has, or how many. Fix it by moving
  the count to the chapter's first line, and check the count against the code or the record first.
- **A fix usually adds words.** Say so when the runtime grows, with the new word count (`spoken_text.py` prints it).
- **The cold reader is not Mike.** It cannot hear whether a line is in his voice; that is the persona's job
  (`spoken_voice`) and his gate.

## History

- 2026-12-04, built on Architecture-decisions after Mike recorded CH1 to CH9 from a script he had to decipher. Round 1
  on the reworded CH6 to CH19 (198 spoken lines): 3 lost (a count of clips the listener could not square with a count
  of labels, a qualifier with no reason given, two names that sound the same aloud), 19 stumbles, 13 things with two
  names, 4 names with two meanings. It also caught 2 lines that contradicted each other and a promise the closing list
  did not keep, which no lint could have. The fixes took the chapters from around 3,200 to around 3,580 words.
