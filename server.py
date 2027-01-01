import os
import tempfile
import requests
from fastmcp import FastMCP
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

mcp = FastMCP("YouTube Shorts Uploader")

def _get_youtube_service():
    client_id = os.environ["GOOGLE_CLIENT_ID"]
    client_secret = os.environ["GOOGLE_CLIENT_SECRET"]
    refresh_token = os.environ["GOOGLE_REFRESH_TOKEN"]
    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    return build("youtube", "v3", credentials=creds)

@mcp.tool()
def upload_youtube_short(
    video_url: str,
    title: str,
    description: str = "",
    tags: list[str] | None = None,
    privacy_status: str = "unlisted",
    made_for_kids: bool = False,
) -> dict:
    """Download an MP4 from video_url and upload it as a YouTube Short."""
    if privacy_status not in ("public", "unlisted", "private"):
        raise ValueError("privacy_status must be 'public', 'unlisted', or 'private'")

    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=True) as tmp:
        with requests.get(video_url, stream=True, timeout=120) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    tmp.write(chunk)
        tmp.flush()

        youtube = _get_youtube_service()
        body = {
            "snippet": {
                "title": title[:100],
                "description": description,
                "tags": tags or ["Shorts", "TamilShorts"],
                "categoryId": "28",  # Science & Technology
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": made_for_kids,
            },
        }
        media = MediaFileUpload(tmp.name, mimetype="video/mp4", resumable=True)
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media,
        )
        response = None
        while response is None:
            _, response = request.next_chunk()

    video_id = response.get("id")
    return {
        "video_id": video_id,
        "url": f"https://www.youtube.com/shorts/{video_id}",
        "privacy_status": privacy_status,
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port, path="/mcp")
