import os
import re
from youtube_transcript_api import YouTubeTranscriptApi

api = YouTubeTranscriptApi()


def extract_video_id(url: str) -> str:
    """Extract 11-character YouTube video ID from various URL formats."""
    # Matches watch?v=..., youtu.be/..., shorts/..., embed/..., or plain 11-char ID (handling ?, &, #, / or end)
    pattern = r"(?:v=|\/embed\/|\/shorts\/|youtu\.be\/|^)([a-zA-Z0-9_-]{11})(?:[?&#/]|$)"
    match = re.search(pattern, url.strip())
    if match:
        return match.group(1)
    raise ValueError(f"Invalid YouTube URL or video ID: {url}")


def chunk_extractor(url: str) -> dict:
    try:
        video_id = extract_video_id(url)
        
        # Support YouTubeTranscriptApi fetching
        if hasattr(api, "fetch"):
            response = api.fetch(video_id, languages=["hi", "en"])
        else:
            response = YouTubeTranscriptApi.get_transcript(video_id, languages=["hi", "en"])

        response_text = " ".join(
            line.text if hasattr(line, "text") else line.get("text", "")
            for line in response
        )
        print(f"Extracted transcript for video ID: {video_id}")
        return {
            "text": response_text,
            "video_id": video_id
        }

    except Exception as e:
        print(f"Error extracting transcript: {e}")
        raise Exception(f"Failed to extract transcript: {e}")


if __name__ == "__main__":
    result = chunk_extractor("https://www.youtube.com/watch?v=4JofSJIrjwU")
    print(result)



