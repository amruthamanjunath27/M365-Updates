import requests
import feedparser

url = "https://www.microsoft.com/en-us/microsoft-365/roadmap/rss"
print(f"Testing RSS feed: {url}")

try:
    response = requests.get(url, timeout=30)
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
    print(f"Content length: {len(response.content)}")
    
    # Show first 500 chars of content
    content_preview = response.text[:500]
    print(f"Content preview:\n{content_preview}")
    
    # Try parsing
    feed = feedparser.parse(response.content)
    print(f"Bozo: {feed.bozo}")
    if feed.bozo:
        print(f"Bozo exception: {feed.bozo_exception}")
    
    print(f"Entries found: {len(feed.entries)}")
    if len(feed.entries) > 0:
        print(f"First entry title: {feed.entries[0].get('title', 'No title')}")
        
except Exception as e:
    print(f"Error: {e}")