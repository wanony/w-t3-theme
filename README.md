# w-t3-theme

A T3 Code theme pack with ten distinct, model-aware chibi mascots and their companion pets. The theme changes the look of a running T3 Code environment; it does not install providers, sign into accounts, or grant access to paid models.

| Winter · dark | Winter · light |
| --- | --- |
| ![Winter dark with falling snow](docs/winter-dark.png) | ![Winter light with the typing Claude mascot](docs/winter-light.png) |

All images are rendered with the included theme in a fictional T3-style preview. No real workspace, chats, or source reference images are included. The generated mascot and companion sheets live in `assets/raw/` so you can rebuild or customize them.

## Seasons

| Northern Hemisphere | Theme | Effect |
| --- | --- | --- |
| Dec–Feb | [Winter](docs/winter-dark.png) | Slow snowfall, a snow-covered composer and nine winter outfits (Mistral keeps its standard outfit) |
| Mar–May | [Spring](docs/spring.png) | Falling blossom petals and a pink blossom ledge |
| Jun–Aug | [Summer](docs/summer.png) | Still firefly glows and a warm grassy ledge |
| Sep–Nov | [Autumn](docs/autumn.png) | Falling amber leaves and an amber ledge |

No stretched side decorations or flying star bursts. Reduced Motion keeps the ambient art still. The Southern Hemisphere option shifts the seasons by six months.

## Install / select

Requires Python 3 and a running T3 Code build with the `t3 theme` CLI. From the cloned repo:

```sh
python3 scripts/select_season.py                   # apply today's local season
python3 scripts/select_season.py --hemisphere south
python3 scripts/select_season.py --season winter  # apply a specific season
python3 scripts/select_season.py --print-only     # show the choice without changing T3
```

The theme itself is CSS and cannot read the date. To keep it current automatically, put `python3 /absolute/path/to/w-t3-theme/scripts/select_season.py --if-managed` in your own daily scheduler. Use `--t3-bin /absolute/path/to/t3` if the scheduler can't find T3. It only switches if one of this pack's themes is active, and leaves other themes alone. No launch agent or scheduled job is installed by the pack. To opt out, stop that job and pick another theme in T3 Appearance.

## Mascot mappings

These are **appearance mappings**, not a list of first-class T3 providers. The theme looks at the composer model picker's label, so the same model can work through different harnesses if it exposes a recognized name. Unmatched labels use the Gemini/default fox. Each family has its own character, companion, frames and glow. The images below use the standard generated sprites shipped for spring, summer and autumn. Winter adds alternate outfits for nine model families while keeping their companions.

| Family | Example label (used in screenshot) | Preview |
| --- | --- | --- |
| Google Gemini / Antigravity | `Gemini 4 Neon High` | [Screenshot](docs/provider-gemini.png) |
| Anthropic Claude | `Claude Opus 5.5` | [Screenshot](docs/provider-claude.png) |
| OpenAI / Codex | `GPT-6.3 Astra` | [Screenshot](docs/provider-openai.png) |
| xAI Grok | `Grok 4` | [Screenshot](docs/provider-grok.png) |
| DeepSeek | `DeepSeek V4` | [Screenshot](docs/provider-deepseek.png) |
| Mistral | `Mistral Large 3` | [Screenshot](docs/provider-mistral.png) |
| Alibaba Qwen | `Qwen 3.5 Coder` | [Screenshot](docs/provider-qwen.png) |
| Moonshot Kimi | `Kimi K2.5` | [Screenshot](docs/provider-kimi.png) |
| Zhipu / Z.ai GLM | `GLM-5` | [Screenshot](docs/provider-glm.png) |
| MiniMax | `MiniMax M2` | [Screenshot](docs/provider-minimax.png) |


<details>
<summary>Show all 10 mascot screenshots</summary>

**Google Gemini / Antigravity**

![Google Gemini / Antigravity mascot and companion in a demo composer](docs/provider-gemini.png)

**Anthropic Claude**

![Anthropic Claude mascot and companion in a demo composer](docs/provider-claude.png)

**OpenAI / Codex**

![OpenAI / Codex mascot and companion in a demo composer](docs/provider-openai.png)

**xAI Grok**

![xAI Grok mascot and companion in a demo composer](docs/provider-grok.png)

**DeepSeek**

![DeepSeek mascot and companion in a demo composer](docs/provider-deepseek.png)

**Mistral**

![Mistral mascot and companion in a demo composer](docs/provider-mistral.png)

**Alibaba Qwen**

![Alibaba Qwen mascot and companion in a demo composer](docs/provider-qwen.png)

**Moonshot Kimi**

![Moonshot Kimi mascot and companion in a demo composer](docs/provider-kimi.png)

**Zhipu / Z.ai GLM**

![Zhipu / Z.ai GLM mascot and companion in a demo composer](docs/provider-glm.png)

**MiniMax**

![MiniMax mascot and companion in a demo composer](docs/provider-minimax.png)

</details>

## Extend it

See [the contributor and agent guide](docs/EXTENDING.md) for aliases, character and pet assets, atlas geometry, adding seasonal effects, and checks before publishing.

## Licence

[GNU General Public License v3.0](LICENSE) (GPL-3.0-only) for the project code and included artwork, to the extent we can grant rights in them. The official download is free. GPLv3 allows redistribution, including for a fee, and requires distributors of modified versions to provide the corresponding source under GPLv3. T3 Code and the model/provider brands are separate projects and not covered by this licence.
