
## Encoding

By default beacon replaces invalid UTF-8 and reports how many lines were affected
(`undecodable`). `beacon summary FILE --strict` exits 4 instead (files only, not stdin).
