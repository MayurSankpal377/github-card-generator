import os
from pathlib import Path
from dotenv import load_dotenv

from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool import StdioConnectionParams

from mcp import StdioServerParameters

load_dotenv()

MCP_SERVER_PATH = Path(__file__).parent / "mcp_server.py"

SYSTEM_INSTRUCTION = """
You are a GitHub profile analyst.

When the user gives a GitHub username:
1. First call scrape_github
2. Then call analyze_profile
3. Return the final analysis clearly

DO NOT generate HTML.
DO NOT save files.
"""

github_card_agent = LlmAgent(
    model="gemini-1.5-flash",
    name="github_card_agent",
    instruction=SYSTEM_INSTRUCTION,
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="uv",
                    args=["run", "python", str(MCP_SERVER_PATH)],
                    env={
                        **os.environ,
                        "PYTHONPATH": str(Path(__file__).parent)
                    }
                )
            )
        )
    ]
)