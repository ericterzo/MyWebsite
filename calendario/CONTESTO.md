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

## Next step (not done yet)
Fill each month's picture area with a collage of only that month's photos. The month comes from the date in each photo's file name.
- Separate the photos with a thin border.
- Crop as needed, keeping the person (a baby) fully in the shot.
- Ask the user what to do with months that have no photos.
