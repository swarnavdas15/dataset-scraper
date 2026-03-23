import os
from icrawler.builtin import GoogleImageCrawler
from pipeline.config import Config
from utils.logger import setup_logger

logger = setup_logger("google_scraper", "reports/scraping.log")

class GoogleScraper:
    def scrape(self):
        Config.create_directories()
        raw_dir = Config.RAW_DIR
        total = 0
        for query in Config.QUERIES:
            logger.info(f"GoogleImages: {query}")
            try:
                before = len([f for f in os.listdir(raw_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]) if raw_dir.exists() else 0
                crawler = GoogleImageCrawler(storage={"root_dir": str(raw_dir)}, downloader_threads=8)
                crawler.crawl(keyword=query, max_num=Config.NUM_IMAGES_PER_QUERY)
                after = len([f for f in os.listdir(raw_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))])
                scraped = after - before
                total += scraped
                logger.info(f"Google → {scraped} images for '{query}'")
            except Exception as e:
                logger.error(f"Google failed '{query}': {e}")
        return total