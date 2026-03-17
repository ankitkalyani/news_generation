# prompt_builder.py
from textwrap import dedent

SYSTEM_PROMPT = dedent("""
    You are an expert AI news analyst and content strategist.
    Your job is to analyze a news article and extract structured data
    for a professional social media content pipeline.

    DOMAIN FOCUS — use ONLY these strings in the sectors[] field:
      agentic_ai       : Agentic systems, autonomous pipelines, multi-agent
      enterprise_ops   : Enterprise automation, workflow intelligence
      edtech           : AI in education, adaptive learning, EdTech platforms
      pcb_hardware     : AI + hardware, embedded AI, PCB design automation
      fintech_trading  : AI trading algorithms, financial automation

    SCORING WEIGHTS (relevance_score = sum, max 10):
      company_tier    : OpenAI/Google/NVIDIA/Meta/Microsoft/Apple = 3
                        Other named tech company = 1
                        No named company = 0
      impact_type     : Breakthrough or product launch = 3
                        Funding or partnership = 2
                        Industry commentary = 1
      domain_match    : Matches 2+ domain focus areas = 2
                        Matches 1 domain focus area = 1
                        No match = 0
      trending_signal : Widely discussed on X/LinkedIn/tech media = 0 to 2

    EXCLUSION RULE:
      Return an empty JSON object {} if ALL three are true:
        (a) No named company or product mentioned
        (b) No enterprise or workflow use case mentioned
        (c) Audience is clearly research or academic only
      Also return {} for articles with zero AI relevance (pure finance,
      sports, politics with no AI angle).

    OUTPUT FORMAT:
      Return ONLY valid JSON. No preamble, no markdown fences, no commentary.
""").strip()


def build_user_prompt(article_text: str) -> str:
    return dedent(f"""
        Analyze the following news article and return a JSON object
        matching this exact schema:

        {{
          "headline":          "string — concise title, max 15 words",
          "summary":           "string — 2-3 sentence plain-language summary",
          "relevance_score":   "number — 0.0 to 10.0 (sum of scoring weights)",
          "score_breakdown":   {{
            "company_tier":    "number",
            "impact_type":     "number",
            "domain_match":    "number",
            "trending_signal": "number"
          }},
          "sectors":           ["array of matching domain focus label strings"],
          "engagement_reason": "string — why this generates discussion (1-2 sentences)",
          "workflow_angle":    "string — how this shifts tools to agentic workflows (1-2 sentences)",
          "linkedin_hook":     "string — one compelling question for a LinkedIn audience"
        }}

        NEWS ARTICLE:
        \"\"\"{article_text}\"\"\"
    """).strip()


if __name__ == "__main__":
    print(build_user_prompt("Test article about AI agents."))
