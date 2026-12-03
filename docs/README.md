# GPL Reference Guide / Manuale GPL

This folder also holds [MANUAL.md](MANUAL.md), the manual of the editor.
The files below are the guide to the GPL language.

A beginner's reference to the GPL language of the TI-99/4A, laid out like
TI's *User's Reference Guide* for TI BASIC, in English and in Italian.
Its examples are written for the GPL Editor (numbered lines, RUN, RTN); a
chapter shows what changes when GPL is written on a PC for xga99, and how
mkcart turns an editor listing into a cartridge.

| | English | Italiano |
| --- | --- | --- |
| A4 PDF | `gpl-manual.pdf` | `manuale-gpl.pdf` |
| Page (self-contained) | `html/gpl-manual.html` | `html/manuale-gpl.html` |
| Source | `html/src.en.html` | `html/src.html` |
| Example programs (editor listings) and screenshots | `html/examples/` | `html/esempi/` |

The PDFs are the pages printed. Everything the HTML edition needs is in
`html/`:

- `build.py` turns the sources into the pages, inlining fonts, screenshots
  and example programs.
- `fonts/`: Archivo, Source Serif 4 and IBM Plex Mono (SIL Open Font
  License, see the `OFL-*.txt` files).
- `tifont.json`: the console's character patterns, used for the pixel
  lettering on the cover.

The two sources share their stylesheet: a change to the `<style>` block of
one goes in the other too.

## Rebuilding

In `html/`:

```
python3 build.py            # both languages; or: python3 build.py en
google-chrome --headless --no-pdf-header-footer --print-to-pdf=../gpl-manual.pdf gpl-manual.html
google-chrome --headless --no-pdf-header-footer --print-to-pdf=../manuale-gpl.pdf manuale-gpl.html
```

Every example in the manual was typed into the GPL Editor and run on the
emulated console (js99er, through ti99-headless, as the tests do). After
changing a program in `html/examples/` or `html/esempi/`, type it into the
editor again, RUN it and retake its screenshot (256x192 PNG, same name)
before rebuilding.
