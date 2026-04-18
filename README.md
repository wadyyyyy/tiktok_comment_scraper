# TikTok Comment Scraper

A Python-based command-line tool that automates the extraction of comments from TikTok videos. Built with Playwright, this scraper can bypass basic bot protections by running in a visible browser instance, scroll through dynamically loaded comments, filter them by a specific keyword, and export the results to a CSV file.

## Features

- **Automated Browser Scraping:** Uses Playwright to load JavaScript-rendered comments that standard HTTP requests cannot access.
- **Dynamic Scrolling:** Automatically scrolls the comments section to load older comments.
- **Keyword Filtering:** (Optional) Only extracts and saves comments containing a specific keyword (case-insensitive).
- **CSV Export:** Cleanly formats and exports the extracted authors and comment texts to a CSV file for data analysis.
- **Persistent Sessions:** Saves browser cookies and login states locally to drastically reduce CAPTCHAs on subsequent runs.

## Installation

1. **Clone the repository and set up a virtual environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

2. **Install the required Python packages:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Install the Playwright browser binaries:**
   ```bash
   playwright install chromium
   ```

## Usage

Run the scraper from the command line by passing the TikTok video URL.

**Important Manual Steps:** When the browser opens, you have a 10-second window (configurable via `-t`) to perform the following actions:

1. Solve any CAPTCHAs or log into your account if prompted.
2. **Manually click to open the "Comments" button** on the video. The scraper requires the comments panel to be visible in the DOM to begin scrolling and extracting.

Subsequent runs will use the saved session to bypass login checks, but you must still ensure the comments section is open before the waiting timer runs out.

### Basic Usage (Scrape all comments)

```bash
python src/scraper.py "https://www.tiktok.com/@username/video/1234567890123456789"
```

### Advanced Usage (Filter by keyword and customize scrolls)

You can filter the comments to only include those containing a specific word (e.g., "song") and increase the number of scrolls to load more comments.

```bash
python src/scraper.py "https://www.tiktok.com/@username/video/1234567890123456789" -k "song" -s 20 -o "filtered_comments.csv"
```

### Command Line Arguments

- `url` (Required): The full URL of the TikTok video.
- `-k`, `--keyword`: Filter comments containing this specific keyword.
- `-s`, `--scrolls`: Number of times to scroll down to load more comments (Default: 10).
- `-o`, `--output`: The filename for the exported CSV (Default: `comments.csv`).
- `-t`, `--solvetime`: Seconds to wait for manual CAPTCHA solving or login before scraping begins (Default: 10).

## Tech Stack

- **Python 3.8+**
- **Playwright:** For browser automation and DOM interaction.
- **CSV:** Standard library for data export.
