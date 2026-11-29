"""Thin client for the official Meta Graph API (Pages). No scraping, no browser."""
import requests
from . import config


class GraphError(Exception):
    pass


def _url(path):
    return f"https://graph.facebook.com/{config.GRAPH_VERSION}/{path.lstrip('/')}"


def _call(method, path, **params):
    if not config.TOKEN:
        raise GraphError("FB_PAGE_ACCESS_TOKEN is empty. See README step 3.")
    params["access_token"] = config.TOKEN
    r = requests.request(method, _url(path),
                         **({"params": params} if method == "GET" else {"data": params}),
                         timeout=30)
    data = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in data:
        err = data.get("error", {})
        raise GraphError(f"{r.status_code}: {err.get('message', r.text)} (code {err.get('code')})")
    return data


def publish_post(message, scheduled_unix=None):
    p = {"message": message}
    if scheduled_unix:
        p.update(published="false", scheduled_publish_time=int(scheduled_unix))
    return _call("POST", f"{config.PAGE_ID}/feed", **p)


def recent_posts(limit=10):
    return _call("GET", f"{config.PAGE_ID}/posts", fields="id,message,created_time",
                 limit=limit).get("data", [])


def comments(post_id, limit=50):
    return _call("GET", f"{post_id}/comments",
                 fields="id,message,from,created_time,comment_count",
                 order="reverse_chronological", limit=limit).get("data", [])


def reply_to_comment(comment_id, message):
    return _call("POST", f"{comment_id}/comments", message=message)


def conversations(limit=20):
    return _call("GET", f"{config.PAGE_ID}/conversations", platform="messenger",
                 fields="id,updated_time,messages.limit(1){id,message,from,created_time}",
                 limit=limit).get("data", [])


def send_message(psid, text):
    # Messenger allows replies only within 24h of the user's last message.
    import json
    return _call("POST", f"{config.PAGE_ID}/messages",
                 recipient=json.dumps({"id": psid}),
                 message=json.dumps({"text": text}),
                 messaging_type="RESPONSE")
