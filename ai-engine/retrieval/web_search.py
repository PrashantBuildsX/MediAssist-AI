
import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from tavily import TavilyClient


ALLOWED_DOMAINS = [
    "who.int",
    "cdc.gov",
    "medlineplus.gov",
]


class TrustedMedicalSearch:
    """Discover medical information from approved websites."""

    def __init__(self):
        # Load environment variables from ai-engine/.env
        ai_engine_dir = Path(__file__).resolve().parent.parent

        load_dotenv(
            dotenv_path=ai_engine_dir / ".env",
            override=False,
        )

        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError(
                "TAVILY_API_KEY is not configured in ai-engine/.env."
            )

        self.client = TavilyClient(api_key=api_key)

    def search(
        self,
        question: str,
        max_results: int = 5,
    ) -> list[dict]:
        """Search approved medical websites for relevant information."""

        if not question or not question.strip():
            raise ValueError("Search question cannot be empty.")

        if max_results <= 0:
            raise ValueError("max_results must be greater than zero.")

        response = self.client.search(
            query=f"Medical information and guidance about: {question}",
            topic="general",
            search_depth="basic",
            max_results=max_results,
            include_domains=ALLOWED_DOMAINS,
            include_domains_mode="restrict",
            include_raw_content=True,
            include_answer=False,
        )

        trusted_results = []

        for result in response.get("results", []):
            url = result.get("url", "")
            parsed = urlparse(url)
            hostname = (parsed.hostname or "").lower()

            # Accept only HTTPS URLs from approved domains.
            if parsed.scheme != "https":
                continue

            if not any(
                hostname == domain
                or hostname.endswith("." + domain)
                for domain in ALLOWED_DOMAINS
            ):
                continue

            content = (
                result.get("raw_content")
                or result.get("content")
                or ""
            )

            if len(content.strip()) < 200:
                continue

            trusted_results.append({
                "title": result.get("title", "Medical reference"),
                "url": url,
                "content": content.strip(),
                "score": result.get("score"),
            })

        # Remove duplicate URLs.
        unique_results = []
        seen_urls = set()

        for result in trusted_results:
            normalized_url = (
                result["url"].split("#")[0].rstrip("/")
            )

            if normalized_url not in seen_urls:
                seen_urls.add(normalized_url)
                unique_results.append(result)

        return unique_results


if __name__ == "__main__":
    search_engine = TrustedMedicalSearch()

    results = search_engine.search(
        "What are the symptoms and complications of hypertension?"
    )

    print("\nTrusted medical search results:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Title:", result["title"])
        print("URL:", result["url"])
        print("Score:", result["score"])
        print("Content preview:", result["content"][:300])

    print("\nTotal unique results:", len(results))
