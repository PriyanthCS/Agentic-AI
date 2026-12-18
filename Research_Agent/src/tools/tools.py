import os
import re
import requests
import trafilatura

from datetime import datetime
from dotenv import load_dotenv
from tavily import TavilyClient
from langchain.tools import tool
from bs4 import BeautifulSoup
from readability import Document


# =========================================================
# CONFIGURATION
# =========================================================

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from your .env file")

tavily = TavilyClient(api_key=TAVILY_API_KEY)


# =========================================================
# TOOL 1: WEB SEARCH AGENT
# =========================================================

@tool
def web_search(query: str) -> str:
    """
    Search the web for relevant, recent and reliable information.

    Returns:
        - Title
        - URL
        - Publication date
        - Search snippet
        - Relevance score

    This tool only searches the web.
    It does not scrape or extract full webpage content.
    """

    try:

        current_date = datetime.now().strftime("%Y-%m-%d")

        q = query.lower()

        # Identify queries requiring recent information
        recent_keywords = [
            "latest",
            "recent",
            "today",
            "current",
            "this week",
            "this month",
            "new updates",
            "new developments",
            "announcements",
            "released",
            "release",
            "breaking"
        ]

        news_keywords = [
            "news",
            "headlines",
            "breaking news"
        ]

        is_recent = any(
            keyword in q for keyword in recent_keywords
        )

        is_news = any(
            keyword in q for keyword in news_keywords
        )

        # Select search configuration
        search_topic = "news" if (is_recent or is_news) else "general"

        search_args = {
            "query": query,
            "topic": search_topic,
            "search_depth": "advanced",
            "max_results": 10,
            "include_answer": False
        }

        # Apply date filtering for news searches only
        if search_topic == "news":
            search_args["time_range"] = "month"

        # Execute Tavily search
        results = tavily.search(**search_args)

        search_results = results.get("results", [])

        if not search_results:
            return "No relevant search results found."

        output = []

        for index, result in enumerate(search_results, start=1):

            title = result.get("title", "Unknown")
            url = result.get("url", "Unknown")
            content = result.get("content", "No snippet available")
            published_date = result.get("published_date")
            score = result.get("score", "N/A")

            output.append(
                f"""
RESULT {index}

Title: {title}

URL: {url}

Published Date: {published_date or "Unknown"}

Relevance Score: {score}

Snippet:
{content[:500]}
"""
            )

        final_output = f"""
WEB SEARCH RESULTS

Search Date: {current_date}

User Query: {query}

Search Topic: {search_topic}

Results Found: {len(search_results)}

IMPORTANT:
- Publication dates marked Unknown have not been verified.
- Do not assume undated pages are recent.
- These are search snippets, not full webpage content.
- Use the separate scrape_url tool to extract webpage content.

{"=" * 60}

{"".join(output)}
"""

        return final_output

    except Exception as e:

        return f"Web search failed: {str(e)}"


# =========================================================
# TOOL 2: WEBPAGE CONTENT EXTRACTION AGENT
# =========================================================

@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content from a webpage.

    Extraction priority:
        1. Trafilatura
        2. Readability
        3. BeautifulSoup fallback

    This tool extracts webpage content.
    It does not perform web searches.
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }

    try:

        # ---------------------------------------------
        # STEP 1: FETCH WEBPAGE
        # ---------------------------------------------

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        html = response.text

        # ---------------------------------------------
        # STEP 2: TRAFILATURA EXTRACTION
        # ---------------------------------------------

        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            include_links=False
        )

        if extracted and len(extracted.strip()) > 200:

            cleaned = re.sub(r"\s+", " ", extracted)

            return f"""
EXTRACTION METHOD: Trafilatura

SOURCE URL: {url}

EXTRACTED CONTENT:

{cleaned[:10000]}
"""

        # ---------------------------------------------
        # STEP 3: READABILITY EXTRACTION
        # ---------------------------------------------

        document = Document(html)

        clean_html = document.summary()

        soup = BeautifulSoup(
            clean_html,
            "html.parser"
        )

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
            tag.decompose()

        text = soup.get_text(
            separator=" ",
            strip=True
        )

        if text and len(text.strip()) > 200:

            cleaned = re.sub(r"\s+", " ", text)

            return f"""
EXTRACTION METHOD: Readability

SOURCE URL: {url}

EXTRACTED CONTENT:

{cleaned[:10000]}
"""

        # ---------------------------------------------
        # STEP 4: BEAUTIFULSOUP FALLBACK
        # ---------------------------------------------

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
            "noscript"
        ]):
            tag.decompose()

        text = soup.get_text(
            separator=" ",
            strip=True
        )

        cleaned = re.sub(r"\s+", " ", text)

        if cleaned:

            return f"""
EXTRACTION METHOD: BeautifulSoup

SOURCE URL: {url}

EXTRACTED CONTENT:

{cleaned[:10000]}
"""

        return "Could not extract meaningful content from the webpage."

    except requests.exceptions.Timeout:

        return "Request timed out while scraping the URL."

    except requests.exceptions.HTTPError as e:

        return f"HTTP error occurred: {str(e)}"

    except requests.exceptions.RequestException as e:

        return f"Request failed: {str(e)}"

    except Exception as e:

        return f"Could not scrape URL: {str(e)}"
