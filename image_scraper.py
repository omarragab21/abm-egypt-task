"""
Image and Text Scraper for Captcha Page
Scrapes all images and visible images, plus visible text instructions
"""
import asyncio
import json
import base64
from playwright.async_api import async_playwright, Page
from typing import List, Dict
import time

class ImageScraper:
    """Scraper for images and text from captcha page."""
    
    def __init__(self, url: str):
        self.url = url
        self.all_images: List[Dict] = []
        self.visible_images: List[Dict] = []
        self.visible_text: List[str] = []
    
    async def get_image_base64(self, page: Page, img_element) -> str:
        """Convert image to base64."""
        try:
            # Get image source
            src = await img_element.get_attribute('src')
            
            if src.startswith('data:'):
                # Already base64
                return src.split(',')[1] if ',' in src else src
            elif src.startswith('http'):
                # External URL - fetch and convert
                response = await page.request.get(src)
                image_bytes = await response.body()
                return base64.b64encode(image_bytes).decode('utf-8')
            else:
                # Relative URL or inline
                # Try to get as base64 via screenshot
                try:
                    box = await img_element.bounding_box()
                    if box:
                        screenshot = await page.screenshot(
                            clip={
                                'x': box['x'],
                                'y': box['y'],
                                'width': box['width'],
                                'height': box['height']
                            }
                        )
                        return base64.b64encode(screenshot).decode('utf-8')
                except:
                    pass
                
                # Fallback: try to get via evaluate
                try:
                    base64_data = await page.evaluate("""
                        (img) => {
                            return new Promise((resolve) => {
                                const canvas = document.createElement('canvas');
                                const ctx = canvas.getContext('2d');
                                canvas.width = img.naturalWidth || img.width;
                                canvas.height = img.naturalHeight || img.height;
                                ctx.drawImage(img, 0, 0);
                                resolve(canvas.toDataURL('image/png').split(',')[1]);
                            });
                        }
                    """, img_element)
                    return base64_data
                except:
                    pass
                
                return None
        except Exception as e:
            print(f"Error converting image to base64: {e}")
            return None
    
    async def is_visible(self, page: Page, element) -> bool:
        """Check if element is visible to human."""
        try:
            # Check if element exists and is in DOM
            if not element:
                return False
            
            # Check visibility using JavaScript
            is_visible = await page.evaluate("""
                (el) => {
                    if (!el) return false;
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    
                    return (
                        style.display !== 'none' &&
                        style.visibility !== 'hidden' &&
                        style.opacity !== '0' &&
                        rect.width > 0 &&
                        rect.height > 0 &&
                        rect.top >= 0 &&
                        rect.left >= 0 &&
                        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
                        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
                    );
                }
            """, element)
            
            return is_visible
        except Exception as e:
            print(f"Error checking visibility: {e}")
            return False
    
    async def scrape_all_images(self, page: Page):
        """Scrape all images from the page."""
        print("[*] Scraping all images...")
        
        # Get all img elements
        img_elements = await page.query_selector_all('img')
        
        # Also get canvas elements (often used for captcha)
        canvas_elements = await page.query_selector_all('canvas')
        
        print(f"[*] Found {len(img_elements)} img elements and {len(canvas_elements)} canvas elements")
        
        # Process img elements
        for idx, img in enumerate(img_elements):
            try:
                # Get image attributes
                src = await img.get_attribute('src') or ''
                alt = await img.get_attribute('alt') or ''
                width = await img.get_attribute('width') or ''
                height = await img.get_attribute('height') or ''
                
                # Get bounding box
                box = await img.bounding_box()
                
                # Convert to base64
                base64_data = await self.get_image_base64(page, img)
                
                if base64_data:
                    image_data = {
                        "index": idx,
                        "type": "img",
                        "src": src,
                        "alt": alt,
                        "width": width,
                        "height": height,
                        "bounding_box": box,
                        "base64": base64_data,
                        "mime_type": "image/png"
                    }
                    
                    self.all_images.append(image_data)
                    print(f"[+] Scraped img {idx + 1}/{len(img_elements)}")
                else:
                    print(f"[-] Failed to get base64 for img {idx + 1}")
                    
            except Exception as e:
                print(f"[-] Error scraping img {idx + 1}: {e}")
                continue
        
        # Process canvas elements
        for idx, canvas in enumerate(canvas_elements):
            try:
                # Get canvas attributes
                width = await canvas.get_attribute('width') or ''
                height = await canvas.get_attribute('height') or ''
                
                # Get bounding box
                box = await canvas.bounding_box()
                
                # Convert canvas to base64
                base64_data = await page.evaluate("""
                    (canvas) => {
                        return canvas.toDataURL('image/png').split(',')[1];
                    }
                """, canvas)
                
                if base64_data:
                    image_data = {
                        "index": len(img_elements) + idx,
                        "type": "canvas",
                        "src": "canvas",
                        "alt": "",
                        "width": width,
                        "height": height,
                        "bounding_box": box,
                        "base64": base64_data,
                        "mime_type": "image/png"
                    }
                    
                    self.all_images.append(image_data)
                    print(f"[+] Scraped canvas {idx + 1}/{len(canvas_elements)}")
                    
            except Exception as e:
                print(f"[-] Error scraping canvas {idx + 1}: {e}")
                continue
    
    async def scrape_visible_images(self, page: Page):
        """Scrape only visible images (9 images as per requirement)."""
        print("[*] Scraping visible images (human-visible)...")
        
        # Get all img and canvas elements
        img_elements = await page.query_selector_all('img')
        canvas_elements = await page.query_selector_all('canvas')
        
        visible_count = 0
        
        # Process img elements first
        for idx, img in enumerate(img_elements):
            try:
                # Check if visible
                if await self.is_visible(page, img):
                    # Get image attributes
                    src = await img.get_attribute('src') or ''
                    alt = await img.get_attribute('alt') or ''
                    width = await img.get_attribute('width') or ''
                    height = await img.get_attribute('height') or ''
                    
                    # Get bounding box
                    box = await img.bounding_box()
                    
                    # Convert to base64
                    base64_data = await self.get_image_base64(page, img)
                    
                    if base64_data:
                        image_data = {
                            "index": idx,
                            "visible_index": visible_count,
                            "type": "img",
                            "src": src,
                            "alt": alt,
                            "width": width,
                            "height": height,
                            "bounding_box": box,
                            "base64": base64_data,
                            "mime_type": "image/png"
                        }
                        
                        self.visible_images.append(image_data)
                        visible_count += 1
                        print(f"[+] Found visible image {visible_count}: {alt or src[:50]}")
                        
                        # Stop at 9 visible images as per requirement
                        if visible_count >= 9:
                            print(f"[*] Found 9 visible images, stopping...")
                            break
                            
            except Exception as e:
                print(f"[-] Error checking img {idx + 1}: {e}")
                continue
        
        # Process canvas elements if we haven't reached 9 yet
        if visible_count < 9:
            for idx, canvas in enumerate(canvas_elements):
                try:
                    # Check if visible
                    if await self.is_visible(page, canvas):
                        # Get canvas attributes
                        width = await canvas.get_attribute('width') or ''
                        height = await canvas.get_attribute('height') or ''
                        
                        # Get bounding box
                        box = await canvas.bounding_box()
                        
                        # Convert canvas to base64
                        base64_data = await page.evaluate("""
                            (canvas) => {
                                return canvas.toDataURL('image/png').split(',')[1];
                            }
                        """, canvas)
                        
                        if base64_data:
                            image_data = {
                                "index": len(img_elements) + idx,
                                "visible_index": visible_count,
                                "type": "canvas",
                                "src": "canvas",
                                "alt": "",
                                "width": width,
                                "height": height,
                                "bounding_box": box,
                                "base64": base64_data,
                                "mime_type": "image/png"
                            }
                            
                            self.visible_images.append(image_data)
                            visible_count += 1
                            print(f"[+] Found visible canvas {visible_count}: canvas element")
                            
                            # Stop at 9 visible images as per requirement
                            if visible_count >= 9:
                                print(f"[*] Found 9 visible images, stopping...")
                                break
                                
                except Exception as e:
                    print(f"[-] Error checking canvas {idx + 1}: {e}")
                    continue
        
        print(f"[+] Total visible images found: {len(self.visible_images)}")
    
    async def scrape_visible_text(self, page: Page):
        """Scrape visible text instructions."""
        print("[*] Scraping visible text instructions...")
        
        try:
            # Get all text content from visible elements
            visible_text = await page.evaluate("""
                () => {
                    const texts = [];
                    const walker = document.createTreeWalker(
                        document.body,
                        NodeFilter.SHOW_TEXT,
                        {
                            acceptNode: (node) => {
                                const parent = node.parentElement;
                                if (!parent) return NodeFilter.FILTER_REJECT;
                                
                                const style = window.getComputedStyle(parent);
                                const rect = parent.getBoundingClientRect();
                                
                                // Check if visible
                                if (
                                    style.display === 'none' ||
                                    style.visibility === 'hidden' ||
                                    style.opacity === '0' ||
                                    rect.width === 0 ||
                                    rect.height === 0
                                ) {
                                    return NodeFilter.FILTER_REJECT;
                                }
                                
                                // Check if in viewport
                                if (
                                    rect.top < 0 ||
                                    rect.left < 0 ||
                                    rect.bottom > (window.innerHeight || document.documentElement.clientHeight) ||
                                    rect.right > (window.innerWidth || document.documentElement.clientWidth)
                                ) {
                                    return NodeFilter.FILTER_REJECT;
                                }
                                
                                return NodeFilter.FILTER_ACCEPT;
                            }
                        }
                    );
                    
                    let node;
                    while (node = walker.nextNode()) {
                        const text = node.textContent.trim();
                        if (text && text.length > 0) {
                            texts.push(text);
                        }
                    }
                    
                    return texts;
                }
            """)
            
            # Filter out empty strings and very short texts
            self.visible_text = [
                text for text in visible_text 
                if text and len(text.strip()) > 0
            ]
            
            # Remove duplicates while preserving order
            seen = set()
            unique_texts = []
            for text in self.visible_text:
                if text not in seen:
                    seen.add(text)
                    unique_texts.append(text)
            
            self.visible_text = unique_texts
            
            print(f"[+] Found {len(self.visible_text)} visible text elements")
            
        except Exception as e:
            print(f"[-] Error scraping visible text: {e}")
    
    async def run(self):
        """Main scraping function."""
        print("=" * 60)
        print("Image and Text Scraper")
        print("=" * 60)
        print(f"URL: {self.url}")
        print()
        
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=False)  # Set to True for headless
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            page = await context.new_page()
            
            try:
                # Navigate to page
                print("[*] Navigating to page...")
                await page.goto(self.url, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(3000)  # Wait for dynamic content
                
                # Scroll to load lazy-loaded images
                print("[*] Scrolling to load all content...")
                await page.evaluate("""
                    () => {
                        window.scrollTo(0, document.body.scrollHeight);
                    }
                """)
                await page.wait_for_timeout(2000)
                
                # Scroll back to top
                await page.evaluate("window.scrollTo(0, 0)")
                await page.wait_for_timeout(1000)
                
                # Scrape all images
                await self.scrape_all_images(page)
                print()
                
                # Scrape visible images (9 images)
                await self.scrape_visible_images(page)
                print()
                
                # Scrape visible text
                await self.scrape_visible_text(page)
                print()
                
                # Save results
                await self.save_results()
                
            except Exception as e:
                print(f"[-] Error during scraping: {e}")
                import traceback
                traceback.print_exc()
            finally:
                await browser.close()
    
    async def save_results(self):
        """Save scraped data to JSON files."""
        print("[*] Saving results to files...")
        
        # Save all images
        all_images_data = {
            "total_images": len(self.all_images),
            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "url": self.url,
            "images": self.all_images
        }
        
        with open('allimages.json', 'w', encoding='utf-8') as f:
            json.dump(all_images_data, f, indent=2, ensure_ascii=False)
        
        print(f"[+] Saved {len(self.all_images)} images to allimages.json")
        
        # Save visible images only
        visible_images_data = {
            "total_visible_images": len(self.visible_images),
            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "url": self.url,
            "images": self.visible_images
        }
        
        with open('visible_images_only.json', 'w', encoding='utf-8') as f:
            json.dump(visible_images_data, f, indent=2, ensure_ascii=False)
        
        print(f"[+] Saved {len(self.visible_images)} visible images to visible_images_only.json")
        
        # Save visible text
        visible_text_data = {
            "total_text_elements": len(self.visible_text),
            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "url": self.url,
            "text_instructions": self.visible_text
        }
        
        with open('visible_text.json', 'w', encoding='utf-8') as f:
            json.dump(visible_text_data, f, indent=2, ensure_ascii=False)
        
        print(f"[+] Saved {len(self.visible_text)} text elements to visible_text.json")
        
        # Print summary
        print()
        print("=" * 60)
        print("Scraping Summary")
        print("=" * 60)
        print(f"Total images scraped: {len(self.all_images)}")
        print(f"Visible images scraped: {len(self.visible_images)}")
        print(f"Visible text elements: {len(self.visible_text)}")
        print()
        print("Files created:")
        print("  - allimages.json")
        print("  - visible_images_only.json")
        print("  - visible_text.json")
        print("=" * 60)


async def main():
    url = "https://egypt.blsspainglobal.com/Global/CaptchaPublic/GenerateCaptcha?data=4CDiA9odF2%2b%2bsWCkAU8htqZkgDyUa5SR6waINtJfg1ThGb6rPIIpxNjefP9UkAaSp%2fGsNNuJJi5Zt1nbVACkDRusgqfb418%2bScFkcoa1F0I%3d"
    
    scraper = ImageScraper(url)
    await scraper.run()


if __name__ == "__main__":
    asyncio.run(main())
