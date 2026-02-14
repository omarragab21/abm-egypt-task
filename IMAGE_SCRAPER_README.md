# Image and Text Scraper

## Overview

This script scrapes images and text from a captcha page:
- **All images** (100+) as base64 → `allimages.json`
- **9 visible images** (human-visible) as base64 → `visible_images_only.json`
- **Visible text instructions** → `visible_text.json`

## Usage

```bash
python3 image_scraper.py
```

## What It Does

1. **Opens the URL** using Playwright browser automation
2. **Scrapes all images** from the page (img elements + canvas elements)
3. **Filters visible images** (checks viewport, display, opacity, etc.)
4. **Extracts 9 visible images** (as a human would see)
5. **Scrapes visible text** instructions
6. **Converts to base64** and saves to JSON files

## Output Files

### `allimages.json`
Contains all images found on the page:
```json
{
  "total_images": 54,
  "scraped_at": "2024-01-15 10:30:00",
  "url": "https://...",
  "images": [
    {
      "index": 0,
      "type": "img",
      "src": "...",
      "alt": "...",
      "width": "...",
      "height": "...",
      "bounding_box": {...},
      "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
      "mime_type": "image/png"
    }
  ]
}
```

### `visible_images_only.json`
Contains exactly 9 visible images:
```json
{
  "total_visible_images": 9,
  "scraped_at": "2024-01-15 10:30:00",
  "url": "https://...",
  "images": [
    {
      "index": 0,
      "visible_index": 0,
      "type": "img",
      "src": "...",
      "alt": "...",
      "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
      "mime_type": "image/png"
    }
  ]
}
```

### `visible_text.json`
Contains visible text instructions:
```json
{
  "total_text_elements": 15,
  "scraped_at": "2024-01-15 10:30:00",
  "url": "https://...",
  "text_instructions": [
    "Select all images with...",
    "Click on the images that show...",
    ...
  ]
}
```

## Features

- ✅ Scrapes all images (img + canvas elements)
- ✅ Filters for human-visible images
- ✅ Converts images to base64
- ✅ Extracts visible text instructions
- ✅ Handles lazy-loaded content
- ✅ Scrolls to load all images
- ✅ Saves to JSON files

## Visibility Detection

An image is considered "visible" if:
- `display !== 'none'`
- `visibility !== 'hidden'`
- `opacity !== '0'`
- Has width > 0 and height > 0
- Is within viewport bounds
- Not scrolled out of view

## Requirements

- Python 3.7+
- playwright
- Already installed as part of project dependencies

## Example Output

```
============================================================
Image and Text Scraper
============================================================
URL: https://egypt.blsspainglobal.com/...

[*] Navigating to page...
[*] Scrolling to load all content...
[*] Scraping all images...
[*] Found 54 img elements and 0 canvas elements
[+] Scraped img 1/54
[+] Scraped img 2/54
...
[*] Scraping visible images (human-visible)...
[+] Found visible image 1: ...
[+] Found visible image 2: ...
...
[+] Found 9 visible images, stopping...
[*] Scraping visible text instructions...
[+] Found 15 visible text elements
[*] Saving results to files...
[+] Saved 54 images to allimages.json
[+] Saved 9 visible images to visible_images_only.json
[+] Saved 15 text elements to visible_text.json

============================================================
Scraping Summary
============================================================
Total images scraped: 54
Visible images scraped: 9
Visible text elements: 15

Files created:
  - allimages.json
  - visible_images_only.json
  - visible_text.json
============================================================
```
