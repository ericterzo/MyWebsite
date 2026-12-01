# Verdant Outpost Games website (www.verdantoutpost.com)

Static site, published by GitHub Pages from `.github/workflows/pages.yml`.

## Preview first, then publish

- **Live site:** the default branch (`claude/amazing-meitner-is3b7j`). Whatever is on it is what visitors see.
- **Preview:** the `preview` branch, published at https://www.verdantoutpost.com/preview/ with a red PREVIEW marker and hidden from search engines.

Make every change on `preview` first and push it, then ask Eric to check the preview. Only when he approves, merge `preview` into the default branch (a fast-forward) and push: that publishes it. Never push unapproved changes to the default branch.

## Notes

- The pages came from the IONOS website builder, so most of the HTML is the builder's generated markup. Hand-written additions live in `assets/` (`site.css`, `site.js`, `contact.js`); the home and A Tavola! pages are mostly hand-built (`vo-` classes).
- Paths are relative, so the site works both at the root and under /preview/.
- The contact form sends through Web3Forms (`data-access-key` in `contact-us/index.html`).
- The A Tavola! strategy guide is built from `tools/strategy-guide/guide.html` with `node tools/strategy-guide/build.cjs`.
