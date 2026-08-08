# Icelandic ↔ English for Linux and Windows (GoldenDict-ng)

The macOS build ships as Dictionary.app bundles. For Linux and Windows the same
data ships as **StarDict**, read by [GoldenDict-ng](https://xiaoyifang.github.io/goldendict-ng/).

You get the same dictionaries and, importantly, the same select-a-word-and-look-it-up
workflow macOS gives you natively — GoldenDict calls it **Scan Popup**.

| Bundle | | |
|---|---|---|
| `IcelandicEnglish` | Íslensk-ensk orðabók (Ís-en) | 107,898 entries |
| `EnglishIcelandic` | Ensk-íslensk orðabók (En-ís) | 119,135 entries |
| `EnglishIcelandicENRICHED` | En-ís+, ÍNO-enriched | 119,135 entries — **local only**, see below |

The Icelandic side is indexed with BÍN, so `hestinum` finds `hestur` and
`bókanna` finds `bók`. You do not have to know the lemma.

## Which bundles you can download

The first two are **CC BY-SA 4.0** throughout and ship in the release zip.

`EnglishIcelandicENRICHED` folds in **Íslensk nútímamálsorðabók**, which is
CC BY-NC-**ND** 4.0. The NoDerivatives clause forbids distributing converted
versions, and a StarDict set is a conversion just as much as a `.dictionary`
bundle is — so it is never released. Exactly as with `make install-local` on
macOS, you build that one yourself:

```bash
python scripts/build_dict.py --all --with-ino
./scripts/package_goldendict.sh
```

The script puts it in `dist/goldendict-local/`, separate from the release
folder, and never zips it. Point your own GoldenDict at that folder; do not
publish it.

## 1. Install GoldenDict-ng

Not the original GoldenDict — the maintained `-ng` fork. Both are packaged
widely; on Linux prefer your distro package or the Flatpak, on Windows use the
installer from the project's releases page.

## 2. Add the dictionaries

1. Download `IcelandicEnglish-GoldenDict-<version>.zip` from the
   [releases page](https://github.com/Josolon/icelandic-english-dictionary/releases)
   and unzip it somewhere permanent — the files are read in place, not copied.
2. In GoldenDict: **Edit → Dictionaries → Sources → Files → Add…**
3. Select the unzipped `goldendict` folder (and `goldendict-local`, if you
   built it).
4. **Apply**. Indexing takes a minute or two the first time; GoldenDict builds
   its own index cache beside the files.

Both directions are separate dictionaries, so GoldenDict shows both in one
result page when a word exists on both sides. Under **Dictionaries → Groups**
you can put Ís-en and En-ís in one group and switch to it with a single key.

## 3. Apply the stylesheet

StarDict has no stylesheet slot, so the CSS ships separately. Without it the
entries are readable but unstyled — no declension tables, no section headings,
no idiom lists.

Find your configuration folder:

| OS | Path |
|---|---|
| Linux | `~/.goldendict` or `~/.config/goldendict` |
| Windows | `%APPDATA%\GoldenDict` |
| macOS | `~/Library/Application Support/GoldenDict` |

**Recommended — as an addon style, which leaves your own styling alone:**

Create `styles/IcelandicEnglish/` in that folder and put `article-style.css`
inside it:

```
<config folder>/styles/IcelandicEnglish/article-style.css
```

Then pick **IcelandicEnglish** under **Edit → Preferences → Appearances → Style**.

**Alternative:** append the contents of `article-style.css` to the
`article-style.css` sitting directly in the config folder. Everything is scoped
to `.isen-article`, so it will not disturb your other dictionaries — worth
noting, because the class names inside (`.translations`, `.idioms`, `.examples`)
are generic enough that unscoped they would.

Restart GoldenDict either way — it only reads styles at startup.

The stylesheet includes a dark-mode block via `prefers-color-scheme`, and
shrinks the declension tables below 520px so they fit popup width.

## 4. Turn on Scan Popup — the Look Up equivalent

**Edit → Preferences → Scan Popup.** Two modes worth knowing:

- **Instant popup** on selection.
- **Scan Flag** — a small icon appears next to your selection and only expands
  into the full article if you click it. Much less intrusive when you are
  reading continuous text.

On **Linux/X11** this is genuinely better than macOS: X11's PRIMARY selection
means merely highlighting a word fires the lookup, with no keystroke at all.

On **Windows** it works from the clipboard via a configurable global hotkey.
Selection-based lookup is reliable; the hover-without-selecting mode is hit or
miss in Chromium- and Electron-based apps.

### If you are on Wayland

Global hotkeys and Scan Flag do not work under native Wayland — the compositor
deliberately withholds the global input access they need. GoldenDict-ng defaults
to native Wayland from 25.12.0 onward for HiDPI reasons, so you may need to opt
out. Their [own Wayland notes](https://xiaoyifang.github.io/goldendict-ng/topic_wayland/)
recommend forcing X11 mode:

```bash
QT_QPA_PLATFORM=xcb goldendict
```

For the Flatpak, set the same variable with Flatseal or `flatpak override`. The
in-window lookup works fine under native Wayland either way — it is only the
select-anywhere-on-screen behaviour that needs XWayland.

## Notes and limitations

- **Icelandic characters.** No fold-stripped duplicates are emitted; GoldenDict
  normalises at search time, so `bokanna` finds `bókanna`. Selecting real text
  matches the index directly.
- **Three classes the macOS CSS misses.** Converting surfaced that the generated
  XML emits `.geo-note`, `.idiom-sense` and `div.idioms`, none of which
  `src/shared/Dictionary.css` styles — it still only has `details.idioms`, from
  before the build went fold-free. The GoldenDict stylesheet styles all three.
  The gap is still open on the macOS side.
- **Inline greys.** The generated XML hardcodes `#555`/`#666` on grammar labels.
  Inline styles beat the stylesheet, so the dark-mode block overrides them with
  `!important`. That is the one place the CSS shouts.
- **Disk size.** Each body ships as `.dict.dz` — dictzip, which is ordinary gzip
  plus a chunk table that lets GoldenDict seek to a single article instead of
  inflating the whole file.

## Attribution

The glossary is CLARIN Iceland / Stofnun Árna Magnússonar, CC BY-SA 4.0.
Morphology is BÍN (Miðeind ehf.) — see `CREDITS.md` for BÍN's required verbatim
credit line. English definitions are Open English WordNet. The ÍNO-enriched
bundle additionally uses Íslensk nútímamálsorðabók, CC BY-NC-ND 4.0, and is not
redistributable. The build scripts are MIT.

## Rebuilding from source

```bash
python scripts/build_dict.py --all          # add --with-ino for the En-ís+ bundle
./scripts/package_goldendict.sh v1.3.0
```

`scripts/verify_stardict.py` reads a built set back independently of the writer
and checks sort order, offset integrity and UTF-8 validity:

```bash
python3 scripts/verify_stardict.py dist/goldendict/IcelandicEnglish --lookup hestinum
```

The check that matters is that an *inflected* form resolves, not the lemma.
