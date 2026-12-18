# My Little Robot Employee — book website

Showcase site for *My Little Robot Employee, Volume 1* by M.S. Picton: a blueprint-themed one-pager with an interactive flipbook that reads the book straight from the PDF.

It's plain HTML, CSS and JS with no build step, so it runs on GitHub Pages as-is.

## What's where

```
index.html                 the site
book/mlre.pdf              the book (the flipbook reads this)
book/front-cover.png       front cover (first page of the flipbook)
book/back-cover.png        back cover (last page of the flipbook)
assets/css/style.css       blueprint theme
assets/js/flipbook.js      flipbook (PDF.js + StPageFlip), settings at the top
assets/js/main.js          contents links, gallery lightbox, small animations
assets/img/                web-sized covers and illustrations used on the page
assets/vendor/             PDF.js 3.11 and StPageFlip 2.0.7 (bundled, no CDN needed)
```

## Updating the book

1. Replace `book/mlre.pdf`, `book/front-cover.png` and/or `book/back-cover.png` (keep the same names).
2. If chapter pages moved, edit the `BOOK.chapters` list at the top of `assets/js/flipbook.js`, and the matching `data-pdf-page` numbers in the Contents list in `index.html`.
3. `skipPdfPages: [1, 68]` hides the PDF's own front and back cover pages, because the flipbook uses the cover images instead. Adjust it if a new PDF has a different number of pages.

## Book PDF layout repair (Dec 2026)

The exported *ABSOLUTE MASTER - MLRE1* PDF had drawings running off the bottom of the gallery pages and headings stranded at the bottom of pages. `book/mlre.pdf` is a repaired copy, made with `tools/repair_pdf.py`:

- Chapters 1–5 and the Epilogue each open on their own title page, with the heading centred.
- Each Art Gallery drawing is shown whole, on its own page.
- The Acknowledgements are on one page.
- Body text is a consistent #222.

The story text is the original typesetting, moved as whole lines, and no word was changed. The unrepaired file is kept on the `backup/pdf-original-2026-12-18` branch. To repair a new export the same way, run `python3 tools/repair_pdf.py in.pdf out.pdf` (needs `pip install pikepdf`). The page measurements in the script are specific to that export.

## Release countdown

Until the release date, the reader section shows a countdown instead of the flipbook, and the PDF isn't loaded. At the release time, the page reloads itself and the flipbook appears.

- Change the date: edit `window.MLRE_RELEASE` near the top of `index.html` (currently `2027-02-07T00:00:00+10:00`, World Robotics Day, midnight AEST).
- Preview the flipbook early: add `?preview=book` to the URL.
- Elements marked `data-pre` show only before release, and `data-post` only after.

The PDF is still a public file in this repo (`book/mlre.pdf`), so anyone who goes looking can download it before release day.

## Run it locally

The flipbook loads the PDF over HTTP, so opening `index.html` directly from disk won't work. From this folder:

```
python -m http.server 8000
```

Then open http://localhost:8000.

## Publish with GitHub Pages

Repo **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)`**. The site will appear at `https://<owner>.github.io/<repo>/`.

## Credits

Story © M.S. Picton. Illustrations by Josh. PDF.js (Apache-2.0) and StPageFlip (MIT); licences are in `assets/vendor/`.
