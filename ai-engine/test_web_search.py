
from retrieval.web_search import TrustedMedicalSearch


def main():
    search_engine = TrustedMedicalSearch()

    results = search_engine.search(
        "What are the symptoms and complications of hypertension?"
    )

    print("\nTrusted medical search results:")

    for result in results:
        print("\nTitle:", result["title"])
        print("URL:", result["url"])
        print("Score:", result["score"])
        print("Content preview:", result["content"][:300])

    print("\nTotal trusted results:", len(results))


if __name__ == "__main__":
    main()
