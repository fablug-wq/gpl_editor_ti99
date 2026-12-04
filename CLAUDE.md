# Working rules

The GPL editor: a TI BASIC-like editor and GPL assembler for the TI-99/4A,
written in GPL (xga99 syntax). README.md is the user's side, HANDOFF.md
the inside.

```
tools/setup.sh                                  # once: xdt99, ti99-headless
python3 tools/build.py                          # build/GPLEDG.BIN
cd tests && python3 -m unittest test_editor -v  # about 6 minutes
```

- Every change keeps the tests green; a new feature comes with a test in
  the emulator, and new syntax with a corpus line compared to xga99.
- The editor is in GPL; the assembler's heavy work is in 9900 machine
  code (src/fast.a99, xas99 syntax, copied to >2000 and called with
  XML), where speed matters. `BR`/`BS` stay within their GROM (the build
  checks); mind byte versus word operations (`DECT` vs `DDECT`).
- tools/ext/ti99-headless is only read; anything the tests need from
  js99er goes in tools/gram_card.cjs.
- After a change to the editor, `dist/GPLEDG.BIN` is rebuilt
  (`cp build/GPLEDG.BIN dist/`). `dist/EXAMPLES.DSK` holds programs saved
  by the editor (lines in tokens): rebuild it (`tools/mkdisk.py`) after a
  change to examples/ and after any change to the stored form (records,
  tokens: then also the format number after `magic` in disk.gpl, and OLD
  keeps reading the older formats). The tests load it.
- Comments and documentation in English; conversation with Fabrizio in
  Italian.
- Commit messages end with the attribution lines given in the session.
