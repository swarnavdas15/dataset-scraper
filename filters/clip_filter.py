import torch
import open_clip
from PIL import Image
from tqdm import tqdm
from pipeline.config import Config
from utils.logger import setup_logger

logger = setup_logger("clip_filter", "reports/filtering.log")

class CLIPFilter:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32", pretrained="laion2b_s34b_b79k"
        )
        self.model.to(self.device).eval()
        self.tokenizer = open_clip.get_tokenizer("ViT-B-32")
        text_tokens = self.tokenizer([Config.CLIP_TEXT_PROMPT]).to(self.device)
        with torch.no_grad():
            self.text_features = self.model.encode_text(text_tokens)
            self.text_features /= self.text_features.norm(dim=-1, keepdim=True)
        self.threshold = Config.CLIP_THRESHOLD

    def filter(self, image_paths):
        kept, removed = [], 0
        for path in tqdm(image_paths, desc="CLIP semantic filter"):
            try:
                img = self.preprocess(Image.open(path)).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    img_feat = self.model.encode_image(img)
                    img_feat /= img_feat.norm(dim=-1, keepdim=True)
                sim = (img_feat @ self.text_features.T).item()
                if sim >= self.threshold:
                    kept.append(path)
                else:
                    removed += 1
            except Exception as e:
                removed += 1
                logger.error(f"CLIP error {path}: {e}")
        logger.info(f"CLIP: kept {len(kept)}, removed {removed}")
        return kept, removed
