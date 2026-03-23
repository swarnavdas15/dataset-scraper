import imagehash
from tqdm import tqdm
from pipeline.config import Config
from utils.image_utils import compute_dhash
from utils.logger import setup_logger

logger = setup_logger("duplicate_remover", "reports/filtering.log")

class DuplicateRemover:
    def filter(self, image_paths):
        hash_dict = {}  # str(hash) -> path
        kept, removed = [], 0
        for path in tqdm(image_paths, desc="Deduplication"):
            try:
                h = compute_dhash(path)
                if h is None:
                    removed += 1
                    continue
                h_str = str(h)
                is_dup = False
                for ex_h_str, _ in list(hash_dict.items()):
                    ex_h = imagehash.hex_to_hash(ex_h_str)
                    if (h - ex_h) < Config.DUPLICATE_HASH_THRESHOLD:
                        is_dup = True
                        break
                if is_dup:
                    removed += 1
                else:
                    hash_dict[h_str] = path
                    kept.append(path)
            except Exception as e:
                removed += 1
                logger.error(f"Dedup error {path}: {e}")
        logger.info(f"Dedup: kept {len(kept)}, removed {removed}")
        return kept, removed
