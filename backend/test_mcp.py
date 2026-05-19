import asyncio
import json
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()

async def test_mcp():
    # Parameters for the MCP server
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
        env={**os.environ, "PYTHONPATH": "."}
    )

    print("Connecting to MCP server...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Scrape GitHub for 'torvalds'
            print("Step 1: Scraping GitHub for 'torvalds'...")
            scrape_result = await session.call_tool("scrape_github", {"username": "torvalds"})
            if not scrape_result.content or scrape_result.isError:
                 print(f"Error in scrape_github: {scrape_result}")
                 return
            
            # FastMCP tools return content as a list of TextContent/ImageContent/etc.
            github_data = json.loads(scrape_result.content[0].text)
            print("Scrape successful.")

            # 2. Analyze profile
            print("Step 2: Analyzing profile...")
            analysis_result = await session.call_tool("analyze_profile", {"github_data": github_data})
            if not analysis_result.content or analysis_result.isError:
                print(f"Error in analyze_profile: {analysis_result}")
                return
            
            analysis = json.loads(analysis_result.content[0].text)
            print("Analysis successful.")

            # 3. Generate HTML card
            print("Step 3: Generating HTML card...")
            html_result = await session.call_tool("generate_card_html", {
                "username": "torvalds",
                "github_data": github_data,
                "analysis": analysis
            })
            if not html_result.content or html_result.isError:
                print(f"Error in generate_card_html: {html_result}")
                return
            
            print("HTML Generation successful.")

            # 4. Print results
            print("\n--- Test Results ---")
            print(f"Card Theme: {analysis.get('card_theme')}")
            print(f"Developer Vibe: {analysis.get('developer_vibe')}")
            print("--------------------\n")

if __name__ == "__main__":
    asyncio.run(test_mcp())
