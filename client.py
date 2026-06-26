import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)


async def call_mcp_tool(tool_name: str, arguments: dict) -> str:
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments
            )

            return result.content[0].text


async def main():
    user_prompt = input("Ask me: ")

    tools = [
        types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name="get_today_news",
                    description=(
                        "Get today's news from configured sources. "
                        "Category can be business, sports, or all."
                    ),
                    parameters={
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string",
                                "description": "News category: business, sports, or all",
                            }
                        },
                        "required": ["category"],
                    },
                )
            ]
        )
    ]

    try:
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                tools=tools
            ),
        )

        function_call = None

        for part in response.candidates[0].content.parts:
            if part.function_call:
                function_call = part.function_call
                break

        if function_call:
            tool_name = function_call.name
            arguments = dict(function_call.args)

           # print("\nGemini selected MCP tool:", tool_name)
            print("\nGemini selected MCP tool:")
           # print("Arguments:", arguments)

            tool_result = await call_mcp_tool(
                tool_name,
                arguments
            )

            print("\nGenerating summary using Gemini...\n")

            final_response = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"""
You are a professional news summarizer.

User Request:
{user_prompt}

News retrieved from the MCP tool:

{tool_result}

Instructions:

- Extract only actual news articles.
- Ignore menus, advertisements, login links, navigation text and repeated content.
- Start with a one-line overview of today's major updates.
- Group news into categories.
- Use emojis for each category.
- Keep each point to 1-2 sentences.
- Do not invent information.
- End with "That's your news update for today."

Return output like this:

📰 Today's Business Highlights

Here's what's happening today:

🚗 Automotive
• ...

💻 Technology
• ...

📈 Markets
• ...

🌍 Global
• ...

⚡ Quick Updates
• ...

That's your news update for today.
"""
            )

            print("\n==============================")
            print("FINAL ANSWER")
            print("==============================\n")
            print(final_response.text)

        else:
            print("\nGemini Response:\n")
            print(response.text)

    except ClientError as e:
        error_text = str(e)

        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
            print("\nGemini API quota exceeded.")
            print("Please wait 30-60 seconds and try again.")
            print("You are hitting the free-tier request limit.")
        else:
            print("\nGemini API error:")
            print(error_text)

    except Exception as e:
        print("\nUnexpected error:")
        print(e)


if __name__ == "__main__":
    asyncio.run(main())