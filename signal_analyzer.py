import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

def clean_tweet(text: str) -> str:
    """Clean tweet/post content by removing links and extra whitespace."""
    if not text:
        return ""
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"www\.\S+", "", text)
    return re.sub(r"\s+", " ", text).strip()

def process_posts(posts: List[Dict[str, Any]], twitter_handle: str, days_limit: int = 7) -> List[Dict[str, Any]]:
    """Filter, clean, and format raw post items into a structured list."""
    cleaned_posts = []
    cutoff_date = datetime.now().date() - timedelta(days=days_limit)
    
    for item in posts:
        text = clean_tweet(item.get("text", ""))
        if not text:
            continue
            
        author = item.get("author", twitter_handle).replace("@", "")
        if author.lower() != twitter_handle.lower().replace("@", ""):
            continue
            
        post_date_str = item.get("date", str(datetime.now().date()))
        cleaned_posts.append({
            "id": str(item.get("id", "")),
            "text": text,
            "author": author,
            "date": post_date_str,
            "views": item.get("views", 0),
            "likes": item.get("likes", 0),
            "reposts": item.get("reposts", 0),
            "replies": item.get("replies", 0),
        })
        
    return cleaned_posts

def build_grok_prompt(twitter_handle: str, posts: List[Dict[str, Any]]) -> str:
    """
    Generates a structured prompt optimized for Grok (xAI) analysis to score 
    Yap vs. Lap, signal quality, and verifiable receipts.
    """
    clean_handle = twitter_handle.replace("@", "")
    processed = process_posts(posts, clean_handle)
    
    if not processed:
        return f"No posts found for @{clean_handle} within the given window."

    # Group posts by date
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for p in processed:
        grouped.setdefault(p["date"], []).append(p)

    formatted_posts_text = ""
    for post_date in sorted(grouped.keys(), reverse=True):
        formatted_posts_text += f"\n--- Date: {post_date} ---\n"
        for item in grouped[post_date]:
            metrics = f"[Views: {item['views']} | Likes: {item['likes']} | Reposts: {item['reposts']}]"
            formatted_posts_text += f"- {metrics}: {item['text']}\n"

    grok_prompt = f"""You are a senior Solana & Crypto Twitter (CT) intelligence evaluator analyzing user @{clean_handle}.
Your job is to separate real CT contributors ("yappers") from empty hype farmers ("lappers").

Evaluate the following recent posts from @{clean_handle}:

{formatted_posts_text}

### Evaluation Criteria:
1. **Yap vs. Lap Score (0 - 100):** (0 = Superficial farmer / empty engagement; 100 = High-conviction alpha / real builder).
2. **Receipt Verification:** Are there verifiable transaction signatures, GitHub links, live code, or clear receipts provided?
3. **Sentiment & Market Stance:** Overall directional bias (Bullish/Bearish/Neutral score 0-100).
4. **Hindsight Bias & Noise Level:** Does this account post after price pumps (hindsight cap) or share actionable upfront thesis?

### Required Output Format:
Return ONLY a valid JSON object matching this exact schema:
{{
  "handle": "{clean_handle}",
  "yap_vs_lap_score": 0-100,
  "verdict": "REAL YAPPER" or "FAKE LAPPER" or "NEUTRAL",
  "sentiment_score": 0-100,
  "has_verifiable_receipts": true/false,
  "key_findings": ["point 1", "point 2"],
  "grok_summary": "Short 2-sentence executive breakdown."
}}
"""
    return grok_prompt.strip()

if __name__ == "__main__":
    sample_data = [
        {"id": "1", "text": "Building open-source tools on Solana. Check the repo: github.com/yappershub", "author": "yappershub", "date": "2026-11-27", "views": 2200, "likes": 40, "reposts": 5},
        {"id": "2", "text": "LFG 100x coming soon buy now!", "author": "yappershub", "date": "2026-11-27", "views": 500, "likes": 2, "reposts": 0}
    ]
    prompt = build_grok_prompt("yappershub", sample_data)
    print("=== GENERATED GROK PROMPT ===")
    print(prompt)
