#!/usr/bin/env python3
"""Builds books/queue.json from books/posting-pack.md (captions) once.
Each item: n, file, book, amazon, ready (bool), sent (date or null)."""
import json, re

ITEMS = [
 (1, "what-i-love-about-you-reel-15s.mp4", "What I Love About You", "https://www.amazon.co.uk/dp/B0HWGCNXXR", True),
 (2, "vision-board-2027-reel-15s.mp4", "Vision Board 2027", "https://www.amazon.co.uk/dp/B0HTCC8Y9Y", True),
 (3, "vision-board-for-students-2027-reel-15s.mp4", "Vision Board for Students 2027", "https://www.amazon.co.uk/dp/B0HXG1FHBS", True),
 (4, "no-spend-challenge-2027-reel-15s.mp4", "No-Spend Challenge Journal 2027", "https://www.amazon.co.uk/dp/B0HWH2R91C", True),
 (5, "manifest-2027-reel-15s.mp4", "Manifest 2027", "https://www.amazon.co.uk/dp/B0HTFPJ3LN", True),
 (6, "2027-planner-reel-15s.mp4", "2027 Planner", "https://www.amazon.co.uk/dp/B0HTFS1Z6G", True),
 (7, "the-year-of-becoming-reel-15s.mp4", "2027 The Year of Becoming", "https://www.amazon.co.uk/dp/B0HT8MM133", True),
 (8, "letters-to-my-future-self-reel-15s.mp4", "Letters to My Future Self", "https://www.amazon.co.uk/dp/B0HVWB26V3", True),
 (9, "scripting-journal-reel-15s.mp4", "Scripting Journal", "https://www.amazon.co.uk/dp/B0HVW11YYK", True),
 (10, "fitness-journal-for-women-reel-15s.mp4", "Fitness Journal for Women", "https://www.amazon.co.uk/dp/B0HVW1THMQ", True),
 (11, "hooponopono-journal-reel-15s.mp4", "Ho'oponopono Journal", "https://www.amazon.co.uk/dp/B0HVVW1VTK", True),
 (12, "vision-board-images-book-2027-reel-15s.mp4", "Vision Board Images Book 2027", None, False),
 (13, "boho-monthly-planner-reel-15s.mp4", "2027 Boho Monthly Planner", None, False),
]

md = open("books/posting-pack.md").read()
caps = {}
for m in re.finditer(r"^### (\d+)\. [^\n]*\n(.*?)(?=\n### |\n## |\Z)", md, re.S | re.M):
    caps[int(m.group(1))] = m.group(2).strip()

# Owner's hashtag words (23 Dec): book, buy, visionboard, manifest, 2027, dreams, goals, happy, satisfied, fulfilled
TAGS = {1: "#book #buy #happy #dreams #2027", 2: "#visionboard #manifest #2027 #dreams #goals",
 3: "#visionboard #book #2027 #goals #dreams", 4: "#book #goals #2027 #happy #satisfied",
 5: "#manifest #visionboard #2027 #dreams #fulfilled", 6: "#book #2027 #goals #happy #buy",
 7: "#book #2027 #happy #goals #fulfilled", 8: "#book #dreams #2027 #happy #goals",
 9: "#manifest #dreams #goals #2027 #book", 10: "#book #goals #2027 #happy #satisfied",
 11: "#book #happy #fulfilled #satisfied #manifest", 12: "#visionboard #manifest #2027 #dreams #book",
 13: "#book #2027 #goals #happy #buy"}
for n in caps:
    lines = caps[n].split("\n"); assert lines[-1].startswith("#"); lines[-1] = TAGS[n]; caps[n] = "\n".join(lines)

q = []
for n, f, book, amz, ready in ITEMS:
    q.append({"n": n, "file": f, "book": book, "amazon": amz, "ready": ready,
              "caption": caps[n], "sent": None})
json.dump(q, open("books/queue.json", "w"), indent=1, ensure_ascii=False)
print(len(q), "items;", sum(1 for x in q if x["ready"]), "ready")
