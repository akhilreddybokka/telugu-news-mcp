import requests
from bs4 import BeautifulSoup

def fetch_page_text(url):

    headers = {
        "User-Agent":"Mozilla/5.0"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    for tag in soup(["script","style","noscript"]):
        tag.decompose()

    lines = [
        line.strip()
        for line in soup.get_text(
            separator="\n"
        ).splitlines()
        if line.strip()
    ]

    return "\n".join(lines[:100])