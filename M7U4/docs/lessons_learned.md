---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/lessons_learned.md
---

# Cypher Syntax

42N81: Syntax error or access rule violation - missing request parameter
Expected $`rules`, but got nothing.
Show more
To set your missing parameter run:
:param { rules: "your_value_here" }
See other examples of the correct syntax below:
:param {luckyNumber: 17}
set $luckyNumber to be 17 (integer)
:param {myFloat: 3.0}
set $myFloat to be 3.0 (float)
:param {num: rand() * 3.0}
set $num to a random number between 0 and 3
:param {name: "Ninetales", caught: date("1996-09-27")}
set $name to "Ninetales" and $caught to a date in 1996.
