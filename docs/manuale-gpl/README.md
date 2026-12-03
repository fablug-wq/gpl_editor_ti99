# Manuale GPL (beginner's guide to GPL, in Italian)

A beginner's reference to the GPL language of the TI-99/4A, laid out like
TI's *User's Reference Guide* for TI BASIC. It is written in Italian.

- `index.html`: the manual, one self-contained page (fonts, screenshots and
  example programs inlined). Open it in a browser.
- `manuale-gpl.pdf`: the same page printed on A4.
- `src.html`: the source of the page; `build.py` turns it into `index.html`.
- `esempi/`: the nine example cartridges of Part III (`.gpl`) and their
  screenshots, taken on js99er through ti99-headless.
- `fonts/`: Archivo, Source Serif 4 and IBM Plex Mono (SIL Open Font
  License, see the `OFL-*.txt` files).
- `tifont.json`: the console's character patterns, used for the pixel
  lettering on the cover.

## Rebuilding

```
python3 build.py
google-chrome --headless --no-pdf-header-footer --print-to-pdf=manuale-gpl.pdf index.html
```

Every example in the manual was assembled with xga99 3.6.5 and run on the
emulated console. After changing a program in `esempi/`, assemble and run it
again (`python3 xga99.py esempi/NAME.gpl -o NAMEG.bin`) and retake its
screenshot before rebuilding.
