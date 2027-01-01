"""Uploads the next video in videos/ to YouTube, timed for 6:00 AM India time.
python upload.py            daily run
python upload.py --test     private test upload; does not use up the queue
python upload.py --dry-run  only shows what would happen
"""
import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parent
DONE = ROOT / "done.json"
IST = timezone(timedelta(hours=5, minutes=30))
PUBLISH_HOUR = 6


def next_video(done):
    for video in sorted((ROOT / "videos").glob("*.mp4")):
        if video.stem not in done:
            return video
    return None


def load_meta(video):
    meta = json.loads(video.with_suffix(".json").read_text(encoding="utf-8"))
    if not 0 < len(meta["title"]) <= 100:
        raise SystemExit(f"{video.stem}: title must be 1-100 characters")
    return meta


def build_status(now, test=False):
    status = {"selfDeclaredMadeForKids": True, "privacyStatus": "private"}
    if test:
        return status
    local = now.astimezone(IST)
    target = local.replace(hour=PUBLISH_HOUR, minute=0, second=0, microsecond=0)
    if local.hour >= 12:  # evening run: aim for tomorrow morning
        target += timedelta(days=1)
    if now < target - timedelta(minutes=10):
        status["publishAt"] = target.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    else:  # GitHub started late: publish straight away
        status["privacyStatus"] = "public"
    return status


def service():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN"]))
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def recent_titles(yt):
    channel = yt.channels().list(part="contentDetails,snippet", mine=True).execute()["items"][0]
    print("Channel:", channel["snippet"]["title"])
    playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    try:
        items = yt.playlistItems().list(part="snippet", playlistId=playlist, maxResults=50).execute()["items"]
    except Exception as err:
        if getattr(getattr(err, "resp", None), "status", None) == 404:  # channel has no videos yet
            return set()
        raise
    return {i["snippet"]["title"] for i in items}


def upload(yt, video, meta, status):
    from googleapiclient.http import MediaFileUpload
    body = {"snippet": {"title": meta["title"], "description": meta["description"], "tags": meta.get("tags", []),
                        "categoryId": "1", "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": status}
    request = yt.videos().insert(part="snippet,status", body=body, notifySubscribers=True,
                                 media_body=MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 << 20, resumable=True))
    response = None
    while response is None:
        _, response = request.next_chunk(num_retries=4)
    return response["id"]


def main(args, yt=None, now=None):
    test, dry = "--test" in args, "--dry-run" in args
    done = json.loads(DONE.read_text())
    video = next_video(done)
    if video is None:
        raise SystemExit("Queue is empty: add new videos to videos/")
    meta, status = load_meta(video), build_status(now or datetime.now(timezone.utc), test)
    if test:
        meta["title"] = "TEST " + meta["title"][:90]
    print("Video:", video.name, "|", meta["title"], "|", status)
    if dry:
        return
    yt = yt or service()
    if meta["title"] in recent_titles(yt):
        print("Already on the channel, not uploading again.")
    else:
        print("Uploaded: https://youtu.be/" + upload(yt, video, meta, status))
    if not test:
        done.append(video.stem)
        DONE.write_text(json.dumps(done, indent=2) + "\n")
        left = len([v for v in (ROOT / "videos").glob("*.mp4") if v.stem not in done])
        print(f"::{'warning' if left < 3 else 'notice'}::{left} videos left in the queue")


if __name__ == "__main__":
    main(sys.argv[1:])
