
import httpx

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"


def generate_grounded_answer(question: str, articles: list[dict]) -> str:

    if not articles:
        return "No relevant support articles found. Please ask a human expert."

    context_parts = []

    # Use only the two most relevant articles.
    for index, article in enumerate(articles[:2], start=1):
        context_parts.append(
            f"Article {index}: {article.get('title', 'Untitled')}\n"
            f"URL: {article.get('url', '')}\n"
            f"Content: {article.get('text', '')[:2500]}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are a customer support assistant for Brilliant Directories.

Answer the question using only the support information below.
Give simple step-by-step instructions when possible.
Do not invent information.
Mention the source article title.

SUPPORT INFORMATION:
{context}

CUSTOMER QUESTION:
{question}

ANSWER:
"""

    try:
        response = httpx.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 300,
                    "temperature": 0.2
                }
            },
            timeout=300.0
        )

        response.raise_for_status()

        answer = response.json().get("response", "").strip()

        if not answer:
            return "The AI model returned an empty answer. Please try again."

        return answer

    except (httpx.HTTPError, ValueError) as exc:
        return f"Ollama AI generation failed: {exc}"
