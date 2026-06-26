from mcp.server.fastmcp import FastMCP

from config import NEWS_SOURCES
from scraper import fetch_page_text

# Create MCP Server
mcp = FastMCP("Telugu News MCP Server")


@mcp.tool()
def get_today_news(category: str = "all") -> str:
    """
    Get today's news from configured news sources.

    Categories:
    - business
    - sports
    - all
    """

    category = category.lower()

    # Return all configured news
    if category == "all":

        all_news = []

        for source in NEWS_SOURCES.values():

            news = fetch_page_text(source["url"])

            all_news.append(
                f"""
Source : {source['name']}
URL    : {source['url']}

{news}
"""
            )

        return "\n\n----------------------------------------\n\n".join(all_news)

    # Invalid category
    if category not in NEWS_SOURCES:
        return (
            f"Invalid category '{category}'. "
            f"Available categories are: "
            f"{', '.join(NEWS_SOURCES.keys())}"
        )

    # Fetch selected category
    source = NEWS_SOURCES[category]

    news = fetch_page_text(source["url"])

    return f"""
Source : {source['name']}
URL    : {source['url']}

{news}
"""


if __name__ == "__main__":
    mcp.run()