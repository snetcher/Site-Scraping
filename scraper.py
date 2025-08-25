import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import csv
import time
import argparse
import logging
import sys
import io
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class WebsiteScraper:
    def __init__(self, base_url, max_pages=None, delay=1, concurrency=5):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.visited_urls = set()
        self.to_visit = [base_url]
        self.results = []
        self.max_pages = max_pages
        self.delay = delay
        self.concurrency = concurrency
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def is_valid_url(self, url):
        """Check if URL belongs to the same domain and is not a resource file"""
        if not url or not url.startswith('http'):
            return False
        
        parsed_url = urlparse(url)
        
        # Check if URL belongs to the same domain
        if parsed_url.netloc != self.domain:
            return False
        
        # Exclude resource files
        excluded_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx', 
                              '.xls', '.xlsx', '.css', '.js', '.xml', '.json', '.zip', 
                              '.tar', '.gz', '.rar']
        
        return not any(url.lower().endswith(ext) for ext in excluded_extensions)
    
    def extract_page_data(self, url):
        """Extract data from a single page"""
        try:
            logging.info(f"Scraping: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract page metadata
            title = soup.title.text.strip() if soup.title else ""
            meta_description = ""
            meta_keywords = ""
            
            for meta in soup.find_all('meta'):
                if meta.get('name', '').lower() == 'description':
                    meta_description = meta.get('content', '')
                elif meta.get('name', '').lower() == 'keywords':
                    meta_keywords = meta.get('content', '')
            
            # Extract all headings
            headings = defaultdict(list)
            for i in range(1, 7):
                for heading in soup.find_all(f'h{i}'):
                    headings[f'h{i}'].append(heading.get_text(strip=True))
            
            # Extract all links for further crawling
            links = []
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                absolute_url = urljoin(url, href)
                if self.is_valid_url(absolute_url) and absolute_url not in self.visited_urls:
                    links.append(absolute_url)
            
            return {
                'url': url,
                'title': title,
                'meta_description': meta_description,
                'meta_keywords': meta_keywords,
                'headings': dict(headings),
                'links': links
            }
            
        except Exception as e:
            logging.error(f"Error scraping {url}: {str(e)}")
            return {
                'url': url,
                'title': '',
                'meta_description': '',
                'meta_keywords': '',
                'headings': {},
                'links': []
            }
    
    def process_page(self, url):
        """Process a single page and update the to_visit list"""
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        page_data = self.extract_page_data(url)
        self.results.append(page_data)
        
        # Add new URLs to visit
        for link in page_data['links']:
            if link not in self.visited_urls and link not in self.to_visit:
                self.to_visit.append(link)
        
        # Respect the crawl delay
        time.sleep(self.delay)
    
    def crawl(self):
        """Crawl the website using thread pool"""
        logging.info(f"Starting crawl of {self.base_url}")
        
        while self.to_visit and (self.max_pages is None or len(self.visited_urls) < self.max_pages):
            # Get batch of URLs to process
            batch_size = min(self.concurrency, len(self.to_visit))
            if self.max_pages is not None:
                remaining = self.max_pages - len(self.visited_urls)
                batch_size = min(batch_size, remaining)
            
            if batch_size <= 0:
                break
                
            batch = [self.to_visit.pop(0) for _ in range(batch_size)]
            
            # Process batch with thread pool
            with ThreadPoolExecutor(max_workers=self.concurrency) as executor:
                executor.map(self.process_page, batch)
            
            logging.info(f"Processed {len(self.visited_urls)} pages, {len(self.to_visit)} in queue")
        
        logging.info(f"Crawl completed. Scraped {len(self.results)} pages.")
        return self.results
    
    def save_to_csv(self, filename):
        """Save results to CSV file"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['url', 'title', 'meta_description', 'meta_keywords', 
                         'h1', 'h2', 'h3', 'h4', 'h5', 'h6']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in self.results:
                row = {
                    'url': result['url'],
                    'title': result['title'],
                    'meta_description': result['meta_description'],
                    'meta_keywords': result['meta_keywords']
                }
                
                # Add headings
                for i in range(1, 7):
                    key = f'h{i}'
                    row[key] = ' | '.join(result['headings'].get(key, []))
                
                writer.writerow(row)
        
        logging.info(f"Results saved to {filename}")


def main():
    parser = argparse.ArgumentParser(description='Website Scraper')
    parser.add_argument('url', help='Base URL to start scraping')
    parser.add_argument('--output', default='scraping_results.csv', help='Output CSV file')
    parser.add_argument('--max-pages', type=int, help='Maximum number of pages to scrape')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between requests in seconds')
    parser.add_argument('--concurrency', type=int, default=5, help='Number of concurrent requests')
    
    args = parser.parse_args()
    
    scraper = WebsiteScraper(
        args.url,
        max_pages=args.max_pages,
        delay=args.delay,
        concurrency=args.concurrency
    )
    
    scraper.crawl()
    scraper.save_to_csv(args.output)


if __name__ == "__main__":
    main()