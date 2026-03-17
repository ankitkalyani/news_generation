# report.py  ──  Auto-organizes reports into a reports/ folder
import json
import os
from datetime import datetime


def generate_report(input_file="output.json", output_file=None):
    """
    Saves each day's report into a reports/ subfolder automatically.
    You never need to delete or rename anything.
    """

    # Create reports/ folder if it doesn't exist
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)

    # Auto-generate dated filename inside reports/
    today = datetime.now().strftime("%Y-%m-%d")
    if output_file is None:
        output_file = os.path.join(reports_dir, f"ai_news_report_{today}.json")

    with open(input_file, "r", encoding="utf-8") as f:
        raw = json.load(f)

    relevant = [a for a in raw if a.get("relevance_score", 0) > 0]

    report = {
        "report_title": "AI News Intelligence Report",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "date":         today,
        "summary": {
            "total_articles_analyzed": len(raw),
            "relevant_ai_articles":    len(relevant),
            "excluded_non_ai":         len(raw) - len(relevant),
            "top_score":               relevant[0]["relevance_score"] if relevant else 0,
        },
        "top_articles": []
    }

    for rank, article in enumerate(relevant, start=1):
        report["top_articles"].append({
            "rank":            rank,
            "headline":        article.get("headline", ""),
            "relevance_score": article.get("relevance_score", 0),
            "sectors":         article.get("sectors", []),
            "summary":         article.get("summary", ""),
            "why_it_matters":  article.get("engagement_reason", ""),
            "workflow_angle":  article.get("workflow_angle", ""),
            "linkedin_hook":   article.get("linkedin_hook", ""),
            "score_breakdown": article.get("score_breakdown", {}),
        })

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Print summary
    print(f"\n{'='*55}")
    print(f"  AI NEWS REPORT — {report['generated_at']}")
    print(f"{'='*55}")
    print(f"  Articles analyzed : {report['summary']['total_articles_analyzed']}")
    print(f"  Relevant AI news  : {report['summary']['relevant_ai_articles']}")
    print(f"  Excluded (non-AI) : {report['summary']['excluded_non_ai']}")
    print(f"{'='*55}\n")
    for a in report["top_articles"]:
        print(f"  #{a['rank']}  [{a['relevance_score']}/10]  {a['headline']}")
        print(f"      Sectors : {', '.join(a['sectors'])}")
        print(f"      Hook    : {a['linkedin_hook']}\n")
    print(f"  Report saved → {output_file}\n")

    # Show all saved reports so far
    all_reports = sorted(os.listdir(reports_dir))
    print(f"  All reports in reports/ folder ({len(all_reports)} total):")
    for r in all_reports:
        print(f"    • {r}")
    print()

    return report


if __name__ == "__main__":
    generate_report()
