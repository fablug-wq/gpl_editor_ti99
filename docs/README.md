# GPL Reference Guide / Manuale GPL

This folder also holds [MANUAL.md](MANUAL.md), the manual of the editor.
The files below are the guide to the GPL language.

A beginner's reference to the GPL language of the TI-99/4A, laid out like
TI's *User's Reference Guide* for TI BASIC, in English and in Italian.

| | English | Italiano |
| --- | --- | --- |
| Page (self-contained) | `gpl-manual.html` | `manuale-gpl.html` |
| A4 PDF | `gpl-manual.pdf` | `manuale-gpl.pdf` |
| Source | `src.en.html` | `src.html` |
| Example cartridges and screenshots | `examples/` | `esempi/` |

- `build.py` turns the sources into the pages, inlining fonts, screenshots
  and example programs.
- `fonts/`: Archivo, Source Serif 4 and IBM Plex Mono (SIL Open Font
  License, see the `OFL-*.txt` files).
- `tifont.json`: the console's character patterns, used for the pixel
  lettering on the cover.

The two sources share their stylesheet: a change to the `<style>` block of
one goes in the other too.

## Rebuilding

```
python3 build.py            # both languages; or: python3 build.py en
google-chrome --headless --no-pdf-header-footer --print-to-pdf=gpl-manual.pdf gpl-manual.html
google-chrome --headless --no-pdf-header-footer --print-to-pdf=manuale-gpl.pdf manuale-gpl.html
```

Every example in the manual was assembled with xga99 3.6.5 and run on the
emulated console (js99er, through ti99-headless). After changing a program
in `examples/` or `esempi/`, assemble and run it again
(`python3 xga99.py examples/NAME.gpl -o NAMEG.bin`) and retake its
screenshot before rebuilding.
