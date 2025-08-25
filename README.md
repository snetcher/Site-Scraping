# Website Scraper

This script collects data from a website, including:
- Page URLs
- Page titles
- Meta descriptions
- Meta keywords
- All content headings (h1-h6)

## Installation

1. Install dependencies:
```
pip install -r requirements.txt
```

## Usage

Basic usage:
```
python scraper.py https://example.com
```

Additional parameters:
```
python scraper.py https://example.com --output results.csv --max-pages 100 --delay 2 --concurrency 3
```

### Parameters

- `url`: Website URL to scan
- `--output`: Output CSV filename (default: scraping_results.csv)
- `--max-pages`: Maximum number of pages to scan (default: unlimited)
- `--delay`: Delay between requests in seconds (default: 1.0)
- `--concurrency`: Number of concurrent requests (default: 5)

## Results

Results are saved to a CSV file with the following columns:
- url
- title
- meta_description
- meta_keywords
- h1
- h2
- h3
- h4
- h5
- h6

For each heading column (h1-h6), values are separated by the " | " character.

## Converting CSV to HTML

To view results in a browser without needing to run a web server, use the `csv_to_html.py` script:

### Basic usage:
```
python csv_to_html.py scraping_results.csv
```

### Additional parameters:
```
python csv_to_html.py scraping_results.csv --output website_data.html --title "Website Scanning Results"
```

### Parameters for csv_to_html.py:

- `csv_file`: Path to the CSV file (required parameter)
- `--output`, `-o`: Path to the output HTML file (default: csv_filename.html)
- `--title`, `-t`: HTML page title (default: "CSV Data")

### HTML Report Features:

- Interactive table with pagination
- Search across all table fields
- Selection of rows per page (10, 25, 50, 100)
- Automatic formatting of URLs as clickable links
- Responsive design for convenient viewing
- Works locally without requiring a web server (resolves CORS issues)