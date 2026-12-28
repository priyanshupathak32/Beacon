# Failure lab: corrupt encoding (28 Dec 2026)

Broke it: two log lines with invalid UTF-8 (`\xff\xfe`, `\xfe\xff`) in the path.
- Strict decoding: `UnicodeDecodeError ... byte 0xff in position 455`. Raised while
  iterating (a chunk is decoded when read), not at open().
- beacon (errors="replace"): no crash, but both bad paths became `/caf��` and `top`
  counted them as one key (count 2). `summary` showed skipped 0 and looked clean.
- Different bad bytes collapse into the same replacement character: information lost.

Tradeoff: strict = never wrong but one bad byte kills a long job; replace = job survives
but hides damage. Decision: keep replace, count lines containing U+FFFD, show it as
"undecodable" in summary and JSON. Not solved: `top` still merges such paths.
Possible later step: a `--strict` flag that exits non-zero instead.

Memory (same day): 2M lines, 264 MB file. Stream 29 MB, readlines() 393 MB.
