# main.py
import json
import time
from typing import List, Dict, Any

from news_api import get_news
from prompt_builder import SYSTEM_PROMPT, build_user_prompt
from ai_analyzer import analyze_article
from ranking import sort_by_relevance
from report import generate_report


def analyze_news_articles() -> List[Dict[str, Any]]:
    articles = get_news()
    results: List[Dict[str, Any]] = []

    print(f"\nAnalyzing {len(articles)} articles...\n")

    for i, article in enumerate(articles):
        title         = article.get("title", "")
        content       = article.get("content", "")
        combined_text = f"{title}\n\n{content}"

        print(f"  [{i+1}/{len(articles)}] {title[:60]}...")

        user_prompt = build_user_prompt(combined_text)
        analysis    = analyze_article(SYSTEM_PROMPT, user_prompt)

        if not analysis.get("headline") or analysis.get("relevance_score", 0) == 0:
            print(f"         Excluded (not AI-relevant)")
            time.sleep(4)
            continue

        analysis["original_title"]   = title
        analysis["original_content"] = content
        results.append(analysis)
        time.sleep(4)

    return sort_by_relevance(results)


if __name__ == "__main__":
    ranked = analyze_news_articles()

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(ranked, f, indent=2)

    generate_report(input_file="output.json", output_file="ai_news_report.json")
