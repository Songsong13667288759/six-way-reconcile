#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render a self-contained HTML dashboard from _six_check_summary.json.

Cross-industry: the universal six-way layout stays constant; the active industry
profile is shown as a badge and drives ledger names and platform API suggestions
(`ledgers` / `ledgersEn`, `p0`–`p2` / `p0En`–`p2En`) so music is clearly one
category among many. The English dashboard reads only English profile fields.
Version comes from the summary.
"""
import argparse
import html
import json
import os
import sys

p = argparse.ArgumentParser()
p.add_argument("workspace", nargs="?", default=".")
p.add_argument("--locale", choices=("zh", "en", "bilingual"), default="zh")
p.add_argument("--output", default="六相符_看板.html", help="Output HTML filename inside workspace")
A = p.parse_args()
# v4.0: official-site design system (six skins + embedded display font, zero external requests)
ART_FONT_CSS = '@font-face{font-family:"Instrument Sans";font-style:normal;font-weight:700 800;font-display:swap;src:url("data:font/woff2;base64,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") format("woff2")}\n/* Instrument Sans — Copyright 2022 The Instrument Sans Project Authors, SIL Open Font License 1.1; embedded for offline user-end boards (zero external requests) */\n'
ART_TOKENS_CSS = ':root{\ncolor-scheme:dark;\n  --bg:#060912; --bg-soft:#0a1020; --surface:#0e1526; --surface-2:#131c31;\n  --header-bg:rgba(6,9,18,.82);\n  --border:#1c2942; --border-strong:#2c3e63;\n  --text:#eef3ff; --text-2:#c6d2e8; --muted:#96a6c2; --faint:#8091ad;\n  --accent:#6ea8ff; --accent-2:#34d8b6; --accent-3:#a78bfa;\n  --ok:#34d399; --warn:#fbbf24; --danger:#fb7185;\n  --grad:linear-gradient(92deg,#67e8f9,#7aa2ff 55%,#a78bfa);\n  --btn-primary-bg:linear-gradient(92deg,#5eead4,#60a5fa 55%,#818cf8);\n  --btn-primary-ink:#04101c;\n  --code-bg:#080d19; --code-ink:#cfe0f7; --code-border:#1b2942;\n  --ring:#8ab4ff;\n  --glow-1:rgba(34,211,238,.13); --glow-2:rgba(129,140,248,.13);\n  --shadow-1:0 1px 0 rgba(255,255,255,.03) inset,0 14px 36px rgba(2,6,18,.45);\n  --shadow-2:0 30px 80px rgba(2,6,18,.62);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --container:1200px; --gutter:24px; --measure:68ch;\n  --font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;\n  --font-mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --section-py:clamp(40px,6vw,72px);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:rgba(148,178,255,.09);--h1:#0e4f5b;--h2:#0b7a7a;--h3:#14b8a6;--h4:#5eead4;}\n@media (prefers-color-scheme: light){:root:not([data-skin]){color-scheme:light;\n  --bg:#f6f8fc; --bg-soft:#eef2f9; --surface:#ffffff; --surface-2:#f1f4fa;\n  --header-bg:rgba(255,255,255,.86);\n  --border:#e0e7f1; --border-strong:#c3d0e3;\n  --text:#0d1526; --text-2:#2c3a52; --muted:#4f5f78; --faint:#5d6d86;\n  --accent:#1b57d6; --accent-2:#0b7a68; --accent-3:#6d28d9;\n  --ok:#047857; --warn:#92400e; --danger:#b91c1c;\n  --grad:linear-gradient(92deg,#0e7490,#1d4ed8 55%,#6d28d9);\n  --btn-primary-bg:linear-gradient(92deg,#0d9488,#2563eb 60%,#4f46e5);\n  --btn-primary-ink:#ffffff;\n  --code-bg:#f1f5fb; --code-ink:#16233b; --code-border:#d8e2f0;\n  --ring:#1d4ed8;\n  --glow-1:rgba(14,165,233,.10); --glow-2:rgba(99,102,241,.08);\n  --shadow-1:0 1px 2px rgba(15,23,42,.05),0 10px 28px rgba(15,23,42,.07);\n  --shadow-2:0 24px 60px rgba(15,23,42,.16);}}\nhtml[data-theme=light]{color-scheme:light;\n  --bg:#f6f8fc; --bg-soft:#eef2f9; --surface:#ffffff; --surface-2:#f1f4fa;\n  --header-bg:rgba(255,255,255,.86);\n  --border:#e0e7f1; --border-strong:#c3d0e3;\n  --text:#0d1526; --text-2:#2c3a52; --muted:#4f5f78; --faint:#5d6d86;\n  --accent:#1b57d6; --accent-2:#0b7a68; --accent-3:#6d28d9;\n  --ok:#047857; --warn:#92400e; --danger:#b91c1c;\n  --grad:linear-gradient(92deg,#0e7490,#1d4ed8 55%,#6d28d9);\n  --btn-primary-bg:linear-gradient(92deg,#0d9488,#2563eb 60%,#4f46e5);\n  --btn-primary-ink:#ffffff;\n  --code-bg:#f1f5fb; --code-ink:#16233b; --code-border:#d8e2f0;\n  --ring:#1d4ed8;\n  --glow-1:rgba(14,165,233,.10); --glow-2:rgba(99,102,241,.08);\n  --shadow-1:0 1px 2px rgba(15,23,42,.05),0 10px 28px rgba(15,23,42,.07);\n  --shadow-2:0 24px 60px rgba(15,23,42,.16);}\nhtml[data-theme=dark]{color-scheme:dark;\n  --bg:#060912; --bg-soft:#0a1020; --surface:#0e1526; --surface-2:#131c31;\n  --header-bg:rgba(6,9,18,.82);\n  --border:#1c2942; --border-strong:#2c3e63;\n  --text:#eef3ff; --text-2:#c6d2e8; --muted:#96a6c2; --faint:#8091ad;\n  --accent:#6ea8ff; --accent-2:#34d8b6; --accent-3:#a78bfa;\n  --ok:#34d399; --warn:#fbbf24; --danger:#fb7185;\n  --grad:linear-gradient(92deg,#67e8f9,#7aa2ff 55%,#a78bfa);\n  --btn-primary-bg:linear-gradient(92deg,#5eead4,#60a5fa 55%,#818cf8);\n  --btn-primary-ink:#04101c;\n  --code-bg:#080d19; --code-ink:#cfe0f7; --code-border:#1b2942;\n  --ring:#8ab4ff;\n  --glow-1:rgba(34,211,238,.13); --glow-2:rgba(129,140,248,.13);\n  --shadow-1:0 1px 0 rgba(255,255,255,.03) inset,0 14px 36px rgba(2,6,18,.45);\n  --shadow-2:0 30px 80px rgba(2,6,18,.62);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --container:1200px; --gutter:24px; --measure:68ch;\n  --font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;\n  --font-mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --section-py:clamp(40px,6vw,72px);}\nhtml[data-skin="ink"]{\ncolor-scheme:dark;--bg:#0b0a08;--bg-soft:#12100c;--surface:#16130e;--surface-2:#1e1912;--header-bg:rgba(11,10,8,.82);--border:#2b2518;--border-strong:#41371f;--text:#f4ecdc;--text-2:#d9cdb5;--muted:#b4a789;--faint:#9a8d70;--accent:#e0b45c;--accent-2:#7fbfae;--accent-3:#e0603f;--ok:#7acb9a;--warn:#e8b84a;--danger:#f07a6a;--grad:linear-gradient(92deg,#f2d38f,#e0b45c 46%,#8fd0bd);--btn-primary-bg:linear-gradient(92deg,#f2d38f,#d9a441 55%,#c8862c);--btn-primary-ink:#17110a;--code-bg:#0e0c09;--code-ink:#e9dfc8;--code-border:#2b2518;--ring:#e8c87a;--glow-1:rgba(224,180,92,.16);--glow-2:rgba(127,191,174,.11);--shadow-1:0 1px 0 rgba(255,240,210,.04) inset,0 14px 36px rgba(0,0,0,.5);--shadow-2:0 30px 80px rgba(0,0,0,.66);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:rgba(224,180,92,.10);--h1:#3b3020;--h2:#6b5428;--h3:#b58b3d;--h4:#e0b45c;}\nhtml[data-skin="porcelain"]{\ncolor-scheme:light;--bg:#f2f5fa;--bg-soft:#e9eef7;--surface:#ffffff;--surface-2:#eef3fb;--header-bg:rgba(255,255,255,.86);--border:#dbe4f2;--border-strong:#b6c8e4;--text:#0e1a30;--text-2:#243a5c;--muted:#4a5f80;--faint:#566b8c;--accent:#1f5fa8;--accent-2:#0f7b7a;--accent-3:#b23b2e;--ok:#0b6e4f;--warn:#8a5a00;--danger:#a5281c;--grad:linear-gradient(92deg,#1b4f95,#2f7cc4 55%,#0f8a8a);--btn-primary-bg:linear-gradient(92deg,#1b4f95,#2b6fbd 60%,#0f7b8f);--btn-primary-ink:#ffffff;--code-bg:#eef3fb;--code-ink:#14294a;--code-border:#cfdcf0;--ring:#1f5fa8;--glow-1:rgba(47,124,196,.14);--glow-2:rgba(15,138,138,.10);--shadow-1:0 1px 2px rgba(15,23,42,.05),0 10px 28px rgba(15,23,42,.07);--shadow-2:0 24px 60px rgba(15,23,42,.16);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:#e9eff7;--h1:#c7efe3;--h2:#8fe0cd;--h3:#3dc7a7;--h4:#0f9f82;}\nhtml[data-skin="cinnabar"]{\ncolor-scheme:light;--bg:#f8f2e7;--bg-soft:#f1e9da;--surface:#fffdf8;--surface-2:#f4ecdd;--header-bg:rgba(255,253,248,.86);--border:#e6dbc6;--border-strong:#cdbc9e;--text:#2a1d14;--text-2:#463325;--muted:#6b5546;--faint:#786252;--accent:#b5301f;--accent-2:#1f6f63;--accent-3:#a15d12;--ok:#1f6b43;--warn:#8a4b00;--danger:#b01f1f;--grad:linear-gradient(92deg,#9c2416,#c8452a 50%,#b07a1e);--btn-primary-bg:linear-gradient(92deg,#b5301f,#c9482c 60%,#a25a18);--btn-primary-ink:#fffaf0;--code-bg:#f6eee1;--code-ink:#3a2818;--code-border:#e0d2bb;--ring:#b5301f;--glow-1:rgba(200,69,42,.10);--glow-2:rgba(183,122,30,.10);--shadow-1:0 1px 2px rgba(60,40,20,.06),0 10px 28px rgba(60,40,20,.08);--shadow-2:0 24px 60px rgba(60,40,20,.18);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:#f4e8d8;--h1:#e8c3b0;--h2:#d98f6d;--h3:#c94f34;--h4:#b5301f;}\nhtml[data-skin="aurora"]{\ncolor-scheme:dark;\n  --bg:#060912; --bg-soft:#0a1020; --surface:#0e1526; --surface-2:#131c31;\n  --header-bg:rgba(6,9,18,.82);\n  --border:#1c2942; --border-strong:#2c3e63;\n  --text:#eef3ff; --text-2:#c6d2e8; --muted:#96a6c2; --faint:#8091ad;\n  --accent:#6ea8ff; --accent-2:#34d8b6; --accent-3:#a78bfa;\n  --ok:#34d399; --warn:#fbbf24; --danger:#fb7185;\n  --grad:linear-gradient(92deg,#67e8f9,#7aa2ff 55%,#a78bfa);\n  --btn-primary-bg:linear-gradient(92deg,#5eead4,#60a5fa 55%,#818cf8);\n  --btn-primary-ink:#04101c;\n  --code-bg:#080d19; --code-ink:#cfe0f7; --code-border:#1b2942;\n  --ring:#8ab4ff;\n  --glow-1:rgba(34,211,238,.13); --glow-2:rgba(129,140,248,.13);\n  --shadow-1:0 1px 0 rgba(255,255,255,.03) inset,0 14px 36px rgba(2,6,18,.45);\n  --shadow-2:0 30px 80px rgba(2,6,18,.62);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --container:1200px; --gutter:24px; --measure:68ch;\n  --font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;\n  --font-mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --section-py:clamp(40px,6vw,72px);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:rgba(148,178,255,.09);--h1:#0e4f5b;--h2:#0b7a7a;--h3:#14b8a6;--h4:#5eead4;}\nhtml[data-skin="neon"]{\ncolor-scheme:dark;--bg:#07040f;--bg-soft:#0d0718;--surface:#120a22;--surface-2:#1a0f30;--header-bg:rgba(7,4,15,.82);--border:#2a1c4a;--border-strong:#44306e;--text:#f2ecff;--text-2:#d3c6f0;--muted:#a795cf;--faint:#9885c2;--accent:#ff5fd2;--accent-2:#22e3ff;--accent-3:#c8ff4d;--ok:#5cffb0;--warn:#ffd166;--danger:#ff6b81;--grad:linear-gradient(92deg,#22e3ff,#ff5fd2 55%,#c8ff4d);--btn-primary-bg:linear-gradient(92deg,#22e3ff,#8b5cf6 55%,#ff5fd2);--btn-primary-ink:#070410;--code-bg:#0a0614;--code-ink:#e4d8ff;--code-border:#2a1c4a;--ring:#ff5fd2;--glow-1:rgba(255,95,210,.18);--glow-2:rgba(34,227,255,.15);--shadow-1:0 1px 0 rgba(255,255,255,.04) inset,0 14px 36px rgba(2,0,10,.55);--shadow-2:0 30px 80px rgba(2,0,10,.7);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:rgba(168,85,247,.10);--h1:#2e1454;--h2:#5b2594;--h3:#22e3ff;--h4:#c8ff4d;}\nhtml[data-skin="chrome"]{\ncolor-scheme:light;--bg:#f3f4f7;--bg-soft:#e9ebf0;--surface:#ffffff;--surface-2:#eef0f5;--header-bg:rgba(255,255,255,.84);--border:#dce0e8;--border-strong:#b9c0ce;--text:#0a0c12;--text-2:#252a36;--muted:#4d5566;--faint:#5a6376;--accent:#4338ca;--accent-2:#0891b2;--accent-3:#c026d3;--ok:#047857;--warn:#92400e;--danger:#be123c;--grad:linear-gradient(92deg,#4f46e5,#0e7490 50%,#a21caf);--btn-primary-bg:linear-gradient(92deg,#111827,#4338ca 55%,#0e7490);--btn-primary-ink:#ffffff;--code-bg:#eef0f5;--code-ink:#111827;--code-border:#d5dae5;--ring:#4338ca;--glow-1:rgba(79,70,229,.12);--glow-2:rgba(8,145,178,.10);--shadow-1:0 1px 2px rgba(15,23,42,.06),0 10px 28px rgba(15,23,42,.08);--shadow-2:0 24px 60px rgba(15,23,42,.18);\n  --radius-sm:8px; --radius-md:12px; --radius-lg:14px; --radius-xl:18px; --radius-full:999px;\n  --fs-12:12px; --fs-13:13px; --fs-14:14px; --fs-15:15px; --fs-16:16px; --fs-17:17px; --fs-18:18px; --fs-20:20px; --fs-25:25px; --fs-31:31px; --fs-39:39px;\n  --s-1:4px; --s-2:8px; --s-3:12px; --s-4:16px; --s-5:24px; --s-6:32px; --s-7:48px; --s-8:64px; --s-9:96px;\n  --dur:.18s; --ease:cubic-bezier(.2,.7,.2,1);\n  --h0:#eef0f5;--h1:#dbeafe;--h2:#a5d8f3;--h3:#0e7490;--h4:#4338ca;}\n:root,html[data-skin]{\n  --ink:var(--text); --ink-2:var(--text-2); --bg-dot:var(--bg-soft);\n  --card:var(--surface); --card-2:var(--surface-2); --topbar:var(--header-bg);\n  --chip-bg:var(--surface-2); --chip-border:var(--border-strong);\n  --track:var(--border); --grid:var(--border); --shadow:var(--shadow-1); --glow-3:var(--glow-2);\n  --bad:var(--danger); --accent-cyan:var(--accent-2); --accent-violet:var(--accent-3); --accent-blue:var(--accent);\n  --radius:var(--radius-lg); --on-accent:var(--btn-primary-ink);\n  --font:var(--font-sans); --mono:var(--font-mono);}\n'
ART_PICKER_CSS = '/* ----- official six-skin picker (same tokens & persistence as the public site) ----- */\n.skin-picker{position:relative}\n.skin-btn{position:relative}\n.skin-btn .pal{width:18px;height:18px}\n.skin-panel{position:absolute;right:0;top:calc(100% + 12px);z-index:80;width:332px;max-width:calc(100vw - 24px);padding:14px;border:1px solid var(--border-strong);border-radius:16px;background:var(--surface);box-shadow:var(--shadow-2);color:var(--text)}\n.skin-panel[hidden]{display:none}\n.skin-grp+.skin-grp{margin-top:12px;padding-top:12px;border-top:1px solid var(--border)}\n.skin-grp-title{margin:0 0 8px;color:var(--faint);font-size:12px;font-weight:700;letter-spacing:.06em}\n.skin-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}\n.skin-opt{display:flex;flex-direction:column;align-items:stretch;gap:6px;padding:7px;border-radius:11px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:600 12px/1.3 var(--font-sans);cursor:pointer;text-align:left;transition:border-color var(--dur) var(--ease),transform var(--dur) var(--ease)}\n.skin-opt:hover{border-color:var(--accent);transform:translateY(-1px)}\n.skin-opt[aria-pressed="true"]{border-color:var(--accent);box-shadow:0 0 0 2px var(--ring) inset}\n.skin-opt .sw{display:block;height:38px;border-radius:8px;border:1px solid rgba(128,128,128,.28)}\n.skin-opt b{font-weight:700;font-size:12px;line-height:1.25}\n.skin-opt small{color:var(--muted);font-size:12px;font-weight:500;line-height:1.35}\n.sw[data-skin="ink"]{background:linear-gradient(135deg,#0b0a08 0 46%,#e0b45c 46% 72%,#7fbfae 72%)}\n.sw[data-skin="porcelain"]{background:linear-gradient(135deg,#f2f5fa 0 42%,#1f5fa8 42% 72%,#0f7a7a 72%)}\n.sw[data-skin="cinnabar"]{background:linear-gradient(135deg,#f8f2e7 0 42%,#b5301f 42% 72%,#b07a1e 72%)}\n.sw[data-skin="aurora"]{background:linear-gradient(135deg,#060912 0 38%,#34d8b6 38% 58%,#6ea8ff 58% 78%,#a78bfa 78%)}\n.sw[data-skin="neon"]{background:linear-gradient(135deg,#07040f 0 38%,#22e3ff 38% 58%,#ff5fd2 58% 78%,#c8ff4d 78%)}\n.sw[data-skin="chrome"]{background:linear-gradient(135deg,#f3f4f7 0 38%,#c7ccd6 38% 56%,#4338ca 56% 78%,#0e7490 78%)}\n@media(max-width:560px){.skin-panel{right:-66px}}\n'
SKIN_PICKER_ZH = '<div class="skin-picker"><button class="icon-btn skin-btn" id="skinBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="skinPanel" aria-label="选择皮肤" title="选择皮肤"><svg class="pal" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18c1.2 0 2-.9 2-2 0-.6-.2-1-.5-1.4-.3-.4-.5-.8-.5-1.3 0-1 .8-1.8 1.9-1.8H17a4 4 0 0 0 4-4c0-4.1-4-7.5-9-7.5z"/><circle cx="7.5" cy="11.5" r="1.1" fill="currentColor" stroke="none"/><circle cx="10" cy="7.6" r="1.1" fill="currentColor" stroke="none"/><circle cx="14.6" cy="7.2" r="1.1" fill="currentColor" stroke="none"/><circle cx="17.6" cy="10.6" r="1.1" fill="currentColor" stroke="none"/></svg></button><div class="skin-panel" id="skinPanel" hidden><div class="skin-grp" role="group" aria-label="国风皮肤"><p class="skin-grp-title">国风皮肤</p><div class="skin-grid"><button class="skin-opt" type="button" data-skin="ink" aria-pressed="false"><span class="sw" data-skin="ink" aria-hidden="true"></span><b>水墨鎏金</b><small>暗 · 水墨金辉</small></button><button class="skin-opt" type="button" data-skin="porcelain" aria-pressed="false"><span class="sw" data-skin="porcelain" aria-hidden="true"></span><b>青花瓷韵</b><small>亮 · 青花蓝白</small></button><button class="skin-opt" type="button" data-skin="cinnabar" aria-pressed="false"><span class="sw" data-skin="cinnabar" aria-hidden="true"></span><b>朱砂宣纸</b><small>亮 · 宣纸朱砂</small></button></div></div><div class="skin-grp" role="group" aria-label="国际皮肤"><p class="skin-grp-title">国际皮肤</p><div class="skin-grid"><button class="skin-opt" type="button" data-skin="aurora" aria-pressed="false"><span class="sw" data-skin="aurora" aria-hidden="true"></span><b>极光玻璃</b><small>暗 · 极光渐变</small></button><button class="skin-opt" type="button" data-skin="neon" aria-pressed="false"><span class="sw" data-skin="neon" aria-hidden="true"></span><b>霓虹赛博</b><small>暗 · 赛博霓虹</small></button><button class="skin-opt" type="button" data-skin="chrome" aria-pressed="false"><span class="sw" data-skin="chrome" aria-hidden="true"></span><b>液态白金</b><small>亮 · 铬光极简</small></button></div></div></div></div>'
SKIN_PICKER_EN = '<div class="skin-picker"><button class="icon-btn skin-btn" id="skinBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="skinPanel" aria-label="Select skin" title="Select skin"><svg class="pal" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18c1.2 0 2-.9 2-2 0-.6-.2-1-.5-1.4-.3-.4-.5-.8-.5-1.3 0-1 .8-1.8 1.9-1.8H17a4 4 0 0 0 4-4c0-4.1-4-7.5-9-7.5z"/><circle cx="7.5" cy="11.5" r="1.1" fill="currentColor" stroke="none"/><circle cx="10" cy="7.6" r="1.1" fill="currentColor" stroke="none"/><circle cx="14.6" cy="7.2" r="1.1" fill="currentColor" stroke="none"/><circle cx="17.6" cy="10.6" r="1.1" fill="currentColor" stroke="none"/></svg></button><div class="skin-panel" id="skinPanel" hidden><div class="skin-grp" role="group" aria-label="Chinese skins"><p class="skin-grp-title">Chinese skins</p><div class="skin-grid"><button class="skin-opt" type="button" data-skin="ink" aria-pressed="false"><span class="sw" data-skin="ink" aria-hidden="true"></span><b>Ink & Gilt</b><small>Dark · ink gold</small></button><button class="skin-opt" type="button" data-skin="porcelain" aria-pressed="false"><span class="sw" data-skin="porcelain" aria-hidden="true"></span><b>Blue & White</b><small>Light · porcelain blue</small></button><button class="skin-opt" type="button" data-skin="cinnabar" aria-pressed="false"><span class="sw" data-skin="cinnabar" aria-hidden="true"></span><b>Cinnabar Paper</b><small>Light · rice paper</small></button></div></div><div class="skin-grp" role="group" aria-label="Global skins"><p class="skin-grp-title">Global skins</p><div class="skin-grid"><button class="skin-opt" type="button" data-skin="aurora" aria-pressed="false"><span class="sw" data-skin="aurora" aria-hidden="true"></span><b>Aurora Glass</b><small>Dark · aurora glass</small></button><button class="skin-opt" type="button" data-skin="neon" aria-pressed="false"><span class="sw" data-skin="neon" aria-hidden="true"></span><b>Neon Pulse</b><small>Dark · cyber neon</small></button><button class="skin-opt" type="button" data-skin="chrome" aria-pressed="false"><span class="sw" data-skin="chrome" aria-hidden="true"></span><b>Liquid Chrome</b><small>Light · chrome minimal</small></button></div></div></div></div>'
THEME_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
THEME_BOOT_JS = "(function(){var d=document.documentElement;var tone={ink:'dark',porcelain:'light',cinnabar:'light',aurora:'dark',neon:'dark',chrome:'light'};var s='aurora';try{var v=localStorage.getItem('arb-skin');if(tone[v])s=v;}catch(e){}d.setAttribute('data-skin',s);d.setAttribute('data-theme',tone[s]);})();"
THEME_JS = r"""

(function(){
  var doc=document.documentElement, btn=document.getElementById('themeBtn');
  var tone={ink:'dark',porcelain:'light',cinnabar:'light',aurora:'dark',neon:'dark',chrome:'light'};
  function sync(){
    if(!btn)return;
    var light=doc.getAttribute('data-theme')==='light';
    btn.setAttribute('aria-pressed',light?'true':'false');
    btn.setAttribute('aria-label',light?'Switch to dark':'Switch to light');
    btn.title=light?'Switch to dark':'Switch to light';
  }
  if(btn){
    btn.addEventListener('click',function(){
      var next=doc.getAttribute('data-theme')==='light'?'dark':'light';
      doc.setAttribute('data-theme',next);
      try{localStorage.setItem('t0-dashboard-theme',next);}catch(e){}
      sync();
    });
    sync();
  }
  var sb=document.getElementById('skinBtn'),sp=document.getElementById('skinPanel');
  function apply(id){
    if(!tone[id])id='aurora';
    doc.setAttribute('data-skin',id);
    doc.setAttribute('data-theme',tone[id]);
    try{localStorage.setItem('arb-skin',id);localStorage.removeItem('t0-dashboard-theme');}catch(e){}
    var opts=sp?sp.querySelectorAll('.skin-opt'):[];
    Array.prototype.forEach.call(opts,function(b){b.setAttribute('aria-pressed',b.getAttribute('data-skin')===id?'true':'false');});
    if(sp)sp.hidden=true;
    if(sb)sb.setAttribute('aria-expanded','false');
    sync();
  }
  if(sb&&sp){
    sb.addEventListener('click',function(e){e.stopPropagation();var open=sp.hidden;sp.hidden=!open;sb.setAttribute('aria-expanded',open?'true':'false');});
    Array.prototype.forEach.call(sp.querySelectorAll('.skin-opt'),function(b){b.addEventListener('click',function(){apply(b.getAttribute('data-skin'));});});
    document.addEventListener('click',function(e){if(!sp.hidden&&!sp.contains(e.target)&&!sb.contains(e.target)){sp.hidden=true;sb.setAttribute('aria-expanded','false');}});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){sp.hidden=true;sb.setAttribute('aria-expanded','false');}});
    var cur=doc.getAttribute('data-skin')||'aurora';
    Array.prototype.forEach.call(sp.querySelectorAll('.skin-opt'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-skin')===cur?'true':'false');});
  }
})();
"""
BASE = os.path.abspath(A.workspace)
SUM = os.path.join(BASE, "_six_check_summary.json")
if not os.path.isfile(SUM):
    raise SystemExit("Run six_check.py first to generate _six_check_summary.json")

d = json.load(open(SUM, encoding="utf-8"))
esc = lambda x: html.escape(str(x))
rows = d.get("rows", [])
layers = d.get("layers", {})
acc = d.get("account", {})
en_mode = A.locale == "en"
bi = A.locale == "bilingual"
industry = d.get("industry", "universal")
ind_label = d.get("industry_label", industry)
VERSION = str(d.get("plugin_version") or "")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# v8.6.2: optional "one-click update" control (opt-in click only; the page itself
# stays offline). Degrades silently if updater.py is absent from this copy.
_MODULES = os.path.join(ROOT, "modules")
if _MODULES not in sys.path:
    sys.path.insert(0, _MODULES)
try:
    import updater as UPDATER
except Exception:  # pragma: no cover - stripped deployment
    UPDATER = None
try:
    with open(os.path.join(ROOT, "profiles", "industries.json"), encoding="utf-8") as _f:
        PROFILES = json.load(_f)
except (OSError, ValueError):
    PROFILES = {}
UNI = PROFILES.get("universal", {})
PROF = (PROFILES.get("industries", {}) or {}).get(industry) or UNI

DIM_EN = {
    "一 · 账号连接": "1 · Connection", "二 · 实体索引": "2 · Entity Index",
    "三 · 资产实物": "3 · Asset Integrity", "四 · 清单报表": "4 · Reports",
    "五 · 口径分层": "5 · Scope Layers", "六 · 内容权属": "6 · Ownership",
}
SUM_EN = {
    "T0结清，T0结算，T0数据六维互证数据洞察": "T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified",
    "T0结清，T0结算，T0数据六维互证数据洞察（含已知边界）": "Reconciled with known boundaries",
    "存在不符项，需处理": "Variances require action",
}

TITLE = "Real-Time Six-Way Reconcile Board" if en_mode else "实时清 · 实时结 · T0结清，T0结算，T0数据六维互证数据洞察"
SUB = (f"AllWays Reconcile Board v{VERSION} · Cross-Industry Overseas Release Grade · Industry profile: {industry}") if en_mode else \
      (f"AllWays Reconcile Board v{VERSION} · 跨行业海外发行级 · 适用行业：" + f"{ind_label}（{industry}）")
HEADLINE = "Ledger-to-ledger · Ledger-to-asset · Evidence-backed" if en_mode else "账账相符 · 账实相符 · 凭证可解释"
DESC = ("Universal six-way core — connection, entity index, asset integrity, reports, scope layers, "
        "ownership & compliance. Any industry plugs in via configuration; music is the first verified category. "
        "No fabricated data, no unverified platform capability claims.") if en_mode else \
       ("通用T0结清，T0结算，T0数据六维互证数据洞察内核 —— 账号连接、实体索引、资产实物、清单报表、口径分层、内容权属；"
        "任意行业通过配置接入，音乐是首个已验证类别。不伪造数据、不把平台侧未开放的能力写成已生效。")
K1 = "persisted files / size" if en_mode else "全量落盘文件 / 体积"
K2 = "registered asset entries" if en_mode else "资产登记条目"
K3 = "scope layers (no double count)" if en_mode else "口径分层（不重复计数）"
K4 = "reconciled dimensions" if en_mode else "T0结清，T0结算，T0数据六维互证数据洞察通过维度"
SIX = "Six-Way Cross-Verification" if en_mode else "T0结清，T0结算，T0数据六维互证数据洞察 · 六维账账与账实互证"
LOGIC = "Financial Logic · Four Ledgers × Four Layers" if en_mode else "财务逻辑 · 四账 × 四层"
FLOW = ("Real-Time Clear (idempotent events · reversal) → Reconcile (six-way) → "
        "Real-Time Settle (persist & write-back) → Evidence (100% variance explained)") if en_mode else \
       "实时清（幂等事件归集 · 异常冲正） → 对账（六维互证） → 实时结（秒级落盘回写） → 凭证（差异 100% 可解释）"
APIS = "Platform Interface Recommendations (P0–P2, industry-agnostic)" if en_mode else "平台接口建议（P0–P2，跨行业通用）"
ACCEPT = ("Acceptance: six-way PASS 100% · event-to-persist P95 < 1s · duplicate charges 0 · "
          "variances 0 or 100% evidenced.") if en_mode else \
         "验收口径：T0结清，T0结算，T0数据六维互证数据洞察 PASS 100% · 事件到落盘 P95 小于 1s · 重复扣费 0 · 账实差异 0 或 100% 有凭证解释。"
BOUND = ("Boundary: one-command second-level verification is supported locally; event-driven auto-persistence "
         "requires platform event stream, inventory and entitlement ledger APIs. Every industry shares the same "
         "honest boundary statement.") if en_mode else \
        "边界声明：可做到一键秒级复核已落盘数据与增量发现；平台事件驱动的新增对象自动秒级落盘，需平台开放只读事件流、全量对象与资产清单、逐笔权益账本接口后方能达成。各行业共用同一诚实边界口径。"
AUDIT = "Tamper-evident chained SHA-256 audit log · offline verifiable via verify_audit.py" if en_mode else \
        "防篡改链式 SHA-256 审计日志 · 可用 verify_audit.py 离线验证"
SUMMARY = SUM_EN.get(d.get("summary", ""), d.get("summary", "")) if en_mode else d.get("summary", "")
STATUS = str(d.get("industry_status") or "")
DET = d.get("detection") or {}
SEC = d.get("security") or {}
_sec_ws = SEC.get("workspace") or {}
_sec_sev = _sec_ws.get("bySeverity") or {}
SEC_LEVEL = str(SEC.get("riskLevel") or "") if SEC else ""
if en_mode:
    STATUS_NOTE = (f" · profile status: {STATUS}" if STATUS else "") + \
                  (f" · detected by {DET.get('method')} (score {DET.get('score', '—')})" if DET else "")
    if DET.get("ambiguous"):
        STATUS_NOTE += " · AMBIGUOUS candidates: " + ", ".join(str(x) for x in (DET.get("candidates") or []))
    if SEC_LEVEL:
        STATUS_NOTE += f" · security posture: {SEC_LEVEL}"
    BANNERS = []
    if d.get("redacted"):
        BANNERS.append("REDACTED: all entity keys are masked (hash-prefix tokens) in this report.")
    if d.get("sample"):
        BANNERS.append("SAMPLE DATA: this run is marked as sample mode and is not a production reconciliation.")
    if SEC_LEVEL and SEC_LEVEL != "low":
        BANNERS.append("SECURITY CHECK: risk " + SEC_LEVEL.upper() + f" (high {_sec_sev.get('high', 0)} / medium {_sec_sev.get('medium', 0)} / low {_sec_sev.get('low', 0)}) — masked findings only; run security_audit or --security-report for details.")
else:
    STATUS_NOTE = (f" · 配置状态：{STATUS}" if STATUS else "") + \
                  (f" · 识别方式：{DET.get('method')}（分值 {DET.get('score', '—')}）" if DET else "")
    if DET.get("ambiguous"):
        STATUS_NOTE += " · 候选歧义：" + "、".join(str(x) for x in (DET.get("candidates") or []))
    if SEC_LEVEL:
        STATUS_NOTE += f" · 安全体检：{SEC_LEVEL}"
    BANNERS = []
    if d.get("redacted"):
        BANNERS.append("已脱敏：本报告内全部实体主键均已掩码（哈希前缀令牌）。")
    if d.get("sample"):
        BANNERS.append("样例数据：本次运行标记为样例模式，不构成生产对账结论。")
    if SEC_LEVEL and SEC_LEVEL != "low":
        BANNERS.append("网络安全体检：风险 " + SEC_LEVEL.upper() + f"（高危 {_sec_sev.get('high', 0)} / 中危 {_sec_sev.get('medium', 0)} / 低危 {_sec_sev.get('low', 0)}）；仅列掩码结果，运行 security_audit 或 --security-report 查看详情。")
BANNER_HTML = "".join(f'<div class="banner">{esc(b)}</div>' for b in BANNERS)

color = {"PASS": "ok", "WARN": "warn", "FAIL": "bad"}

cards = []
for r in rows:
    st = r["status"]
    dim = DIM_EN.get(r["dimension"], r["dimension"]) if en_mode else r["dimension"]
    if bi:
        dim = f"{r['dimension']} / {DIM_EN.get(r['dimension'], '')}"
    cards.append(f"""
      <div class="card">
        <div class="card-head"><span class="dim">{esc(dim)}</span><span class="pill {color.get(st,'warn')}">{esc(st)}</span></div>
        <div class="item">{esc(r['item'])}</div>
        <div class="measured">{esc(r['measured'])}</div>
        <div class="note">{esc(r['note'])}</div>
      </div>""")

DEFAULT_LEDGERS_ZH = ["权益账", "业务对象账", "资产账", "合规账"]
DEFAULT_LEDGERS_EN = ["Entitlement Ledger", "Entity Ledger", "Asset Ledger", "Compliance Ledger"]
LEDGER_DESC_ZH = [
    "可用 / 赠送 / 冻结 · 逐笔流水 · 冲正凭证",
    "创建 / 删除 / 状态机 · 主键 ID",
    "任意资产类型 · SHA 与跨端映射",
    "权属预检 · 审核状态 · 整改留痕",
]
LEDGER_DESC_EN = [
    "Available / granted / frozen · event ledger · reversal evidence",
    "Create / delete / state machine · primary keys",
    "Any asset type · SHA and cross-platform mapping",
    "Rights pre-check · review state · remediation trail",
]
if en_mode:
    names = (PROF.get("ledgersEn") or UNI.get("ledgersEn") or DEFAULT_LEDGERS_EN)[:4]
    names = names + DEFAULT_LEDGERS_EN[len(names):4]
    ledgers = [(names[i], LEDGER_DESC_EN[i]) for i in range(4)]
else:
    names = (PROF.get("ledgers") or UNI.get("ledgers") or DEFAULT_LEDGERS_ZH)[:4]
    names = names + DEFAULT_LEDGERS_ZH[len(names):4]
    ledgers = [(names[i], LEDGER_DESC_ZH[i]) for i in range(4)]
ledger_html = "".join(
    f'<div class="ledger"><div class="lname">{esc(a)}</div><div class="ldesc">{esc(b)}</div></div>'
    for a, b in ledgers)

apis = []
if en_mode:
    for prefix, key in (("P0", "p0En"), ("P1", "p1En"), ("P2", "p2En")):
        for i, txt in enumerate((PROF.get(key) or UNI.get(key) or []), 1):
            apis.append((f"{prefix}-{i}", txt))
    if not apis:
        apis = [
            ("P0-1", "Read-only event stream / Webhook: entity create, delete, state change, entitlement movement, artifact ready"),
            ("P1-1", "Cross-platform mapping API: key <-> portal entry <-> external object <-> derived task"),
            ("P2-1", "Sync idempotency: globally unique event IDs, replay-safe without duplicate charges or rows"),
        ]
else:
    for prefix, key in (("P0", "p0"), ("P1", "p1"), ("P2", "p2")):
        items = PROF.get(key) or UNI.get(key) or []
        for i, txt in enumerate(items, 1):
            apis.append((f"{prefix}-{i}", txt))
    if not apis:
        apis = [("P0-1", "只读事件流 / Webhook"), ("P1-1", "跨端资产映射 API"), ("P2-1", "同步幂等与去重")]
api_html = "".join(
    f'<div class="api-row"><span class="tag">{esc(a)}</span><span>{esc(b)}</span></div>'
    for a, b in apis)

if UPDATER is not None:
    _uloc = "en" if en_mode else "zh"
    UPD_BTN = UPDATER.update_button_html(_uloc, "upd-btn")
    UPD_DIALOG = UPDATER.update_dialog_html(_uloc, version=VERSION or "0.0.0")
    UPD_CSS = UPDATER.DASH_UPDATE_CSS
    UPD_JS = UPDATER.UPDATE_JS
else:
    UPD_BTN = UPD_DIALOG = UPD_CSS = UPD_JS = ""

doc = f"""<!DOCTYPE html>
<html lang="{'en' if en_mode else 'zh-CN'}" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="generator" content="render_dashboard.py / allways-dashboard/4.0">
<script>{THEME_BOOT_JS}</script>
<title>{esc(TITLE)} · {esc(d['now'])}</title>
<style>
{ART_FONT_CSS}{ART_TOKENS_CSS}
{ART_PICKER_CSS}

/* ----- official-site baseline: typography, glass, motion, a11y ----- */
:root,html[data-skin]{{--blue:var(--accent);--green:var(--ok);--line:var(--border)}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:88px}}
body{{margin:0;background:var(--bg);color:var(--text);font:400 14px/1.6 var(--font-sans);
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}}
body::before{{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(1100px 560px at 8% -8%,var(--glow-1),transparent 62%),
             radial-gradient(900px 520px at 96% -6%,var(--glow-2),transparent 58%)}}
h1,h2,h3{{color:var(--text);margin:0;font-weight:700;letter-spacing:-.02em;text-wrap:balance}}
code{{font-family:var(--font-mono);font-size:.92em}}
a{{color:var(--accent)}}
:focus-visible{{outline:2px solid var(--ring);outline-offset:2px;border-radius:6px}}
::selection{{background:var(--glow-2)}}
.skip{{position:absolute;left:12px;top:-56px;z-index:99;padding:8px 14px;border-radius:10px;background:var(--accent);
  color:var(--btn-primary-ink);font-size:13px;font-weight:700;transition:top .2s}}
.skip:focus{{top:12px}}
.icon-btn{{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;padding:0;
  border-radius:var(--radius-sm);border:1px solid var(--border);background:var(--surface-2);color:var(--text-2);
  cursor:pointer;font-size:13px;font-weight:700;transition:border-color var(--dur) var(--ease),color var(--dur) var(--ease),transform var(--dur) var(--ease)}}
.icon-btn:hover{{border-color:var(--border-strong);color:var(--text)}}
.icon-btn:active,.upd-btn:active{{transform:scale(.97)}}
.wrap{{position:relative;z-index:1;max-width:1248px;margin:0 auto;padding:28px 24px 56px}}
.head{{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}}
h1{{font-family:"Instrument Sans",var(--font-sans);font-size:clamp(28px,3.2vw,42px);line-height:1.12;
  background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
.sub{{color:var(--muted);font-size:14px;line-height:1.65;text-wrap:pretty}}
.badge{{display:inline-flex;align-items:center;padding:10px 16px;border-radius:var(--radius-md);
  background:var(--surface-2);border:1px solid var(--border);color:var(--ok);font-weight:700;font-size:14px;white-space:nowrap}}
.ind{{display:inline-block;margin-top:8px;padding:4px 10px;border-radius:var(--radius-full);
  background:var(--surface-2);border:1px solid var(--border);color:var(--accent);font-size:12px;font-weight:700}}
.hero{{margin-top:26px;padding:28px 32px;border-radius:var(--radius-xl);background:var(--surface);
  border:1px solid var(--border-strong);box-shadow:var(--shadow-1);backdrop-filter:blur(14px);
  -webkit-backdrop-filter:blur(14px);display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;
  animation:rise .45s var(--ease) both}}
.big{{font-family:"Instrument Sans",var(--font-sans);font-size:clamp(48px,5vw,72px);font-weight:800;
  color:var(--accent);line-height:1;font-variant-numeric:tabular-nums;letter-spacing:-.03em}}
.unit{{color:var(--muted);font-size:14px;margin-top:6px}}
.hero-r{{flex:1;min-width:0}}
.hero-r h2{{font-size:20px;line-height:1.3}}
.hero-r p{{margin:0;color:var(--muted);font-size:14px;line-height:1.6}}
.kpis{{margin-top:20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:16px}}
.kpi{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:18px 20px;
  box-shadow:var(--shadow-1);animation:fadeIn .45s var(--ease) both}}
.kpi .n{{font-family:"Instrument Sans",var(--font-sans);font-size:clamp(22px,2vw,28px);font-weight:800;
  color:var(--accent);font-variant-numeric:tabular-nums}}
.kpi .l{{margin-top:6px;color:var(--muted);font-size:12px}}
section{{margin-top:34px}}
h3{{font-size:20px;margin:0 0 16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:18px 20px;
  box-shadow:var(--shadow-1)}}
.card-head{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}}
.dim{{font-weight:700;font-size:15px}}
.pill{{padding:3px 10px;border-radius:var(--radius-full);font-size:12px;font-weight:700;
  background:var(--surface-2);border:1px solid var(--border)}}
.pill.ok{{color:var(--ok)}}.pill.warn{{color:var(--warn)}}.pill.bad{{color:var(--danger)}}
.item{{color:var(--accent);font-size:13px;margin-top:8px;font-weight:600}}
.measured{{margin-top:8px;font-size:14px;line-height:1.6;overflow-wrap:anywhere}}
.note{{margin-top:6px;color:var(--muted);font-size:13px;line-height:1.55}}
.ledgers{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:14px}}
.ledger{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:16px 18px}}
.lname{{font-weight:700;color:var(--accent);font-size:15px}}
.ldesc{{color:var(--muted);font-size:13px;line-height:1.6;margin-top:6px}}
.flow{{margin-top:14px;padding:16px;border-radius:var(--radius-lg);background:var(--surface-2);
  border:1px solid var(--border);color:var(--text-2);font-weight:600;font-size:14px;text-align:center;line-height:1.7}}
.api-row{{display:flex;gap:14px;align-items:center;background:var(--surface);border:1px solid var(--border);
  border-radius:var(--radius-md);padding:12px 16px;margin-bottom:8px;font-size:14px;line-height:1.6;flex-wrap:wrap}}
.tag{{min-width:52px;font-weight:800;color:var(--accent);font-family:var(--font-mono)}}
.foot{{margin-top:30px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);
  padding:18px 20px;color:var(--muted);font-size:13px;line-height:1.65}}
.foot strong{{color:var(--text)}}
.banner{{margin-top:10px;padding:8px 12px;border-radius:var(--radius-md);background:var(--surface-2);
  border:1px solid var(--border);color:var(--warn);font-size:13px;font-weight:600}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes fadeIn{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes pop{{from{{opacity:0;transform:translateY(6px) scale(.985)}}to{{opacity:1;transform:none}}}}
.head-r,.card-head>*{{min-width:0}}.badge{{white-space:normal;text-align:center}}.dim{{overflow-wrap:anywhere}}
@media(max-width:560px){{.wrap{{padding:20px 16px 40px}}.hero{{padding:20px}}.skin-panel{{right:-66px}}}}
@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important;scroll-behavior:auto!important}}}}
@media print{{body::before,.head-r,.skin-panel,.skip{{display:none!important}}.hero,.kpi,.card,.ledger{{box-shadow:none;break-inside:avoid}}}}

{UPD_CSS}
/* theme-aware overrides for the shared one-click update control (updater.py unchanged) */
.head-r{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.upd-btn{{background:var(--surface-2);border-color:var(--border-strong);color:var(--accent);font-size:13px}}
.upd-btn:hover{{border-color:var(--accent)}}
.upd-dlg{{background:var(--surface);border-color:var(--border-strong);color:var(--text);box-shadow:var(--shadow-2)}}
.upd-dlg h3{{color:var(--text)}}
.upd-dlg p{{color:var(--muted)}}
.upd-dlg .upd-meta,.upd-dlg .upd-cmd{{background:var(--surface-2);border-color:var(--border);color:var(--text-2)}}
.upd-dlg button{{background:var(--surface-2);border-color:var(--border-strong);color:var(--text)}}
.upd-dlg button.primary{{background:var(--accent);border-color:var(--accent);color:var(--btn-primary-ink)}}
</style></head><body><a class="skip" href="#main">{'Skip to content' if en_mode else '跳转到主要内容'}</a><div class="wrap"><main id="main">
<div class="head">
  <div><h1>{esc(TITLE)}</h1>
  <div class="sub">{esc(SUB)}{esc(STATUS_NOTE)}</div>
  <div class="sub">Check at {esc(d['checked_at'])} · <code>{esc(d['base'])}</code></div>
  <span class="ind">{'Industry' if en_mode else '行业'}: {esc(industry)} · {esc(ind_label)}</span></div>
  <div class="head-r"><div class="badge">{esc(SUMMARY)} · PASS {d['pass']} / WARN {d['warn']} / FAIL {d['fail']}</div>{SKIN_PICKER_EN if en_mode else SKIN_PICKER_ZH}<button id="themeBtn" class="icon-btn" type="button" aria-pressed="false" title="{'Switch to light' if en_mode else '切换浅色'}">{THEME_ICON}</button>{UPD_BTN}</div>
</div>{BANNER_HTML}
<div class="hero">
  <div><div class="big">{d['elapsed']}</div><div class="unit">{'s / one-command check' if en_mode else '秒 / 一键六维复核'}</div></div>
  <div class="hero-r"><h2>{esc(HEADLINE)}</h2>
  <p>{esc(DESC)} {('Account: ' + esc(acc.get('nickname','')) + ' · balance ' + esc(acc.get('availablePoints','—'))) if acc else ''}</p></div>
</div>
<div class="kpis">
  <div class="kpi"><div class="n">{d['file_total']} / {d['size_mb']} MB</div><div class="l">{esc(K1)}</div></div>
  <div class="kpi"><div class="n">{d['asset_total']}</div><div class="l">{esc(K2)}</div></div>
  <div class="kpi"><div class="n">A {layers.get('A',0)} / B3 {layers.get('B3',0)} / C {layers.get('C',0)} / D {layers.get('D',0)}</div><div class="l">{esc(K3)}</div></div>
  <div class="kpi"><div class="n">{d['pass']} / {len(rows)}</div><div class="l">{esc(K4)}</div></div>
</div>
<section><h3>{esc(SIX)}</h3><div class="grid">{''.join(cards)}</div></section>
<section><h3>{esc(LOGIC)}</h3><div class="ledgers">{ledger_html}</div>
<div class="flow">{esc(FLOW)}</div></section>
<section><h3>{esc(APIS)}</h3>{api_html}</section>
<div class="foot"><strong>{esc(ACCEPT)}</strong><br>
{esc(BOUND)}<br>{esc(AUDIT)}</div>
</div></main></div>{UPD_DIALOG}
<script>{THEME_JS}</script>
<script>{UPD_JS}</script></body></html>"""

out = os.path.join(BASE, os.path.basename(A.output))
if os.path.commonpath([os.path.realpath(BASE), os.path.realpath(out)]) != os.path.realpath(BASE):
    raise SystemExit("Output path escapes workspace root")
open(out, "w", encoding="utf-8").write(doc)
print("DASHBOARD", out, round(len(doc) / 1024, 1), "KB", "locale=" + A.locale, "industry=" + industry)
