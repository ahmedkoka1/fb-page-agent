import argparse
import sys
from agent import config, graph, inbox, posts


def main():
    ap = argparse.ArgumentParser(description="Facebook Page helper (official Graph API)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="test token and page connection")
    t = sub.add_parser("topic", help="add a topic for a future weekly post")
    t.add_argument("text")
    sub.add_parser("post", help="write a draft post from the next topic")
    p = sub.add_parser("publish", help="publish the draft (optionally schedule)")
    p.add_argument("--days", type=int, default=0, help="schedule N days ahead (min 10 minutes ahead is required by Facebook)")
    sub.add_parser("scan", help="find new comments/messages and draft replies")
    sub.add_parser("review", help="approve/edit/skip drafted replies")
    sub.add_parser("run", help="scan (and send in auto mode) then review if interactive")
    a = ap.parse_args()

    if a.cmd == "check":
        print(graph._call("GET", config.PAGE_ID, fields="id,name,fan_count"))
    elif a.cmd == "topic":
        posts.add_topic(a.text)
    elif a.cmd == "post":
        posts.prepare()
    elif a.cmd == "publish":
        posts.publish(a.days)
    elif a.cmd == "scan":
        print("ردود جديدة:", inbox.scan())
    elif a.cmd == "review":
        inbox.review()
    elif a.cmd == "run":
        print("ردود جديدة:", inbox.scan())
        if config.REPLY_MODE != "auto" and sys.stdin.isatty():
            inbox.review()


if __name__ == "__main__":
    main()
