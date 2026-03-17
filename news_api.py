# news_api.py  ──  Strict AI-only news from 3 sources
import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

NEWSAPI_COUNT    = 20
GNEWS_COUNT      = 19
HACKERNEWS_COUNT = 19

# ── Strict AI-only keywords for pre-filtering ───────────────────
AI_KEYWORDS = [
    "artificial intelligence", "machine learning", "deep learning",
    "large language model", "llm", "generative ai", "openai", "chatgpt",
    "gemini", "claude", "gpt", "copilot", "nvidia ai", "google ai",
    "meta ai", "microsoft ai", "anthropic", "hugging face", "mistral",
    "ai model", "ai agent", "agentic", "ai chip", "ai startup",
    "ai funding", "ai tool", "neural network", "ai research",
    "ai automation", "ai workflow", "ai assistant", "foundation model",
    "transformer model", "computer vision", "natural language processing",
    "nlp", "reinforcement learning", "ai regulation", "ai policy",
]

def _is_ai_relevant(title: str, content: str) -> bool:
    """Return True only if title or content contains a strong AI keyword."""
    text = (title + " " + content).lower()
    return any(kw in text for kw in AI_KEYWORDS)


# ── SOURCE 1: NewsAPI ────────────────────────────────────────────
def _fetch_newsapi() -> List[Dict[str, str]]:
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        print("  [!] NEWS_API_KEY missing — skipping NewsAPI")
        return []
    try:
        response = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                # Strict query — must contain these exact phrases
                "q":        '"artificial intelligence" OR "machine learning" OR "large language model" OR "generative AI" OR "OpenAI" OR "ChatGPT" OR "Gemini AI" OR "AI model"',
                "language": "en",
                "sortBy":   "publishedAt",
                "pageSize": NEWSAPI_COUNT,
                "apiKey":   api_key,
            },
            timeout=10
        )
        response.raise_for_status()
        articles = []
        for item in response.json().get("articles", []):
            title   = item.get("title", "").strip()
            content = (item.get("description") or item.get("content") or "").strip()
            if title and title != "[Removed]" and _is_ai_relevant(title, content):
                articles.append({"title": title, "content": content, "source": "NewsAPI"})
        print(f"  NewsAPI    → {len(articles)} AI articles fetched")
        return articles
    except Exception as e:
        print(f"  [!] NewsAPI error: {e}")
        return []


# ── SOURCE 2: GNews ──────────────────────────────────────────────
def _fetch_gnews() -> List[Dict[str, str]]:
    api_key = os.getenv("GNEWS_API_KEY")
    if not api_key:
        print("  [!] GNEWS_API_KEY missing — skipping GNews")
        return []
    try:
        response = requests.get(
            "https://gnews.io/api/v4/search",
            params={
                "q":      '"artificial intelligence" OR "AI model" OR "machine learning" OR "OpenAI" OR "ChatGPT" OR "LLM"',
                "lang":   "en",
                "sortby": "publishedAt",
                "max":    GNEWS_COUNT,
                "apikey": api_key,
            },
            timeout=10
        )
        response.raise_for_status()
        articles = []
        for item in response.json().get("articles", []):
            title   = item.get("title", "").strip()
            content = (item.get("description") or item.get("content") or "").strip()
            if title and _is_ai_relevant(title, content):
                articles.append({"title": title, "content": content, "source": "GNews"})
        print(f"  GNews      → {len(articles)} AI articles fetched")
        return articles
    except Exception as e:
        print(f"  [!] GNews error: {e}")
        return []


# ── SOURCE 3: Hacker News ────────────────────────────────────────
def _fetch_hackernews() -> List[Dict[str, str]]:
    try:
        ids_response = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json",
            timeout=10
        )
        ids_response.raise_for_status()
        top_ids = ids_response.json()[:50]

        articles = []
        for story_id in top_ids:
            if len(articles) >= HACKERNEWS_COUNT:
                break
            try:
                item  = requests.get(
                    f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
                    timeout=5
                ).json()
                title = item.get("title", "").strip()
                url   = item.get("url", "")
                if title and _is_ai_relevant(title, ""):
                    articles.append({
                        "title":   title,
                        "content": f"Trending on Hacker News. URL: {url}",
                        "source":  "HackerNews"
                    })
            except Exception:
                continue

        print(f"  HackerNews → {len(articles)} AI articles found")
        return articles
    except Exception as e:
        print(f"  [!] HackerNews error: {e}")
        return []


# ── DEDUPLICATE ──────────────────────────────────────────────────
def _deduplicate(articles: List[Dict[str, str]]) -> List[Dict[str, str]]:
    seen, unique = set(), []
    for article in articles:
        key = " ".join(article["title"].lower().split()[:6])
        if key not in seen:
            seen.add(key)
            unique.append(article)
    return unique


# ── MAIN ─────────────────────────────────────────────────────────
def get_news() -> List[Dict[str, str]]:
    print("  Fetching AI-only news from all sources...")
    print("  " + "-"*40)
    all_articles = _fetch_newsapi() + _fetch_gnews() + _fetch_hackernews()
    unique = _deduplicate(all_articles)
    print("  " + "-"*40)
    print(f"  Total unique AI articles → {len(unique)}\n")
    return unique


if __name__ == "__main__":
    articles = get_news()
    for i, a in enumerate(articles, 1):
        print(f"[{i}] [{a['source']}] {a['title']}")
