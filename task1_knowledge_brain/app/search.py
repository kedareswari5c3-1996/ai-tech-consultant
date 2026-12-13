
import json
import re
from pathlib import Path

from app.rag import generate_grounded_answer

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "articles.json"

STOP_WORDS = {
    "the", "and", "for", "are", "what", "how", "can", "does",
    "with", "from", "this", "that", "you", "your", "have",
    "is", "a", "an", "to", "of", "in", "on", "i", "my",
    "please", "tell", "me", "about"
}


def search_articles(question: str, limit: int = 3) -> list[dict]:
    """Find relevant articles using keyword matching."""

    if not DATA_FILE.exists():
        return []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        articles = json.load(file)

    # If the database contains individual Brilliant Directories
    # articles, prioritize those. Otherwise, allow test/sample URLs.
    support_articles = [
        article for article in articles
        if "/support/solutions/articles/" in article.get("url", "")
    ]

    if support_articles:
        articles = support_articles

    words = set(re.findall(r"\b[a-z0-9]+\b", question.lower()))
    words -= STOP_WORDS

    if not words:
        return []

    results = []

    for article in articles:
        title = article.get("title", "")
        content = article.get("text", "")
        article_url = article.get("url", "")

        title_lower = title.lower()
        content_lower = content.lower()

        title_matches = sum(
            len(re.findall(r"\b" + re.escape(word) + r"\b", title_lower))
            for word in words
        )

        content_matches = sum(
            len(re.findall(r"\b" + re.escape(word) + r"\b", content_lower))
            for word in words
        )

        score = (title_matches * 20) + content_matches

        if score >= 30:
            results.append({
                "title": title,
                "url": article_url,
                "score": score,
                "snippet": content[:500],
                "text": content[:18000],
            })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:limit]


def answer_question(question: str) -> dict:
    """Generate an AI answer using retrieved articles."""

    if not question.strip():
        return {
            "answer": "Please enter a question.",
            "sources": [],
        }

    results = search_articles(question)

    if not results:
        return {
            "answer": (
                "I could not find relevant information in the saved "
                "support articles. Please ask a human expert."
            ),
            "sources": [],
        }

    answer = generate_grounded_answer(question, results)

    sources = [
        {
            "title": item["title"],
            "url": item["url"],
            "snippet": item["snippet"],
        }
        for item in results
    ]

    return {
        "answer": answer,
        "sources": sources,
    }
