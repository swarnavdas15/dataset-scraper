# ... imports ...
import requests
from bs4 import BeautifulSoup
from pipeline.config import Config

class YouTubeScraper:
    def scrape(self):
        # ...
        for query in Config.QUERIES:
            logger.info(f"YouTube frames: {query}")
            try:
                search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                resp = requests.get(search_url, headers=headers, timeout=15)
                soup = BeautifulSoup(resp.text, "html.parser")

                video_links = []
                for a in soup.find_all("a", id="video-title"):
                    href = a.get("href")
                    if href and "/watch?v=" in href:
                        video_links.append("https://www.youtube.com" + href)
                    if len(video_links) >= Config.NUM_VIDEOS_PER_QUERY:
                        break

                for link in video_links[:Config.NUM_VIDEOS_PER_QUERY]:
                    try:
                        yt = YouTube(link)
                        # ... rest same as before: get stream, download temp, extract frames ...
                    except Exception as ve:
                        logger.warning(f"YT video skipped {link}: {ve}")
                        continue
            except Exception as e:
                logger.error(f"YouTube search failed '{query}': {e}")
