import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse

from pydantic import BaseModel

from pathlib import Path

# IMPORT MCP TOOLS DIRECTLY
from mcp_server import (
    scrape_github,
    analyze_profile,
    generate_card_html,
    save_card
)

# ============================================
# FASTAPI APP
# ============================================

app = FastAPI(
    title="GitHub Dev Card Generator API"
)

# ============================================
# PATHS
# ============================================

STATIC_DIR = Path(__file__).parent / "static"

FRONTEND_DIR = Path(
    r"C:\Users\ACER\Desktop\adk_agent\github-card-generator\frontend"
)

CARDS_DIR = STATIC_DIR / "cards"

CARDS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ============================================
# STATIC FILES
# ============================================

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# ============================================
# FRONTEND ROUTE
# ============================================

@app.get("/")
async def serve_frontend():

    index_file = FRONTEND_DIR / "index.html"

    return FileResponse(index_file)

# ============================================
# CORS
# ============================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# REQUEST MODEL
# ============================================

class GenerateRequest(BaseModel):

    username: str

# ============================================
# HEALTH ROUTE
# ============================================

@app.get("/health")
async def health():

    return {
        "status": "ok",
        "message": "GitHub Dev Card Generator is healthy"
    }

# ============================================
# GENERATE CARD
# ============================================

@app.post("/generate")
async def generate_card(request: GenerateRequest):

    username = request.username.strip()

    if not username:

        raise HTTPException(
            status_code=400,
            detail="Username is required"
        )

    try:

        print("===================================")
        print("Generating card for:", username)
        print("===================================")

        # STEP 1
        github_data = await scrape_github(username)

        print("GitHub data fetched")

        if "error" in github_data:

            raise HTTPException(
                status_code=404,
                detail=github_data["error"]
            )

        # STEP 2
        analysis = await analyze_profile(github_data)

        print("Profile analyzed")

        # STEP 3
        html = await generate_card_html(
            username,
            github_data,
            analysis
        )

        print("HTML generated")

        # STEP 4
        card_url = await save_card(
            username,
            html
        )

        print("Card saved")

        return {

            "username": username,

            "card_url": card_url,

            "card_html": html,

            "status": "success",

            "message": "Card generated successfully"
        }

    except Exception as e:

        print("======== ERROR ========")
        print(str(e))
        print("=======================")

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ============================================
# OPEN CARD
# ============================================

@app.get("/card/{username}")
async def get_card(username: str):

    file_path = CARDS_DIR / f"{username}.html"

    if not file_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as f:

        html_content = f.read()

    return HTMLResponse(
        content=html_content
    )

# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080
    )