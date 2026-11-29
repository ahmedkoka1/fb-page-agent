"""Finds new comments/messages, drafts replies, queues them for approval (or sends in auto mode)."""
from . import config, graph, llm, store


def _queue():
    return store.load("queue.json", [])


def scan():
    seen = set(store.load("seen.json", []))
    queue = _queue()
    new = 0
    items = []
    for post in graph.recent_posts(10):
        for c in graph.comments(post["id"]):
            # skip the page's own replies
            if c.get("from", {}).get("id") == config.PAGE_ID:
                continue
            items.append(("comment", c["id"], c["id"], c.get("message", "")))
    for conv in graph.conversations(20):
        msgs = conv.get("messages", {}).get("data", [])
        if msgs and msgs[0].get("from", {}).get("id") != config.PAGE_ID:
            m = msgs[0]
            items.append(("message", m["id"], m["from"]["id"], m.get("message", "")))
    for kind, item_id, target, text in items:
        if item_id in seen or not text.strip():
            continue
        seen.add(item_id)
        draft = llm.draft_reply(text, kind)
        if draft.strip().upper().startswith("SKIP"):
            continue
        entry = {"kind": kind, "target": target, "incoming": text,
                 "reply": draft, "status": "pending"}
        queue.append(entry)
        new += 1
        if config.REPLY_MODE == "auto":
            send(entry)
    store.save("seen.json", sorted(seen))
    store.save("queue.json", queue)
    return new


def send(entry):
    if entry["kind"] == "comment":
        graph.reply_to_comment(entry["target"], entry["reply"])
    else:
        graph.send_message(entry["target"], entry["reply"])
    entry["status"] = "sent"


def review():
    queue = _queue()
    pending = [q for q in queue if q["status"] == "pending"]
    if not pending:
        print("No pending replies. / مفيش ردود مستنية.")
        return
    for q in pending:
        print("\n--- %s ---\nالرسالة: %s\nالرد المقترح: %s" % (q["kind"], q["incoming"], q["reply"]))
        a = input("[y] ابعت / [e] عدل / [n] تجاهل / [q] خروج: ").strip().lower()
        if a == "q":
            break
        if a == "e":
            q["reply"] = input("الرد الجديد: ").strip()
            a = "y"
        if a == "y":
            try:
                send(q)
                print("تم الإرسال")
            except Exception as e:
                print("فشل:", e)
        elif a == "n":
            q["status"] = "skipped"
    store.save("queue.json", queue)
