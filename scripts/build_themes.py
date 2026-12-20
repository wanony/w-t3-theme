#!/usr/bin/env python3
"""Assemble the 4 seasonal T3 Code themes (atlas WebP + validated JSON + CSS).

Atlas layout (3840 x 3500 px RGBA, identical across all 4 seasons):
- y =    0 .. 1919 : 10 mascot rows x 20 cols of 192x192 (0.5x CSS = 96x96)
- y = 1920 .. 2015 : 10 companion pets x 4 frames of 96x96 (0.5x CSS = 48x48)
- y = 2016 .. 2029 : 14px transparent safety gutter
- y = 2030 .. 2099 : Composer Ledge (1920x70 Dark | 1920x70 Light)
- y = 2100 .. 3499 : Side Borders (640x1400 x 4) + FX strips (256x192 x 4 x 2)
"""

from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Dict, List

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PROC_MASCOTS = ROOT / "assets" / "processed" / "mascots"
PROC_PETS = ROOT / "assets" / "processed" / "pets"
PROC_BORDERS = ROOT / "assets" / "processed" / "borders"
OUT_THEMES = ROOT / "themes"

ATLAS_W, ATLAS_H = 3840, 3500
MAX_CSS_LEN = 100_000
MAX_JSON_BYTES = 6 * 1024 * 1024 + 16384  # T3 Code limit (6 MB + 16 KB)
MAX_WEBP_BYTES = 16_777_216  # 16 MB

# T3 Code's exact forbidden-CSS regexes from environmentTheme.mjs
FORBIDDEN_FN_RE = re.compile(r"image-set\(|\bsrc\(", re.IGNORECASE)
FORBIDDEN_URL_RE = re.compile(r"""url\((?![ \t\n\f\r]*["']?(?:data:|#))""", re.IGNORECASE)

MASCOTS = [
    ("gemini",   0, "#a78bfa", ["gemini", "orchestrator", "antigravity", "google"]),
    ("claude",   1, "#f59e0b", ["claude", "opus", "sonnet", "haiku", "fable", "anthropic"]),
    ("openai",   2, "#c4b5fd", ["gpt", "codex", "openai", "astra", "sol", "terra", "luna", "o1", "o3", "o4"]),
    ("grok",     3, "#f43f5e", ["grok", "xai"]),
    ("deepseek", 4, "#38bdf8", ["deepseek"]),
    ("mistral",  5, "#fb923c", ["mistral", "devstral", "codestral", "pixtral", "ministral", "magistral"]),
    ("qwen",     6, "#818cf8", ["qwen", "qwq"]),
    ("kimi",     7, "#e2e8f0", ["kimi", "moonshot"]),
    ("glm",      8, "#60a5fa", ["glm", "zhipu", "z.ai"]),
    ("minimax",  9, "#67e8f9", ["minimax"]),
]

SEASONS: Dict[str, dict] = {
    "chibi-winter-xmas": {
        "season_dir": "winter-xmas",
        "name": "Chibi Winter Xmas",
        "appearance": "dark",
        "canvas": "#0f121a",
        "accent": "#8cb4ff",
        "frost_corners": False,
        "side_art": False,
        "falling_snow": True,
        "drift_snow": False,
        "action_fx": False,
        "dark": {
            "canvas": "#0f121a",
            "chrome": "#111520",
            "toolbar": "#121622",
            "toolbarForeground": "#edf2ff",
            "toolbarBorder": "#2a334b",
            "toolbarControl": "#1a2133",
            "toolbarControlForeground": "#e5ecff",
            "toolbarControlHover": "#252f49",
            "surface": "#141824",
            "surfaceRaised": "#1b2131",
            "surfaceOverlay": "#20273b",
            "text": "#eef3ff",
            "textMuted": "#98a7c7",
            "border": "#28324a",
            "input": "#2d3852",
            "focus": "#8cb4ff",
            "accent": "#8cb4ff",
            "accentForeground": "#0d1322",
            "secondary": "#1d2436",
            "secondaryForeground": "#dce6ff",
            "muted": "#191f2f",
            "mutedForeground": "#93a2c4",
            "placeholder": "#7686aa",
            "accentSurface": "#1d2a47",
            "accentSurfaceForeground": "#dbe8ff",
            "messageSurface": "#182034",
            "messageForeground": "#edf2ff",
            "messageAction": "#8cb4ff",
            "messageActionForeground": "#0e1526",
            "messageActionHover": "#a8c7ff",
            "codeBackground": "#0b0e16",
            "codeForeground": "#dbe6ff",
            "sidebar": "#0d1018",
            "sidebarForeground": "#dbe4f8",
            "sidebarMutedForeground": "#8291b2",
            "sidebarControlSurface": "#171d2c",
            "sidebarRowHover": "#192133",
            "sidebarRowActive": "#212b42",
            "sidebarRowSelected": "#24314c",
            "sidebarBorder": "#222b40",
            "terminalBackground": "#0b0e15",
            "terminalForeground": "#e6edff",
            "terminalCursor": "#a5c8ff",
            "terminalSelection": "#2a3b61",
            "composer_bg": "rgba(20, 26, 40, 0.78)",
            "composer_border": "rgba(182, 208, 255, 0.34)",
            "composer_shadow": "0 12px 36px rgba(3, 6, 16, 0.55), 0 0 0 1px rgba(190, 218, 255, 0.14)",
            "particle_a": "#ffffff",
            "particle_b": "#cfe4ff",
            "particle_c": "#ffe8b6",
        },
        "light": {
            "canvas": "#fbfcff",
            "chrome": "#f4f6fc",
            "toolbar": "#f6f8fd",
            "toolbarForeground": "#1f2740",
            "toolbarBorder": "#d6dff2",
            "toolbarControl": "#eaEFFa",
            "toolbarControlForeground": "#27314f",
            "toolbarControlHover": "#dce4f5",
            "surface": "#ffffff",
            "surfaceRaised": "#ffffff",
            "surfaceOverlay": "#f7f9ff",
            "text": "#1f2740",
            "textMuted": "#5f6e8f",
            "border": "#d6dff2",
            "input": "#ccd7ee",
            "focus": "#5e72e4",
            "accent": "#5e72e4",
            "accentForeground": "#ffffff",
            "secondary": "#edf1fb",
            "secondaryForeground": "#283252",
            "muted": "#f1f4fc",
            "mutedForeground": "#637292",
            "placeholder": "#7d8cab",
            "accentSurface": "#e8edfd",
            "accentSurfaceForeground": "#2d3b7d",
            "messageSurface": "#edf1fc",
            "messageForeground": "#1e2742",
            "messageAction": "#5e72e4",
            "messageActionForeground": "#ffffff",
            "messageActionHover": "#4a5fd1",
            "codeBackground": "#f1f4fb",
            "codeForeground": "#212b47",
            "sidebar": "#f3f5fc",
            "sidebarForeground": "#232c47",
            "sidebarMutedForeground": "#647393",
            "sidebarControlSurface": "#e8edf8",
            "sidebarRowHover": "#e5ebf8",
            "sidebarRowActive": "#dbe3f6",
            "sidebarRowSelected": "#d2dcf4",
            "sidebarBorder": "#d7e0f2",
            "terminalBackground": "#f7f9fe",
            "terminalForeground": "#1f2740",
            "terminalCursor": "#5e72e4",
            "terminalSelection": "#d2ddf9",
            "composer_bg": "rgba(255, 255, 255, 0.84)",
            "composer_border": "rgba(130, 158, 224, 0.42)",
            "composer_shadow": "0 12px 34px rgba(56, 78, 140, 0.14), 0 0 0 1px rgba(130, 158, 224, 0.18)",
            "particle_a": "#8aa8e8",
            "particle_b": "#b6c8f5",
            "particle_c": "#d9b4e8",
        },
        "particle_kind": "snow",
    },
    "chibi-sakura-spring": {
        "season_dir": "sakura-spring",
        "drift_snow": False,
        "action_fx": False,
        "name": "Chibi Sakura Spring",
        "appearance": "dark",
        "canvas": "#15101a",
        "accent": "#f48fb1",
        "frost_corners": False,
        "dark": {
            "canvas": "#15101a",
            "chrome": "#18121f",
            "toolbar": "#1a1421",
            "toolbarForeground": "#fceef5",
            "toolbarBorder": "#3b2b44",
            "toolbarControl": "#241b2c",
            "toolbarControlForeground": "#f7dfec",
            "toolbarControlHover": "#32253d",
            "surface": "#1c1523",
            "surfaceRaised": "#241c2d",
            "surfaceOverlay": "#2b2136",
            "text": "#fcedf4",
            "textMuted": "#b698af",
            "border": "#392942",
            "input": "#42304c",
            "focus": "#f48fb1",
            "accent": "#f48fb1",
            "accentForeground": "#22101d",
            "secondary": "#281e32",
            "secondaryForeground": "#f4dce8",
            "muted": "#231a2b",
            "mutedForeground": "#b092a9",
            "placeholder": "#8f7189",
            "accentSurface": "#3a2136",
            "accentSurfaceForeground": "#ffd8e8",
            "messageSurface": "#261c30",
            "messageForeground": "#fbedf4",
            "messageAction": "#f48fb1",
            "messageActionForeground": "#200f1b",
            "messageActionHover": "#f8a8c3",
            "codeBackground": "#100c15",
            "codeForeground": "#f4dce9",
            "sidebar": "#120d17",
            "sidebarForeground": "#f2dce7",
            "sidebarMutedForeground": "#9c7e96",
            "sidebarControlSurface": "#1f1727",
            "sidebarRowHover": "#251c2f",
            "sidebarRowActive": "#30233b",
            "sidebarRowSelected": "#392742",
            "sidebarBorder": "#32243b",
            "terminalBackground": "#100c14",
            "terminalForeground": "#f8e6ef",
            "terminalCursor": "#f9a8c5",
            "terminalSelection": "#4c2c46",
            "composer_bg": "rgba(30, 22, 38, 0.79)",
            "composer_border": "rgba(248, 174, 206, 0.34)",
            "composer_shadow": "0 12px 36px rgba(10, 4, 16, 0.56), 0 0 0 1px rgba(248, 174, 206, 0.14)",
            "particle_a": "#ffc8de",
            "particle_b": "#ffeaf3",
            "particle_c": "#f79cc2",
        },
        "light": {
            "canvas": "#fffafb",
            "chrome": "#fbf2f5",
            "toolbar": "#fcf4f7",
            "toolbarForeground": "#3a2232",
            "toolbarBorder": "#ecd2dc",
            "toolbarControl": "#f5e6ec",
            "toolbarControlForeground": "#45293b",
            "toolbarControlHover": "#ecd6e0",
            "surface": "#ffffff",
            "surfaceRaised": "#ffffff",
            "surfaceOverlay": "#fff6f9",
            "text": "#382030",
            "textMuted": "#856275",
            "border": "#ead0da",
            "input": "#e3c2cf",
            "focus": "#db5f91",
            "accent": "#db5f91",
            "accentForeground": "#ffffff",
            "secondary": "#f8ebf0",
            "secondaryForeground": "#462639",
            "muted": "#fbf0f4",
            "mutedForeground": "#886477",
            "placeholder": "#a38193",
            "accentSurface": "#fce4ee",
            "accentSurfaceForeground": "#7f234b",
            "messageSurface": "#f8ecf1",
            "messageForeground": "#381f2f",
            "messageAction": "#db5f91",
            "messageActionForeground": "#ffffff",
            "messageActionHover": "#c64a7d",
            "codeBackground": "#faf1f5",
            "codeForeground": "#3d2234",
            "sidebar": "#faf0f4",
            "sidebarForeground": "#3a2232",
            "sidebarMutedForeground": "#876376",
            "sidebarControlSurface": "#f2e1e8",
            "sidebarRowHover": "#f0dce4",
            "sidebarRowActive": "#ead1db",
            "sidebarRowSelected": "#e5c5d2",
            "sidebarBorder": "#ebd1db",
            "terminalBackground": "#fff7fa",
            "terminalForeground": "#382030",
            "terminalCursor": "#db5f91",
            "terminalSelection": "#f6d4e2",
            "composer_bg": "rgba(255, 252, 253, 0.85)",
            "composer_border": "rgba(224, 128, 168, 0.40)",
            "composer_shadow": "0 12px 34px rgba(150, 62, 102, 0.14), 0 0 0 1px rgba(224, 128, 168, 0.18)",
            "particle_a": "#f3a2c4",
            "particle_b": "#f8c6dc",
            "particle_c": "#e07aa7",
        },
        "particle_kind": "petals",
    },
    "chibi-autumn-maple": {
        "season_dir": "autumn-maple",
        "name": "Chibi Autumn Maple",
        "appearance": "dark",
        "canvas": "#16110e",
        "accent": "#f59e42",
        "frost_corners": False,
        "dark": {
            "canvas": "#16110e",
            "chrome": "#1a1410",
            "toolbar": "#1c1612",
            "toolbarForeground": "#fff3e8",
            "toolbarBorder": "#412e24",
            "toolbarControl": "#271d17",
            "toolbarControlForeground": "#fbe6d4",
            "toolbarControlHover": "#35261e",
            "surface": "#1e1713",
            "surfaceRaised": "#271e19",
            "surfaceOverlay": "#2f241e",
            "text": "#fef1e5",
            "textMuted": "#b99a84",
            "border": "#3f2c22",
            "input": "#493328",
            "focus": "#f59e42",
            "accent": "#f59e42",
            "accentForeground": "#231206",
            "secondary": "#2c211b",
            "secondaryForeground": "#f6dec8",
            "muted": "#251c17",
            "mutedForeground": "#b2947e",
            "placeholder": "#90735f",
            "accentSurface": "#3d2515",
            "accentSurfaceForeground": "#ffe0bd",
            "messageSurface": "#291e18",
            "messageForeground": "#fef1e5",
            "messageAction": "#f59e42",
            "messageActionForeground": "#221205",
            "messageActionHover": "#f8b468",
            "codeBackground": "#110d0a",
            "codeForeground": "#f6dfd0",
            "sidebar": "#130e0b",
            "sidebarForeground": "#f3dfd0",
            "sidebarMutedForeground": "#a0826d",
            "sidebarControlSurface": "#221914",
            "sidebarRowHover": "#291e18",
            "sidebarRowActive": "#35261d",
            "sidebarRowSelected": "#3f2b1f",
            "sidebarBorder": "#37261e",
            "terminalBackground": "#110d0a",
            "terminalForeground": "#faeadd",
            "terminalCursor": "#f8b05d",
            "terminalSelection": "#50311f",
            "composer_bg": "rgba(32, 24, 19, 0.80)",
            "composer_border": "rgba(245, 162, 82, 0.34)",
            "composer_shadow": "0 12px 36px rgba(10, 5, 2, 0.56), 0 0 0 1px rgba(245, 162, 82, 0.14)",
            "particle_a": "#f59e42",
            "particle_b": "#eb5e38",
            "particle_c": "#ffd166",
        },
        "light": {
            "canvas": "#fffaf5",
            "chrome": "#f8f0e8",
            "toolbar": "#faf3eb",
            "toolbarForeground": "#3a2518",
            "toolbarBorder": "#e7d2be",
            "toolbarControl": "#f2e3d4",
            "toolbarControlForeground": "#472d1d",
            "toolbarControlHover": "#e8d3be",
            "surface": "#ffffff",
            "surfaceRaised": "#ffffff",
            "surfaceOverlay": "#fff7ef",
            "text": "#382316",
            "textMuted": "#83624c",
            "border": "#e5cfba",
            "input": "#dcc0a7",
            "focus": "#cf5a2e",
            "accent": "#cf5a2e",
            "accentForeground": "#ffffff",
            "secondary": "#f6eadf",
            "secondaryForeground": "#462b1a",
            "muted": "#faf0e6",
            "mutedForeground": "#86644f",
            "placeholder": "#a1806a",
            "accentSurface": "#fae4d5",
            "accentSurfaceForeground": "#7f2e10",
            "messageSurface": "#f7ece1",
            "messageForeground": "#382316",
            "messageAction": "#cf5a2e",
            "messageActionForeground": "#ffffff",
            "messageActionHover": "#b84920",
            "codeBackground": "#f9f0e7",
            "codeForeground": "#3e2618",
            "sidebar": "#f8efe6",
            "sidebarForeground": "#3a2417",
            "sidebarMutedForeground": "#84634e",
            "sidebarControlSurface": "#efe0d1",
            "sidebarRowHover": "#ecdac9",
            "sidebarRowActive": "#e5cfba",
            "sidebarRowSelected": "#dec3a9",
            "sidebarBorder": "#e5d0bc",
            "terminalBackground": "#fff8f1",
            "terminalForeground": "#382316",
            "terminalCursor": "#cf5a2e",
            "terminalSelection": "#f4d6be",
            "composer_bg": "rgba(255, 252, 248, 0.86)",
            "composer_border": "rgba(208, 118, 56, 0.40)",
            "composer_shadow": "0 12px 34px rgba(138, 66, 28, 0.14), 0 0 0 1px rgba(208, 118, 56, 0.18)",
            "particle_a": "#d96b38",
            "particle_b": "#e59a38",
            "particle_c": "#bd4032",
        },
        "particle_kind": "leaves",
    },
    "chibi-starlight-clean": {
        "season_dir": "starlight-clean",
        "name": "Chibi Starlight Clean",
        "appearance": "dark",
        "canvas": "#0d101b",
        "accent": "#9f8cff",
        "frost_corners": False,
        "dark": {
            "canvas": "#0d101b",
            "chrome": "#101321",
            "toolbar": "#111524",
            "toolbarForeground": "#f0eeff",
            "toolbarBorder": "#2a2f4d",
            "toolbarControl": "#191e33",
            "toolbarControlForeground": "#e5e3ff",
            "toolbarControlHover": "#242b48",
            "surface": "#131726",
            "surfaceRaised": "#1a2034",
            "surfaceOverlay": "#202740",
            "text": "#f1efff",
            "textMuted": "#98a0c6",
            "border": "#282e4b",
            "input": "#30385a",
            "focus": "#9f8cff",
            "accent": "#9f8cff",
            "accentForeground": "#100d24",
            "secondary": "#1d233a",
            "secondaryForeground": "#e0dcff",
            "muted": "#181d30",
            "mutedForeground": "#939bc2",
            "placeholder": "#767fa6",
            "accentSurface": "#23214a",
            "accentSurfaceForeground": "#e3deff",
            "messageSurface": "#181d32",
            "messageForeground": "#f1efff",
            "messageAction": "#9f8cff",
            "messageActionForeground": "#100c24",
            "messageActionHover": "#b8a8ff",
            "codeBackground": "#090b14",
            "codeForeground": "#e0deff",
            "sidebar": "#0b0d17",
            "sidebarForeground": "#e1dfff",
            "sidebarMutedForeground": "#8189af",
            "sidebarControlSurface": "#161b2d",
            "sidebarRowHover": "#1a2035",
            "sidebarRowActive": "#222944",
            "sidebarRowSelected": "#292c50",
            "sidebarBorder": "#222742",
            "terminalBackground": "#090b14",
            "terminalForeground": "#eae9ff",
            "terminalCursor": "#8ce8ff",
            "terminalSelection": "#2e3162",
            "composer_bg": "rgba(18, 22, 38, 0.78)",
            "composer_border": "rgba(170, 156, 255, 0.34)",
            "composer_shadow": "0 12px 36px rgba(4, 5, 16, 0.56), 0 0 0 1px rgba(140, 232, 255, 0.14)",
            "particle_a": "#ffffff",
            "particle_b": "#a8ecff",
            "particle_c": "#d9b8ff",
        },
        "light": {
            "canvas": "#f9faff",
            "chrome": "#f2f3fc",
            "toolbar": "#f4f5fd",
            "toolbarForeground": "#222442",
            "toolbarBorder": "#d5d8f0",
            "toolbarControl": "#e8eaf8",
            "toolbarControlForeground": "#2a2d52",
            "toolbarControlHover": "#dadcf2",
            "surface": "#ffffff",
            "surfaceRaised": "#ffffff",
            "surfaceOverlay": "#f6f7ff",
            "text": "#212340",
            "textMuted": "#62688c",
            "border": "#d4d7ee",
            "input": "#c9cde8",
            "focus": "#6c5ce7",
            "accent": "#6c5ce7",
            "accentForeground": "#ffffff",
            "secondary": "#ecedf9",
            "secondaryForeground": "#2a2d52",
            "muted": "#f1f2fb",
            "mutedForeground": "#656b8f",
            "placeholder": "#8086a9",
            "accentSurface": "#e7e4fd",
            "accentSurfaceForeground": "#3a2e94",
            "messageSurface": "#eef0fc",
            "messageForeground": "#20223e",
            "messageAction": "#6c5ce7",
            "messageActionForeground": "#ffffff",
            "messageActionHover": "#5948d6",
            "codeBackground": "#f1f2fa",
            "codeForeground": "#242748",
            "sidebar": "#f2f3fb",
            "sidebarForeground": "#242644",
            "sidebarMutedForeground": "#656b90",
            "sidebarControlSurface": "#e6e8f6",
            "sidebarRowHover": "#e2e4f4",
            "sidebarRowActive": "#d8daf0",
            "sidebarRowSelected": "#cfd1eb",
            "sidebarBorder": "#d5d8ef",
            "terminalBackground": "#f6f7fe",
            "terminalForeground": "#212340",
            "terminalCursor": "#6c5ce7",
            "terminalSelection": "#d7d4fb",
            "composer_bg": "rgba(255, 255, 255, 0.85)",
            "composer_border": "rgba(132, 118, 232, 0.38)",
            "composer_shadow": "0 12px 34px rgba(68, 60, 148, 0.14), 0 0 0 1px rgba(100, 198, 236, 0.18)",
            "particle_a": "#8b80ec",
            "particle_b": "#69b8e6",
            "particle_c": "#b980e8",
        },
        "particle_kind": "stars",
    },
}


def svg_data_uri(svg: str) -> str:
    compact = " ".join(svg.split())
    encoded = urllib.parse.quote(compact, safe="=:/,-.")
    return f'url("data:image/svg+xml,{encoded}")'


def make_particles_bg(kind: str, a: str, b: str, c: str) -> tuple[str, str]:
    """Return (layer_far_uri, layer_near_uri) for drifting seasonal ambient particles."""
    if kind == "snow":
        far = f"""<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320' viewBox='0 0 320 320'>
          <circle cx='28' cy='40' r='1.7' fill='{a}' opacity='.55'/>
          <circle cx='96' cy='112' r='1.3' fill='{b}' opacity='.45'/>
          <circle cx='172' cy='24' r='2.0' fill='{a}' opacity='.5'/>
          <circle cx='248' cy='88' r='1.5' fill='{b}' opacity='.45'/>
          <circle cx='298' cy='168' r='1.2' fill='{a}' opacity='.4'/>
          <circle cx='54' cy='204' r='1.8' fill='{b}' opacity='.5'/>
          <circle cx='144' cy='244' r='1.4' fill='{a}' opacity='.45'/>
          <circle cx='216' cy='292' r='1.9' fill='{b}' opacity='.5'/>
          <circle cx='278' cy='256' r='1.3' fill='{c}' opacity='.4'/>
          <circle cx='120' cy='170' r='1.2' fill='{a}' opacity='.38'/>
        </svg>"""
        near = f"""<svg xmlns='http://www.w3.org/2000/svg' width='420' height='420' viewBox='0 0 420 420'>
          <circle cx='62' cy='68' r='2.8' fill='{a}' opacity='.72'/>
          <circle cx='188' cy='142' r='2.4' fill='{b}' opacity='.62'/>
          <circle cx='336' cy='54' r='3.0' fill='{a}' opacity='.68'/>
          <circle cx='122' cy='286' r='2.6' fill='{a}' opacity='.64'/>
          <circle cx='272' cy='318' r='2.2' fill='{b}' opacity='.58'/>
          <circle cx='382' cy='248' r='2.9' fill='{a}' opacity='.66'/>
          <circle cx='44' cy='368' r='2.1' fill='{c}' opacity='.52'/>
        </svg>"""
    elif kind == "petals":
        far = f"""<svg xmlns='http://www.w3.org/2000/svg' width='340' height='340' viewBox='0 0 340 340'>
          <ellipse cx='42' cy='56' rx='4.2' ry='2.3' transform='rotate(28 42 56)' fill='{a}' opacity='.55'/>
          <ellipse cx='164' cy='38' rx='3.6' ry='2.0' transform='rotate(-32 164 38)' fill='{b}' opacity='.48'/>
          <ellipse cx='268' cy='116' rx='4.0' ry='2.2' transform='rotate(45 268 116)' fill='{c}' opacity='.5'/>
          <ellipse cx='96' cy='218' rx='3.8' ry='2.1' transform='rotate(-18 96 218)' fill='{a}' opacity='.46'/>
          <ellipse cx='216' cy='272' rx='4.4' ry='2.4' transform='rotate(22 216 272)' fill='{b}' opacity='.5'/>
          <ellipse cx='306' cy='298' rx='3.5' ry='2.0' transform='rotate(-40 306 298)' fill='{c}' opacity='.42'/>
        </svg>"""
        near = f"""<svg xmlns='http://www.w3.org/2000/svg' width='440' height='440' viewBox='0 0 440 440'>
          <ellipse cx='76' cy='82' rx='6.2' ry='3.4' transform='rotate(34 76 82)' fill='{a}' opacity='.68'/>
          <ellipse cx='262' cy='162' rx='5.4' ry='3.0' transform='rotate(-26 262 162)' fill='{c}' opacity='.6'/>
          <ellipse cx='366' cy='76' rx='5.8' ry='3.2' transform='rotate(48 366 76)' fill='{b}' opacity='.64'/>
          <ellipse cx='158' cy='336' rx='6.0' ry='3.3' transform='rotate(-36 158 336)' fill='{a}' opacity='.62'/>
          <ellipse cx='328' cy='364' rx='5.2' ry='2.9' transform='rotate(18 328 364)' fill='{c}' opacity='.56'/>
        </svg>"""
    elif kind == "leaves":
        def autumn_layer(size, points):
            groups = "".join(
                f"<g transform='translate({x} {y}) rotate({angle})' opacity='{opacity}'>"
                f"<path d='M0 10 C-10 5 -10 -4 -6 -10 C4 -10 9 -5 7 1 Q5 7 0 10Z' fill='{col}'/>"
                f"<path d='M0 14 Q0 5 -4 -6' fill='none' stroke='{vein}' stroke-width='1.25'/></g>"
                for x,y,angle,col,opacity in points
            )
            return f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}'>" + groups + "</svg>"
        vein = "#6b432c"
        far = autumn_layer(360, [(48,44,-30,a,.45),(210,74,38,b,.40),(124,226,65,a,.36),(296,260,-82,c,.35)])
        near = autumn_layer(460, [(86,92,55,b,.58),(322,146,-35,a,.55),(196,346,-67,c,.46),(392,332,93,b,.50)])
    elif kind == "fireflies":
        def lights(size, points):
            return f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}'>" + "".join(
                f"<circle cx='{x}' cy='{y}' r='{r*3}' fill='{c}' opacity='.12'/>"
                f"<circle cx='{x}' cy='{y}' r='{r}' fill='{color}' opacity='.78'/>"
                for x,y,r,color in points
            ) + "</svg>"
        far = lights(320, [(53,166,2,a),(172,53,1.8,b),(280,242,2.2,a),(122,280,1.4,b)])
        near = lights(420, [(95,92,3,a),(287,175,2.5,b),(372,363,2.8,a),(200,326,3,b)])
    else:  # stars
        far = f"""<svg xmlns='http://www.w3.org/2000/svg' width='360' height='360' viewBox='0 0 360 360'>
          <path d='M52 46 l1.4 4.2 l4.2 1.4 l-4.2 1.4 l-1.4 4.2 l-1.4 -4.2 l-4.2 -1.4 l4.2 -1.4 z' fill='{a}' opacity='.62'/>
          <circle cx='148' cy='86' r='1.3' fill='{b}' opacity='.52'/>
          <path d='M258 42 l1.2 3.6 l3.6 1.2 l-3.6 1.2 l-1.2 3.6 l-1.2 -3.6 l-3.6 -1.2 l3.6 -1.2 z' fill='{c}' opacity='.56'/>
          <circle cx='316' cy='168' r='1.6' fill='{a}' opacity='.5'/>
          <circle cx='88' cy='218' r='1.4' fill='{c}' opacity='.48'/>
          <path d='M196 254 l1.5 4.5 l4.5 1.5 l-4.5 1.5 l-1.5 4.5 l-1.5 -4.5 l-4.5 -1.5 l4.5 -1.5 z' fill='{b}' opacity='.58'/>
          <circle cx='286' cy='312' r='1.2' fill='{a}' opacity='.46'/>
        </svg>"""
        near = f"""<svg xmlns='http://www.w3.org/2000/svg' width='440' height='440' viewBox='0 0 440 440'>
          <path d='M92 94 l1.8 6.4 l6.4 1.8 l-6.4 1.8 l-1.8 6.4 l-1.8 -6.4 l-6.4 -1.8 l6.4 -1.8 z' fill='{b}' opacity='.72'/>
          <path d='M338 112 l1.6 5.4 l5.4 1.6 l-5.4 1.6 l-1.6 5.4 l-1.6 -5.4 l-5.4 -1.6 l5.4 -1.6 z' fill='{a}' opacity='.66'/>
          <path d='M214 316 l1.7 5.8 l5.8 1.7 l-5.8 1.7 l-1.7 5.8 l-1.7 -5.8 l-5.8 -1.7 l5.8 -1.7 z' fill='{c}' opacity='.68'/>
          <circle cx='382' cy='286' r='2.1' fill='{a}' opacity='.56'/>
          <circle cx='66' cy='352' r='1.8' fill='{b}' opacity='.52'/>
        </svg>"""
    return svg_data_uri(far), svg_data_uri(near)


def make_frost_overlay_uri(dark: bool) -> str:
    stroke = "%23dff0ff" if dark else "%238aa9ea"
    op = "0.26" if dark else "0.24"
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 420 120' preserveAspectRatio='none'>"
        f"<g fill='none' stroke='{stroke}' stroke-width='0.9' opacity='{op}' stroke-linecap='round'>"
        f"<path d='M338 0 L356 26 L382 14 M356 26 L364 48 L398 42 M376 0 L388 30 L420 22 M392 38 L408 64 L420 56'/>"
        f"<path d='M420 82 L396 94 L378 120 M402 90 L384 78 M366 120 L358 102'/>"
        f"<path d='M68 0 L48 22 L18 14 M48 22 L38 44 L8 38 M28 0 L18 28 L0 24'/>"
        f"<path d='M0 84 L22 96 L38 120 M16 92 L34 80'/>"
        f"</g></svg>"
    )
    return f'url("data:image/svg+xml,{svg}")'


def build_model_selectors_css() -> str:
    blocks: List[str] = []
    for name, row, glow, keywords in MASCOTS:
        if row == 0:
            continue  # Gemini is default fallback
        conds = [f'[data-chat-provider-model-picker][aria-label*="{kw}" i]' for kw in keywords]
        # Extra fallback for Claude provider icon tint when label might be abbreviated
        if name == "claude":
            conds.append(r'[data-chat-provider-model-picker] .text-\[\#d97757\]')
        has_list = ",\n".join(f'[data-chat-composer-form="true"]:has({c})' for c in conds)
        mascot_y = -row * 96
        pet_x = -row * 192
        blocks.append(
            f"/* {name} */\n{has_list} {{\n"
            f"  --mascot-y: {mascot_y}px;\n"
            f"  --pet-x: {pet_x}px;\n"
            f"  --mascot-glow: {glow};\n"
            f"}}"
        )
    return "\n".join(blocks)



def step_mascot_atlas(css: str) -> str:
    """Step atlas frames without stepping the character's screen movement."""
    patrol = re.compile(r"(@keyframes t3-mascot-patrol \{\n)(.*?)(\n\})", re.S)
    frames = re.compile(r"(^\s*[\d.]+%\s*\{)[^\n]*?background-position-x:\s*(-?\d+)px;", re.M)
    match = patrol.search(css)
    assert match
    entries = frames.findall(match[2])
    assert entries and all(int(x) % 96 == 0 for _, x in entries)
    pose_keys = "@keyframes t3-mascot-frame-patrol {\n" + "".join(
        f"{key.strip()} background-position-x: {x}px; }}\n" for key, x in entries
    ) + "}"
    movement = re.sub(r" background-position-x:\s*-?\d+px;", "", match[2])
    css = css[:match.start()] + match[1] + movement + match[3] + "\n\n" + pose_keys + css[match.end():]
    return css.replace(
        "t3-mascot-patrol 20s linear infinite;",
        "t3-mascot-patrol 20s linear infinite, t3-mascot-frame-patrol 20s step-end infinite;",
        1,
    )


def build_theme_css(theme_id: str, cfg: dict) -> str:
    d_pal = cfg["dark"]
    l_pal = cfg["light"]
    far_d, near_d = make_particles_bg(cfg["particle_kind"], d_pal["particle_a"], d_pal["particle_b"], d_pal["particle_c"])
    far_l, near_l = make_particles_bg(cfg["particle_kind"], l_pal["particle_a"], l_pal["particle_b"], l_pal["particle_c"])

    drift_keyframe = (
        """@keyframes t3-particles-drift {
  0%   { background-position: 0px 0px, 0px 0px; }
  50%  { background-position: 42px 160px, -28px 210px; }
  100% { background-position: 0px 320px, 0px 420px; }
}"""
        if cfg["particle_kind"] != "stars"
        else """@keyframes t3-particles-drift {
  0%   { background-position: 0px 0px, 0px 0px; }
  50%  { background-position: 18px 22px, -16px -18px; }
  100% { background-position: 0px 0px, 0px 0px; }
}"""
    )

    frost_dark = (
        f"""
html.dark [data-chat-composer-surface="true"] {{
  background-image: {make_frost_overlay_uri(True)} !important;
  background-size: 100% 100% !important;
  background-repeat: no-repeat !important;
}}
:root:not(.dark) [data-chat-composer-surface="true"] {{
  background-image: {make_frost_overlay_uri(False)} !important;
  background-size: 100% 100% !important;
  background-repeat: no-repeat !important;
}}"""
        if cfg["frost_corners"]
        else ""
    )

    side_art_css = (
        """/* Seasonal watercolor side borders (left + right, non-interactive) */
[data-workspace-area="conversation"]::before,
[data-workspace-area="conversation"]::after {
  content: "";
  position: absolute;
  top: 0;
  /* Keep the original 847 x 1512 crop proportions, not the packed tile ratio. */
  width: min(14%, 168px, 30vh);
  aspect-ratio: 847 / 1512;
  mask-image: linear-gradient(to bottom, #000 0%, #000 48%, transparent 100%);
  pointer-events: none;
  z-index: 1;
  background-image: var(--theme-background-image);
  background-repeat: no-repeat;
  background-size: 600% 250%;
  opacity: 0.80;
  transition: opacity 280ms ease;
}

[data-workspace-area="conversation"]::before {
  left: 0;
  background-position: var(--border-left-x) 100%;
}

[data-workspace-area="conversation"]::after {
  right: 0;
  background-position: var(--border-right-x) 100%;
}

/* Responsive border attenuation on narrower viewports */
@media (max-width: 1120px) {
  [data-workspace-area="conversation"]::before,
  [data-workspace-area="conversation"]::after {
    width: min(13%, 120px, 28vh);
    opacity: 0.64;
  }
}

@media (max-width: 760px) {
  [data-workspace-area="conversation"]::before,
  [data-workspace-area="conversation"]::after {
    width: min(11%, 64px, 24vh);
    opacity: 0.32;
  }
}

"""
        if cfg.get("side_art", True)
        else ""
    )

    particle_animation = (
        ('t3-particles-drift ' + ('14s' if cfg['particle_kind'] == 'stars' else '20s') + ' linear infinite')
        if cfg.get('drift_snow', True) else 'none'
    )
    if cfg.get("falling_snow", False):
        particle_animation = "t3-snowfall-vertical 38s linear infinite"
        drift_keyframe = """@keyframes t3-snowfall-vertical {
  from { background-position: 0 0, 0 0; }
  to { background-position: 0 320px, 0 420px; }
}"""
    if cfg.get("gentle_fall") in ("petals", "leaves"):
        tile_a, tile_b = (340, 440) if cfg["gentle_fall"] == "petals" else (360, 460)
        particle_animation = "t3-season-fall 48s linear infinite"
        drift_keyframe = (
            "@keyframes t3-season-fall { from { background-position: 0 0, 0 0; } "
            f"to {{ background-position: 0 {tile_a}px, 0 {tile_b}px; }} }}"
        )
    tiles = {"petals": (340, 440), "leaves": (360, 460), "stars": (360, 440)}.get(cfg["particle_kind"], (320, 420))
    model_rules = build_model_selectors_css()

    css = f"""/* {cfg['name']} — Multi-Model Animated Chibi Theme for T3 Code */
/* Atlas: 3840x3500 WebP via var(--theme-background-image), 0.5x CSS scale (1920px 1750px) */

:root {{
  --mascot-y: 0px;
  --pet-x: 0px;
  --mascot-glow: #a78bfa;
  --ledge-pos-x: 100%;
  --border-left-x: 40%;
  --border-right-x: 60%;
  --composer-bg-glass: {l_pal['composer_bg']};
  --composer-border-tint: {l_pal['composer_border']};
  --composer-shadow-tint: {l_pal['composer_shadow']};
}}

html.dark {{
  --ledge-pos-x: 0%;
  --border-left-x: 0%;
  --border-right-x: 20%;
  --composer-bg-glass: {d_pal['composer_bg']};
  --composer-border-tint: {d_pal['composer_border']};
  --composer-shadow-tint: {d_pal['composer_shadow']};
}}

/* Conversation backdrop + drifting seasonal particles */
[data-workspace-area="conversation"] {{
  position: relative !important;
  isolation: isolate;
  background-color: var(--app-theme-canvas) !important;
  background-image: {far_l}, {near_l} !important;
  background-repeat: repeat, repeat !important;
  background-size: {tiles[0]}px {tiles[0]}px, {tiles[1]}px {tiles[1]}px !important;
  animation: {particle_animation} !important;
}}

html.dark [data-workspace-area="conversation"] {{
  background-image: {far_d}, {near_d} !important;
}}

{side_art_css}

/* Keep chat text, header, and composer cleanly above watercolor edges */
[data-chat-header],
.messages-timeline-scroll {{
  position: relative;
  z-index: 2;
}}

[data-chat-composer-overlay="true"] {{
  z-index: 20 !important;
}}

/* Composer card polish (do NOT clobber composer-shell::before or composer-host::after!) */
[data-chat-composer-stack="true"] {{
  position: relative !important;
}}

[data-slot="composer-host"] {{
  box-shadow: var(--composer-shadow-tint) !important;
  border-color: var(--composer-border-tint) !important;
}}

[data-chat-composer-surface="true"] {{
  background-color: var(--composer-bg-glass) !important;
  border-radius: 16px !important;
  backdrop-filter: blur(14px) saturate(1.18) !important;
  -webkit-backdrop-filter: blur(14px) saturate(1.18) !important;
  box-shadow: inset 0 1px 0 color-mix(in srgb, var(--mascot-glow) 22%, transparent) !important;
}}
{frost_dark}

/* Seasonal composer ledge (snow cap / sakura petals / maple leaves / aurora rim) */
[data-chat-composer-stack="true"]::before {{
  content: "";
  position: absolute;
  left: -4px;
  right: -4px;
  top: -24px;
  height: 35px;
  pointer-events: none;
  z-index: 24;
  background-image: var(--theme-background-image);
  background-repeat: no-repeat;
  background-size: 200% 5000%;
  background-position: var(--ledge-pos-x) 59.183673%;
}}

/* Synced FX layer (jump burst during idle patrol, sparkle/heart burst while working) */
[data-chat-composer-stack="true"]::after {{
  content: "";
  position: absolute;
  left: calc(24% - 64px);
  top: -102px;
  width: 128px;
  height: 96px;
  pointer-events: none;
  z-index: 23;
  background-image: var(--theme-background-image);
  background-repeat: no-repeat;
  background-size: 1920px 1750px;
  background-position: -1280px -1050px;
  opacity: 0;
  animation: { 't3-fx-idle-sync 20s linear infinite' if cfg.get('action_fx', True) else 'none' };
}}

/* Model-reactive sprite selection via T3 Code's ProviderModelPicker aria-label */
[data-chat-composer-form="true"] {{
  position: relative !important;
}}

{model_rules}

/* Chibi AI Mascot actor (96x96 CSS, 192x192 2x Retina source) */
[data-chat-composer-form="true"]::before {{
  content: "";
  position: absolute;
  top: -90px;
  left: calc(74% - 48px);
  width: 96px;
  height: 96px;
  pointer-events: none;
  z-index: 26;
  background-image: var(--theme-background-image);
  background-repeat: no-repeat;
  background-size: 1920px 1750px;
  background-position: 0px var(--mascot-y);
  filter: drop-shadow(0 5px 10px rgba(0, 0, 0, 0.28));
  will-change: left, transform, background-position;
  animation: t3-mascot-patrol 20s linear infinite;
  transition: opacity 220ms ease;
}}

/* Companion Pet actor (48x48 CSS, 96x96 2x Retina source) */
[data-chat-composer-form="true"]::after {{
  content: "";
  position: absolute;
  top: -68px;
  left: calc(74% + 48px);
  width: 48px;
  height: 48px;
  pointer-events: none;
  z-index: 25;
  background-image: var(--theme-background-image);
  background-repeat: no-repeat;
  background-size: 1920px 1750px;
  background-position: var(--pet-x) -960px;
  filter: drop-shadow(0 4px 10px color-mix(in srgb, var(--mascot-glow) 42%, transparent));
  will-change: left, transform, background-position;
  animation: t3-pet-patrol 20s linear infinite, t3-pet-frames 16s step-end infinite, t3-pet-soft-swap 4s ease-in-out infinite, t3-pet-bob 3.2s ease-in-out infinite;
  transition: opacity 220ms ease;
}}

/* Live TYPING state: user has typed content -> mascot sits & codes on laptop! */
[data-chat-composer-form="true"]:has(button[type="submit"]:not(:disabled))::before,
[data-chat-composer-form="true"]:has(.composer-tiptap):not(:has(.is-editor-empty))::before {{
  left: calc(58% - 48px);
  top: -88px;
  transform: translateY(0);
  animation: t3-mascot-type 0.8s step-end infinite;
}}

[data-chat-composer-form="true"]:has(button[type="submit"]:not(:disabled))::after,
[data-chat-composer-form="true"]:has(.composer-tiptap):not(:has(.is-editor-empty))::after {{
  left: calc(58% - 92px);
  top: -96px;
  animation: t3-pet-frames 16s step-end infinite, t3-pet-soft-swap 4s ease-in-out infinite, t3-pet-bob 3.2s ease-in-out infinite;
}}

/* Live WORKING / STREAMING state: Stop button visible -> turbo coding + hearts & sparkles! */
[data-chat-composer-form="true"]:has(button[aria-label*="Stop" i])::before {{
  left: calc(58% - 48px);
  top: -88px;
  animation: t3-mascot-type 0.42s step-end infinite, t3-mascot-excited 0.42s ease-in-out infinite;
}}

[data-chat-composer-form="true"]:has(button[aria-label*="Stop" i])::after {{
  left: calc(58% - 92px);
  top: -102px;
  animation: t3-pet-frames 16s step-end infinite, t3-pet-soft-swap 4s ease-in-out infinite, t3-pet-bob 3.2s ease-in-out infinite;
}}

[data-chat-composer-stack="true"]:has(button[aria-label*="Stop" i])::after {{
  left: calc(58% - 64px);
  top: -120px;
  opacity: 0.96;
  background-position-y: -1146px;
  animation: { 't3-fx-work 0.95s step-end infinite' if cfg.get('action_fx', True) else 'none' };
  display: { 'block' if cfg.get('action_fx', True) else 'none' };
}}

/* Polite drawer courtesy: soften mascot when slash/mention popup is open */
[data-chat-composer-form="true"]:has([data-composer-command-drawer])::before,
[data-chat-composer-form="true"]:has([data-composer-command-drawer])::after {{
  opacity: 0.2 !important;
}}

/* Compact mascot on narrow panes */
@media (max-width: 640px) {{
  [data-chat-composer-form="true"]::before {{
    transform-origin: bottom center;
    scale: 0.78;
    top: -86px;
  }}
  [data-chat-composer-form="true"]::after {{
    scale: 0.76;
    top: -64px;
  }}
}}

/* Keyframes */
{drift_keyframe}

/* 20s autonomous idle patrol choreography (demo loop)
   0–14%  : Idle & wink at right (74%)
   14–26% : Run left (74% -> 24%)
   26–36% : Joyful jump with sparkle burst at left (24%)
   36–48% : Run right to center-right (24% -> 58%)
   48–80% : Sit & type on laptop (58%)
   80–90% : Run right back to right spot (58% -> 74%)
   90–100%: Idle & happy wink (74%)
*/
@keyframes t3-mascot-patrol {{
  0%      {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: 0px; }}
  3.5%    {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: -96px; }}
  7%      {{ left: calc(74% - 48px); transform: translateY(-2px); background-position-x: -192px; }}
  10.5%   {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: -288px; }}
  13.99%  {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: -96px; }}

  /* Run Left (4-frame loop x 3 cycles = 12 steps across 14%..26%) */
  14%     {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: -384px; }}
  15%     {{ left: calc(69.8% - 48px); transform: translateY(-2px); background-position-x: -480px; }}
  16%     {{ left: calc(65.6% - 48px); transform: translateY(0); background-position-x: -576px; }}
  17%     {{ left: calc(61.5% - 48px); transform: translateY(-3px); background-position-x: -672px; }}
  18%     {{ left: calc(57.3% - 48px); transform: translateY(0); background-position-x: -384px; }}
  19%     {{ left: calc(53.1% - 48px); transform: translateY(-2px); background-position-x: -480px; }}
  20%     {{ left: calc(49.0% - 48px); transform: translateY(0); background-position-x: -576px; }}
  21%     {{ left: calc(44.8% - 48px); transform: translateY(-3px); background-position-x: -672px; }}
  22%     {{ left: calc(40.6% - 48px); transform: translateY(0); background-position-x: -384px; }}
  23%     {{ left: calc(36.5% - 48px); transform: translateY(-2px); background-position-x: -480px; }}
  24%     {{ left: calc(32.3% - 48px); transform: translateY(0); background-position-x: -576px; }}
  25%     {{ left: calc(28.1% - 48px); transform: translateY(-3px); background-position-x: -672px; }}

  /* Joyful Jump at left (26%..36%) */
  26%     {{ left: calc(24% - 48px); transform: translateY(2px); background-position-x: -1152px; }}
  28%     {{ left: calc(24% - 48px); transform: translateY(-16px); background-position-x: -1248px; }}
  31%     {{ left: calc(24% - 48px); transform: translateY(-30px); background-position-x: -1344px; }}
  33.5%   {{ left: calc(24% - 48px); transform: translateY(-14px); background-position-x: -1248px; }}
  35%     {{ left: calc(24% - 48px); transform: translateY(0); background-position-x: -1440px; }}

  /* Run Right (24% -> 58%, 36%..48%) */
  36%     {{ left: calc(24% - 48px); transform: translateY(0); background-position-x: -768px; }}
  37.5%   {{ left: calc(28.2% - 48px); transform: translateY(-2px); background-position-x: -864px; }}
  39%     {{ left: calc(32.5% - 48px); transform: translateY(0); background-position-x: -960px; }}
  40.5%   {{ left: calc(36.7% - 48px); transform: translateY(-3px); background-position-x: -1056px; }}
  42%     {{ left: calc(41.0% - 48px); transform: translateY(0); background-position-x: -768px; }}
  43.5%   {{ left: calc(45.2% - 48px); transform: translateY(-2px); background-position-x: -864px; }}
  45%     {{ left: calc(49.5% - 48px); transform: translateY(0); background-position-x: -960px; }}
  46.5%   {{ left: calc(53.7% - 48px); transform: translateY(-3px); background-position-x: -1056px; }}

  /* Sit & Type on Laptop at 58% (48%..80%) */
  48%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1536px; }}
  51%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1632px; }}
  54%     {{ left: calc(58% - 48px); transform: translateY(1px); background-position-x: -1728px; }}
  57%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1824px; }}
  60%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1536px; }}
  63%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1632px; }}
  66%     {{ left: calc(58% - 48px); transform: translateY(1px); background-position-x: -1728px; }}
  69%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1824px; }}
  72%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1536px; }}
  75%     {{ left: calc(58% - 48px); transform: translateY(2px); background-position-x: -1632px; }}
  78%     {{ left: calc(58% - 48px); transform: translateY(1px); background-position-x: -1728px; }}

  /* Run Right back to resting spot (58% -> 74%, 80%..90%) */
  80%     {{ left: calc(58% - 48px); transform: translateY(0); background-position-x: -768px; }}
  82%     {{ left: calc(61.2% - 48px); transform: translateY(-2px); background-position-x: -864px; }}
  84%     {{ left: calc(64.4% - 48px); transform: translateY(0); background-position-x: -960px; }}
  86%     {{ left: calc(67.6% - 48px); transform: translateY(-3px); background-position-x: -1056px; }}
  88%     {{ left: calc(70.8% - 48px); transform: translateY(0); background-position-x: -768px; }}

  /* Return to idle & wink (90%..100%) */
  90%     {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: 0px; }}
  93.5%   {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: -96px; }}
  97%     {{ left: calc(74% - 48px); transform: translateY(-1px); background-position-x: -288px; }}
  100%    {{ left: calc(74% - 48px); transform: translateY(0); background-position-x: 0px; }}
}}

/* Companion pet follows the mascot without sliding through atlas frames */
@keyframes t3-pet-patrol {{
  0%      {{ left: calc(74% + 52px); }}
  7%      {{ left: calc(74% + 52px); }}
  14%     {{ left: calc(74% + 56px); }}
  25%     {{ left: calc(28% + 56px); }}
  31%     {{ left: calc(24% + 58px); }}
  36%     {{ left: calc(24% - 56px); }}
  48%     {{ left: calc(58% - 92px); }}
  56%     {{ left: calc(58% - 92px); }}
  64%     {{ left: calc(58% - 92px); }}
  72%     {{ left: calc(58% - 92px); }}
  80%     {{ left: calc(58% - 56px); }}
  90%     {{ left: calc(74% + 52px); }}
  100%    {{ left: calc(74% + 52px); }}
}}

/* Synced jump burst FX during 26%..36% of idle patrol */
@keyframes t3-fx-idle-sync {{
  0%, 26.9%  {{ opacity: 0; background-position: -1280px -1050px; }}
  27.5%      {{ opacity: 0.95; background-position: -1280px -1050px; }}
  29.5%      {{ opacity: 1; background-position: -1408px -1050px; }}
  31.8%      {{ opacity: 0.95; background-position: -1536px -1050px; }}
  34.0%      {{ opacity: 0.72; background-position: -1664px -1050px; }}
  36.0%, 100% {{ opacity: 0; background-position: -1664px -1050px; }}
}}

/* Typing & working sprite loops */
@keyframes t3-mascot-type {{
  0%, 24.99%  {{ background-position-x: -1536px; }}
  25%, 49.99% {{ background-position-x: -1632px; }}
  50%, 74.99% {{ background-position-x: -1728px; }}
  75%, 100%   {{ background-position-x: -1824px; }}
}}

@keyframes t3-mascot-excited {{
  0%, 100% {{ transform: translateY(0px); }}
  50%      {{ transform: translateY(-4px); }}
}}

@keyframes t3-pet-frames {{
  0%, 24.99%  {{ background-position-x: var(--pet-x); }}
  25%, 49.99% {{ background-position-x: calc(var(--pet-x) - 48px); }}
  50%, 74.99% {{ background-position-x: calc(var(--pet-x) - 96px); }}
  75%, 100%   {{ background-position-x: calc(var(--pet-x) - 144px); }}
}}

@keyframes t3-pet-bob {{
  0%, 100% {{ transform: translateY(0px); }}
  50%      {{ transform: translateY(-4px); }}
}}

/* A brief dim at the exact frame boundary disguises the discrete swap. */
@keyframes t3-pet-soft-swap {{
  0%, 100% {{ opacity: 0.60; }}
  5%, 95%  {{ opacity: 1; }}
}}

@keyframes t3-fx-work {{
  0%, 24.99%  {{ background-position-x: -1280px; }}
  25%, 49.99% {{ background-position-x: -1408px; }}
  50%, 74.99% {{ background-position-x: -1536px; }}
  75%, 100%   {{ background-position-x: -1664px; }}
}}

/* Accessibility: honor prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {{
  [data-workspace-area="conversation"],
  [data-chat-composer-form="true"]::before,
  [data-chat-composer-form="true"]::after,
  [data-chat-composer-stack="true"]::after {{
    animation: none !important;
  }}
  [data-chat-composer-form="true"]::before {{
    left: calc(74% - 48px);
    background-position-x: -96px;
  }}
  [data-chat-composer-form="true"]::after {{
    left: calc(74% + 52px);
    background-position-x: var(--pet-x);
  }}
  [data-chat-composer-stack="true"]::after {{
    opacity: 0 !important;
  }}
}}
"""
    if cfg.get("step_mascot_frames", True):
        css = step_mascot_atlas(css)
    return css


def strip_palette_extras(pal: dict) -> dict:
    keep_keys = [
        "canvas", "chrome", "toolbar", "toolbarForeground", "toolbarBorder",
        "toolbarControl", "toolbarControlForeground", "toolbarControlHover",
        "surface", "surfaceRaised", "surfaceOverlay", "text", "textMuted",
        "border", "input", "focus", "accent", "accentForeground", "secondary",
        "secondaryForeground", "muted", "mutedForeground", "placeholder",
        "accentSurface", "accentSurfaceForeground", "messageSurface",
        "messageForeground", "messageAction", "messageActionForeground",
        "messageActionHover", "codeBackground", "codeForeground",
        "sidebar", "sidebarForeground", "sidebarMutedForeground",
        "sidebarControlSurface", "sidebarRowHover", "sidebarRowActive",
        "sidebarRowSelected", "sidebarBorder", "terminalBackground",
        "terminalForeground", "terminalCursor", "terminalSelection",
    ]
    return {k: pal[k] for k in keep_keys if k in pal}


def pack_atlas(season_dir: Path, out_webp: Path) -> int:
    atlas = Image.new("RGBA", (ATLAS_W, ATLAS_H), (0, 0, 0, 0))

    # 1. Mascots (10 rows x 192px)
    for name, row, _, _ in MASCOTS:
        strip = Image.open(PROC_MASCOTS / f"{name}.png").convert("RGBA")
        assert strip.size == (3840, 192), f"Unexpected mascot strip size for {name}: {strip.size}"
        atlas.paste(strip, (0, row * 192))

    # 2. Companion pets (y = 1920..2015)
    pets = Image.open(PROC_PETS / "all-pets.png").convert("RGBA")
    assert pets.size == (3840, 96), f"Unexpected pets strip size: {pets.size}"
    atlas.paste(pets, (0, 1920))

    # 3. Safety gutter y = 2016..2029 stays transparent

    # 4. Composer ledges (y = 2030..2099)
    ledge_d = Image.open(season_dir / "ledge-dark.png").convert("RGBA")
    ledge_l = Image.open(season_dir / "ledge-light.png").convert("RGBA")
    assert ledge_d.size == (1920, 70) and ledge_l.size == (1920, 70)
    atlas.paste(ledge_d, (0, 2030))
    atlas.paste(ledge_l, (1920, 2030))

    # 5. Side borders (y = 2100..3499)
    for idx, fname in enumerate(["dark-left.png", "dark-right.png", "light-left.png", "light-right.png"]):
        bp = Image.open(season_dir / fname).convert("RGBA")
        assert bp.size == (640, 1400), f"Unexpected border size {fname}: {bp.size}"
        atlas.paste(bp, (idx * 640, 2100))

    # 6. FX strips (x = 2560..3583)
    fx_jump = Image.open(season_dir / "fx-jump.png").convert("RGBA")
    fx_work = Image.open(season_dir / "fx-work.png").convert("RGBA")
    assert fx_jump.size == (1024, 192) and fx_work.size == (1024, 192)
    atlas.paste(fx_jump, (2560, 2100))
    atlas.paste(fx_work, (2560, 2292))

    # Save WebP with lossless alpha; drop quality slightly only if > 15 MB.
    for q in (90, 86, 82, 78):
        atlas.save(out_webp, format="WEBP", quality=q, method=6, alpha_quality=100)
        sz = out_webp.stat().st_size
        if sz < 15_000_000:
            return sz
    raise RuntimeError(f"Atlas {out_webp} exceeded size budget even at q=78 ({out_webp.stat().st_size} bytes)")


def validate_theme(theme_id: str, theme_obj: dict, json_path: Path, webp_path: Path) -> None:
    css = theme_obj["css"]
    assert len(css) < MAX_CSS_LEN, f"{theme_id}: CSS too long ({len(css)} >= {MAX_CSS_LEN})"
    assert "@import" not in css.lower(), f"{theme_id}: CSS contains forbidden @import"
    # Strip comments before checking url()/image-set()/src()
    css_noc = re.sub(r"/\*[\s\S]*?\*/", "", css)
    m1 = FORBIDDEN_FN_RE.search(css_noc)
    assert m1 is None, f"{theme_id}: CSS contains forbidden function {m1.group(0)}"
    m2 = FORBIDDEN_URL_RE.search(css_noc)
    assert m2 is None, f"{theme_id}: CSS contains forbidden url(): {css_noc[m2.start():m2.start()+60]}"

    jsz = json_path.stat().st_size
    wsz = webp_path.stat().st_size
    assert jsz < MAX_JSON_BYTES, f"{theme_id}: JSON too large ({jsz} bytes)"
    assert wsz < MAX_WEBP_BYTES, f"{theme_id}: WebP too large ({wsz} bytes)"

    # Confirm JSON round-trips cleanly
    parsed = json.loads(json_path.read_text(encoding="utf-8"))
    assert parsed["name"] == theme_obj["name"]
    assert parsed["appearance"] in ("dark", "light")
    print(f"  [OK] {theme_id:22s} | CSS {len(css):5d} chars | JSON {jsz/1024:5.1f} KB | WebP {wsz/1024/1024:4.2f} MB")


def main() -> None:
    OUT_THEMES.mkdir(parents=True, exist_ok=True)
    built = 0
    for theme_id, cfg in SEASONS.items():
        season_dir = PROC_BORDERS / cfg["season_dir"]
        needed = [
            season_dir / "dark-left.png",
            season_dir / "dark-right.png",
            season_dir / "light-left.png",
            season_dir / "light-right.png",
            season_dir / "ledge-dark.png",
            season_dir / "ledge-light.png",
            season_dir / "fx-jump.png",
            season_dir / "fx-work.png",
        ]
        missing = [p.name for p in needed if not p.exists()]
        if missing:
            print(f"  [skip] {theme_id:22s} | missing processed assets: {', '.join(missing)}")
            continue

        webp_path = OUT_THEMES / f"{theme_id}.webp"
        json_path = OUT_THEMES / f"{theme_id}.json"

        pack_atlas(season_dir, webp_path)
        css = build_theme_css(theme_id, cfg)

        theme_obj = {
            "version": 1,
            "name": cfg["name"],
            "appearance": cfg["appearance"],
            "canvas": cfg["canvas"],
            "accent": cfg["accent"],
            "colors": strip_palette_extras(cfg["dark"]),
            "variants": {
                "dark": strip_palette_extras(cfg["dark"]),
                "light": strip_palette_extras(cfg["light"]),
            },
            "css": css,
        }
        json_path.write_text(json.dumps(theme_obj, indent=2), encoding="utf-8")
        validate_theme(theme_id, theme_obj, json_path, webp_path)
        built += 1
    print(f"Built {built}/{len(SEASONS)} complete seasonal theme(s).")


if __name__ == "__main__":
    main()
