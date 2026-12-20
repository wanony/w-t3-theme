#!/usr/bin/env python3
"""Generate interactive preview/simulator.html and static html_preview QA snapshots."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / "themes"
PREVIEW_DIR = ROOT / "preview"
SCRATCH_DIR = PREVIEW_DIR / "qa"

MODELS = [
    ("gemini",   "Gemini 4 Neon High"),
    ("claude",   "Claude Opus 5.5"),
    ("openai",   "GPT-6.3 Astra"),
    ("grok",     "Grok 4"),
    ("deepseek", "DeepSeek V4"),
    ("mistral",  "Mistral Large 3"),
    ("qwen",     "Qwen 3.5 Coder"),
    ("kimi",     "Kimi K2.5"),
    ("glm",      "GLM-5"),
    ("minimax",  "MiniMax M2"),
]

BASE_SHELL_CSS = """
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
body {
  background: var(--app-theme-canvas, #0f121a);
  color: var(--app-theme-text, #eef3ff);
  display: flex;
  flex-direction: column;
}
.sim-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  padding: 8px 14px;
  background: var(--app-theme-toolbar, #121622);
  border-bottom: 1px solid var(--app-theme-toolbar-border, #2a334b);
  color: var(--app-theme-toolbar-foreground, #edf2ff);
  font-size: 12px;
  z-index: 40;
}
.sim-toolbar label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.sim-toolbar select, .sim-toolbar button {
  background: var(--app-theme-toolbar-control, #1a2133);
  color: var(--app-theme-toolbar-control-foreground, #e5ecff);
  border: 1px solid var(--app-theme-toolbar-border, #2a334b);
  border-radius: 7px;
  padding: 4px 8px;
  font-size: 12px;
  cursor: pointer;
}
.sim-toolbar button.active {
  background: var(--app-theme-accent, #8cb4ff);
  color: var(--app-theme-accent-foreground, #0d1322);
  border-color: transparent;
  font-weight: 600;
}
.sim-stage {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
[data-workspace-area="conversation"] {
  flex: 1;
  min-height: 540px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}
[data-chat-header] {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  border-bottom: 1px solid var(--app-theme-border, rgba(255,255,255,0.08));
  font-size: 13px;
  font-weight: 600;
  background: color-mix(in srgb, var(--app-theme-toolbar, #121622) 72%, transparent);
  backdrop-filter: blur(8px);
}
.messages-timeline-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 28px 24px 168px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  align-items: center;
}
.msg-col {
  width: 100%;
  max-width: 660px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
[data-message-role="user"] {
  align-self: flex-end;
  max-width: 78%;
}
[data-user-message-bubble] {
  background: var(--app-theme-message-surface, #182034);
  color: var(--app-theme-message-foreground, #edf2ff);
  padding: 10px 14px;
  border-radius: 14px;
  font-size: 14px;
  line-height: 1.45;
  border: 1px solid var(--app-theme-border, rgba(255,255,255,0.08));
}
[data-message-role="assistant"] {
  font-size: 14px;
  line-height: 1.55;
  color: var(--app-theme-text, #eef3ff);
  padding: 2px 4px;
}
[data-chat-composer-overlay="true"] {
  position: absolute;
  inset-inline: 0;
  bottom: 0;
  padding: 0 24px 24px;
  pointer-events: none;
}
.chat-composer-lane {
  width: 100%;
  display: flex;
  justify-content: center;
}
[data-chat-composer-stack="true"] {
  width: 100%;
  max-width: 680px;
  pointer-events: auto;
  position: relative;
}
[data-chat-composer-form="true"] {
  width: 100%;
  position: relative;
}
[data-slot="composer-host"] {
  border-radius: 16px;
  border: 1px solid var(--app-theme-border, rgba(255,255,255,0.16));
  position: relative;
}
[data-chat-composer-surface="true"] {
  padding: 14px 16px 12px;
  border-radius: 16px;
}
.composer-tiptap {
  min-height: 30px;
  font-size: 15px;
  line-height: 1.45;
  margin-bottom: 12px;
  color: var(--app-theme-text, #eef3ff);
}
.composer-tiptap p { margin: 0; }
.composer-tiptap p.is-editor-empty {
  color: var(--app-theme-placeholder, #7686aa);
}
.composer-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.footer-left, .footer-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
[data-chat-provider-model-picker="true"] {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 999px;
  background: var(--app-theme-toolbar-control, #1a2133);
  color: var(--app-theme-toolbar-control-foreground, #e5ecff);
  border: 1px solid var(--app-theme-border, rgba(255,255,255,0.14));
  font-size: 13px;
  font-weight: 500;
}
.sim-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--mascot-glow, #8cb4ff);
}
.sim-icon-btn {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--app-theme-border, rgba(255,255,255,0.12));
  background: var(--app-theme-toolbar-control, #1a2133);
  color: var(--app-theme-text-muted, #98a7c7);
  font-size: 14px;
}
button[type="submit"], button.stop-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}
button[type="submit"] {
  background: var(--app-theme-message-action, #8cb4ff);
  color: var(--app-theme-message-action-foreground, #0e1526);
}
button[type="submit"]:disabled {
  opacity: 0.4;
  cursor: default;
}
button.stop-btn {
  background: #e14d58;
  color: #ffffff;
}
.mock-drawer {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 16px;
  width: 240px;
  background: var(--app-theme-surface-overlay, #20273b);
  border: 1px solid var(--app-theme-border, #2a334b);
  border-radius: 12px;
  padding: 6px;
  font-size: 12px;
  box-shadow: 0 10px 28px rgba(0,0,0,0.35);
}
.mock-drawer div { padding: 6px 8px; border-radius: 6px; }
"""


def palette_vars_css(theme_obj: dict, dark: bool) -> str:
    pal = theme_obj["variants"]["dark" if dark else "light"]
    def kebab(s: str) -> str:
        out = []
        for ch in s:
            if ch.isupper():
                out.append("-" + ch.lower())
            else:
                out.append(ch)
        return "".join(out)
    lines = [f"  --app-theme-{kebab(k)}: {v};" for k, v in pal.items()]
    return ":root {\n" + "\n".join(lines) + "\n}"


def load_built_themes() -> dict:
    themes = {}
    for p in sorted(THEMES_DIR.glob("*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        themes[p.stem] = obj
    return themes


def build_interactive_simulator(themes: dict) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    # Build JSON payload for JS switcher
    themes_js = {}
    for tid, obj in themes.items():
        themes_js[tid] = {
            "name": obj["name"],
            "webp": f"../themes/{tid}.webp",
            "darkVars": palette_vars_css(obj, True),
            "lightVars": palette_vars_css(obj, False),
            "css": obj["css"],
        }
    season_opts = "\n".join(
        f'<option value="{tid}">{obj["name"]}</option>' for tid, obj in themes.items()
    )
    model_opts = "\n".join(
        f'<option value="{lbl}">{lbl}</option>' for _, lbl in MODELS
    )
    first_tid = "w-winter-demo" if "w-winter-demo" in themes else next(iter(themes))
    html = f"""<!doctype html>
<html lang="en" class="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>T3 Code Chibi Theme Simulator</title>
<style id="base-shell">{BASE_SHELL_CSS}</style>
<style id="theme-vars"></style>
<style id="theme-css"></style>
</head>
<body>
  <div class="sim-toolbar">
    <strong>T3 Chibi Theme Simulator</strong>
    <label>Season: <select id="sel-season">{season_opts}</select></label>
    <label>Model: <select id="sel-model">{model_opts}</select></label>
    <label>Mode:
      <button id="btn-dark" class="active" type="button">Dark</button>
      <button id="btn-light" type="button">Light</button>
    </label>
    <label>State:
      <select id="sel-state">
        <option value="idle">Idle Patrol (20s loop)</option>
        <option value="typing">Typing (laptop)</option>
        <option value="working">Working / Streaming (turbo + hearts)</option>
        <option value="drawer">Command Drawer Open (dimmed)</option>
      </select>
    </label>
  </div>
  <div class="sim-stage">
    <div data-workspace-area="conversation">
      <div data-chat-header>
        <span>t3-theme — Multi-Model Chibi Preview</span>
        <span style="opacity:.65;font-weight:400" id="lbl-status">Idle Patrol</span>
      </div>
      <div class="messages-timeline-scroll">
        <div class="msg-col">
          <div data-message-role="user"><div data-user-message-bubble>Recreate the animated chibi mascot theme for all T3 Code models with seasonal borders!</div></div>
          <div data-message-role="assistant">Try switching <strong>Model</strong>, <strong>Mode (Dark/Light)</strong>, and <strong>State</strong> above. The mascot, companion pet, and glow accent switch dynamically in pure CSS via <code>[data-chat-provider-model-picker][aria-label]</code>.</div>
        </div>
      </div>
      <div data-chat-composer-overlay="true">
        <div class="chat-composer-lane">
          <div data-chat-composer-stack="true">
            <form data-chat-composer-form="true" onsubmit="return false">
              <div id="drawer-slot"></div>
              <div data-slot="composer-host">
                <div data-chat-composer-surface="true">
                  <div class="composer-tiptap" id="editor-box">
                    <p class="is-editor-empty">Ask anything, @ to mention, / for actions</p>
                  </div>
                  <div class="composer-footer">
                    <div class="footer-left">
                      <span class="sim-icon-btn">+</span>
                      <button type="button" data-chat-provider-model-picker="true" id="picker-btn" aria-label="Gemini 4 Neon High">
                        <span class="sim-dot"></span>
                        <span data-chat-provider-model-picker-label="true" id="picker-label">Gemini 4 Neon High</span>
                        <span style="opacity:.6">⌄</span>
                      </button>
                    </div>
                    <div class="footer-right" id="actions-slot">
                      <button type="submit" disabled aria-label="Send message">↑</button>
                    </div>
                  </div>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
<script>
const THEMES = {json.dumps(themes_js)};
const selSeason = document.getElementById("sel-season");
const selModel = document.getElementById("sel-model");
const selState = document.getElementById("sel-state");
const btnDark = document.getElementById("btn-dark");
const btnLight = document.getElementById("btn-light");
const styleVars = document.getElementById("theme-vars");
const styleCss = document.getElementById("theme-css");
const pickerBtn = document.getElementById("picker-btn");
const pickerLbl = document.getElementById("picker-label");
const editorBox = document.getElementById("editor-box");
const actionsSlot = document.getElementById("actions-slot");
const drawerSlot = document.getElementById("drawer-slot");
const lblStatus = document.getElementById("lbl-status");

let isDark = true;
function applyTheme() {{
  const tid = selSeason.value;
  const t = THEMES[tid];
  document.documentElement.classList.toggle("dark", isDark);
  document.documentElement.style.setProperty("--theme-background-image", `url("${{t.webp}}")`);
  styleVars.textContent = isDark ? t.darkVars : t.lightVars;
  styleCss.textContent = t.css;
  btnDark.classList.toggle("active", isDark);
  btnLight.classList.toggle("active", !isDark);
}}
function applyModel() {{
  const m = selModel.value;
  pickerBtn.setAttribute("aria-label", m);
  pickerLbl.textContent = m;
}}
function applyState() {{
  const st = selState.value;
  drawerSlot.innerHTML = "";
  if (st === "idle") {{
    editorBox.innerHTML = '<p class="is-editor-empty">Ask anything, @ to mention, / for actions</p>';
    actionsSlot.innerHTML = '<button type="submit" disabled aria-label="Send message">↑</button>';
    lblStatus.textContent = "Idle Patrol";
  }} else if (st === "typing") {{
    editorBox.innerHTML = '<p>Make the glow a little softer</p>';
    actionsSlot.innerHTML = '<button type="submit" aria-label="Send message">↑</button>';
    lblStatus.textContent = "Typing (Laptop)";
  }} else if (st === "working") {{
    editorBox.innerHTML = '<p class="is-editor-empty">Streaming response…</p>';
    actionsSlot.innerHTML = '<button type="button" class="stop-btn" aria-label="Stop generation">■</button>';
    lblStatus.textContent = "Working / Streaming";
  }} else if (st === "drawer") {{
    editorBox.innerHTML = '<p>/theme</p>';
    actionsSlot.innerHTML = '<button type="submit" aria-label="Send message">↑</button>';
    drawerSlot.innerHTML = '<div data-composer-command-drawer="true" class="mock-drawer"><div><strong>/theme</strong> — Switch theme</div><div><strong>/clear</strong> — Reset thread</div><div><strong>@file</strong> — Attach context</div></div>';
    lblStatus.textContent = "Command Drawer Open";
  }}
}}
selSeason.addEventListener("change", applyTheme);
selModel.addEventListener("change", applyModel);
selState.addEventListener("change", applyState);
btnDark.addEventListener("click", () => {{ isDark = true; applyTheme(); }});
btnLight.addEventListener("click", () => {{ isDark = false; applyTheme(); }});
selSeason.value = {json.dumps(first_tid)};
applyTheme();
applyModel();
applyState();
</script>
</body>
</html>
"""
    out = PREVIEW_DIR / "simulator.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote interactive simulator -> {out} ({out.stat().st_size / 1024:.1f} KB)")
    return out


def make_preview_data_uri(webp_path: Path) -> str:
    """Create a compact aspect-exact WebP data URI for html_preview snapshots only."""
    import base64, io
    from PIL import Image
    im = Image.open(webp_path).convert("RGBA")
    # Preserve exact 3840:3500 ratio so all CSS background-size/position rules stay 1:1
    resized = im.resize((1056, 962), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format="WEBP", quality=62, method=6, alpha_quality=75)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/webp;base64,{b64}"


def build_static_snapshot(themes: dict, name: str, tid: str, model_label: str, dark: bool, state: str, data_uri: str) -> Path:
    """Build a static self-contained HTML snapshot for html_preview visual QA."""
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    obj = themes[tid]
    dark_cls = "dark" if dark else ""
    vars_css = palette_vars_css(obj, dark)

    if state == "idle":
        ed = '<p class="is-editor-empty">Ask anything, @ to mention, / for actions</p>'
        act = '<button type="submit" disabled aria-label="Send message">↑</button>'
        pause_override = """
[data-chat-composer-form="true"]::before { animation: none !important; left: calc(74% - 48px); background-position-x: -96px; }
[data-chat-composer-form="true"]::after  { animation: none !important; left: calc(74% + 52px); background-position-x: var(--pet-x); }
[data-chat-composer-stack="true"]::after { animation: none !important; opacity: 0; }
"""
    elif state == "jump":
        ed = '<p class="is-editor-empty">Ask anything, @ to mention, / for actions</p>'
        act = '<button type="submit" disabled aria-label="Send message">↑</button>'
        pause_override = """
[data-chat-composer-form="true"]::before { animation: none !important; left: calc(24% - 48px); transform: translateY(-28px); background-position-x: -1344px; }
[data-chat-composer-form="true"]::after  { animation: none !important; left: calc(24% + 58px); top: -82px; background-position-x: calc(var(--pet-x) - 144px); }
[data-chat-composer-stack="true"]::after { animation: none !important; opacity: 1; left: calc(24% - 64px); top: -102px; background-position: -1408px -1050px; }
"""
    elif state == "typing":
        ed = '<p>Make the glow a little softer</p>'
        act = '<button type="submit" aria-label="Send message">↑</button>'
        pause_override = """
[data-chat-composer-form="true"]::before { animation: none !important; left: calc(58% - 48px); top: -90px; background-position-x: -1536px; }
[data-chat-composer-form="true"]::after  { animation: none !important; left: calc(58% - 92px); top: -96px; background-position-x: calc(var(--pet-x) - 96px); }
"""
    else:  # working
        ed = '<p class="is-editor-empty">Generating response…</p>'
        act = '<button type="button" class="stop-btn" aria-label="Stop generation">■</button>'
        pause_override = """
[data-chat-composer-form="true"]::before { animation: none !important; left: calc(58% - 48px); top: -90px; background-position-x: -1728px; }
[data-chat-composer-form="true"]::after  { animation: none !important; left: calc(58% - 92px); top: -104px; background-position-x: calc(var(--pet-x) - 144px); }
[data-chat-composer-stack="true"]::after { animation: none !important; opacity: 0.96; left: calc(58% - 64px); top: -120px; background-position: -1408px -1146px; }
"""

    html = f"""<!doctype html>
<html lang="en" class="{dark_cls}">
<head>
<meta charset="utf-8">
<style>
:root {{
  --theme-background-image: url("{data_uri}");
}}
{BASE_SHELL_CSS}
html, body {{ height: auto; background: transparent !important; }}
.sim-stage {{ height: 470px; border-radius: 12px; overflow: hidden; }}
[data-workspace-area="conversation"] {{ min-height: 470px; animation: none !important; }}
{vars_css}
{obj["css"]}
{pause_override}
</style>
</head>
<body>
  <div class="sim-stage">
    <div data-workspace-area="conversation">
      <div data-chat-header>
        <span>{obj["name"]} — {"Dark" if dark else "Light"}</span>
        <span style="opacity:.7;font-weight:400">{model_label} · {state}</span>
      </div>
      <div class="messages-timeline-scroll">
        <div class="msg-col">
          <div data-message-role="user"><div data-user-message-bubble>Can we try a seasonal palette?</div></div>
          <div data-message-role="assistant">Here’s a seasonal draft, with a chibi mascot and its companion keeping watch over the composer.</div>
        </div>
      </div>
      <div data-chat-composer-overlay="true">
        <div class="chat-composer-lane">
          <div data-chat-composer-stack="true">
            <form data-chat-composer-form="true" onsubmit="return false">
              <div data-slot="composer-host">
                <div data-chat-composer-surface="true">
                  <div class="composer-tiptap">{ed}</div>
                  <div class="composer-footer">
                    <div class="footer-left">
                      <span class="sim-icon-btn">+</span>
                      <button type="button" data-chat-provider-model-picker="true" aria-label="{model_label}">
                        <span class="sim-dot"></span>
                        <span data-chat-provider-model-picker-label="true">{model_label}</span>
                        <span style="opacity:.6">⌄</span>
                      </button>
                    </div>
                    <div class="footer-right">{act}</div>
                  </div>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""
    out = SCRATCH_DIR / f"qa-{name}.html"
    out.write_text(html, encoding="utf-8")
    return out


def main() -> None:
    themes = load_built_themes()
    if not themes:
        raise RuntimeError("No built themes found in themes/")
    build_interactive_simulator(themes)
    # Build static QA snapshots for html_preview
    first = "w-winter-demo" if "w-winter-demo" in themes else next(iter(themes))
    snaps = [
        ("xmas-dark-gemini-idle", first, "Gemini 4 Neon High", True, "idle"),
        ("xmas-dark-gemini-jump", first, "Gemini 4 Neon High", True, "jump"),
        ("xmas-light-claude-type", first, "Claude Opus 5.5", False, "typing"),
        ("xmas-dark-glm-work", first, "GLM-5", True, "working"),
        ("xmas-dark-kimi-idle", first, "Kimi K2.5", True, "idle"),
        ("xmas-dark-minimax-type", first, "MiniMax M2", True, "typing"),
    ]
    uri_cache = {}
    for name, tid, model, dark, state in snaps:
        if tid not in uri_cache:
            uri_cache[tid] = make_preview_data_uri(THEMES_DIR / f"{tid}.webp")
        p = build_static_snapshot(themes, name, tid, model, dark, state, uri_cache[tid])
        print(f"Wrote snapshot -> {p} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
