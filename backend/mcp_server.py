import os
import json
import httpx
import google.generativeai as genai

from dotenv import load_dotenv
from typing import Dict, Any
from pathlib import Path
from mcp.server.fastmcp import FastMCP

load_dotenv()

# =========================
# MCP SERVER
# =========================

mcp = FastMCP("GitHubDevCard")

# =========================
# GEMINI
# =========================

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

# =========================
# GITHUB TOKEN
# =========================

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"token {GITHUB_TOKEN}"

# =========================
# SCRAPE GITHUB
# =========================

@mcp.tool()
async def scrape_github(username: str) -> Dict[str, Any]:

    async with httpx.AsyncClient(headers=HEADERS) as client:

        user_resp = await client.get(f"https://api.github.com/users/{username}")

        if user_resp.status_code != 200:
            return {"error": f"User {username} not found"}

        user_data = user_resp.json()

        repos_resp = await client.get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=100"
        )

        repos = repos_resp.json() if repos_resp.status_code == 200 else []

        top_repos = sorted(
            repos,
            key=lambda x: x.get("stargazers_count", 0),
            reverse=True
        )[:4]

        formatted_repos = [
            {
                "name": r.get("name"),
                "stars": r.get("stargazers_count"),
                "language": r.get("language"),
            }
            for r in top_repos
        ]

        languages = {}
        for r in repos:
            lang = r.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + 1

        sorted_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)

        return {
            "name": user_data.get("name") or username,
            "bio": user_data.get("bio"),
            "avatar_url": user_data.get("avatar_url"),
            "public_repos": user_data.get("public_repos"),
            "followers": user_data.get("followers"),
            "top_repos": formatted_repos,
            "most_used_languages": [l[0] for l in sorted_languages[:5]],
        }

# =========================
# ANALYZE PROFILE
# =========================

@mcp.tool()
async def analyze_profile(github_data: Dict[str, Any]) -> Dict[str, Any]:

    if "error" in github_data:
        return github_data

    prompt = f"""
    Analyze GitHub profile and return JSON:

    {json.dumps(github_data)}

    {{
        "developer_vibe": "...",
        "top_skills": ["...", "...", "..."],
        "fun_fact": "...",
        "card_theme": "hacker"
    }}
    """

    response = model.generate_content(prompt)

    try:
        text = response.text.strip()

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()

        return json.loads(text)

    except Exception:
        return {
            "developer_vibe": "Creative developer",
            "top_skills": github_data.get("most_used_languages", ["Python"])[:3],
            "fun_fact": "Loves building projects.",
            "card_theme": "hacker"
        }

# =========================
# GENERATE HTML (COMPACT CARD)
# =========================

@mcp.tool()
async def generate_card_html(username: str, github_data: Dict[str, Any], analysis: Dict[str, Any]) -> str:

    theme_colors = {
        "hacker": {"bg": "#0b1120", "card": "#111827", "text": "#f8fafc", "accent": "#6366f1"},
        "builder": {"bg": "#0f172a", "card": "#1e293b", "text": "#f8fafc", "accent": "#3b82f6"},
        "researcher": {"bg": "#111827", "card": "#1f2937", "text": "#f8fafc", "accent": "#8b5cf6"},
    }

    theme = theme_colors.get(analysis.get("card_theme", "builder"), theme_colors["builder"])

    # SKILLS (compact)
    skills_html = "".join([
        f"""
        <span style="
            background:{theme['accent']}22;
            color:{theme['text']};
            padding:4px 10px;
            border-radius:14px;
            font-size:12px;
            margin:3px;
            display:inline-block;
            border:1px solid {theme['accent']}55;
        ">{skill}</span>
        """
        for skill in analysis.get("top_skills", [])[:4]
    ])

    # REPOS (ONLY 2 for compact card)
    repos_html = "".join([
        f"""
        <div style="
            background:rgba(255,255,255,0.04);
            padding:10px;
            border-radius:10px;
            margin-bottom:8px;
        ">
            <div style="font-weight:600; font-size:14px;">
                {repo['name']}
            </div>
            <div style="font-size:12px; color:#94a3b8;">
                {repo.get('language','N/A')} ⭐ {repo.get('stars',0)}
            </div>
        </div>
        """
        for repo in github_data.get("top_repos", [])[:2]
    ])

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{username} Dev Card</title>
    </head>

    <body style="
        margin:0;
        background:{theme['bg']};
        display:flex;
        justify-content:center;
        align-items:center;
        height:100vh;
        font-family:Arial;
    ">

    <div style="
        width:360px;
        max-height:520px;
        overflow:hidden;
        background:{theme['card']};
        border-radius:18px;
        padding:18px;
        color:{theme['text']};
        border:1px solid {theme['accent']};
        box-shadow:0 0 20px {theme['accent']}55;
    ">

        <!-- HEADER -->
        <div style="display:flex; gap:12px; align-items:center;">
            <img src="{github_data.get('avatar_url')}"
                style="width:60px;height:60px;border-radius:50%;border:2px solid {theme['accent']};">

            <div>
                <h2 style="margin:0;font-size:18px;">
                    {github_data.get('name')}
                </h2>
                <div style="font-size:12px;color:#94a3b8;">
                    @{username}
                </div>
            </div>
        </div>

        <!-- VIBE -->
        <p style="font-size:13px;color:#cbd5e1;margin:10px 0;">
            {analysis.get("developer_vibe")}
        </p>

        <!-- SKILLS -->
        <div style="margin-bottom:10px;">
            {skills_html}
        </div>

        <!-- STATS -->
        <div style="
            display:flex;
            justify-content:space-between;
            font-size:13px;
            background:rgba(255,255,255,0.03);
            padding:10px;
            border-radius:10px;
            margin-bottom:10px;
        ">
            <div>📦 {github_data.get("public_repos")}</div>
            <div>👥 {github_data.get("followers")}</div>
        </div>

        <!-- TOP REPOS -->
        <div>
            <h4 style="margin:8px 0;color:{theme['accent']};font-size:13px;">
                Top Projects
            </h4>
            {repos_html}
        </div>

        <!-- FUN FACT -->
        <div style="
            margin-top:10px;
            font-size:12px;
            color:#cbd5e1;
            border-top:1px solid rgba(255,255,255,0.08);
            padding-top:8px;
        ">
            💡 {analysis.get("fun_fact")}
        </div>

    </div>

    </body>
    </html>
    """

    return html

# =========================
# SAVE CARD
# =========================

@mcp.tool()
async def save_card(username: str, html: str) -> str:

    cards_dir = Path(__file__).parent / "static" / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    file_path = cards_dir / f"{username}.html"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    return f"/static/cards/{username}.html"

# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":
    mcp.run()