# Panoptics Dataset Engine – Production Report

## Architecture
- **Scrapers**: Google/Bing (icrawler), YouTube (youtubesearchpython + pytube + OpenCV)
- **Filters**: CLIP (open-clip-torch), Quality (OpenCV Laplacian), Deduplication (imagehash dhash)
- **Pipeline**: Multithreaded scraping + sequential batched filtering + JSON reporting
- **Utils**: Centralized logging + reusable image helpers

## Flow Diagram
```mermaid
graph TD
    A[Start] --> B[Scrapers: Google + Bing + YouTube]
    B --> C[output/raw/]
    C --> D[CLIP semantic filter]
    D --> E[Quality filter (size + blur)]
    E --> F[output/filtered/]
    F --> G[Deduplication (perceptual hash)]
    G --> H[output/final/]
    H --> I[reports/*.json]
