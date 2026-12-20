# w-t3-theme

A winter theme for T3 Code, with animated model-aware mascots, companion pets, falling snow, and artwork that keeps its proportions as the window changes size. The public edition uses original geometric fox-and-star artwork in ten palettes. It does not include third-party character references or the privately installed fan-art pack.

| Dark · idle | Light · typing |
| --- | --- |
| ![Dark winter theme with a chibi fox and star](docs/winter-dark.png) | ![Light winter theme with a laptop-typing fox](docs/winter-light.png) |

Screenshots are rendered from the included demo and show a fictional conversation, never a real T3 workspace.

## Install on your local T3 Code environment

Requires a T3 Code build with the `t3 theme` CLI. From the cloned repo, while T3 Code is running:

```sh
mkdir -p "$HOME/.t3/userdata/themes"
cp -n themes/w-winter-demo.webp "$HOME/.t3/userdata/themes/"
t3 theme set "$PWD/themes/w-winter-demo.json"
t3 theme show
```

This changes the theme of the local T3 Code environment, not any of its project files. Restore your previous appearance in T3 Code's Appearance settings. To remove the environment default, run `t3 theme clear`; clients can retain their current appearance until you choose another one.

## Preview and customize

Open [preview/simulator.html](preview/simulator.html) locally to switch model family, light/dark mode, and animation states. The renderer watches the composer model label; unrecognized labels use the default mascot. The winter edition is the only bundled season.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/make_demo_atlas.py
python3 scripts/build_preview.py
```

The theme uses a 3840 × 3500 WebP atlas; see [the atlas layout](scripts/build_themes.py) if you want to supply your own artwork. The raw-art processing scripts are provided for custom packs. Use images you made or have permission to redistribute.
