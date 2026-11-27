import json
import argparse
from typing import Dict, Any, List
from signal_analyzer import build_grok_prompt, process_posts

def generate_grok_payload(twitter_handle: str, raw_json_path: str, output_path: str = "grok_payload.json") -> Dict[str, Any]:
    """Reads raw scraped or manual post JSON and outputs a formatted Grok payload."""
    try:
        with open(raw_json_path, "r") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[!] Error reading input JSON file {raw_json_path}: {e}")
        return {}

    posts = data.get("posts", data) if isinstance(data, dict) else data
    
    grok_prompt = build_grok_prompt(twitter_handle, posts)
    cleaned_posts = process_posts(posts, twitter_handle)

    payload = {
        "target_handle": twitter_handle.replace("@", ""),
        "total_posts_analyzed": len(cleaned_posts),
        "grok_prompt": grok_prompt,
        "raw_posts": cleaned_posts
    }

    with open(output_path, "w") as f:
        json.dump(payload, f, indent=2)

    print(f"[+] Grok payload successfully exported to: {output_path}")
    return payload

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="yappershub-signal-core: Grok Formatter Utility")
    parser.add_argument("--handle", type=str, required=True, help="Twitter/X handle to analyze (e.g. yappershub)")
    parser.add_argument("--input", type=str, required=True, help="Path to input JSON file containing posts")
    parser.add_argument("--output", type=str, default="grok_payload.json", help="Path to output Grok payload file")
    
    args = parser.parse_args()
    generate_grok_payload(args.handle, args.input, args.output)
