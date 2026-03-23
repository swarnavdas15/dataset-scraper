import cv2
from PIL import Image
import imagehash
import numpy as np

def get_image_size(image_path: str):
    try:
        with Image.open(image_path) as img:
            return img.size
    except:
        return (0, 0)

def is_blurry(image_path: str, threshold: float = 100.0) -> bool:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return True
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        return lap_var < threshold
    except:
        return True

def compute_dhash(image_path: str):
    try:
        img = Image.open(image_path).convert("RGB")
        return imagehash.dhash(img)
    except:
        return None
