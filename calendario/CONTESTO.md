# Calendario 2027: context for continuing this work

## What exists
- `Calendario_2027_onomastici.pdf` (repo root): 12-page A4 wall calendar in Italian, one month per page.
- `calendario/make.js` builds that PDF. Run it with `node calendario/make.js` (needs Node.js and `playwright` with Chromium installed).

## Design (based on a reference photo of a spiral wall calendar)
- Top ~158 mm of each page is the picture area. It is a light-grey placeholder with a curved white wave at the bottom edge.
- Below it: the year and the month name on the right, then a Monday-first grid (Lunedì to Domenica).
- Weekday cells are lavender, weekend cells pink, Sundays in red.
- Italian public holidays are labelled in small red text (Pasqua 2027 is 28 March, Pasquetta 29 March).

## Name days (onomastici)
Labelled "San/Santa <name>*" in the day square. Each has an asterisk note in Italian at the bottom of that month's page.
| Day | Label | Saint in the note |
|---|---|---|
| 17 Mar | San Patrick* | San Patrizio |
| 8 Apr | Santa Julia* | Santa Giulia Billiart (chosen by the user) |
| 18 May | San Eric* | Sant'Erico IX of Sweden |
| 24 Jun | Santa Ivana* | San Giovanni Battista (Ivana is the female form of Ivan/Giovanni) |
| 17 Jul | Santa Charlotte* | Santa Carlotta della Risurrezione, Martyrs of Compiègne (chosen by the user) |
| 26 Sep | San Cosmo* | San Cosma (with his twin Damiano) |
| 1 Nov | San Furio* | No saint, so celebrated at Ognissanti |

## Photo collages (done)
- `node calendario/make.js <photoDir> [out.pdf]` builds the calendar with photos. Needs `sharp` as well as `playwright`. Without arguments it still builds the photo-free template in the repo root.
- Photos are grouped by the month in the file name; exact duplicates are skipped.
- Collages are laid out in the top 210 x 146 mm (the wave hides everything below that), with 1.2 mm white gaps.
- `LAYOUT` at the top of `make.js` holds the hand-tuned tile positions and crop focal points per month. Months without an entry, or whose files changed, use an automatic layout.
- The user is fine with the lower half of the body being cropped; keep the face and upper body in shot.
- Photos and the photo PDF are kept out of the repo on purpose (public website). `calendario/foto/` and `calendario/out/` are git-ignored.
- Nunito is bundled in `calendario/fonts/` so the build works offline.
- Cover page (first page, only when photos are given): all photos in date order, 4 per row, with a white wavy band across the middle reading "2027" and "Un anno di Cosmini". Title, subtitle and per-photo face heights (`COVER_FY`) are at the top of the photo section in `make.js`.
