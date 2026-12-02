# type-conversion: the facts of the video (the number source for the YT post)

A VS Code coding video (format 3) has no outside research: its facts are the code on screen and what each run printed,
read off the recording (`2026-12-01 13-50-21.mkv`, the FINAL has the same timeline). Every value below was typed or
printed in the video. Nothing else may appear as a fact on a slide.

Series: Learning Python on AI Engineering Simplified, episode 08 (the file's header comment: `# EP 08 - type() and
Converting Between Types`).

| At | Code on line 3 / 5 / 7 | Printed |
|---|---|---|
| 0:51 | `age = '30'` · `print(type(age))` | `<class 'str'>` |
| 1:41 | `age = '30'` · `new_age = int(age)` · `print(type(new_age))` | `<class 'int'>` |
| 2:05 | `new_age = int(age) + 0.5` · `print(type(new_age))` | `<class 'float'>` |
| 2:45 | `age = 30` · `print(type(str(age)))` | `<class 'str'>` |
| 3:08 | `print(type(print))` | `<class 'builtin_function_or_method'>` |
| 3:23 | `print(type(type))` | `<class 'type'>` |

What he says around them (the transcript in `spine/`): the string '30' is a str; int() parses it into an int ("parse
int, if you're coming from another programming language"); 30 plus 0.5 is a float; str() turns the int 30 back into a
string; everything in Python is an object; print is a built-in function; "the type of a type is a type".
