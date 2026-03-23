import os
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# Make imports work when running from dataset_engine/
sys.path.insert(0, os.getcwd())

from scrapers.google_scraper import GoogleScraper
from scrapers.bing_scraper import BingScraper
from scrapers.youtube_scraper import YouTubeScraper
from filters.clip_filter import CLIPFilter
from filters.quality_filter import QualityFilter
from filters.duplicate_remover import DuplicateRemover
from pipeline.config import Config
from utils.logger import setup_logger

logger = setup_logger("main_pipeline", "reports/pipeline.log")

def main():
    Config.create_directories()
    logger.info("=== Panoptics Dataset Scraper Pipeline START ===")

    # === SCRAPING ===
    scrapers = [GoogleScraper(), BingScraper(), YouTubeScraper()]
    scraped_counts = {}
    total_scraped = 0

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(s.scrape): s.__class__.__name__.replace("Scraper", "").lower() for s in scrapers}
        for future in futures:
            source = futures[future]
            try:
                count = future.result()
                scraped_counts[source] = count
                total_scraped += count
            except Exception as e:
                logger.error(f"{source} scraper crashed: {e}")
                scraped_counts[source] = 0

    # Scraping report
    scraping_report = {
        "timestamp": datetime.now().isoformat(),
        "total_scraped": total_scraped,
        "per_source": scraped_counts,
        "queries": Config.QUERIES
    }
    (Config.REPORTS_DIR / "scraping_report.json").write_text(json.dumps(scraping_report, indent=4))
    logger.info(f"Scraping done → {total_scraped} images")

    # Get raw paths
    raw_paths = [p for p in Config.RAW_DIR.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    logger.info(f"Processing {len(raw_paths)} raw images")

    # === FILTERING PIPELINE ===
    clip_f = CLIPFilter()
    quality_f = QualityFilter()
    dedup_f = DuplicateRemover()

    kept_clip, rem_clip = clip_f.filter(raw_paths)
    kept_quality, rem_quality = quality_f.filter(kept_clip)

    # Save post-quality to filtered/
    Config.FILTERED_DIR.mkdir(exist_ok=True)
    for p in kept_quality:
        shutil.copy(p, Config.FILTERED_DIR / p.name)

    kept_final, rem_dup = dedup_f.filter(kept_quality)

    # Save final clean dataset
    Config.FINAL_DIR.mkdir(exist_ok=True)
    for p in kept_final:
        shutil.copy(p, Config.FINAL_DIR / p.name)

    # Filtering report
    filtering_report = {
        "timestamp": datetime.now().isoformat(),
        "removed_by_clip": rem_clip,
        "removed_by_quality": rem_quality,
        "removed_by_duplicate": rem_dup,
        "final_dataset_size": len(kept_final),
        "total_processed": len(raw_paths)
    }
    (Config.REPORTS_DIR / "filtering_report.json").write_text(json.dumps(filtering_report, indent=4))

    logger.info(f"Pipeline FINISHED → Final dataset: {len(kept_final)} images")
    logger.info("Check output/final/, reports/, and logs.")

if __name__ == "__main__":
    main()
