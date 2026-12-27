# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Vietnamese for the Garmin Fenix 3 HR international model (part `006-B2413-00`, stock firmware 5.60): a patched firmware (glyphs, emoji, text decoder) plus a menu language file. Code, comments, docs and commit messages are in Vietnamese. This is a real watch that can be bricked, and only one unit has ever been flashed.

## Commands

Needs Windows, Python 3, `pillow`, `capstone`. There is no lint or test framework; the tests are standalone scripts.

**Run everything from inside `tools/`** (scripts use relative paths such as `../goc`), except the two install scripts, which run from the repo root.

```sh
cd tools
sh dung_firmware.sh            # Git Bash: build out/GUPDATE.RGN from stock 5.60 (downloads it if missing)
python thu_thong_bao.py 0      # notification test at one font size, 0..4 (no argument = all); expect "TỔNG LỖI 0"
python dung_ban_dich.py 03.36  # rebuild out/vietnam.ln2; needs a built GUPDATE.RGN; number must exceed the one on the watch
python xem_chu.py OUT_DIR      # render glyphs to PNG
python hinh_readme.py          # redraw README images
```

```sh
python -I tools/cai_firmware.py --root TEST_DIR   # dry run; TEST_DIR needs GARMIN/GarminDevice.xml
python -I tools/cai_firmware.py                   # flash firmware + language file (backs up the watch first)
python -I tools/chep_ban_dich.py                  # copy the language file only
```

The last two write to a physical watch: ask the user first. The watch must be set to English before plugging in, otherwise activity names stay stuck in the old language.

`out/vietnam.ln2` is tracked in git; `*.RGN` files are not.

## Build pipeline

```
goc/fenix3HR_560.rgn ─tai_firmware.py→ goc/GUPDATE-goc-5.60.RGN
  → dung_0_nen.py        out/tam/buoc-0.RGN  Vietnamese glyphs into 5 fonts, language slot 15 (was Greek)
  → dung_1_net_chu.py    out/tam/buoc-1.RGN  redraw composed glyphs (vn.py, vn2.py)
  → dung_2_thong_bao.py  out/GUPDATE.RGN     decoder patches (ghep_dau.py), emoji (emoji.py)
  → check_accept.py      replays the watch's own acceptance check
dich/cau-dich.tsv + goc/gioi-han.json ─dung_ban_dich.py→ out/vietnam.ln2
```

Two independent text paths: menus come from `vietnam.ln2`; notifications are drawn straight from the fonts in firmware. A translation change needs only the `.ln2`; a glyph or emoji change needs a firmware rebuild.

Shared modules: `font.py` (font format), `enc.py` (glyph compression), `pix.py` (stock fonts), `cau_dich.py` (translation table and width measurement; reads both the stock and built firmware at import). `gia_lap.py` is a small Thumb-2 emulator that runs the watch's real machine code for `thu_thong_bao.py`.

## Firmware invariants

- Strip the 0x3c-byte outer RGN wrapper. With it, the watch misreads the model and silently deletes the file.
- All bytes must sum to 0 mod 256 (fix the last byte).
- Keep version number 5.60.
- File offset = code address − 0x1000, after the wrapper is stripped. `docs/ky-thuat.md` lists offsets; code comments mostly use addresses.
- All addresses belong to this one firmware and model.
- Emulation does not prove screen layout or the install itself. Say what was only emulated, and render output images and look at them.

Before porting to another watch, read `docs/bai-hoc.md` (lessons from Fenix 3 HR and Forerunner 920XT).

## Translation rules

Edit column 3 of `dich/cau-dich.tsv`; follow `dich/cach-dich.md` (never mix English and Vietnamese in one label; activity names at most 23 bytes).

## Experimental variants (research stopped 23/12/2026, never flashed)

- Vietnamese + Chinese: `han_font.py`, `dung_menu_hoa.py`, `dung_3_han.py`, `tools/han/*.rs`, tested by `thu_han.py`; see `docs/ban-anh-hoa-viet.md`.
- Vietnamese on China-region firmware 5.40: `dung_apac.py`, `tools/apac/*.rs`, tested by `thu_apac.py` and `thu_o_tep.py`; see `docs/ban-apac.md`.

Both need Rust (`thumbv7em-none-eabi`) and `unicorn`, and are installed with `cai_firmware.py --hoa` / `--apac`.

## Privacy, copyright, sibling repo

- Never commit Garmin firmware, `_luu-tru/` (watch backups with GPS tracks and device number), or files derived from Windows fonts (`out/hanzi.bin`).
- This is the clean public copy. `_luu-tru/garmin-fenix3hr-cu/` (git-ignored) is the older **private** repo, kept whole with its own `.git`; it holds personal watch data, so copy nothing from its history or its `_luu-tru/` into this repo. It holds material absent here: the comparison against Garmin's official Vietnamese (`dich/chinh-hang.tsv`, `tools/trang_so_sanh.py`) and local watch backups.
