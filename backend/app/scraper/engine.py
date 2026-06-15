"""
Google Maps scraper engine using Playwright.
"""
from playwright.sync_api import sync_playwright, Page, Browser
from typing import List, Dict, Any, Optional
import time
import random
import re
import hashlib


class GoogleMapsScraper:
    """Google Maps scraper using Playwright."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        
    def _init_browser(self):
        """Initialize Playwright browser."""
        if not self.playwright:
            self.playwright = sync_playwright().start()
            
        if not self.browser:
            self.browser = self.playwright.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox'
                ]
            )
            
            # Create browser context with realistic settings
            self.context = self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York'
            )
    
    def scrape(self, query: str, max_results: int = 1000) -> List[Dict[str, Any]]:
        """
        Scrape Google Maps for a query.
        
        Args:
            query: Search query
            max_results: Maximum number of results to scrape
            
        Returns:
            List of business data
        """
        self._init_browser()
        
        page = self.context.new_page()
        businesses = []
        
        try:
            # Navigate to Google Maps
            url = f"https://www.google.com/maps/search/{query}"
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            
            # Wait for results to load (reduced for speed)
            time.sleep(random.uniform(0.8, 1.2))
            
            # Scroll to load more results - increased scrolling
            results_panel = page.query_selector('[role="feed"]')
            if results_panel:
                previous_count = 0
                no_change_count = 0
                
                for scroll_iteration in range(100):  # 100 scrolls for up to 1000 results
                    # Scroll to bottom
                    page.evaluate(
                        '(element) => element.scrollTop = element.scrollHeight',
                        results_panel
                    )
                    time.sleep(random.uniform(0.5, 0.8))  # Faster scrolling
                    
                    # Check if new results loaded
                    current_count = len(page.query_selector_all('div[role="article"]'))
                    
                    if current_count == previous_count:
                        no_change_count += 1
                        if no_change_count >= 5:  # Stop if no new results after 5 scrolls
                            print(f"No new results after {scroll_iteration} scrolls. Total: {current_count}")
                            break
                    else:
                        no_change_count = 0
                    
                    previous_count = current_count
                    
                    # Stop if we have enough results
                    if current_count >= max_results:
                        print(f"Reached max results: {current_count}")
                        break
            
            # Get all business cards
            business_cards = page.query_selector_all('div[role="article"]')
            print(f"Found {len(business_cards)} business cards, processing up to {max_results}")
            
            # Extract data from cards directly (MUCH faster - no clicking)
            for idx, card in enumerate(business_cards[:max_results]):
                try:
                    business_data = self._extract_from_card_fast(card, page)
                    if business_data and business_data.get('name'):
                        businesses.append(business_data)
                        if len(businesses) % 20 == 0:
                            print(f"Extracted {len(businesses)} businesses...")
                except Exception as e:
                    print(f"Error extracting business {idx}: {e}")
                    continue
            
            print(f"Successfully extracted {len(businesses)} businesses")
            
        except Exception as e:
            print(f"Error scraping Google Maps: {e}")
        finally:
            page.close()
        
        return businesses
    
    def _extract_from_card_fast(self, card, page: Page) -> Optional[Dict[str, Any]]:
        """
        Fast extraction from card without clicking (10x faster).
        
        Args:
            card: Business card element
            page: Page object
            
        Returns:
            Business data dictionary
        """
        try:
            business_data = {}
            
            # Name from aria-label (always available)
            try:
                link = card.query_selector('a[aria-label]')
                if link:
                    aria_label = link.get_attribute('aria-label')
                    business_data['name'] = aria_label.strip() if aria_label else None
                    # Get URL from link
                    href = link.get_attribute('href')
                    if href:
                        if href.startswith('/'):
                            business_data['google_maps_url'] = f"https://www.google.com{href}"
                        else:
                            business_data['google_maps_url'] = href
                else:
                    return None
            except:
                return None
            
            # Skip invalid names
            if not business_data.get('name') or business_data['name'] in ['Results', 'Sponsored']:
                return None
            
            # Extract all text content from card for parsing
            card_text = card.inner_text()
            
            # Rating and reviews from card
            try:
                rating_elem = card.query_selector('span[role="img"]')
                if rating_elem:
                    rating_text = rating_elem.get_attribute('aria-label')
                    if rating_text:
                        rating_match = re.search(r'([\d.]+)', rating_text)
                        if rating_match:
                            business_data['rating'] = float(rating_match.group(1))
                        reviews_match = re.search(r'([\d,]+)\s*review', rating_text)
                        if reviews_match:
                            business_data['reviews'] = int(reviews_match.group(1).replace(',', ''))
            except:
                pass
            
            # Category (usually second line in card text)
            try:
                lines = card_text.split('\n')
                if len(lines) > 1:
                    # Category is typically after the name and rating
                    for line in lines[1:4]:
                        # Skip rating lines
                        if not re.search(r'^\d+\.?\d*$', line) and not re.search(r'^\([\d,]+\)$', line):
                            if len(line) < 50 and line not in ['Sponsored', 'Ad']:
                                business_data['category'] = line.strip()
                                break
            except:
                pass
            
            # Address from card text
            try:
                # Look for address pattern in card text
                address_match = re.search(r'(?:^|\n)([^·\n]+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Nagar|Colony|Society)[^·\n]*)', card_text, re.MULTILINE | re.IGNORECASE)
                if address_match:
                    business_data['address'] = address_match.group(1).strip()
            except:
                pass
            
            # Phone from card - improved extraction
            try:
                # Try multiple phone number patterns
                phone_patterns = [
                    r'(\+?\d{1,4}[\s-]?\d{3,4}[\s-]?\d{3,4}[\s-]?\d{3,4})',  # Standard format
                    r'(\d{3,5}[\s-]?\d{3,4}[\s-]?\d{3,4})',  # Without country code
                    r'(\d{10,12})',  # Continuous digits
                ]
                
                phone_found = None
                for pattern in phone_patterns:
                    phone_match = re.search(pattern, card_text)
                    if phone_match:
                        phone_found = phone_match.group(1).strip()
                        # Clean up phone number
                        phone_found = re.sub(r'\s+', ' ', phone_found)  # Normalize spaces
                        # Preserve leading zeros by ensuring it's a string
                        if len(phone_found.replace(' ', '').replace('-', '')) >= 10:
                            business_data['phone'] = phone_found
                            break
            except:
                pass
            
            # Generate place_id from name and URL
            try:
                url = business_data.get('google_maps_url', '')
                place_id_match = re.search(r'!1s([^!&]+)', url)
                if place_id_match:
                    business_data['place_id'] = place_id_match.group(1)
                else:
                    # Generate from name and URL
                    unique_str = f"{business_data.get('name', '')}_{url}"
                    business_data['place_id'] = hashlib.md5(unique_str.encode()).hexdigest()
            except:
                business_data['place_id'] = hashlib.md5(business_data.get('name', '').encode()).hexdigest()
            
            # Extract coordinates from URL
            try:
                url = business_data.get('google_maps_url', '')
                coords_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
                if coords_match:
                    business_data['latitude'] = float(coords_match.group(1))
                    business_data['longitude'] = float(coords_match.group(2))
            except:
                pass
            
            # Set defaults for missing fields
            business_data.setdefault('rating', None)
            business_data.setdefault('reviews', 0)
            business_data.setdefault('category', None)
            business_data.setdefault('address', None)
            business_data.setdefault('phone', None)
            business_data.setdefault('email', None)
            business_data.setdefault('website', None)
            business_data.setdefault('latitude', None)
            business_data.setdefault('longitude', None)
            business_data.setdefault('opening_hours', None)
            business_data.setdefault('photos_count', 0)
            business_data.setdefault('owner_claimed', False)
            
            return business_data
            
        except Exception as e:
            print(f"Error in fast extraction: {e}")
            return None
    
    def _extract_business_data(self, card, page: Page) -> Optional[Dict[str, Any]]:
        """
        Extract data from a business card (DEPRECATED - slow, use _extract_from_card_fast).
        
        Args:
            card: Business card element
            page: Page object
            
        Returns:
            Business data dictionary
        """
        try:
            business_data = {}
            
            # Extract name from card BEFORE clicking (more reliable)
            try:
                name_in_card = card.query_selector('a[aria-label]')
                if name_in_card:
                    business_data['name'] = name_in_card.get_attribute('aria-label')
            except:
                business_data['name'] = None
            
            # Click on the business to open details
            card.click()
            time.sleep(random.uniform(0.5, 0.8))  # Faster extraction
            
            # Wait for details panel to load
            page.wait_for_selector('div[role="main"]', timeout=5000)
            
            # Name (if not extracted from card, try from details panel)
            if not business_data.get('name'):
                name_elem = page.query_selector('h1.DUwDvf')
                if not name_elem:
                    name_elem = page.query_selector('h1')
                business_data['name'] = name_elem.inner_text().strip() if name_elem else None
            
            # Skip if no name found
            if not business_data.get('name') or business_data['name'] == 'Results':
                return None
            
            # Category
            try:
                category_elem = page.query_selector('button[jsaction*="category"]')
                if not category_elem:
                    category_elem = page.query_selector('.DkEaL')
                business_data['category'] = category_elem.inner_text().strip() if category_elem else None
            except:
                business_data['category'] = None
            
            # Rating and Reviews
            try:
                rating_elem = page.query_selector('div.F7nice span[aria-hidden="true"]')
                if rating_elem:
                    rating_text = rating_elem.inner_text()
                    rating_match = re.search(r'([\d.]+)', rating_text)
                    business_data['rating'] = float(rating_match.group(1)) if rating_match else None
                else:
                    business_data['rating'] = None
                
                reviews_elem = page.query_selector('div.F7nice span[aria-label]')
                if reviews_elem:
                    reviews_text = reviews_elem.get_attribute('aria-label')
                    reviews_match = re.search(r'([\d,]+)', reviews_text)
                    business_data['reviews'] = int(reviews_match.group(1).replace(',', '')) if reviews_match else 0
                else:
                    business_data['reviews'] = 0
            except:
                business_data['rating'] = None
                business_data['reviews'] = 0
            
            # Address
            try:
                address_elem = page.query_selector('button[data-item-id="address"] div.Io6YTe')
                if not address_elem:
                    address_elem = page.query_selector('button[data-tooltip="Copy address"] div')
                business_data['address'] = address_elem.inner_text().strip() if address_elem else None
            except:
                business_data['address'] = None
            
            # Phone
            try:
                phone_elem = page.query_selector('button[data-item-id*="phone"] div.Io6YTe')
                if not phone_elem:
                    phone_elem = page.query_selector('button[data-tooltip="Copy phone number"] div')
                business_data['phone'] = phone_elem.inner_text().strip() if phone_elem else None
            except:
                business_data['phone'] = None
            
            # Website
            try:
                website_elem = page.query_selector('a[data-item-id="authority"]')
                if website_elem:
                    business_data['website'] = website_elem.get_attribute('href')
                else:
                    business_data['website'] = None
            except:
                business_data['website'] = None
            
            # Google Maps URL
            business_data['google_maps_url'] = page.url
            
            # Place ID (from URL or generate unique one)
            try:
                # Try multiple patterns for place ID
                place_id_match = re.search(r'/place/[^/]+/data=.*?!1s([^!]+)', page.url)
                if not place_id_match:
                    place_id_match = re.search(r'!1s(0x[a-f0-9:]+)', page.url)
                if not place_id_match:
                    place_id_match = re.search(r'ftid=([^&!]+)', page.url)
                
                if place_id_match:
                    business_data['place_id'] = place_id_match.group(1)
                else:
                    # Generate unique place_id from name + address + coords
                    unique_str = f"{business_data.get('name', '')}_{business_data.get('address', '')}_{page.url}"
                    business_data['place_id'] = hashlib.md5(unique_str.encode()).hexdigest()
            except:
                # Fallback: generate from URL
                business_data['place_id'] = hashlib.md5(page.url.encode()).hexdigest()
            
            # Coordinates (from URL)
            try:
                coords_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', page.url)
                if coords_match:
                    business_data['latitude'] = float(coords_match.group(1))
                    business_data['longitude'] = float(coords_match.group(2))
                else:
                    business_data['latitude'] = None
                    business_data['longitude'] = None
            except:
                business_data['latitude'] = None
                business_data['longitude'] = None
            
            # Opening hours
            try:
                hours_button = page.query_selector('button[data-item-id="oh"]')
                if hours_button:
                    hours_text = hours_button.get_attribute('aria-label')
                    business_data['opening_hours'] = hours_text.strip() if hours_text else None
                else:
                    business_data['opening_hours'] = None
            except:
                business_data['opening_hours'] = None
            
            # Photos count
            try:
                photos_button = page.query_selector('button[jsaction*="pane.photosOpen"]')
                if photos_button:
                    photos_text = photos_button.inner_text()
                    photos_match = re.search(r'(\d+)', photos_text)
                    business_data['photos_count'] = int(photos_match.group(1)) if photos_match else 0
                else:
                    business_data['photos_count'] = 0
            except:
                business_data['photos_count'] = 0
            
            # Owner claimed (check if there's a verification badge)
            try:
                verified_elem = page.query_selector('[aria-label*="Verified"]')
                business_data['owner_claimed'] = verified_elem is not None
            except:
                business_data['owner_claimed'] = False
            
            # Email extraction (not always available)
            business_data['email'] = None
            
            return business_data
            
        except Exception as e:
            print(f"Error extracting business data: {e}")
            return None
    
    def close(self):
        """Close browser and cleanup."""
        if self.context:
            self.context.close()
            self.context = None
        
        if self.browser:
            self.browser.close()
            self.browser = None
        
        if self.playwright:
            self.playwright.stop()
            self.playwright = None
