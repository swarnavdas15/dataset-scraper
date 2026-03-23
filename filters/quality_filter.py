from tqdm import tqdm
from pipeline.config import Config
from utils.image_utils import get_image_size, is_blurry
from utils.logger import setup_logger

logger = setup_logger("quality_filter", "reports/filtering.log")

class QualityFilter:
    def filter(self, image_paths):
        kept, removed = [], 0
        for path in tqdm(image_paths, desc="Quality filter"):
            try:
                w, h = get_image_size(path)
                if w < Config.QUALITY_MIN_SIZE or h < Config.QUALITY_MIN_SIZE:
                    removed += 1
                    continue
                if is_blurry(path, Config.QUALITY_BLUR_THRESHOLD):
                    removed += 1
                    continue
                kept.append(path)
            except Exception as e:
                removed += 1
                logger.error(f"Quality error {path}: {e}")
        logger.info(f"Quality: kept {len(kept)}, removed {removed}")
        return kept, removed
