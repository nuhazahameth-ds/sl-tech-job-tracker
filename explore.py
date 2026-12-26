import feedparser

URL = "https://itpro.lk/rss/ai-and-data/"
feed = feedparser.parse(URL)

print("HTTP status:", feed.get("status"))
print("Entries:", len(feed.entries))
if feed.bozo:
    print("Parse warning:", feed.bozo_exception)

if feed.entries:
    first = feed.entries[0]
    for key in first.keys():
        print(f"\n--- {key} ---")
        print(str(first[key])[:300])