"""Weekly post: topic comes from state/topics.json (you add topics), reviewed before publishing."""
import time
from . import graph, llm, store


def add_topic(topic):
    t = store.load("topics.json", [])
    t.append(topic)
    store.save("topics.json", t)
    print("تمت إضافة الموضوع. المواضيع المستنية:", len(t))


def prepare():
    topics = store.load("topics.json", [])
    if not topics:
        print("مفيش مواضيع. ضيف موضوع: python main.py topic \"الموضوع\"")
        return
    topic = topics.pop(0)
    text = llm.write_post(topic)
    store.save("topics.json", topics)
    store.save("post_draft.json", {"topic": topic, "text": text})
    print("\n--- مسودة البوست ---\n" + text + "\n")
    print("لو تمام: python main.py publish   (أو python main.py publish --days 2 للجدولة)")


def publish(days_from_now=0):
    d = store.load("post_draft.json", None)
    if not d:
        print("مفيش مسودة. شغل: python main.py post")
        return
    when = time.time() + days_from_now * 86400 + 600 if days_from_now else None
    res = graph.publish_post(d["text"], when)
    print("تم. id =", res.get("id"))
    store.save("post_draft.json", None)
