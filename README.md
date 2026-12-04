# zeyunlu.github.io

My personal website: <https://zeyunlu.github.io>

One page, built with Jekyll, served by GitHub Pages from `master`.

## Layout

| Path | What it is |
|---|---|
| `_pages/about.md` | The page content |
| `_layouts/home.html` | The whole document: head, theme toggle, masthead, footer |
| `assets/css/site.css` | All styling; light and dark palettes as custom properties |
| `assets/js/theme-toggle.js` | Theme switching, no dependencies |
| `script/verify.py` | Pre-deploy checks |

## Build

```bash
bundle install
bundle exec jekyll serve
```

## Checks

`script/verify.py` reads the built `_site/` and fails on: a stale build, any
link missing `target="_blank"` or `rel="noopener noreferrer"`, a wrong link
target, text that drops below WCAG AA contrast (recomputed from the CSS custom
properties rather than trusted), or a page over its transfer budget.

```bash
bundle exec jekyll build && python3 script/verify.py
```

## Third party

- [Jekyll](https://jekyllrb.com) builds the site
- Type is [Inter](https://rsms.me/inter/) and
  [Fraunces](https://fonts.google.com/specimen/Fraunces), both SIL OFL, served
  by Google Fonts
- [Plausible](https://plausible.io) for analytics
- The three profile icons follow each service's own mark

See `LICENSE` for the notice this repository carries from its history.
