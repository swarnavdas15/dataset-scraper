from pathlib import Path

class Config:
    BASE_DIR = Path(__file__).parent.parent
    RAW_DIR = BASE_DIR / "output" / "raw"
    FILTERED_DIR = BASE_DIR / "output" / "filtered"
    FINAL_DIR = BASE_DIR / "output" / "final"
    REPORTS_DIR = BASE_DIR / "reports"

    QUERIES = [
        "people shopping clothes mall",
        "person wearing t shirt street",
        "retail clothing store cctv",
        "trial room clothing store",
        "shopping mall walking people"
    ]

    # Scraping limits
    NUM_IMAGES_PER_QUERY = 200          # Google & Bing
    NUM_VIDEOS_PER_QUERY = 3
    FRAME_INTERVAL = 30                 # extract every N frames
    MAX_FRAMES_PER_VIDEO = 10

    # Filtering thresholds (tuned for clothing detection)
    CLIP_TEXT_PROMPT = "a photo of a person wearing clothes in a retail store or shopping mall"
    CLIP_THRESHOLD = 0.24          # was 0.28 → lower = less strict, more images kept
    QUALITY_MIN_SIZE = 224         # 256 is aggressive for scraped data
    QUALITY_BLUR_THRESHOLD = 60.0  # lower = accept more slightly blurry images
    DUPLICATE_HASH_THRESHOLD = 10  # higher = allow more similar images
    @classmethod
    def create_directories(cls):
        for d in [cls.RAW_DIR, cls.FILTERED_DIR, cls.FINAL_DIR, cls.REPORTS_DIR]:
            d.mkdir(parents=True, exist_ok=True)
