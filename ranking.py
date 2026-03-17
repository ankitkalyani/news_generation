# ranking.py
from typing import List, Dict, Any


def sort_by_relevance(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Sort article analysis results by relevance_score (highest first)."""
    return sorted(results, key=lambda r: r.get("relevance_score", 0), reverse=True)


if __name__ == "__main__":
    sample = [
        {"headline": "A", "relevance_score": 2.0},
        {"headline": "B", "relevance_score": 9.2},
        {"headline": "C", "relevance_score": 5.5},
    ]
    for item in sort_by_relevance(sample):
        print(item["relevance_score"], item["headline"])
