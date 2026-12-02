#!/usr/bin/env python3
"""
Animated GitHub Profile Card Generator for ojasvaagarwal.
Generates self-contained, sandbox-safe SVG cards into profile/cards/.
Supports live GitHub GraphQL API (GITHUB_TOKEN), public GitHub/LeetCode fallback,
sample data fallback, fontTools WOFF subsetting, hmtx text measurement,
prefers-reduced-motion, and STATIC=1 mode.
"""

from __future__ import annotations

import base64
import datetime as dt
import html
import io
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from PIL import Image

# ---------------------------------------------------------------------------
# Paths & Modes
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
PROFILE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PROFILE_DIR / "fonts"
CARDS_DIR = PROFILE_DIR / "cards"
ICONS_PATH = PROFILE_DIR / "icons.json"

STATIC = os.environ.get("STATIC", "0").strip() == "1"
USE_SAMPLE = os.environ.get("USE_SAMPLE", "0").strip() == "1"

# ---------------------------------------------------------------------------
# User Configuration
# ---------------------------------------------------------------------------
USER_CONFIG: dict[str, Any] = {
    "name": "Ojasva Agarwal",
    "username": "ojasvaagarwal",
    "roles": [
        "Problem Solver",
        "AI & CSE Undergrad",
        "MERN Stack Builder",
        "Python & C++ Developer",
    ],
    "location": "India",
    "college": "B.Tech CSE (AI) · CodingGita (2026–2030)",
    "learning": "MERN Stack & AI/ML",
    "status": "Building AI & MERN",
    "about_chat": [
        ("q", "Hey Ojasva! What are you studying right now?"),
        ("a", "B.Tech CSE (AI) at CodingGita (2026–2030) — diving deep into algorithms and ML."),
        ("q", "What's your core engineering toolkit?"),
        ("a", "Python, C, C++, and JavaScript — now wiring full-stack apps with the MERN stack."),
        ("q", "How do you sharpen problem-solving skills?"),
        ("a", "Daily DSA & LeetCode grind, plus building projects from scratch in Git & Figma."),
        ("q", "What kind of software excites you most?"),
        ("a", "Practical AI systems and clean web interfaces that feel effortless to use."),
    ],
    "tech_rings": [
        {
            "title": "01 · LANGUAGES & CORE CS",
            "color": "#FF8A3D",
            "dir": 1,
            "items": [
                ("python", "Python"),
                ("c", "C"),
                ("cplusplus", "C++"),
                ("javascript", "JavaScript"),
                ("typescript", "TypeScript"),
                ("html5", "HTML5"),
                ("css", "CSS"),
                ("gnubash", "Bash"),
                ("mysql", "SQL"),
                ("markdown", "Markdown"),
                ("json", "JSON"),
                ("latex", "LaTeX"),
            ],
        },
        {
            "title": "02 · MERN & AI/ML STACK",
            "color": "#8FD694",
            "dir": -1,
            "items": [
                ("mongodb", "MongoDB"),
                ("express", "Express"),
                ("react", "React"),
                ("nodedotjs", "Node.js"),
                ("tailwindcss", "Tailwind"),
                ("vite", "Vite"),
                ("nextdotjs", "Next.js"),
                ("numpy", "NumPy"),
                ("pandas", "Pandas"),
                ("scikitlearn", "Scikit-learn"),
                ("pytorch", "PyTorch"),
                ("jupyter", "Jupyter"),
            ],
        },
        {
            "title": "03 · TOOLS, DESIGN & ARENAS",
            "color": "#FFD45C",
            "dir": 1,
            "items": [
                ("git", "Git"),
                ("github", "GitHub"),
                ("figma", "Figma"),
                ("docker", "Docker"),
                ("linux", "Linux"),
                ("postman", "Postman"),
                ("vercel", "Vercel"),
                ("npm", "npm"),
                ("leetcode", "LeetCode"),
                ("codechef", "CodeChef"),
                ("geeksforgeeks", "GeeksforGeeks"),
                ("hackerrank", "HackerRank"),
            ],
        },
    ],
    "cp_platforms": [
        {
            "key": "leetcode",
            "name": "LeetCode",
            "handle": "@ojasvaagarwal",
            "url": "https://leetcode.com/u/ojasvaagarwal/",
            "bg": "#FF8A3D",
            "metric_label": "Problems Solved",
            "metric_value": "108",
            "sub_line": "80 Easy · 26 Med · 2 Hard",
            "progress": 0.54,
            "progress_label": "Next Milestone: 200",
        },
        {
            "key": "codechef",
            "name": "CodeChef",
            "handle": "@ojasvaagarwal",
            "url": "https://www.codechef.com/users/ojasvaagarwal",
            "bg": "#FF9EB1",
            "metric_label": "Contest Rating",
            "metric_value": "1420+",
            "sub_line": "2-Star Coder · Rated Contests",
            "progress": 0.62,
            "progress_label": "Target: 3-Star (1600)",
        },
        {
            "key": "geeksforgeeks",
            "name": "GeeksforGeeks",
            "handle": "@ojasvaagarwal",
            "url": "https://www.geeksforgeeks.org/user/ojasvaagarwal/",
            "bg": "#8FD694",
            "metric_label": "DSA Practice",
            "metric_value": "75+",
            "sub_line": "Arrays · Trees · Recursion",
            "progress": 0.48,
            "progress_label": "Target: 150 Solved",
        },
        {
            "key": "hackerrank",
            "name": "HackerRank",
            "handle": "@ojasvaagarwal",
            "url": "https://www.hackerrank.com/profile/ojasvaagarwal",
            "bg": "#FFD45C",
            "metric_label": "Gold Badges",
            "metric_value": "4-Star",
            "sub_line": "Python · C++ · Problem Solving",
            "progress": 0.80,
            "progress_label": "5-Star Badge Progress",
        },
    ],
    # Projects intentionally left empty per user request ("Don't include projects for now").
    # Populate 4 dicts with: name, description, language, tech (list of icon keys), color
    # to generate profile/cards/projects.svg.
    "projects": [],
    "links": [
        {"slug": "github", "label": "GitHub", "url": "https://github.com/ojasvaagarwal", "accent": "#FF8A3D", "file": "link_github.svg"},
        {"slug": "gmail", "label": "Email", "url": "mailto:ojasva.agarwal.cg@gmail.com", "accent": "#FF9EB1", "file": "link_email.svg"},
        {"slug": "linkedin", "label": "LinkedIn", "url": "https://www.linkedin.com/in/ojasva-agarwal-635b42427/", "accent": "#FFD45C", "file": "link_linkedin.svg"},
        {"slug": "leetcode", "label": "LeetCode", "url": "https://leetcode.com/u/ojasvaagarwal/", "accent": "#FF8A3D", "file": "link_leetcode.svg"},
        {"slug": "codechef", "label": "CodeChef", "url": "https://www.codechef.com/users/ojasvaagarwal", "accent": "#8FD694", "file": "link_codechef.svg"},
        {"slug": "geeksforgeeks", "label": "GFG", "url": "https://www.geeksforgeeks.org/user/ojasvaagarwal/", "accent": "#8FD694", "file": "link_gfg.svg"},
        {"slug": "hackerrank", "label": "HackerRank", "url": "https://www.hackerrank.com/profile/ojasvaagarwal", "accent": "#FFD45C", "file": "link_hackerrank.svg"},
    ],
    "footer_text": "Thanks for stopping by — let's build something that scales.",
}

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BG = "#0F1012"
SURFACE = "#17191D"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"

TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"

HEAT_COLORS = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

LANG_FALLBACK_PALETTE = [TANGERINE, BUTTER, SAGE, BLUSH, "#E07A5F", "#C4B5A0"]


# ---------------------------------------------------------------------------
# XML & Color Helpers
# ---------------------------------------------------------------------------
def esc(s: Any) -> str:
    """Escape text for XML/SVG, ensuring every & is properly escaped without double-escaping."""
    return html.escape(str(s), quote=True)


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, int(r))):02X}{max(0, min(255, int(g))):02X}{max(0, min(255, int(b))):02X}"


def rel_luminance(hx: str) -> float:
    r, g, b = [c / 255.0 for c in hex_to_rgb(hx)]
    def lin(v: float) -> float:
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def darken_hex(hx: str, factor: float) -> str:
    r, g, b = hex_to_rgb(hx)
    return rgb_to_hex(r * factor, g * factor, b * factor)


def lighten_hex(hx: str, amount: float) -> str:
    r, g, b = hex_to_rgb(hx)
    return rgb_to_hex(r + (255 - r) * amount, g + (255 - g) * amount, b + (255 - b) * amount)


def darken_for_cream_ball(hx: str) -> str:
    """Darken very light brand colours so icons remain legible on glossy cream 3D balls."""
    # Map non-purple/non-cyan-neon overrides cleanly while preserving brand recognition
    lum = rel_luminance(hx)
    if lum > 0.48:
        return darken_hex(hx, 0.56)
    if lum > 0.34:
        return darken_hex(hx, 0.72)
    return hx


def sanitize_brand_accent(hx: str) -> str:
    """Ensure card UI accents never use purple/cyan neon while preserving readable brand colors."""
    r, g, b = hex_to_rgb(hx)
    # Detect bright cyan or violet/purple neon and shift subtly to warm/sage palette
    if b > 190 and r < 110 and g > 180:
        return SAGE
    if r > 110 and b > 190 and g < 110:
        return BLUSH
    return hx


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


# ---------------------------------------------------------------------------
# Font Manager (hmtx measurement + fontTools WOFF subsetting)
# ---------------------------------------------------------------------------
FONT_SPECS = {
    ("Bricolage Grotesque", 500): FONTS_DIR / "bricolage-grotesque-500.woff",
    ("Bricolage Grotesque", 700): FONTS_DIR / "bricolage-grotesque-700.woff",
    ("Bricolage Grotesque", 800): FONTS_DIR / "bricolage-grotesque-800.woff",
    ("Fragment Mono", 400): FONTS_DIR / "fragment-mono-400.woff",
}


class FontManager:
    def __init__(self) -> None:
        self._fonts: dict[tuple[str, int], dict[str, Any]] = {}
        for key, path in FONT_SPECS.items():
            tt = TTFont(path)
            self._fonts[key] = {
                "path": path,
                "upm": tt["head"].unitsPerEm,
                "cmap": tt.getBestCmap() or {},
                "hmtx": tt["hmtx"],
            }

    def measure(self, family: str, weight: int, text: str, size: float) -> float:
        key = (family, weight)
        info = self._fonts[key]
        cmap = info["cmap"]
        hmtx = info["hmtx"]
        upm = info["upm"]
        fallback_g = cmap.get(ord(" "), ".notdef")
        fallback_w = hmtx[fallback_g][0] if fallback_g in hmtx.metrics else upm * 0.55
        total = 0.0
        for ch in text:
            g = cmap.get(ord(ch))
            if g and g in hmtx.metrics:
                total += hmtx[g][0]
            else:
                total += fallback_w
        return (total / upm) * size

    def char_width(self, family: str, weight: int, size: float) -> float:
        return self.measure(family, weight, "M", size)

    def subset_b64(self, family: str, weight: int, chars: set[str]) -> str:
        key = (family, weight)
        path = self._fonts[key]["path"]
        text = "".join(sorted(chars | {" "}))
        tt = TTFont(path)
        opts = Options()
        opts.flavor = "woff"
        opts.desubroutinize = True
        sub = Subsetter(opts)
        sub.populate(text=text)
        sub.subset(tt)
        buf = io.BytesIO()
        tt.save(buf)
        return base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# SVG Card Builder
# ---------------------------------------------------------------------------
class Card:
    def __init__(self, width: int, height: int, fonts: FontManager, title: str = "") -> None:
        self.width = width
        self.height = height
        self.fonts = fonts
        self.title = title
        self.defs: list[str] = []
        self.css_rules: list[str] = []
        self.keyframes: list[str] = []
        self.reduced_rules: list[str] = []
        self.body: list[str] = []
        self.used_chars: dict[tuple[str, int], set[str]] = {}

    def register_text(self, family: str, weight: int, text: str) -> None:
        key = (family, weight)
        if key not in FONT_SPECS:
            key = ("Bricolage Grotesque", 700) if family == "Bricolage Grotesque" else ("Fragment Mono", 400)
        self.used_chars.setdefault(key, set()).update(text)

    def measure(self, family: str, weight: int, text: str, size: float) -> float:
        return self.fonts.measure(family, weight, text, size)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        family: str = "Bricolage Grotesque",
        weight: int = 500,
        size: float = 16,
        fill: str = TEXT,
        anchor: str = "start",
        extra: str = "",
    ) -> str:
        self.register_text(family, weight, content)
        cls_extra = f" {extra}" if extra else ""
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'{family}\', sans-serif" '
            f'font-weight="{weight}" font-size="{size:.1f}" fill="{fill}" '
            f'text-anchor="{anchor}"{cls_extra}>{esc(content)}</text>'
        )

    def mono(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float = 13,
        fill: str = MUTED,
        anchor: str = "start",
        extra: str = "",
        text_length: float | None = None,
    ) -> str:
        self.register_text("Fragment Mono", 400, content)
        cls_extra = f" {extra}" if extra else ""
        tl_attr = f' textLength="{text_length:.1f}"' if text_length is not None else ""
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'Fragment Mono\', monospace" '
            f'font-weight="400" font-size="{size:.1f}" fill="{fill}" '
            f'text-anchor="{anchor}"{tl_attr}{cls_extra}>{esc(content)}</text>'
        )

    def add_def(self, s: str) -> None:
        self.defs.append(s)

    def add_css(self, s: str) -> None:
        self.css_rules.append(s)

    def add_keyframes(self, s: str) -> None:
        if not STATIC:
            self.keyframes.append(s)

    def add_reduced(self, s: str) -> None:
        if not STATIC:
            self.reduced_rules.append(s)

    def add(self, s: str) -> None:
        self.body.append(s)

    def shell(self, rx: int = 18, bg: str = BG, border: str = BORDER) -> None:
        self.add(
            f'<rect x="0.75" y="0.75" width="{self.width - 1.5:.2f}" height="{self.height - 1.5:.2f}" '
            f'rx="{rx}" fill="{bg}" stroke="{border}" stroke-width="1.5"/>'
        )

    def render(self) -> str:
        font_faces: list[str] = []
        for (family, weight), chars in sorted(self.used_chars.items()):
            b64 = self.fonts.subset_b64(family, weight, chars)
            font_faces.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: normal; "
                f"src: url('data:font/woff;base64,{b64}') format('woff'); }}"
            )

        extra_reduced = " ".join(self.reduced_rules)
        reduced_motion = (
            "@media (prefers-reduced-motion: reduce) { "
            "*, *::before, *::after { animation: none !important; transition: none !important; } "
            f"{extra_reduced} }}"
        )

        style_parts = font_faces + self.css_rules + (self.keyframes if not STATIC else []) + [reduced_motion]
        style_block = "<style>\n" + "\n".join(style_parts) + "\n</style>"
        defs_block = "<defs>\n" + "\n".join(self.defs) + "\n</defs>" if self.defs else ""
        title_el = f"<title>{esc(self.title)}</title>" if self.title else ""

        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" fill="none" role="img" aria-label="{esc(self.title)}">\n'
            f"{title_el}\n"
            f"{style_block}\n"
            f"{defs_block}\n"
            + "\n".join(self.body)
            + "\n</svg>\n"
        )
        # Validate well-formed XML (verifies every & and attribute is cleanly escaped)
        ET.fromstring(svg)
        return svg


# ---------------------------------------------------------------------------
# Data Fetching (GraphQL -> Public API/Scraping -> Sample Fallback)
# ---------------------------------------------------------------------------
SAMPLE_DATA: dict[str, Any] = {
    "is_sample": True,
    "sample_reason": "Fallback sample data",
    "followers": 14,
    "stars": 18,
    "public_repos": 16,
    "contributed_to": 4,
    "commits": 342,
    "prs": 14,
    "issues": 9,
    "account_years": 1,
    "total_contributions": 237,
    "languages": [
        {"name": "Python", "bytes": 48200, "color": "#3572A5"},
        {"name": "JavaScript", "bytes": 34500, "color": "#F1E05A"},
        {"name": "HTML", "bytes": 24100, "color": "#E34C26"},
        {"name": "CSS", "bytes": 16800, "color": "#563D7C"},
        {"name": "C++", "bytes": 12400, "color": "#F34B7D"},
    ],
    "achievements": [
        {"name": "Pull Shark", "tier": "x2"},
        {"name": "Quickdraw", "tier": ""},
    ],
}


def build_sample_calendar() -> list[dict[str, Any]]:
    today = dt.date.today()
    start = today - dt.timedelta(days=364)
    # Deterministic wave pattern for offline preview
    days = []
    for i in range(365):
        d = start + dt.timedelta(days=i)
        v = max(0, int(3.2 * math.sin(i * 0.23) + 2.4 * math.cos(i * 0.09) + ((i * 7) % 5) - 1.5))
        if d.weekday() == 6 and v > 0:
            v = max(0, v - 2)
        lvl = 0 if v == 0 else (1 if v <= 2 else (2 if v <= 5 else (3 if v <= 9 else 4)))
        days.append({"date": d.isoformat(), "count": v, "level": lvl})
    return days


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> bytes:
    hdrs = {"User-Agent": "ojasvaagarwal-profile-renderer/1.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str] | None = None, timeout: int = 15) -> dict[str, Any]:
    hdrs = {
        "Content-Type": "application/json",
        "User-Agent": "ojasvaagarwal-profile-renderer/1.0",
    }
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_graphql(username: str, token: str) -> dict[str, Any]:
    query = """
    query($login: String!) {
      user(login: $login) {
        name
        login
        avatarUrl
        createdAt
        followers { totalCount }
        pullRequests { totalCount }
        issues { totalCount }
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
          totalCount
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            name
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    res = http_post_json(
        "https://api.github.com/graphql",
        {"query": query, "variables": {"login": username}},
        headers={"Authorization": f"Bearer {token}"},
    )
    if "errors" in res or not res.get("data", {}).get("user"):
        raise RuntimeError(f"GraphQL error: {res.get('errors')}")
    u = res["data"]["user"]
    repos = u["repositories"]["nodes"] or []
    stars = sum(r["stargazerCount"] for r in repos)
    lang_totals: dict[str, dict[str, Any]] = {}
    for r in repos:
        for edge in (r.get("languages") or {}).get("edges") or []:
            nm = edge["node"]["name"]
            col = edge["node"]["color"] or TANGERINE
            if nm not in lang_totals:
                lang_totals[nm] = {"name": nm, "bytes": 0, "color": col}
            lang_totals[nm]["bytes"] += edge["size"]
    langs = sorted(lang_totals.values(), key=lambda x: x["bytes"], reverse=True)

    level_map = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    days = []
    for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in wk["contributionDays"]:
            days.append({
                "date": d["date"],
                "count": int(d["contributionCount"]),
                "level": level_map.get(d["contributionLevel"], 0),
            })

    created_year = int(u["createdAt"][:4])
    years = max(1, dt.date.today().year - created_year + 1)
    cc = u["contributionsCollection"]
    commits = int(cc["totalCommitContributions"]) + int(cc["restrictedContributionsCount"])

    return {
        "is_sample": False,
        "avatar_url": u["avatarUrl"],
        "followers": int(u["followers"]["totalCount"]),
        "stars": stars,
        "public_repos": int(u["repositories"]["totalCount"]),
        "contributed_to": int(u["repositoriesContributedTo"]["totalCount"]),
        "commits": commits,
        "prs": int(u["pullRequests"]["totalCount"]),
        "issues": int(u["issues"]["totalCount"]),
        "account_years": years,
        "total_contributions": int(cc["contributionCalendar"]["totalContributions"]),
        "days": days,
        "languages": langs,
    }


def fetch_github_public_fallback(username: str) -> dict[str, Any]:
    """Fetch public REST + contributions HTML without GITHUB_TOKEN before falling back to sample."""
    user = json.loads(http_get(f"https://api.github.com/users/{username}").decode("utf-8"))
    repos = json.loads(http_get(f"https://api.github.com/users/{username}/repos?per_page=100").decode("utf-8"))
    stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))

    # Aggregate repo language bytes (or size fallback)
    lang_totals: dict[str, dict[str, Any]] = {}
    lang_colors = {
        "Python": "#3572A5",
        "JavaScript": "#F1E05A",
        "HTML": "#E34C26",
        "CSS": "#1572B6",
        "C++": "#F34B7D",
        "C": "#555555",
        "TypeScript": "#3178C6",
    }
    own_repos = [r for r in repos if not r.get("fork")]
    for r in own_repos[:14]:
        try:
            ldata = json.loads(http_get(r["languages_url"], timeout=6).decode("utf-8"))
            for nm, bts in ldata.items():
                if nm not in lang_totals:
                    lang_totals[nm] = {"name": nm, "bytes": 0, "color": lang_colors.get(nm, TANGERINE)}
                lang_totals[nm]["bytes"] += int(bts)
        except Exception:
            lang_nm = r.get("language")
            if lang_nm:
                if lang_nm not in lang_totals:
                    lang_totals[lang_nm] = {"name": lang_nm, "bytes": 0, "color": lang_colors.get(lang_nm, TANGERINE)}
                lang_totals[lang_nm]["bytes"] += max(500, int(r.get("size", 10)) * 1024)
    langs = sorted(lang_totals.values(), key=lambda x: x["bytes"], reverse=True)

    # Parse contribution calendar HTML
    contrib_html = http_get(f"https://github.com/users/{username}/contributions").decode("utf-8", "ignore")
    tips = dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', contrib_html))
    days = []
    for td_m in re.finditer(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', contrib_html):
        tag = td_m.group(0)
        dm = re.search(r'data-date="([^"]+)"', tag)
        lm = re.search(r'data-level="(\d)"', tag)
        im = re.search(r'id="(contribution-day-component-[^"]+)"', tag)
        if not (dm and lm and im):
            continue
        tip = tips.get(im.group(1), "")
        cm = re.match(r"(\d+)\s+contribution", tip.strip())
        cnt = int(cm.group(1)) if cm else 0
        days.append({"date": dm.group(1), "count": cnt, "level": int(lm.group(1))})
    days.sort(key=lambda d: d["date"])

    tot_m = re.search(r"([\d,]+)\s+contributions?\s+in", contrib_html)
    total_contrib = int(tot_m.group(1).replace(",", "")) if tot_m else sum(d["count"] for d in days)

    prs = 0
    issues = 0
    try:
        pr_res = json.loads(http_get(f"https://api.github.com/search/issues?q=author:{username}+type:pr", timeout=6).decode("utf-8"))
        prs = int(pr_res.get("total_count", 0))
        is_res = json.loads(http_get(f"https://api.github.com/search/issues?q=author:{username}+type:issue", timeout=6).decode("utf-8"))
        issues = int(is_res.get("total_count", 0))
    except Exception:
        pass

    created_year = int(user["created_at"][:4])
    years = max(1, dt.date.today().year - created_year + 1)

    return {
        "is_sample": False,
        "avatar_url": user.get("avatar_url", f"https://avatars.githubusercontent.com/{username}"),
        "followers": int(user.get("followers", 0)),
        "stars": stars,
        "public_repos": int(user.get("public_repos", len(repos))),
        "contributed_to": sum(1 for r in repos if r.get("fork")),
        "commits": max(0, total_contrib - prs - issues),
        "prs": prs,
        "issues": issues,
        "account_years": years,
        "total_contributions": total_contrib,
        "days": days if days else build_sample_calendar(),
        "languages": langs if langs else SAMPLE_DATA["languages"],
    }


def fetch_achievements(username: str) -> list[dict[str, str]]:
    try:
        page = http_get(f"https://github.com/{username}?tab=achievements").decode("utf-8", "ignore")
        blocks = re.findall(r'class="achievement-badge-card"[\s\S]{0,600}?</summary>', page)
        out: list[dict[str, str]] = []
        seen: set[str] = set()
        for blk in blocks:
            nm_m = re.search(r"<h3[^>]*>\s*([^<]+?)\s*</h3>", blk)
            if not nm_m:
                continue
            name = nm_m.group(1).strip()
            if name in seen:
                continue
            seen.add(name)
            tier_m = re.search(r"achievement-tier-label[^>]*>\s*(x\d+)\s*<", blk)
            tier = tier_m.group(1).strip() if tier_m else ""
            out.append({"name": name, "tier": tier})
        if out:
            return out
    except Exception as e:
        print(f"[warn] achievements scrape failed: {e}")
    return SAMPLE_DATA["achievements"]


def fetch_avatar(username: str, avatar_url: str | None) -> tuple[Image.Image, bool]:
    urls = [u for u in [avatar_url, f"https://avatars.githubusercontent.com/{username}?s=256"] if u]
    for url in urls:
        try:
            raw = http_get(url, timeout=10)
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            return img, False
        except Exception:
            continue
    # Fallback synthetic warm gradient portrait
    img = Image.new("RGB", (200, 200), (28, 30, 34))
    px = img.load()
    for y in range(200):
        for x in range(200):
            dx, dy = (x - 100) / 100.0, (y - 100) / 100.0
            d = math.hypot(dx, dy)
            r = int(255 * max(0.0, 1.0 - d * 0.65) * 0.9 + 25)
            g = int(170 * max(0.0, 1.0 - abs(dx)) * 0.7 + 40)
            b = int(95 * (1.0 - min(1.0, d)) + 45)
            px[x, y] = (min(255, r), min(255, g), min(255, b))
    return img, True


def fetch_leetcode_live(username: str) -> dict[str, Any] | None:
    try:
        res = http_post_json(
            "https://leetcode.com/graphql",
            {
                "query": (
                    "query($u: String!) { matchedUser(username: $u) { "
                    "profile { ranking } "
                    "submitStatsGlobal { acSubmissionNum { difficulty count } } } }"
                ),
                "variables": {"u": username},
            },
            timeout=8,
        )
        mu = res.get("data", {}).get("matchedUser")
        if not mu:
            return None
        counts = {x["difficulty"]: int(x["count"]) for x in mu["submitStatsGlobal"]["acSubmissionNum"]}
        return {"all": counts.get("All", 0), "easy": counts.get("Easy", 0), "medium": counts.get("Medium", 0), "hard": counts.get("Hard", 0)}
    except Exception:
        return None


def compute_streaks(days: list[dict[str, Any]]) -> dict[str, Any]:
    if not days:
        return {
            "current": 0, "current_start": "", "current_end": "",
            "longest": 0, "longest_start": "", "longest_end": "",
            "total_start": "", "total_end": "",
        }
    total_start = days[0]["date"]
    total_end = days[-1]["date"]

    longest = 0
    l_start = l_end = ""
    cur = 0
    c_start = ""
    for d in days:
        if d["count"] > 0:
            if cur == 0:
                c_start = d["date"]
            cur += 1
            if cur >= longest:
                longest = cur
                l_start = c_start
                l_end = d["date"]
        else:
            cur = 0

    # Current streak: allow today (last entry) to be 0 if yesterday was active
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0 and idx - 1 >= 0 and days[idx - 1]["count"] > 0:
        idx -= 1
    cur_streak = 0
    cs_end = days[idx]["date"] if idx >= 0 and days[idx]["count"] > 0 else ""
    cs_start = cs_end
    while idx >= 0 and days[idx]["count"] > 0:
        cur_streak += 1
        cs_start = days[idx]["date"]
        idx -= 1

    return {
        "current": cur_streak,
        "current_start": cs_start,
        "current_end": cs_end,
        "longest": longest,
        "longest_start": l_start,
        "longest_end": l_end,
        "total_start": total_start,
        "total_end": total_end,
    }


def fmt_date_short(iso: str) -> str:
    if not iso:
        return "—"
    try:
        d = dt.date.fromisoformat(iso)
        return d.strftime("%b %d, %Y")
    except ValueError:
        return iso


def fmt_date_range(a: str, b: str) -> str:
    if not a and not b:
        return "No active streak"
    if a == b:
        return fmt_date_short(a)
    try:
        da, db = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
        if da.year == db.year:
            return f"{da.strftime('%b %d')} – {db.strftime('%b %d, %Y')}"
        return f"{da.strftime('%b %d, %Y')} – {db.strftime('%b %d, %Y')}"
    except ValueError:
        return f"{a} – {b}"


def compute_rank(d: dict[str, Any]) -> tuple[str, int]:
    score = (
        min(40, math.log1p(d["commits"]) * 5.2)
        + min(20, math.log1p(d["prs"]) * 5.0)
        + min(10, math.log1p(d["issues"]) * 3.5)
        + min(15, math.log1p(d["stars"]) * 4.0)
        + min(15, math.log1p(d["followers"] + d["public_repos"]) * 3.5)
    )
    pct = int(round(min(99, max(15, score))))
    if pct >= 85:
        grade = "S"
    elif pct >= 72:
        grade = "A+"
    elif pct >= 58:
        grade = "A"
    elif pct >= 45:
        grade = "A-"
    elif pct >= 32:
        grade = "B+"
    else:
        grade = "B"
    return grade, pct


def gather_all_data() -> dict[str, Any]:
    username = USER_CONFIG["username"]
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    data: dict[str, Any] | None = None

    if not USE_SAMPLE:
        if token:
            try:
                data = fetch_github_graphql(username, token)
                print("[info] Fetched live data via GitHub GraphQL API.")
            except Exception as e:
                print(f"[warn] GraphQL fetch failed ({e}); trying public GitHub endpoints.")
        if data is None:
            try:
                data = fetch_github_public_fallback(username)
                print("[info] Fetched live public GitHub data (REST + contributions HTML).")
            except Exception as e:
                print(f"[warn] Public GitHub fetch failed ({e}); using clearly labelled sample data.")

    if data is None:
        data = dict(SAMPLE_DATA)
        data["days"] = build_sample_calendar()
        data["avatar_url"] = None

    data["achievements"] = fetch_achievements(username) if not USE_SAMPLE else SAMPLE_DATA["achievements"]
    avatar_img, avatar_sample = fetch_avatar(username, data.get("avatar_url"))
    data["avatar_img"] = avatar_img
    data["avatar_is_sample"] = avatar_sample
    data["streaks"] = compute_streaks(data["days"])
    grade, pct = compute_rank(data)
    data["rank_grade"] = grade
    data["rank_pct"] = pct

    if not USE_SAMPLE:
        lc = fetch_leetcode_live(username)
        if lc and lc["all"] > 0:
            USER_CONFIG["cp_platforms"][0]["metric_value"] = str(lc["all"])
            USER_CONFIG["cp_platforms"][0]["sub_line"] = f"{lc['easy']} Easy · {lc['medium']} Med · {lc['hard']} Hard"
            next_m = ((lc["all"] // 100) + 1) * 100
            USER_CONFIG["cp_platforms"][0]["progress"] = min(0.96, lc["all"] / next_m)
            USER_CONFIG["cp_platforms"][0]["progress_label"] = f"Next Milestone: {next_m}"
            print(f"[info] Live LeetCode stats: {lc['all']} solved.")

    return data


# ---------------------------------------------------------------------------
# Icon Helper
# ---------------------------------------------------------------------------
def load_icons() -> dict[str, dict[str, str]]:
    with open(ICONS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def icon_svg(
    icons: dict[str, dict[str, str]],
    slug: str,
    x: float,
    y: float,
    size: float,
    color_override: str | None = None,
    opacity: float = 1.0,
) -> str:
    ic = icons.get(slug)
    if not ic:
        return ""
    col = color_override or ic["hex"]
    scale = size / 24.0
    op_attr = f' opacity="{opacity:.2f}"' if opacity < 1.0 else ""
    return (
        f'<g transform="translate({x:.2f}, {y:.2f}) scale({scale:.4f})"{op_attr}>'
        f'<path d="{ic["path"]}" fill="{col}"/>'
        f"</g>"
    )


def img_to_jpeg_b64(img: Image.Image, size: int = 180, quality: int = 86) -> str:
    resized = img.resize((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# Card 1: Header (1280 x 430)
# ---------------------------------------------------------------------------
def render_header(data: dict[str, Any], icons: dict[str, dict[str, str]], fonts: FontManager) -> str:
    W, H = 1280, 430
    c = Card(W, H, fonts, f"{USER_CONFIG['name']} — GitHub Profile Header")
    c.shell()

    cx, cy = 228.0, 206.0
    av_r = 78.0
    av_img: Image.Image = data["avatar_img"]
    av_b64 = img_to_jpeg_b64(av_img, 192, 88)

    # Subtle ambient glow behind avatar
    c.add_def(
        '<radialGradient id="hdrGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#FF8A3D" stop-opacity="0.22"/>'
        '<stop offset="55%" stop-color="#FFD45C" stop-opacity="0.08"/>'
        '<stop offset="100%" stop-color="#0F1012" stop-opacity="0"/>'
        "</radialGradient>"
    )
    c.add_def(
        '<linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        "</linearGradient>"
    )
    c.add_def(
        f'<clipPath id="avClip"><circle cx="{cx}" cy="{cy}" r="{av_r}"/></clipPath>'
    )
    c.add_def(
        '<linearGradient id="scanBeam" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="45%" stop-color="#FFD45C" stop-opacity="0.48"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.82"/>'
        '<stop offset="55%" stop-color="#FF8A3D" stop-opacity="0.38"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )

    c.add(f'<circle cx="{cx}" cy="{cy}" r="188" fill="url(#hdrGlow)"/>')

    # 52 radial bars showing weekly contributions
    days = data["days"]
    weeks: list[int] = []
    for i in range(0, len(days), 7):
        weeks.append(sum(d["count"] for d in days[i : i + 7]))
    if len(weeks) < 52:
        weeks = ([0] * (52 - len(weeks))) + weeks
    weeks = weeks[-52:]
    max_wk = max(weeks) if max(weeks) > 0 else 1

    bars_svg = ['<g id="weekly-halo">']
    for idx, wval in enumerate(weeks):
        ang = -math.pi / 2 + (2 * math.pi * idx / 52.0)
        norm = wval / max_wk if wval > 0 else 0.0
        bar_len = 6.0 + norm * 22.0
        r0 = av_r + 20.0
        r1 = r0 + bar_len
        x1 = cx + r0 * math.cos(ang)
        y1 = cy + r0 * math.sin(ang)
        x2 = cx + r1 * math.cos(ang)
        y2 = cy + r1 * math.sin(ang)
        if wval == 0:
            col = HEAT_COLORS[0]
        elif norm < 0.2:
            col = HEAT_COLORS[1]
        elif norm < 0.4:
            col = HEAT_COLORS[2]
        elif norm < 0.65:
            col = HEAT_COLORS[3]
        elif norm < 0.85:
            col = HEAT_COLORS[4]
        else:
            col = HEAT_COLORS[5]
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    bars_svg.append("</g>")
    c.add("\n".join(bars_svg))

    # Spinning gradient ring around avatar
    spin_anim = (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="11s" repeatCount="indefinite"/>'
        if not STATIC else ""
    )
    c.add(
        f'<g><circle cx="{cx}" cy="{cy}" r="{av_r + 9:.1f}" stroke="url(#ringGrad)" '
        f'stroke-width="3.5" stroke-dasharray="190 22 45 22" stroke-linecap="round"/>{spin_anim}</g>'
    )
    c.add(f'<circle cx="{cx}" cy="{cy}" r="{av_r + 2:.1f}" fill="#14161A" stroke="{BORDER}" stroke-width="1"/>')

    # Avatar photo + 450 colour tile mosaic + scan sweep (14s loop)
    c.add_keyframes(
        """
        @keyframes avPhoto {
          0%, 16% { opacity: 0; }
          24%, 74% { opacity: 1; }
          82%, 100% { opacity: 0; }
        }
        @keyframes avTile {
          0% { opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.45); }
          14%, 20% { opacity: 1; transform: translate(0px, 0px) rotate(0deg) scale(1); }
          26%, 72% { opacity: 0; transform: translate(0px, 0px) rotate(0deg) scale(1); }
          78% { opacity: 1; transform: translate(0px, 0px) rotate(0deg) scale(1); }
          93%, 100% { opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.45); }
        }
        @keyframes avScan {
          0%, 25% { opacity: 0; transform: translateX(-180px); }
          30% { opacity: 0.95; }
          42% { opacity: 0; transform: translateX(180px); }
          100% { opacity: 0; transform: translateX(180px); }
        }
        """
    )
    c.add_css(".av-photo { animation: avPhoto 14s ease-in-out infinite; }")
    c.add_css(".av-tile { transform-box: fill-box; transform-origin: center; animation: avTile 14s cubic-bezier(0.22, 1, 0.36, 1) infinite; }")
    c.add_css(".av-scan { animation: avScan 14s ease-in-out infinite; }")
    c.add_reduced(".av-photo { opacity: 1 !important; } .av-tile, .av-scan { opacity: 0 !important; }")

    photo_cls = "" if STATIC else ' class="av-photo"'
    c.add(
        f'<g clip-path="url(#avClip)">'
        f'<image href="data:image/jpeg;base64,{av_b64}" x="{cx - av_r:.1f}" y="{cy - av_r:.1f}" '
        f'width="{av_r * 2:.1f}" height="{av_r * 2:.1f}" preserveAspectRatio="xMidYMid slice"{photo_cls}/>'
    )
    if not STATIC:
        # Sample ~450 colour tiles from the avatar photo on a 24x24 grid
        grid_n = 24
        small = av_img.resize((grid_n, grid_n), Image.Resampling.BILINEAR)
        px = small.load()
        tile_step = (av_r * 2) / grid_n
        tiles = ['<g id="avatar-mosaic">']
        for gy in range(grid_n):
            for gx in range(grid_n):
                lx = -av_r + (gx + 0.5) * tile_step
                ly = -av_r + (gy + 0.5) * tile_step
                if lx * lx + ly * ly > (av_r + 1.5) ** 2:
                    continue
                r, g, b = px[gx, gy]
                # Deterministic scatter vector based on grid indices
                ang = ((gx * 37 + gy * 73) % 360) * math.pi / 180.0
                dist = 65.0 + ((gx * 19 + gy * 41) % 85)
                dx = dist * math.cos(ang)
                dy = dist * math.sin(ang)
                rot = ((gx * 53 + gy * 29) % 240) - 120
                delay = ((gx + gy) % 12) * 0.035
                tiles.append(
                    f'<rect class="av-tile" x="{cx + lx - tile_step * 0.48:.1f}" y="{cy + ly - tile_step * 0.48:.1f}" '
                    f'width="{tile_step * 0.96:.2f}" height="{tile_step * 0.96:.2f}" rx="1.2" '
                    f'fill="{rgb_to_hex(r, g, b)}" '
                    f'style="--dx:{dx:.1f}px;--dy:{dy:.1f}px;--r:{rot}deg;animation-delay:{delay:.3f}s"/>'
                )
        tiles.append("</g>")
        c.add("\n".join(tiles))
        c.add(
            f'<rect class="av-scan" x="{cx - 42:.1f}" y="{cy - av_r - 10:.1f}" width="84" height="{av_r * 2 + 20:.1f}" '
            f'fill="url(#scanBeam)" transform="rotate(18 {cx} {cy})"/>'
        )
    c.add("</g>")

    # 8 tech logos orbiting on a dashed circle
    orbit_r = 148.0
    c.add(
        f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" stroke="#33373F" stroke-width="1.2" '
        f'stroke-dasharray="4 6"/>'
    )
    orbit_slugs = ["python", "c", "cplusplus", "javascript", "react", "nodedotjs", "git", "figma"]
    orbit_group = ['<g id="orbit-logos">']
    if not STATIC:
        orbit_group.append(
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="32s" repeatCount="indefinite"/>'
        )
    for i, slug in enumerate(orbit_slugs):
        ang = (2 * math.pi * i / len(orbit_slugs)) - math.pi / 4
        ox = cx + orbit_r * math.cos(ang)
        oy = cy + orbit_r * math.sin(ang)
        ic = icons[slug]
        col = sanitize_brand_accent(ic["hex"])
        if rel_luminance(col) < 0.08:
            col = TEXT
        counter_rot = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0 {ox:.1f} {oy:.1f}" to="-360 {ox:.1f} {oy:.1f}" dur="32s" repeatCount="indefinite"/>'
            if not STATIC else ""
        )
        orbit_group.append(
            f'<g><circle cx="{ox:.1f}" cy="{oy:.1f}" r="14" fill="#17191D" stroke="#2D3138" stroke-width="1.2"/>'
            f'{icon_svg(icons, slug, ox - 8, oy - 8, 16, color_override=col)}'
            f'{counter_rot}</g>'
        )
    orbit_group.append("</g>")
    c.add("\n".join(orbit_group))

    # Status bubble below orbit ring (zero collision with orbiting badges)
    status_txt = USER_CONFIG["status"]
    st_w = c.measure("Fragment Mono", 400, status_txt, 12.0) + 42
    st_x = cx - st_w / 2.0
    st_y = 376.0
    c.add(
        f'<rect x="{st_x:.1f}" y="{st_y}" width="{st_w:.1f}" height="28" rx="14" '
        f'fill="#17191D" stroke="#2B2F36" stroke-width="1.2"/>'
    )
    pulse_anim = (
        '<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>'
        if not STATIC else ""
    )
    c.add(f'<circle cx="{st_x + 15:.1f}" cy="{st_y + 14:.1f}" r="4.5" fill="{SAGE}">{pulse_anim}</circle>')
    c.add(c.mono(st_x + 27, st_y + 18, status_txt, size=12.0, fill=TEXT))

    # Right side: identity & metrics
    rx = 448.0
    c.add(c.mono(rx, 66, "~/github", size=14.5, fill=SAGE))
    prompt_w = c.measure("Fragment Mono", 400, "~/github", 14.5)
    c.add(c.mono(rx + prompt_w + 10, 66, "$ whoami", size=14.5, fill=MUTED))
    if data.get("is_sample"):
        badge_txt = "SAMPLE PREVIEW"
        bw = c.measure("Fragment Mono", 400, badge_txt, 11) + 18
        c.add(f'<rect x="{W - 34 - bw:.1f}" y="47" width="{bw:.1f}" height="22" rx="6" fill="#2A2018" stroke="{TANGERINE}" stroke-width="1"/>')
        c.add(c.mono(W - 34 - bw / 2, 62, badge_txt, size=11, fill=TANGERINE, anchor="middle"))

    c.add(c.text(rx, 140, USER_CONFIG["name"], family="Bricolage Grotesque", weight=800, size=70, fill=TEXT))

    # Monospace typewriter cycling 4 roles (16s loop, 4s per role)
    roles = USER_CONFIG["roles"]
    role_size = 19.0
    char_w = c.fonts.char_width("Fragment Mono", 400, role_size)
    type_y = 186.0
    c.add(c.mono(rx, type_y, ">", size=role_size, fill=TANGERINE))
    tx0 = rx + char_w * 1.6

    if STATIC:
        role0 = roles[0]
        c.add(c.mono(tx0, type_y, role0, size=role_size, fill=BUTTER))
        cur_x = tx0 + len(role0) * char_w + 4
        c.add(f'<rect x="{cur_x:.1f}" y="{type_y - 16:.1f}" width="11" height="21" rx="2" fill="{TANGERINE}"/>')
    else:
        c.add_keyframes(
            """
            @keyframes cursorBlink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0.15; } }
            """
        )
        c.add_css(".tw-cursor { animation: cursorBlink 0.9s steps(2, end) infinite; }")
        c.add_reduced(
            ".tw-r0, .tw-c0 { opacity: 1 !important; } "
            ".tw-r1, .tw-r2, .tw-r3, .tw-c1, .tw-c2, .tw-c3 { opacity: 0 !important; } "
            ".tw-rc0 { transform: scaleX(1) !important; }"
        )
        for idx, role in enumerate(roles):
            n = len(role)
            rw = n * char_w + 4
            t_start = idx * 0.25
            t_in_end = t_start + 0.08
            t_hold_end = t_start + 0.20
            t_out_end = t_start + 0.24
            p0 = t_start * 100
            p_on = t_start * 100 + 0.2
            p_typed = t_in_end * 100
            p_hold = t_hold_end * 100
            p_off = t_out_end * 100
            kf_rc = f"twRc{idx}"
            kf_vis = f"twVis{idx}"
            kf_cur = f"twCur{idx}"
            c.add_keyframes(
                f"""
                @keyframes {kf_vis} {{
                  0%, {p0:.2f}% {{ opacity: 0; }}
                  {p_on:.2f}%, {p_hold:.2f}% {{ opacity: 1; }}
                  {p_off:.2f}%, 100% {{ opacity: 0; }}
                }}
                @keyframes {kf_rc} {{
                  0%, {p_on:.2f}% {{ transform: scaleX(0.001); }}
                  {p_typed:.2f}%, {p_hold:.2f}% {{ transform: scaleX(1); }}
                  {p_off:.2f}%, 100% {{ transform: scaleX(0.001); }}
                }}
                @keyframes {kf_cur} {{
                  0%, {p_on:.2f}% {{ transform: translateX(0px); }}
                  {p_typed:.2f}%, {p_hold:.2f}% {{ transform: translateX({rw:.1f}px); }}
                  {p_off:.2f}%, 100% {{ transform: translateX(0px); }}
                }}
                """
            )
            c.add_def(
                f'<clipPath id="rclip{idx}">'
                f'<rect class="tw-rc{idx}" x="{tx0:.1f}" y="{type_y - 22:.1f}" width="{rw + 6:.1f}" height="32"/>'
                f'</clipPath>'
            )
            c.add_css(f".tw-rc{idx} {{ transform-origin: {tx0:.1f}px {type_y:.1f}px; animation: {kf_rc} 16s steps({n}, end) infinite; }}")
            c.add_css(f".tw-r{idx} {{ opacity: {1 if idx == 0 else 0}; animation: {kf_vis} 16s linear infinite; }}")
            c.add_css(f".tw-c{idx} {{ opacity: {1 if idx == 0 else 0}; animation: {kf_vis} 16s linear infinite, {kf_cur} 16s steps({n}, end) infinite; }}")
            c.add(f'<g class="tw-r{idx}" clip-path="url(#rclip{idx})">{c.mono(tx0, type_y, role, size=role_size, fill=BUTTER, text_length=n * char_w)}</g>')
            static_shift = rw if idx == 0 else 0.0
            c.add(
                f'<g class="tw-c{idx}" style="transform: translateX({static_shift:.1f}px)">'
                f'<rect class="tw-cursor" x="{tx0:.1f}" y="{type_y - 16:.1f}" width="11" height="21" rx="2" fill="{TANGERINE}"/></g>'
            )

    # Info lines with drawn icons
    # 1. Location (map pin)
    ly = 232.0
    c.add(
        f'<g transform="translate({rx}, {ly - 13})">'
        f'<path d="M8 1.5C5.2 1.5 3 3.7 3 6.5C3 10.4 8 15 8 15C8 15 13 10.4 13 6.5C13 3.7 10.8 1.5 8 1.5Z" '
        f'stroke="{TANGERINE}" stroke-width="1.5" fill="none"/>'
        f'<circle cx="8" cy="6.5" r="1.8" fill="{TANGERINE}"/></g>'
    )
    c.add(c.text(rx + 26, ly, USER_CONFIG["location"], family="Bricolage Grotesque", weight=500, size=15.5, fill=TEXT))

    # 2. College (graduation cap)
    ly = 262.0
    c.add(
        f'<g transform="translate({rx}, {ly - 13})">'
        f'<path d="M8 2L1 5.5L8 9L15 5.5L8 2Z" stroke="{BUTTER}" stroke-width="1.4" stroke-linejoin="round" fill="none"/>'
        f'<path d="M3.5 7V11.2C3.5 12.5 5.5 13.5 8 13.5C10.5 13.5 12.5 12.5 12.5 11.2V7" stroke="{BUTTER}" stroke-width="1.4" fill="none"/>'
        f'<line x1="14.5" y1="6" x2="14.5" y2="11.5" stroke="{BUTTER}" stroke-width="1.4" stroke-linecap="round"/></g>'
    )
    c.add(c.text(rx + 26, ly, USER_CONFIG["college"], family="Bricolage Grotesque", weight=500, size=15.5, fill=TEXT))

    # 3. Learning (spark/code node)
    ly = 292.0
    c.add(
        f'<g transform="translate({rx}, {ly - 13})">'
        f'<path d="M8 1.5L9.6 6.4L14.5 8L9.6 9.6L8 14.5L6.4 9.6L1.5 8L6.4 6.4L8 1.5Z" '
        f'stroke="{SAGE}" stroke-width="1.4" stroke-linejoin="round" fill="none"/></g>'
    )
    c.add(c.text(rx + 26, ly, f"Currently learning: {USER_CONFIG['learning']}", family="Bricolage Grotesque", weight=500, size=15.5, fill=TEXT))

    # Metric tiles row
    metrics = [
        ("FOLLOWERS", fmt_num(data["followers"]), TANGERINE),
        ("STARS", fmt_num(data["stars"]), BUTTER),
        ("REPOS", fmt_num(data["public_repos"]), SAGE),
        ("YEARLY CONTRIBS", fmt_num(data["total_contributions"]), BLUSH),
    ]
    mw = 184.0
    mgap = 14.0
    my = 326.0
    for idx, (lbl, val, col) in enumerate(metrics):
        mx = rx + idx * (mw + mgap)
        c.add(f'<rect x="{mx:.1f}" y="{my}" width="{mw}" height="74" rx="12" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>')
        c.add(f'<rect x="{mx + 14:.1f}" y="{my + 14}" width="4" height="46" rx="2" fill="{col}"/>')
        c.add(c.mono(mx + 28, my + 29, lbl, size=10.5, fill=MUTED))
        c.add(c.text(mx + 28, my + 58, val, family="Bricolage Grotesque", weight=800, size=24, fill=TEXT))

    return c.render()


# ---------------------------------------------------------------------------
# Card 2: About as a Chat App (1280 x 560)
# ---------------------------------------------------------------------------
def render_about(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 560
    c = Card(W, H, fonts, f"About {USER_CONFIG['name']} — Chat")
    c.shell()

    av_b64 = img_to_jpeg_b64(data["avatar_img"], 96, 86)
    c.add_def('<clipPath id="miniAv"><circle cx="54" cy="40" r="20"/></clipPath>')

    # Chat header bar
    c.add(f'<path d="M18 1 H1262 A17 17 0 0 1 1279 18 V74 H1 V18 A17 17 0 0 1 18 1 Z" fill="#15171B"/>')
    c.add(f'<line x1="1" y1="74" x2="{W - 1}" y2="74" stroke="{BORDER}" stroke-width="1.2"/>')
    c.add(
        f'<g clip-path="url(#miniAv)">'
        f'<image href="data:image/jpeg;base64,{av_b64}" x="34" y="20" width="40" height="40" preserveAspectRatio="xMidYMid slice"/></g>'
    )
    c.add(f'<circle cx="54" cy="40" r="20" stroke="{TANGERINE}" stroke-width="1.5"/>')
    pulse = '<animate attributeName="r" values="5;6.5;5" dur="2.2s" repeatCount="indefinite"/>' if not STATIC else ""
    c.add(f'<circle cx="69" cy="54" r="5" fill="{SAGE}" stroke="#15171B" stroke-width="2">{pulse}</circle>')
    c.add(c.text(88, 37, USER_CONFIG["name"], family="Bricolage Grotesque", weight=700, size=17, fill=TEXT))
    c.add(c.mono(88, 56, "online · usually replies in a commit", size=12, fill=SAGE))
    c.add(c.mono(W - 34, 45, "END-TO-END ENCRYPTED IN GIT", size=11, fill=MUTED, anchor="end"))

    # 8 alternating bubbles on a 22s loop
    chat = USER_CONFIG["about_chat"]
    start_y = 94.0
    row_h = 54.0
    pad_x = 22.0

    c.add_keyframes(
        """
        @keyframes dotBounce {
          0%, 60%, 100% { transform: translateY(0px); opacity: 0.45; }
          30% { transform: translateY(-4px); opacity: 1; }
        }
        """
    )
    c.add_reduced(".t-ind { opacity: 0 !important; } .c-bub { opacity: 1 !important; transform: none !important; }")

    for idx, (side, msg) in enumerate(chat):
        by = start_y + idx * row_h
        is_left = side == "q"
        txt_weight = 500 if is_left else 700
        tw = c.measure("Bricolage Grotesque", txt_weight, msg, 14.5)
        bw = tw + pad_x * 2
        bh = 38.0
        bx = 34.0 if is_left else (W - 34.0 - bw)
        bubble_bg = "#1D2026" if is_left else TANGERINE
        bubble_border = "#2C3039" if is_left else TANGERINE
        txt_col = TEXT if is_left else "#0F1012"
        tx = bx + pad_x

        if STATIC:
            c.add(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh}" rx="14" fill="{bubble_bg}" stroke="{bubble_border}" stroke-width="1"/>')
            c.add(c.text(tx, by + 24, msg, family="Bricolage Grotesque", weight=txt_weight, size=14.5, fill=txt_col))
        else:
            # Typing indicator appears for ~0.9s before bubble pops in, 22s cycle
            # 8 bubbles over 0..17s -> ~2.05s per turn, hold 17..20.8s, fade 20.8..22s
            t_type_start = idx * 9.5
            t_pop = t_type_start + 4.2
            t_hold_end = 94.0
            t_reset = 98.5

            tkf = f"typ{idx}"
            bkf = f"bub{idx}"
            c.add_keyframes(
                f"""
                @keyframes {tkf} {{
                  0%, {max(0.0, t_type_start - 0.5):.2f}% {{ opacity: 0; transform: scale(0.9); }}
                  {t_type_start + 0.5:.2f}%, {t_pop - 0.6:.2f}% {{ opacity: 1; transform: scale(1); }}
                  {t_pop:.2f}%, 100% {{ opacity: 0; transform: scale(0.9); }}
                }}
                @keyframes {bkf} {{
                  0%, {t_pop - 0.4:.2f}% {{ opacity: 0; transform: translateY(8px) scale(0.96); }}
                  {t_pop + 2.2:.2f}%, {t_hold_end:.2f}% {{ opacity: 1; transform: translateY(0px) scale(1); }}
                  {t_reset:.2f}%, 100% {{ opacity: 0; transform: translateY(-4px) scale(0.98); }}
                }}
                """
            )
            c.add_css(f".t-ind-{idx} {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: {tkf} 22s ease-out infinite; }}")
            c.add_css(f".c-bub-{idx} {{ transform-box: fill-box; transform-origin: center; animation: {bkf} 22s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}")

            # Typing indicator pill
            ty_w = 64.0
            ty_x = 34.0 if is_left else (W - 34.0 - ty_w)
            dot_col = MUTED if is_left else "#0F1012"
            c.add(
                f'<g class="t-ind t-ind-{idx}">'
                f'<rect x="{ty_x:.1f}" y="{by:.1f}" width="{ty_w}" height="{bh}" rx="14" fill="{bubble_bg}" stroke="{bubble_border}" stroke-width="1"/>'
                f'<circle cx="{ty_x + 20:.1f}" cy="{by + 19:.1f}" r="3.2" fill="{dot_col}" style="animation: dotBounce 0.9s infinite 0s"/>'
                f'<circle cx="{ty_x + 32:.1f}" cy="{by + 19:.1f}" r="3.2" fill="{dot_col}" style="animation: dotBounce 0.9s infinite 0.18s"/>'
                f'<circle cx="{ty_x + 44:.1f}" cy="{by + 19:.1f}" r="3.2" fill="{dot_col}" style="animation: dotBounce 0.9s infinite 0.36s"/>'
                f'</g>'
            )
            c.add(
                f'<g class="c-bub c-bub-{idx}">'
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh}" rx="14" fill="{bubble_bg}" stroke="{bubble_border}" stroke-width="1"/>'
                f'{c.text(tx, by + 24, msg, family="Bricolage Grotesque", weight=txt_weight, size=14.5, fill=txt_col)}'
                f'</g>'
            )

    return c.render()


# ---------------------------------------------------------------------------
# Card 3: Tech Stack — 36 Tools on Three Tilted 3D Rings (1280 x 520)
# ---------------------------------------------------------------------------
def render_tech_stack(icons: dict[str, dict[str, str]], fonts: FontManager) -> str:
    W, H = 1280, 520
    c = Card(W, H, fonts, "Tech Stack — 36 Tools on 3D Orbital Rings")
    c.shell()

    c.add(c.mono(34, 42, "03 · TECH STACK", size=12, fill=TANGERINE))
    c.add(c.text(34, 72, "Tools & Technologies", family="Bricolage Grotesque", weight=800, size=28, fill=TEXT))
    c.add(c.mono(W - 34, 68, "36 TOOLS · 3 TILTED 3D ORBITS", size=12, fill=MUTED, anchor="end"))

    # Glossy cream 3D ball defs
    c.add_def(
        '<radialGradient id="creamBall" cx="35%" cy="28%" r="68%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="48%" stop-color="#F1EBE0"/>'
        '<stop offset="82%" stop-color="#CFC5B5"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/>'
        "</radialGradient>"
    )
    c.add_def(
        '<radialGradient id="ballShadow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#000000" stop-opacity="0.55"/>'
        '<stop offset="100%" stop-color="#000000" stop-opacity="0"/>'
        "</radialGradient>"
    )
    c.add_def(
        '<radialGradient id="coreShade" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#1E2025" stop-opacity="0.95"/>'
        '<stop offset="75%" stop-color="#131518" stop-opacity="0.9"/>'
        '<stop offset="100%" stop-color="#0F1012" stop-opacity="0"/>'
        "</radialGradient>"
    )

    rings = USER_CONFIG["tech_rings"]
    ring_centers = [(232.0, 315.0, -14.0), (640.0, 315.0, 14.0), (1048.0, 315.0, -14.0)]
    rx, ry = 172.0, 82.0
    ball_r = 21.0
    dur = 22.0
    steps = 24  # keyframe samples around orbit

    for r_idx, ring in enumerate(rings):
        cx, cy, tilt_deg = ring_centers[r_idx]
        tilt = math.radians(tilt_deg)
        rcol = ring["color"]
        direction = ring["dir"]
        items = ring["items"]

        # Ring title in small coloured mono text above each ring
        c.add(c.mono(cx, 128, ring["title"], size=12, fill=rcol, anchor="middle"))

        # Back half of the tilted ellipse track
        # Parametric ellipse rotated by tilt_deg: top/back arc is theta in [pi, 2*pi] (sin < 0 -> back)
        def pt(th: float) -> tuple[float, float]:
            ex = rx * math.cos(th)
            ey = ry * math.sin(th)
            px = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
            py = cy + ex * math.sin(tilt) + ey * math.cos(tilt)
            return px, py

        p_left = pt(math.pi)
        p_right = pt(0.0)
        back_arc = (
            f'<path d="M {p_left[0]:.2f} {p_left[1]:.2f} A {rx} {ry} {tilt_deg} 0 1 {p_right[0]:.2f} {p_right[1]:.2f}" '
            f'stroke="{rcol}" stroke-opacity="0.28" stroke-width="1.8" stroke-dasharray="4 5" fill="none"/>'
        )
        front_arc = (
            f'<path d="M {p_right[0]:.2f} {p_right[1]:.2f} A {rx} {ry} {tilt_deg} 0 1 {p_left[0]:.2f} {p_left[1]:.2f}" '
            f'stroke="{rcol}" stroke-opacity="0.72" stroke-width="2.2" fill="none"/>'
        )

        c.add(back_arc)

        back_layer: list[str] = []
        front_layer: list[str] = []
        kt = ";".join(f"{k / steps:.4f}" for k in range(steps + 1))

        for i, (slug, label) in enumerate(items):
            th0 = 2 * math.pi * i / len(items)
            ic = icons.get(slug, icons["github"])
            logo_col = darken_for_cream_ball(sanitize_brand_accent(ic["hex"]))

            ball_graphic = (
                f'<ellipse cx="0" cy="{ball_r + 5:.1f}" rx="{ball_r * 0.85:.1f}" ry="5.5" fill="url(#ballShadow)"/>'
                f'<circle cx="0" cy="0" r="{ball_r}" fill="url(#creamBall)" stroke="#9A9082" stroke-width="0.9"/>'
                f'<ellipse cx="-6.5" cy="-8.5" rx="7.2" ry="3.8" transform="rotate(-28 -6.5 -8.5)" fill="#FFFFFF" opacity="0.82"/>'
                f'<g transform="translate(-10.5, -10.5) scale(0.875)"><path d="{ic["path"]}" fill="{logo_col}"/></g>'
                f'<title>{esc(label)}</title>'
            )

            if STATIC:
                px, py = pt(th0)
                z = math.sin(th0)  # -1 back, +1 front
                sc = 0.72 + 0.36 * (z + 1.0) * 0.5
                op = 0.55 + 0.45 * (z + 1.0) * 0.5
                el = f'<g transform="translate({px:.1f},{py:.1f}) scale({sc:.3f})" opacity="{op:.2f}">{ball_graphic}</g>'
                if z < 0:
                    back_layer.append(el)
                else:
                    front_layer.append(el)
            else:
                trans_vals = []
                scale_vals = []
                op_vals = []
                vis_back = []
                vis_front = []
                for k in range(steps + 1):
                    th = th0 + direction * (2 * math.pi * k / steps)
                    px, py = pt(th)
                    z = math.sin(th)
                    sc = 0.72 + 0.36 * (z + 1.0) * 0.5
                    op = 0.55 + 0.45 * (z + 1.0) * 0.5
                    trans_vals.append(f"{px:.1f} {py:.1f}")
                    scale_vals.append(f"{sc:.3f}")
                    op_vals.append(f"{op:.2f}")
                    vis_back.append("visible" if z < 0 else "hidden")
                    vis_front.append("visible" if z >= 0 else "hidden")

                tv = ";".join(trans_vals)
                sv = ";".join(scale_vals)
                ov = ";".join(op_vals)
                vb = ";".join(vis_back)
                vf = ";".join(vis_front)

                back_layer.append(
                    f'<g>'
                    f'<animateTransform attributeName="transform" type="translate" values="{tv}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<g><animateTransform attributeName="transform" type="scale" values="{sv}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{ov}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="visibility" values="{vb}" keyTimes="{kt}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
                    f'{ball_graphic}</g></g>'
                )
                front_layer.append(
                    f'<g>'
                    f'<animateTransform attributeName="transform" type="translate" values="{tv}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<g><animateTransform attributeName="transform" type="scale" values="{sv}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{ov}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="visibility" values="{vf}" keyTimes="{kt}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
                    f'{ball_graphic}</g></g>'
                )

        c.add('<g class="ring-back">\n' + "\n".join(back_layer) + "\n</g>")
        # Center planetary hub & front track arc sit between back and front ball layers for true 3D occlusion
        c.add(
            f'<circle cx="{cx}" cy="{cy}" r="50" fill="url(#coreShade)" stroke="{rcol}" stroke-opacity="0.28" stroke-width="1"/>'
            f'{c.mono(cx, cy + 4, f"{len(items)} TOOLS", size=11, fill=rcol, anchor="middle")}'
        )
        c.add(front_arc)
        c.add('<g class="ring-front">\n' + "\n".join(front_layer) + "\n</g>")

    return c.render()


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats — Isometric 3D Bars + Gold Rank Coin (630 x 360)
# ---------------------------------------------------------------------------
def render_stats(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 630, 360
    c = Card(W, H, fonts, "GitHub Stats")
    c.shell()

    c.add(c.mono(28, 38, "04A · GITHUB STATS", size=11.5, fill=TANGERINE))
    c.add(c.text(28, 66, "Activity & Impact", family="Bricolage Grotesque", weight=800, size=24, fill=TEXT))

    # Isometric 3D bars (log-scaled)
    bars = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], BLUSH),
        ("Stars", data["stars"], SAGE),
        ("Repos", data["public_repos"], TANGERINE),
        ("Contrib", data["contributed_to"], BUTTER),
    ]
    max_log = max(math.log1p(v) for _, v, _ in bars) or 1.0
    floor_y = 294.0
    bar_w = 22.0
    iso_dx = 14.0
    iso_dy = -8.0
    max_h = 152.0
    min_h = 18.0
    spacing = 58.0
    x0 = 42.0

    # Subtle isometric floor plane
    c.add(
        f'<polygon points="24,{floor_y + 10} 398,{floor_y + 10} 418,{floor_y - 12} 44,{floor_y - 12}" '
        f'fill="#16181C" stroke="{BORDER}" stroke-width="1"/>'
    )

    c.add_keyframes(
        """
        @keyframes barGrow {
          0% { transform: scaleY(0.03); }
          100% { transform: scaleY(1); }
        }
        @keyframes valPop {
          0%, 45% { opacity: 0; transform: translateY(8px); }
          70%, 100% { opacity: 1; transform: translateY(0px); }
        }
        @keyframes coinFlip {
          0%, 62% { transform: scaleX(1); }
          74% { transform: scaleX(0.06); }
          86%, 100% { transform: scaleX(1); }
        }
        """
    )
    c.add_reduced(".vpop { opacity: 1 !important; transform: none !important; } .iso-bar { transform: scaleY(1) !important; }")

    for idx, (lbl, val, col) in enumerate(bars):
        bx = x0 + idx * spacing
        h = min_h + (max_h - min_h) * (math.log1p(val) / max_log)
        top_col = lighten_hex(col, 0.22)
        side_col = darken_hex(col, 0.62)

        def bar_polys(bh: float) -> tuple[str, str, str]:
            y_top = floor_y - bh
            front = f"{bx:.1f},{y_top:.1f} {bx + bar_w:.1f},{y_top:.1f} {bx + bar_w:.1f},{floor_y:.1f} {bx:.1f},{floor_y:.1f}"
            side = (
                f"{bx + bar_w:.1f},{y_top:.1f} {bx + bar_w + iso_dx:.1f},{y_top + iso_dy:.1f} "
                f"{bx + bar_w + iso_dx:.1f},{floor_y + iso_dy:.1f} {bx + bar_w:.1f},{floor_y:.1f}"
            )
            roof = (
                f"{bx:.1f},{y_top:.1f} {bx + iso_dx:.1f},{y_top + iso_dy:.1f} "
                f"{bx + bar_w + iso_dx:.1f},{y_top + iso_dy:.1f} {bx + bar_w:.1f},{y_top:.1f}"
            )
            return front, side, roof

        f_fin, s_fin, r_fin = bar_polys(h)

        if STATIC:
            c.add(f'<polygon points="{f_fin}" fill="{col}"/>')
            c.add(f'<polygon points="{s_fin}" fill="{side_col}"/>')
            c.add(f'<polygon points="{r_fin}" fill="{top_col}"/>')
            c.add(c.mono(bx + bar_w * 0.65, floor_y - h - 14, fmt_num(val), size=11.5, fill=TEXT, anchor="middle"))
        else:
            c.add_css(
                f".iso-bar-{idx} {{ transform-origin: {bx:.1f}px {floor_y:.1f}px; "
                f"animation: barGrow 0.75s cubic-bezier(0.22, 1, 0.36, 1) {idx * 0.08:.2f}s both; }}"
            )
            c.add(
                f'<g class="iso-bar iso-bar-{idx}">'
                f'<polygon points="{f_fin}" fill="{col}"/>'
                f'<polygon points="{s_fin}" fill="{side_col}"/>'
                f'<polygon points="{r_fin}" fill="{top_col}"/>'
                f'</g>'
            )
            c.add_css(f".vpop-{idx} {{ animation: valPop 1.05s ease-out {idx * 0.08:.2f}s both; }}")
            c.add(
                f'<g class="vpop vpop-{idx}">'
                f'{c.mono(bx + bar_w * 0.65, floor_y - h - 14, fmt_num(val), size=11.5, fill=TEXT, anchor="middle")}'
                f'</g>'
            )

        c.add(c.mono(bx + bar_w * 0.5, floor_y + 28, lbl, size=10.5, fill=MUTED, anchor="middle"))

    # Gold 3D Rank Coin on the right
    cx, cy = 516.0, 190.0
    c.add_def(
        '<linearGradient id="goldFace" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FFF2B2"/>'
        f'<stop offset="40%" stop-color="{BUTTER}"/>'
        f'<stop offset="80%" stop-color="{TANGERINE}"/>'
        '<stop offset="100%" stop-color="#B96A1B"/>'
        "</linearGradient>"
    )
    c.add_def(
        '<linearGradient id="goldRim" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#D99B26"/>'
        '<stop offset="100%" stop-color="#6B4208"/>'
        "</linearGradient>"
    )
    c.add_css(".rank-coin { transform-box: fill-box; transform-origin: center; animation: coinFlip 6s ease-in-out infinite; }")

    coin_cls = "" if STATIC else ' class="rank-coin"'
    c.add(f'<ellipse cx="{cx}" cy="{cy + 78}" rx="56" ry="10" fill="#000000" opacity="0.45"/>')
    c.add(
        f'<g{coin_cls}>'
        f'<circle cx="{cx + 5}" cy="{cy + 4}" r="64" fill="url(#goldRim)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="64" fill="url(#goldFace)" stroke="#FFF2B2" stroke-width="2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="53" fill="none" stroke="#6B4208" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="5 4"/>'
        f'{c.text(cx, cy + 19, data["rank_grade"], family="Bricolage Grotesque", weight=800, size=56, fill="#1E1405", anchor="middle")}'
        f'</g>'
    )
    c.add(c.mono(cx, cy + 104, f"RANK · TOP {100 - data['rank_pct']}%", size=11.5, fill=BUTTER, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 4b: Most Used Languages — Tilted 3D Donut (630 x 360)
# ---------------------------------------------------------------------------
def render_languages(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 630, 360
    c = Card(W, H, fonts, "Most Used Languages")
    c.shell()

    c.add(c.mono(28, 38, "04B · LANGUAGES", size=11.5, fill=SAGE))
    c.add(c.text(28, 66, "Most Used Languages", family="Bricolage Grotesque", weight=800, size=24, fill=TEXT))

    raw_langs = data["languages"][:5]
    tot = sum(x["bytes"] for x in raw_langs) or 1
    slices = []
    for i, lg in enumerate(raw_langs):
        col = LANG_FALLBACK_PALETTE[i % len(LANG_FALLBACK_PALETTE)]
        pct = (lg["bytes"] / tot) * 100.0
        slices.append({"name": lg["name"], "pct": pct, "color": col})

    cx, cy = 188.0, 204.0
    rx, ry = 126.0, 66.0
    irx, iry = 58.0, 30.0
    dz = 26.0

    def p_outer(a: float, y_off: float = 0.0) -> tuple[float, float]:
        return cx + rx * math.cos(a), cy + y_off + ry * math.sin(a)

    def p_inner(a: float, y_off: float = 0.0) -> tuple[float, float]:
        return cx + irx * math.cos(a), cy + y_off + iry * math.sin(a)

    def build_top_path(a0: float, a1: float) -> str:
        x1, y1 = p_outer(a0)
        x2, y2 = p_outer(a1)
        x3, y3 = p_inner(a1)
        x4, y4 = p_inner(a0)
        la = 1 if (a1 - a0) > math.pi else 0
        return (
            f"M {x1:.2f} {y1:.2f} A {rx} {ry} 0 {la} 1 {x2:.2f} {y2:.2f} "
            f"L {x3:.2f} {y3:.2f} A {irx} {iry} 0 {la} 0 {x4:.2f} {y4:.2f} Z"
        )

    def build_wall_quads(a0: float, a1: float, outer: bool, color: str) -> list[str]:
        # Sample small arc segments so 3D wall silhouettes follow the ellipse smoothly
        segs = max(4, int(math.ceil((a1 - a0) / 0.22)))
        out = []
        for s in range(segs):
            sa = a0 + (a1 - a0) * s / segs
            sb = a0 + (a1 - a0) * (s + 1) / segs
            sm = (sa + sb) * 0.5
            # Outer wall visible on front half (sin > 0); inner wall visible on back half (sin < 0)
            if outer and math.sin(sm) <= 0:
                continue
            if (not outer) and math.sin(sm) >= 0:
                continue
            fn = p_outer if outer else p_inner
            p1, p2 = fn(sa, 0.0), fn(sb, 0.0)
            p3, p4 = fn(sb, dz), fn(sa, dz)
            shade = darken_hex(color, 0.62 if outer else 0.48)
            out.append(
                f'<polygon points="{p1[0]:.2f},{p1[1]:.2f} {p2[0]:.2f},{p2[1]:.2f} '
                f'{p3[0]:.2f},{p3[1]:.2f} {p4[0]:.2f},{p4[1]:.2f}" fill="{shade}"/>'
            )
        return out

    # Compute angles starting at -110 deg so top language sits prominently in front/right
    ang = -0.35 * math.pi
    prepared = []
    for i, sl in enumerate(slices):
        span = (sl["pct"] / 100.0) * 2 * math.pi
        a0, a1 = ang, ang + span
        ang = a1
        mid = (a0 + a1) * 0.5
        prepared.append((math.sin(mid), i, sl, a0, a1))

    # Painter's sort: back-most slices first, front-most slices last
    prepared.sort(key=lambda x: x[0])

    c.add_keyframes(
        """
        @keyframes sliceDrop {
          0% { opacity: 0; transform: translateY(-28px); }
          100% { opacity: 1; transform: translateY(0px); }
        }
        @keyframes topLift {
          0%, 35%, 100% { transform: translateY(0px); }
          55%, 75% { transform: translateY(-12px); }
        }
        """
    )

    c.add(f'<ellipse cx="{cx}" cy="{cy + dz + 12}" rx="{rx + 6}" ry="{ry + 6}" fill="#000000" opacity="0.45"/>')

    for _, idx, sl, a0, a1 in prepared:
        col = sl["color"]
        walls = build_wall_quads(a0, a1, outer=True, color=col) + build_wall_quads(a0, a1, outer=False, color=col)
        top = f'<path d="{build_top_path(a0, a1)}" fill="{col}" stroke="{BG}" stroke-width="1"/>'
        if STATIC:
            lift = ' transform="translate(0,-10)"' if idx == 0 else ""
            c.add(f'<g{lift}>{"".join(walls)}{top}</g>')
        else:
            c.add_css(f".sl-drop-{idx} {{ animation: sliceDrop 0.65s cubic-bezier(0.22, 1, 0.36, 1) {idx * 0.11:.2f}s both; }}")
            lift_wrap = '<g style="animation: topLift 6s ease-in-out infinite 1s">' if idx == 0 else "<g>"
            c.add(f'<g class="sl-drop-{idx}">{lift_wrap}{"".join(walls)}{top}</g></g>')

    # Legend on the right
    lx = 358.0
    ly0 = 122.0
    for i, sl in enumerate(slices):
        ly = ly0 + i * 44.0
        c.add(f'<rect x="{lx}" y="{ly}" width="12" height="12" rx="3" fill="{sl["color"]}"/>')
        c.add(c.text(lx + 22, ly + 11, sl["name"], family="Bricolage Grotesque", weight=700, size=15, fill=TEXT))
        c.add(c.mono(W - 32, ly + 11, f"{sl['pct']:.1f}%", size=13, fill=sl["color"], anchor="end"))
        bar_full = 236.0
        bar_fill = max(6.0, bar_full * (sl["pct"] / 100.0))
        c.add(f'<rect x="{lx}" y="{ly + 20}" width="{bar_full}" height="4.5" rx="2.2" fill="#1C1E22"/>')
        c.add(f'<rect x="{lx}" y="{ly + 20}" width="{bar_fill:.1f}" height="4.5" rx="2.2" fill="{sl["color"]}"/>')

    return c.render()


# ---------------------------------------------------------------------------
# Card 5: Streak Card (1280 x 250)
# ---------------------------------------------------------------------------
def render_streak(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 250
    c = Card(W, H, fonts, "GitHub Contribution Streaks")
    c.shell()

    st = data["streaks"]
    c.add(f'<line x1="426" y1="34" x2="426" y2="216" stroke="{BORDER}" stroke-width="1.2"/>')
    c.add(f'<line x1="854" y1="34" x2="854" y2="216" stroke="{BORDER}" stroke-width="1.2"/>')

    # Left: Total Contributions
    c.add(c.mono(213, 56, "TOTAL CONTRIBUTIONS", size=12, fill=MUTED, anchor="middle"))
    c.add(c.text(213, 134, fmt_num(data["total_contributions"]), family="Bricolage Grotesque", weight=800, size=58, fill=TEXT, anchor="middle"))
    c.add(c.mono(213, 182, fmt_date_range(st["total_start"], st["total_end"]), size=12, fill=SAGE, anchor="middle"))

    # Center: Current Streak with Progress Ring & Animated Flame
    cx, cy = 640.0, 110.0
    ring_r = 56.0
    circ = 2 * math.pi * ring_r
    cur_val = st["current"]
    target = max(14, st["longest"], cur_val)
    frac = min(1.0, cur_val / target) if target > 0 else 0.0
    dash_off = circ * (1.0 - frac)

    c.add(f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="#1E2127" stroke-width="7" fill="none"/>')
    ring_anim = (
        f'<animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{dash_off:.1f}" dur="1.4s" fill="freeze"/>'
        if not STATIC else ""
    )
    c.add(
        f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="{TANGERINE}" stroke-width="7" '
        f'stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{dash_off:.1f}" '
        f'transform="rotate(-90 {cx} {cy})" fill="none">{ring_anim}</circle>'
    )

    # Animated Flame SVG above/inside top of ring
    c.add_keyframes(
        """
        @keyframes flameFlicker {
          0%, 100% { transform: scaleY(1) scaleX(1) rotate(0deg); }
          35% { transform: scaleY(1.08) scaleX(0.95) rotate(-2deg); }
          70% { transform: scaleY(0.96) scaleX(1.04) rotate(2deg); }
        }
        """
    )
    fl_cls = "" if STATIC else ' style="transform-box:fill-box;transform-origin:bottom center;animation:flameFlicker 1.4s ease-in-out infinite"'
    c.add(
        f'<g transform="translate({cx - 14}, {cy - 78})"{fl_cls}>'
        f'<path d="M14 2C14 2 22 10 22 18C22 22.4 18.4 26 14 26C9.6 26 6 22.4 6 18C6 13.5 9.2 10.2 10 9.5C10 12 11.5 13 12.5 13C11 9.5 14 2 14 2Z" fill="{TANGERINE}"/>'
        f'<path d="M14 11C14 11 18 14.8 18 19C18 21.2 16.2 23 14 23C11.8 23 10 21.2 10 19C10 16.5 12 14.5 14 11Z" fill="{BUTTER}"/>'
        f'</g>'
    )
    c.add(c.text(cx, cy + 16, str(cur_val), family="Bricolage Grotesque", weight=800, size=44, fill=TANGERINE, anchor="middle"))
    c.add(c.mono(cx, 192, "CURRENT STREAK", size=12, fill=TEXT, anchor="middle"))
    c.add(c.mono(cx, 214, fmt_date_range(st["current_start"], st["current_end"]), size=11.5, fill=BUTTER, anchor="middle"))

    # Right: Longest Streak
    c.add(c.mono(1067, 56, "LONGEST STREAK", size=12, fill=MUTED, anchor="middle"))
    c.add(c.text(1067, 134, f"{st['longest']}d", family="Bricolage Grotesque", weight=800, size=58, fill=BUTTER, anchor="middle"))
    c.add(c.mono(1067, 182, fmt_date_range(st["longest_start"], st["longest_end"]), size=12, fill=MUTED, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 6: Contribution Tetris (1280 x 430)
# ---------------------------------------------------------------------------
def render_tetris(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 430
    c = Card(W, H, fonts, "Contribution Tetris — 53-Week Grid")
    c.shell()

    c.add(c.mono(34, 38, "06 · CONTRIBUTION TETRIS", size=11.5, fill=TANGERINE))
    c.add(c.text(34, 68, "53 Weeks of Commits", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    # Organize days into 53 columns x 7 rows (Sun=0 .. Sat=6)
    raw_days = data["days"]
    by_date = {d["date"]: d for d in raw_days}
    end_d = dt.date.fromisoformat(raw_days[-1]["date"]) if raw_days else dt.date.today()
    # Align grid start to Sunday 52 weeks before end_d's week
    end_sunday = end_d - dt.timedelta(days=(end_d.weekday() + 1) % 7)
    start_sunday = end_sunday - dt.timedelta(weeks=52)

    grid: list[list[dict[str, Any]]] = []
    peak_day = {"date": "", "count": -1, "col": 0, "row": 0}
    today_pos = (52, (end_d.weekday() + 1) % 7)

    for col in range(53):
        col_days = []
        for row in range(7):
            d = start_sunday + dt.timedelta(days=col * 7 + row)
            iso = d.isoformat()
            rec = by_date.get(iso, {"date": iso, "count": 0, "level": 0})
            if d > end_d:
                rec = {"date": iso, "count": 0, "level": -1}
            col_days.append(rec)
            if rec["count"] > peak_day["count"]:
                peak_day = {"date": iso, "count": rec["count"], "col": col, "row": row}
        grid.append(col_days)

    cell = 18.0
    gap = 4.0
    step = cell + gap
    gx0 = 84.0
    gy0 = 148.0
    grid_w = 53 * step - gap

    # Gantry crane rail above grid
    rail_y = 88.0
    c.add(f'<rect x="{gx0 - 10}" y="{rail_y}" width="{grid_w + 20:.1f}" height="5" rx="2.5" fill="#2A2E35"/>')

    # Month labels (skip col < 2 or closer than 50px to avoid crane/label overlap)
    last_mx = -999.0
    last_m = -1
    for col in range(53):
        d = start_sunday + dt.timedelta(days=col * 7)
        if d.month != last_m:
            mx = gx0 + col * step
            if col >= 2 and (mx - last_mx >= 50.0):
                c.add(c.mono(mx, gy0 - 11, d.strftime("%b"), size=11, fill=MUTED))
                last_mx = mx
            last_m = d.month

    # Weekday labels
    for row, wlbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        c.add(c.mono(gx0 - 12, gy0 + row * step + 13, wlbl, size=11, fill=MUTED, anchor="end"))

    # Light sweep gradient + mask of active squares
    c.add_def(
        '<linearGradient id="tetrisSheen" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFF4D2" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )

    mask_rects = []
    cells_svg = []

    if not STATIC:
        # 16s loop: 0..53% drop column by column, 53..82% hold & sheen, 82..94% swell & vanish
        c.add_keyframes(
            """
            @keyframes craneMove {
              0% { transform: translateX(0px); }
              53% { transform: translateX(1144px); }
              82% { transform: translateX(1144px); }
              95%, 100% { transform: translateX(0px); }
            }
            @keyframes sheenSweep {
              0%, 54% { transform: translateX(-220px); opacity: 0; }
              60% { opacity: 1; }
              76% { transform: translateX(1280px); opacity: 1; }
              80%, 100% { transform: translateX(1280px); opacity: 0; }
            }
            @keyframes todayPulse {
              0%, 100% { stroke-opacity: 1; transform: scale(1); }
              50% { stroke-opacity: 0.45; transform: scale(1.14); }
            }
            """
        )
        c.add_css(".crane-trolley { animation: craneMove 16s linear infinite; }")
        c.add_css(".tetris-sheen { animation: sheenSweep 16s ease-in-out infinite; }")
        c.add_css(".today-ring { transform-box: fill-box; transform-origin: center; animation: todayPulse 1.8s ease-in-out infinite; }")
        c.add_reduced(".tetris-sheen { opacity: 0 !important; } .crane-trolley { transform: translateX(1144px) !important; }")

        # Per-column drop keyframes (53 lightweight rules)
        for col in range(53):
            t0 = col * 0.96  # % of 16s: 0..50%
            t_hit = t0 + 3.2
            t_bnc = t0 + 4.4
            c.add_keyframes(
                f"""
                @keyframes tc{col} {{
                  0%, {t0:.2f}% {{ opacity: 0; transform: translateY(-42px) scale(0.85); }}
                  {t_hit:.2f}% {{ opacity: 1; transform: translateY(3px) scale(1.03); }}
                  {t_bnc:.2f}%, 82% {{ opacity: 1; transform: translateY(0px) scale(1); }}
                  88% {{ opacity: 0.85; transform: translateY(0px) scale(1.18); }}
                  94%, 100% {{ opacity: 0; transform: translateY(0px) scale(0.2); }}
                }}
                """
            )
            c.add_css(f".tcol-{col} {{ transform-box: fill-box; transform-origin: center; animation: tc{col} 16s ease-out infinite; }}")

    for col in range(53):
        col_cls = "" if STATIC else f' class="tcol-{col}"'
        col_g = [f"<g{col_cls}>"]
        for row in range(7):
            rec = grid[col][row]
            if rec["level"] < 0:
                continue
            cx_pos = gx0 + col * step
            cy_pos = gy0 + row * step
            lvl = rec["level"]
            cnt = rec["count"]
            if cnt == 0:
                fill_col = HEAT_COLORS[0]
            elif lvl == 1:
                fill_col = HEAT_COLORS[1]
            elif lvl == 2:
                fill_col = HEAT_COLORS[2]
            elif lvl == 3:
                fill_col = HEAT_COLORS[3]
            elif cnt >= max(3, peak_day["count"] * 0.8):
                fill_col = HEAT_COLORS[5]
            else:
                fill_col = HEAT_COLORS[4]
            col_g.append(
                f'<rect x="{cx_pos:.1f}" y="{cy_pos:.1f}" width="{cell}" height="{cell}" rx="4" fill="{fill_col}">'
                f'<title>{esc(rec["date"])}: {cnt} contributions</title></rect>'
            )
            mask_rects.append(f'<rect x="{cx_pos:.1f}" y="{cy_pos:.1f}" width="{cell}" height="{cell}" rx="4" fill="#FFFFFF"/>')
        col_g.append("</g>")
        cells_svg.append("\n".join(col_g))

    c.add_def('<mask id="gridMask">' + "".join(mask_rects) + "</mask>")
    c.add("\n".join(cells_svg))

    # Masked light sweep across the squares
    if not STATIC:
        c.add(
            f'<g mask="url(#gridMask)">'
            f'<rect class="tetris-sheen" x="0" y="{gy0 - 20}" width="180" height="{7 * step + 40}" '
            f'fill="url(#tetrisSheen)" transform="skewX(-18)"/></g>'
        )

    # Today pulsing highlight
    tx = gx0 + today_pos[0] * step
    ty = gy0 + today_pos[1] * step
    t_cls = "" if STATIC else ' class="today-ring"'
    c.add(f'<rect{t_cls} x="{tx - 2:.1f}" y="{ty - 2:.1f}" width="{cell + 4}" height="{cell + 4}" rx="5.5" stroke="{BUTTER}" stroke-width="1.8" fill="none"/>')

    # Gantry crane trolley + cable + claw + block
    crane_x = gx0 + (52 * step if STATIC else 0.0)
    crane_cls = "" if STATIC else ' class="crane-trolley"'
    c.add(
        f'<g{crane_cls}>'
        f'<rect x="{crane_x - 8:.1f}" y="{rail_y - 10:.1f}" width="34" height="14" rx="4" fill="{BUTTER}"/>'
        f'<line x1="{crane_x + 9:.1f}" y1="{rail_y + 4:.1f}" x2="{crane_x + 9:.1f}" y2="{rail_y + 22:.1f}" stroke="{MUTED}" stroke-width="1.8"/>'
        f'<path d="M{crane_x + 2:.1f} {rail_y + 22:.1f} L{crane_x + 9:.1f} {rail_y + 18:.1f} L{crane_x + 16:.1f} {rail_y + 22:.1f}" stroke="{TEXT}" stroke-width="1.6" fill="none"/>'
        f'<rect x="{crane_x + 2:.1f}" y="{rail_y + 22:.1f}" width="14" height="14" rx="3" fill="{TANGERINE}"/>'
        f'</g>'
    )

    # Busiest day tooltip
    if peak_day["count"] > 0:
        px = gx0 + peak_day["col"] * step + cell / 2
        py = gy0 + peak_day["row"] * step
        tip_txt = f"Peak: {peak_day['count']} on {fmt_date_short(peak_day['date'])}"
        tw = c.measure("Fragment Mono", 400, tip_txt, 11.5) + 20
        tx_box = max(34.0, min(W - 34.0 - tw, px - tw / 2))
        ty_box = 318.0
        c.add(f'<line x1="{px:.1f}" y1="{py + cell + 2:.1f}" x2="{px:.1f}" y2="{ty_box}" stroke="{TANGERINE}" stroke-width="1.2" stroke-dasharray="3 3"/>')
        c.add(f'<rect x="{tx_box:.1f}" y="{ty_box}" width="{tw:.1f}" height="28" rx="8" fill="#1A1D22" stroke="{TANGERINE}" stroke-width="1.2"/>')
        c.add(c.mono(tx_box + tw / 2, ty_box + 18, tip_txt, size=11.5, fill=TANGERINE, anchor="middle"))

    # Less -> More legend at bottom right
    leg_x = W - 260.0
    leg_y = 374.0
    c.add(c.mono(leg_x - 10, leg_y + 13, "Less", size=11.5, fill=MUTED, anchor="end"))
    for idx, col in enumerate(HEAT_COLORS):
        c.add(f'<rect x="{leg_x + idx * 22:.1f}" y="{leg_y}" width="16" height="16" rx="3.5" fill="{col}"/>')
    c.add(c.mono(leg_x + len(HEAT_COLORS) * 22 + 6, leg_y + 13, "More", size=11.5, fill=MUTED))

    c.add(c.mono(34, 388, f"TODAY RING: {end_d.isoformat()}", size=11.5, fill=BUTTER))

    return c.render()


# ---------------------------------------------------------------------------
# Card 7: Contribution Activity — 60-Day 3D Extruded Ribbon (1280 x 350)
# ---------------------------------------------------------------------------
def render_activity(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 350
    c = Card(W, H, fonts, "60-Day Contribution Activity")
    c.shell()

    c.add(c.mono(34, 38, "07 · CONTRIBUTION ACTIVITY", size=11.5, fill=BUTTER))
    c.add(c.text(34, 68, "Last 60 Days — 3D Activity Ribbon", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    last60 = data["days"][-60:] if len(data["days"]) >= 60 else data["days"]
    n = len(last60)
    max_v = max((d["count"] for d in last60), default=1) or 1
    peak_idx = max(range(n), key=lambda i: last60[i]["count"]) if n else 0

    c.add_def(
        '<linearGradient id="ribbonFront" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.95"/>'
        f'<stop offset="55%" stop-color="{TANGERINE}" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#1C1E22" stop-opacity="0.85"/>'
        "</linearGradient>"
    )

    # Isometric floor parameters
    x_start, x_end = 90.0, 1140.0
    base_y = 286.0
    rib_dx, rib_dy = 44.0, -24.0  # 3D depth offset
    max_h = 148.0

    # Isometric floor grid
    for g_row in range(4):
        gy = base_y - g_row * 8.0
        gx_shift = g_row * 14.6
        c.add(f'<line x1="{x_start + gx_shift:.1f}" y1="{gy:.1f}" x2="{x_end + gx_shift:.1f}" y2="{gy:.1f}" stroke="#22252B" stroke-width="1"/>')
    for g_col in range(7):
        gx = x_start + (x_end - x_start) * g_col / 6.0
        c.add(f'<line x1="{gx:.1f}" y1="{base_y:.1f}" x2="{gx + rib_dx:.1f}" y2="{base_y + rib_dy:.1f}" stroke="#22252B" stroke-width="1"/>')

    pts_front: list[tuple[float, float]] = []
    pts_back: list[tuple[float, float]] = []
    heights: list[float] = []
    for i, d in enumerate(last60):
        px = x_start + (x_end - x_start) * (i / max(1, n - 1))
        h = 6.0 + (d["count"] / max_v) * max_h
        heights.append(h)
        pts_front.append((px, base_y - h))
        pts_back.append((px + rib_dx, base_y + rib_dy - h))

    # Front face path
    front_poly = (
        f"M {x_start:.1f} {base_y:.1f} "
        + " ".join(f"L {x:.1f} {y:.1f}" for x, y in pts_front)
        + f" L {x_end:.1f} {base_y:.1f} Z"
    )
    ridge_path = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts_front)

    # Roof quads shaded butter to tangerine by height
    roof_quads = []
    for i in range(n - 1):
        h_avg = (heights[i] + heights[i + 1]) * 0.5 / (max_h + 6.0)
        # Blend from tangerine (low) to butter (high)
        r1, g1, b1 = hex_to_rgb(TANGERINE)
        r2, g2, b2 = hex_to_rgb(BUTTER)
        col = rgb_to_hex(r1 + (r2 - r1) * h_avg, g1 + (g2 - g1) * h_avg, b1 + (b2 - b1) * h_avg)
        p1, p2 = pts_front[i], pts_front[i + 1]
        p3, p4 = pts_back[i + 1], pts_back[i]
        roof_quads.append(
            f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} '
            f'{p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" fill="{col}" stroke="{col}" stroke-width="0.4"/>'
        )

    c.add_keyframes(
        """
        @keyframes ribbonRise {
          0% { transform: scaleY(0.03); opacity: 0.2; }
          100% { transform: scaleY(1); opacity: 1; }
        }
        """
    )
    rise_cls = "" if STATIC else f' style="transform-origin: 0px {base_y}px; animation: ribbonRise 1.1s cubic-bezier(0.22, 1, 0.36, 1) both"'
    c.add(f"<g{rise_cls}>")
    c.add("\n".join(roof_quads))
    c.add(f'<path d="{front_poly}" fill="url(#ribbonFront)"/>')
    c.add(f'<path d="{ridge_path}" stroke="{BUTTER}" stroke-width="2.2" fill="none"/>')
    c.add("</g>")

    # Dot riding the ridge via animateMotion
    if STATIC:
        px_p, py_p = pts_front[peak_idx]
        c.add(f'<circle cx="{px_p:.1f}" cy="{py_p:.1f}" r="6" fill="{BUTTER}" stroke="{BG}" stroke-width="2"/>')
    else:
        c.add(
            f'<circle r="6" fill="{BUTTER}" stroke="{BG}" stroke-width="2">'
            f'<animateMotion dur="7s" repeatCount="indefinite" path="{ridge_path}"/></circle>'
        )

    # Peak tag (placed cleanly above the 3D extruded roof without touching back ridge)
    if n > 0:
        px_p, py_p = pts_front[peak_idx]
        p_rec = last60[peak_idx]
        tag = f"Peak: {p_rec['count']} · {fmt_date_short(p_rec['date'])}"
        tw = c.measure("Fragment Mono", 400, tag, 11.5) + 18
        tx = max(34.0, min(W - 34.0 - tw, px_p - tw - 18.0))
        ty = max(62.0, py_p - 64.0)
        c.add(f'<line x1="{px_p:.1f}" y1="{py_p:.1f}" x2="{tx + tw / 2:.1f}" y2="{ty + 24:.1f}" stroke="{BUTTER}" stroke-width="1.2" stroke-dasharray="3 2"/>')
        c.add(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="24" rx="7" fill="#181A20" stroke="{BUTTER}" stroke-width="1.2"/>')
        c.add(c.mono(tx + tw / 2, ty + 16, tag, size=11.5, fill=BUTTER, anchor="middle"))

    c.add(c.mono(x_start, 318, "60 DAYS AGO", size=11, fill=MUTED))
    c.add(c.mono((x_start + x_end) / 2, 318, "30 DAYS AGO", size=11, fill=MUTED, anchor="middle"))
    c.add(c.mono(x_end, 318, "TODAY", size=11, fill=SAGE, anchor="end"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 8: Trophy Cabinet — 7 Auto-Ranked 3D Metal Trophies (1280 x 340)
# ---------------------------------------------------------------------------
def render_trophies(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 340
    c = Card(W, H, fonts, "Trophy Cabinet")
    c.shell()

    c.add(c.mono(34, 38, "08 · TROPHY CABINET", size=11.5, fill=BUTTER))
    c.add(c.text(34, 68, "Auto-Ranked Milestones", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    specs = [
        ("Commits", data["commits"], (50, 250, 1000)),
        ("Stars", data["stars"], (5, 25, 100)),
        ("Pull Requests", data["prs"], (5, 25, 80)),
        ("Repositories", data["public_repos"], (5, 15, 40)),
        ("Followers", data["followers"], (3, 15, 50)),
        ("Issues", data["issues"], (3, 15, 50)),
        ("Experience", data["account_years"], (1, 2, 4)),
    ]

    # Metallic turntable linear gradients (wide gradient sliding across cup)
    metals = {
        "GOLD": ("#FFF2B2", "#FFD45C", "#D48820", "#8C520B"),
        "SILVER": ("#FFFFFF", "#D8DDE6", "#8F97A3", "#565C66"),
        "BRONZE": ("#FFD1B3", "#D98A5C", "#9E522B", "#633015"),
    }
    for mname, (c0, c1, c2, c3) in metals.items():
        slide = (
            '<animate attributeName="x1" values="-100%;0%;-100%" dur="4.8s" repeatCount="indefinite"/>'
            '<animate attributeName="x2" values="100%;200%;100%" dur="4.8s" repeatCount="indefinite"/>'
            if not STATIC else ""
        )
        c.add_def(
            f'<linearGradient id="metal{mname}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{c2}"/>'
            f'<stop offset="28%" stop-color="{c1}"/>'
            f'<stop offset="50%" stop-color="{c0}"/>'
            f'<stop offset="72%" stop-color="{c1}"/>'
            f'<stop offset="100%" stop-color="{c3}"/>'
            f'{slide}</linearGradient>'
        )
    c.add_def(
        '<radialGradient id="spotLight" cx="50%" cy="0%" r="85%">'
        '<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#0F1012" stop-opacity="0"/>'
        "</radialGradient>"
    )

    c.add_keyframes(
        """
        @keyframes trophyFloat {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-7px); }
        }
        """
    )

    col_w = (W - 68.0) / 7.0
    for idx, (label, val, (t_bronze, t_silver, t_gold)) in enumerate(specs):
        cx = 34.0 + col_w * (idx + 0.5)
        if val >= t_gold:
            tier, rank_ch, next_t = "GOLD", "S", t_gold
        elif val >= t_silver:
            tier, rank_ch, next_t = "SILVER", "A", t_gold
        else:
            tier, rank_ch, next_t = "BRONZE", "B", t_silver if val >= t_bronze else t_bronze

        prog = min(1.0, val / max(1, next_t))
        tier_col = BUTTER if tier == "GOLD" else ("#D8DDE6" if tier == "SILVER" else "#E09A6E")

        # Spotlight cone
        c.add(f'<polygon points="{cx - 24},90 {cx + 24},90 {cx + 58},248 {cx - 58},248" fill="url(#spotLight)"/>')

        # Pedestal
        ped_y = 240.0
        c.add(f'<ellipse cx="{cx}" cy="{ped_y + 18}" rx="48" ry="11" fill="#131519" stroke="#282C33" stroke-width="1"/>')
        c.add(f'<path d="M{cx - 38} {ped_y} L{cx + 38} {ped_y} L{cx + 46} {ped_y + 16} L{cx - 46} {ped_y + 16} Z" fill="#1C1F25" stroke="#2D323B" stroke-width="1"/>')
        c.add(f'<ellipse cx="{cx}" cy="{ped_y}" rx="38" ry="8" fill="#252932"/>')

        # Trophy cup floating above pedestal
        fl_style = "" if STATIC else f' style="animation: trophyFloat 3.4s ease-in-out infinite {idx * 0.28:.2f}s"'
        cy_cup = 148.0
        c.add(
            f'<g{fl_style}>'
            f'<path d="M{cx - 30} {cy_cup - 16} C{cx - 44} {cy_cup - 16} {cx - 44} {cy_cup + 10} {cx - 24} {cy_cup + 12}" stroke="url(#metal{tier})" stroke-width="4" fill="none"/>'
            f'<path d="M{cx + 30} {cy_cup - 16} C{cx + 44} {cy_cup - 16} {cx + 44} {cy_cup + 10} {cx + 24} {cy_cup + 12}" stroke="url(#metal{tier})" stroke-width="4" fill="none"/>'
            f'<path d="M{cx - 28} {cy_cup - 26} L{cx + 28} {cy_cup - 26} C{cx + 26} {cy_cup + 14} {cx + 12} {cy_cup + 24} {cx + 6} {cy_cup + 28} '
            f'L{cx + 6} {cy_cup + 46} L{cx + 18} {cy_cup + 54} L{cx - 18} {cy_cup + 54} L{cx - 6} {cy_cup + 46} L{cx - 6} {cy_cup + 28} '
            f'C{cx - 12} {cy_cup + 24} {cx - 26} {cy_cup + 14} {cx - 28} {cy_cup - 26} Z" fill="url(#metal{tier})"/>'
            f'<ellipse cx="{cx}" cy="{cy_cup - 26}" rx="28" ry="6" fill="#2B2418" stroke="{tier_col}" stroke-width="1.2"/>'
            f'{c.text(cx, cy_cup + 8, rank_ch, family="Bricolage Grotesque", weight=800, size=24, fill="#1B1306", anchor="middle")}'
            f'</g>'
        )

        # Label, value, progress bar
        c.add(c.text(cx, 282, label, family="Bricolage Grotesque", weight=700, size=13.5, fill=TEXT, anchor="middle"))
        c.add(c.mono(cx, 300, f"{fmt_num(val)} · {tier}", size=10.5, fill=tier_col, anchor="middle"))
        pb_w = 104.0
        c.add(f'<rect x="{cx - pb_w / 2:.1f}" y="310" width="{pb_w}" height="5" rx="2.5" fill="#1C1E22"/>')
        c.add(f'<rect x="{cx - pb_w / 2:.1f}" y="310" width="{max(6.0, pb_w * prog):.1f}" height="5" rx="2.5" fill="{tier_col}"/>')

    return c.render()


# ---------------------------------------------------------------------------
# Card 9: GitHub Achievements — Hexagon Badges (1280 x 280)
# ---------------------------------------------------------------------------
def achievement_glyph(name: str, cx: float, cy: float, col: str) -> str:
    low = name.lower()
    if "pull" in low:
        # Shark fin + PR merge nodes
        return (
            f'<g transform="translate({cx - 22}, {cy - 22})">'
            f'<path d="M8 32 C14 14 26 8 34 8 C30 17 31 24 36 32 Z" fill="{col}"/>'
            f'<circle cx="12" cy="14" r="3.5" fill="{BG}" stroke="{col}" stroke-width="2"/>'
            f'</g>'
        )
    if "quickdraw" in low:
        # Crisp lightning / rapid bolt
        return (
            f'<g transform="translate({cx - 20}, {cy - 22})">'
            f'<path d="M23 4 L8 23 H19 L16 40 L32 19 H21 Z" fill="{col}"/>'
            f'</g>'
        )
    if "star" in low:
        return (
            f'<g transform="translate({cx - 22}, {cy - 22})">'
            f'<path d="M22 4 L27.2 15.6 L40 17.2 L30.6 26 L33.1 38.6 L22 32.4 L10.9 38.6 L13.4 26 L4 17.2 L16.8 15.6 Z" fill="{col}"/>'
            f'</g>'
        )
    if "pair" in low:
        return (
            f'<g transform="translate({cx - 22}, {cy - 22})">'
            f'<circle cx="15" cy="17" r="6" fill="{col}"/>'
            f'<circle cx="29" cy="17" r="6" fill="{col}" opacity="0.7"/>'
            f'<path d="M6 36 C6 29 24 29 24 36 M20 36 C20 29 38 29 38 36" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
            f'</g>'
        )
    # Default geometric badge glyph
    return (
        f'<g transform="translate({cx - 20}, {cy - 20})">'
        f'<polygon points="20,4 36,20 20,36 4,20" stroke="{col}" stroke-width="3" fill="none"/>'
        f'<circle cx="20" cy="20" r="6" fill="{col}"/>'
        f'</g>'
    )


def render_achievements(data: dict[str, Any], fonts: FontManager) -> str:
    W, H = 1280, 280
    c = Card(W, H, fonts, "GitHub Achievements")
    c.shell()

    c.add(c.mono(34, 38, "09 · GITHUB ACHIEVEMENTS", size=11.5, fill=BLUSH))
    c.add(c.text(34, 68, "Unlocked Badges", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))
    c.add(c.mono(W - 34, 64, f"github.com/{USER_CONFIG['username']}?tab=achievements", size=11.5, fill=MUTED, anchor="end"))

    achs = data["achievements"]
    n = len(achs)
    accents = [TANGERINE, BUTTER, SAGE, BLUSH]

    c.add_keyframes(
        """
        @keyframes hexSpinFlip {
          0% { transform: rotateY(180deg) scale(0.75); opacity: 0; }
          14% { transform: rotateY(0deg) scale(1); opacity: 1; }
          74% { transform: rotateY(0deg) scale(1); opacity: 1; }
          84% { transform: rotateY(180deg) scale(1); opacity: 1; }
          94%, 100% { transform: rotateY(360deg) scale(1); opacity: 1; }
        }
        """
    )

    span = min(310.0, (W - 120.0) / max(1, n))
    start_x = W / 2.0 - span * (n - 1) / 2.0
    cy = 160.0
    hr = 56.0

    for idx, ach in enumerate(achs):
        cx = start_x + idx * span
        col = accents[idx % len(accents)]
        pts = " ".join(
            f"{cx + hr * math.cos(math.radians(60 * k - 90)):.1f},{cy + hr * math.sin(math.radians(60 * k - 90)):.1f}"
            for k in range(6)
        )
        inner_pts = " ".join(
            f"{cx + (hr - 8) * math.cos(math.radians(60 * k - 90)):.1f},{cy + (hr - 8) * math.sin(math.radians(60 * k - 90)):.1f}"
            for k in range(6)
        )
        cls_attr = "" if STATIC else f' class="hex-b-{idx}"'
        if not STATIC:
            c.add_css(
                f".hex-b-{idx} {{ transform-box: fill-box; transform-origin: center; "
                f"animation: hexSpinFlip 9s ease-in-out infinite {idx * 0.7:.2f}s; }}"
            )

        c.add(
            f'<g{cls_attr}>'
            f'<polygon points="{pts}" fill="#17191E" stroke="{col}" stroke-width="2.4"/>'
            f'<polygon points="{inner_pts}" fill="#1D2027" stroke="{col}" stroke-opacity="0.35" stroke-width="1"/>'
            f'{achievement_glyph(ach["name"], cx, cy, col)}'
            f'</g>'
        )
        if ach.get("tier"):
            c.add(f'<rect x="{cx + 24:.1f}" y="{cy + 24:.1f}" width="32" height="20" rx="10" fill="{col}" stroke="{BG}" stroke-width="2"/>')
            c.add(c.mono(cx + 40, cy + 38, ach["tier"], size=11, fill="#0F1012", anchor="middle"))

        c.add(c.text(cx, 246, ach["name"], family="Bricolage Grotesque", weight=700, size=16, fill=TEXT, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 10: Competitive Programming (1280 x 290)
# ---------------------------------------------------------------------------
def render_competitive(icons: dict[str, dict[str, str]], fonts: FontManager) -> str:
    W, H = 1280, 290
    c = Card(W, H, fonts, "Competitive Programming")
    c.shell()

    c.add(c.mono(34, 38, "10 · COMPETITIVE PROGRAMMING", size=11.5, fill=SAGE))
    c.add(c.text(34, 66, "Problem Solving Platforms", family="Bricolage Grotesque", weight=800, size=25, fill=TEXT))

    c.add_def(
        '<linearGradient id="cpSheen" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )
    c.add_keyframes(
        """
        @keyframes cpFloat {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-5px); }
        }
        @keyframes cpShine {
          0%, 60% { transform: translateX(-340px); }
          85%, 100% { transform: translateX(360px); }
        }
        """
    )

    plats = USER_CONFIG["cp_platforms"]
    cw = 288.0
    ch = 176.0
    gap = 20.0
    x0 = 34.0
    y0 = 86.0

    for idx, p in enumerate(plats):
        px = x0 + idx * (cw + gap)
        clip_id = f"cpClip{idx}"
        c.add_def(f'<clipPath id="{clip_id}"><rect x="{px:.1f}" y="{y0:.1f}" width="{cw}" height="{ch}" rx="14"/></clipPath>')

        fl_cls = "" if STATIC else f' class="cp-card-{idx}"'
        if not STATIC:
            c.add_css(f".cp-card-{idx} {{ animation: cpFloat 4.2s ease-in-out infinite {idx * 0.45:.2f}s; }}")
            c.add_css(f".cp-sh-{idx} {{ animation: cpShine 5.5s ease-in-out infinite {idx * 0.8:.2f}s; }}")

        dark = "#0F1012"
        dark_muted = "#2B241E"
        c.add(f'<g{fl_cls}><g clip-path="url(#{clip_id})">')
        c.add(f'<rect x="{px:.1f}" y="{y0:.1f}" width="{cw}" height="{ch}" rx="14" fill="{p["bg"]}"/>')
        # Big faded logo watermark
        c.add(icon_svg(icons, p["key"], px + cw - 112, y0 + ch - 108, 128, color_override=dark, opacity=0.13))
        # Shine sweep
        if not STATIC:
            c.add(f'<rect class="cp-sh-{idx}" x="{px:.1f}" y="{y0 - 20:.1f}" width="90" height="{ch + 40}" fill="url(#cpSheen)" transform="skewX(-20)"/>')

        c.add(icon_svg(icons, p["key"], px + 18, y0 + 16, 24, color_override=dark))
        c.add(c.text(px + 50, y0 + 31, p["name"], family="Bricolage Grotesque", weight=800, size=18, fill=dark))
        c.add(c.mono(px + 50, y0 + 46, p["handle"], size=10.5, fill=dark_muted))

        c.add(c.text(px + 18, y0 + 96, p["metric_value"], family="Bricolage Grotesque", weight=800, size=40, fill=dark))
        c.add(c.mono(px + 18, y0 + 116, p["metric_label"].upper(), size=10.5, fill=dark_muted))
        c.add(c.mono(px + 18, y0 + 134, p["sub_line"], size=10.5, fill=dark))

        # Progress bar
        pb_w = cw - 36.0
        c.add(f'<rect x="{px + 18:.1f}" y="{y0 + 148:.1f}" width="{pb_w}" height="6" rx="3" fill="{dark}" fill-opacity="0.18"/>')
        c.add(f'<rect x="{px + 18:.1f}" y="{y0 + 148:.1f}" width="{pb_w * p["progress"]:.1f}" height="6" rx="3" fill="{dark}"/>')
        c.add(c.mono(px + 18, y0 + 166, p["progress_label"], size=9.5, fill=dark_muted))
        c.add("</g></g>")

    return c.render()


# ---------------------------------------------------------------------------
# Card 11: Projects (Optional — 1280 x 340)
# ---------------------------------------------------------------------------
def render_projects(icons: dict[str, dict[str, str]], fonts: FontManager) -> str:
    W, H = 1280, 340
    c = Card(W, H, fonts, "Featured Projects")
    c.shell()
    c.add(c.mono(34, 38, "11 · FEATURED PROJECTS", size=11.5, fill=TANGERINE))
    c.add(c.text(34, 68, "Pinned Repositories", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    colors = [TANGERINE, BLUSH, SAGE, BUTTER]
    cw, ch, gap = 288.0, 212.0, 20.0
    x0, y0 = 34.0, 96.0
    for idx, pr in enumerate(USER_CONFIG["projects"][:4]):
        px = x0 + idx * (cw + gap)
        bg = pr.get("color", colors[idx % 4])
        dark = "#0F1012"
        url = pr.get("url") or f"https://github.com/{USER_CONFIG['username']}/{pr['name']}"
        c.add(f'<a href="{esc(url)}" target="_blank">')
        c.add(f'<rect x="{px:.1f}" y="{y0:.1f}" width="{cw}" height="{ch}" rx="14" fill="{bg}"/>')
        c.add(c.text(px + 18, y0 + 34, pr["name"], family="Bricolage Grotesque", weight=800, size=18, fill=dark))
        c.add(f'<rect x="{px + cw - 68:.1f}" y="{y0 + 16:.1f}" width="50" height="20" rx="10" fill="{dark}" fill-opacity="0.14"/>')
        c.add(c.mono(px + cw - 43, y0 + 30, "Public", size=10, fill=dark, anchor="middle"))
        for li, line in enumerate(pr.get("description_lines", [pr.get("description", "")])[:2]):
            c.add(c.text(px + 18, y0 + 68 + li * 20, line, family="Bricolage Grotesque", weight=500, size=13.5, fill=dark))
        # Language pill + tech chips
        c.add(f'<rect x="{px + 18:.1f}" y="{y0 + 132:.1f}" width="88" height="24" rx="12" fill="{dark}"/>')
        c.add(c.mono(px + 62, y0 + 148, pr.get("language", "Code"), size=11, fill=bg, anchor="middle"))
        tx = px + 18
        for tslug in pr.get("tech", [])[:4]:
            c.add(f'<circle cx="{tx + 12:.1f}" cy="{y0 + 182:.1f}" r="12" fill="{dark}" fill-opacity="0.16"/>')
            c.add(icon_svg(icons, tslug, tx + 4, y0 + 174, 16, color_override=dark))
            tx += 30
        c.add("</a>")
    return c.render()


# ---------------------------------------------------------------------------
# Card 12a: Individual Link Button SVGs (172 x 74, rendered at 13.4% in README)
# ---------------------------------------------------------------------------
def render_link_button(link: dict[str, str], icons: dict[str, dict[str, str]], fonts: FontManager) -> str:
    W, H = 172, 74
    c = Card(W, H, fonts, f"{link['label']} Link")
    c.shell(rx=14)

    accent = link["accent"]
    slug = link["slug"]
    ic = icons[slug]
    icon_col = sanitize_brand_accent(ic["hex"])
    if rel_luminance(icon_col) < 0.08:
        icon_col = TEXT

    c.add_def(
        f'<linearGradient id="undGlow" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{accent}" stop-opacity="0.1"/>'
        f'<stop offset="50%" stop-color="{accent}" stop-opacity="1"/>'
        f'<stop offset="100%" stop-color="{accent}" stop-opacity="0.1"/>'
        "</linearGradient>"
    )
    if not STATIC:
        c.add_keyframes(
            """
            @keyframes glowPulse {
              0%, 100% { opacity: 0.55; transform: scaleX(0.75); }
              50% { opacity: 1; transform: scaleX(1); }
            }
            """
        )
        c.add_css(".btn-glow { transform-box: fill-box; transform-origin: center; animation: glowPulse 2.8s ease-in-out infinite; }")

    c.add(icon_svg(icons, slug, W / 2 - 12, 12, 24, color_override=icon_col))
    c.add(c.text(W / 2, 54, link["label"], family="Bricolage Grotesque", weight=700, size=14, fill=TEXT, anchor="middle"))
    gl_cls = "" if STATIC else ' class="btn-glow"'
    c.add(f'<rect{gl_cls} x="24" y="64" width="{W - 48}" height="3" rx="1.5" fill="url(#undGlow)"/>')

    return c.render()


# ---------------------------------------------------------------------------
# Card 12b: Monospace Typing Footer (1280 x 88)
# ---------------------------------------------------------------------------
def render_footer(fonts: FontManager) -> str:
    W, H = 1280, 88
    c = Card(W, H, fonts, "Footer")
    c.shell()

    msg = USER_CONFIG["footer_text"]
    size = 17.0
    char_w = c.fonts.char_width("Fragment Mono", 400, size)
    total_w = len(msg) * char_w
    tx = (W - total_w) / 2.0
    ty = 50.0

    if STATIC:
        c.add(c.mono(tx, ty, msg, size=size, fill=TEXT, text_length=total_w))
        c.add(f'<rect x="{tx + total_w + 5:.1f}" y="{ty - 15:.1f}" width="10" height="19" rx="2" fill="{TANGERINE}"/>')
    else:
        n = len(msg)
        c.add_def(
            f'<clipPath id="ftrClip">'
            f'<rect class="ftr-rect" x="{tx:.1f}" y="{ty - 22:.1f}" width="{total_w + 12:.1f}" height="32"/>'
            f'</clipPath>'
        )
        c.add_keyframes(
            f"""
            @keyframes ftrType {{
              0%, 5% {{ transform: scaleX(0.001); }}
              52%, 88% {{ transform: scaleX(1); }}
              96%, 100% {{ transform: scaleX(0.001); }}
            }}
            @keyframes ftrCur {{
              0%, 5% {{ transform: translateX(0px); }}
              52%, 88% {{ transform: translateX({total_w + 5:.1f}px); }}
              96%, 100% {{ transform: translateX(0px); }}
            }}
            @keyframes ftrBlink {{
              0%, 49% {{ opacity: 1; }}
              50%, 100% {{ opacity: 0.2; }}
            }}
            """
        )
        c.add_css(f".ftr-rect {{ transform-origin: {tx:.1f}px {ty:.1f}px; animation: ftrType 10s steps({n}, end) infinite; }}")
        c.add_css(f".ftr-cur {{ animation: ftrCur 10s steps({n}, end) infinite; }}")
        c.add_css(".ftr-blk { animation: ftrBlink 0.9s steps(2, end) infinite; }")
        c.add_reduced(f".ftr-rect {{ transform: scaleX(1) !important; }} .ftr-cur {{ transform: translateX({total_w + 6:.1f}px) !important; }}")

        c.add(f'<g clip-path="url(#ftrClip)">{c.mono(tx, ty, msg, size=size, fill=TEXT, text_length=total_w)}</g>')
        c.add(f'<g class="ftr-cur" style="transform: translateX({total_w + 6:.1f}px)"><rect class="ftr-blk" x="{tx:.1f}" y="{ty - 15:.1f}" width="10" height="19" rx="2" fill="{TANGERINE}"/></g>')

    return c.render()


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------
def main() -> int:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    fonts = FontManager()
    icons = load_icons()
    data = gather_all_data()

    outputs: dict[str, str] = {
        "header.svg": render_header(data, icons, fonts),
        "about.svg": render_about(data, fonts),
        "tech_stack.svg": render_tech_stack(icons, fonts),
        "stats.svg": render_stats(data, fonts),
        "languages.svg": render_languages(data, fonts),
        "streak.svg": render_streak(data, fonts),
        "tetris.svg": render_tetris(data, fonts),
        "activity.svg": render_activity(data, fonts),
        "trophies.svg": render_trophies(data, fonts),
        "achievements.svg": render_achievements(data, fonts),
        "competitive.svg": render_competitive(icons, fonts),
        "footer.svg": render_footer(fonts),
    }

    if USER_CONFIG["projects"]:
        outputs["projects.svg"] = render_projects(icons, fonts)

    for link in USER_CONFIG["links"]:
        outputs[link["file"]] = render_link_button(link, icons, fonts)

    for fname, svg_text in outputs.items():
        out_path = CARDS_DIR / fname
        out_path.write_text(svg_text, encoding="utf-8")
        print(f"[ok] wrote {out_path.relative_to(ROOT_DIR)} ({len(svg_text):,} bytes)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
