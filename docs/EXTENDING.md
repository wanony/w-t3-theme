# Extending the theme

Build and preview locally first. Never publish a screenshot of a real T3 session or include a private sprite/reference directory. Use art you own or can redistribute.

## Add a model/provider alias

1. Open `scripts/build_themes.py` and add a distinctive, lower-case substring to the matching row in `MASCOTS`. Match what T3 displays in the composer, not the vendor's API model ID.
2. Avoid short ambiguous aliases. Later matching rows can override earlier ones. Gemini is row 0 and is the fallback; check an unfamiliar model still uses it.
3. Add a representative label to `MODELS` in `scripts/build_preview.py` and verify the actual art. A model absent from T3 doesn't become supported by adding CSS.

## Replace a mascot or pet

- To replace a character or pet, start from the generated sheets in `assets/raw/`. Replace the matching sheet, not a cropped frame from a WebP. Keep the model row aligned with `MASCOTS`.
- Artwork path: feed your own chroma-green sheets to `scripts/process_sprites.py`. Mascots use a 4×4 sheet (idle, left run, jump, seated typing). The pipeline mirrors left run for right run, then packs 20 frames. Companion sheets have four poses per companion. Use the same character scale, foot/seat baseline, front-facing head position and laptop side across poses. Test on dark and light for leftover green and clipping.
- For winter outfits, use `assets/raw/mascots-winter/` and run `python3 scripts/process_sprites.py --set winter` after the standard pass. Winter uses the same row positions and pet strip; a missing winter sheet keeps the standard outfit.
- Atlas contract: 3840×3500 px. Every mascot row has 20 source cells of 192×192 px (96 CSS px). The companion strip at y=1920 has four 96×96 px cells per model (48 CSS px). Replacing a row needs no coordinate changes. For an **11th unique mascot**, update layout, offsets, CSS background size, ledges/panels, and slot validation together, or map it to an existing row; appending a row without repacking overlaps the pet strip.
- Keep position and pose separate. Position may interpolate; use whole-cell offsets and `step-end` for atlas frames. Check idle → typing → idle at normal speed. The pet changes poses around every four seconds with a brief fade.

## Add or adjust an effect or season

1. Define colors and particle type in `scripts/build_themes.py`; keep particles behind the conversation and the composer usable. Wrap repeat layers by an exact whole tile. Respect `prefers-reduced-motion`; avoid strobing and bursts.
2. Register the variant and optionally draw its ledge in `scripts/make_demo_atlas.py`. Keep the two 1920×70 px ledge cells aligned at y=2030. Side art stays off in the public pack.
3. Update `scripts/select_season.py` if the effect is a new calendar choice. Run with `--print-only --date YYYY-MM-DD` on both sides of each affected boundary; use `--hemisphere south` where relevant.

## Verify the result

```sh
python3 -m pip install -r requirements.txt
python3 scripts/process_sprites.py
python3 scripts/process_sprites.py --set winter
python3 scripts/make_demo_atlas.py
python3 scripts/build_preview.py
python3 scripts/select_season.py --print-only --date 2027-03-01
```

Open `preview/simulator.html` and check both appearances, a known and unknown label, idle and typing, a narrow window, and Reduced Motion. Then opt in on a test T3 environment and confirm the real app renders the atlas and doesn't block chat controls. A simulator screenshot isn't proof of live-app behaviour. Commit source and its matching JSON/WebP, plus fictional screenshots only.
