# Working on w-t3-theme

Read [docs/EXTENDING.md](docs/EXTENDING.md) before changing model aliases, sprite slots, or seasonal effects.

- Keep generated JSON/WebP in sync with their source scripts. Rebuild with `python3 scripts/process_sprites.py`, `python3 scripts/process_sprites.py --set winter`, `python3 scripts/make_demo_atlas.py` and `python3 scripts/build_preview.py`.
- Verify aliases through the composer label in the synthetic preview. Test an unknown label too.
- Verify seasonal boundaries with `python3 scripts/select_season.py --print-only --date YYYY-MM-DD` and both hemisphere settings.
- Check dark/light, idle/typing and reduced motion. Report separately whether you tested in a live T3 app.
- Use only original or appropriately licensed assets. README screenshots must come from the synthetic demo, never a real workspace.
- Do not install a live theme or a scheduler while editing this repo without the user's permission.
