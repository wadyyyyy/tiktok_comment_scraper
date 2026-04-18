import argparse
import csv
import logging
import time
from typing import Optional

from playwright.sync_api import sync_playwright

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def scrape_tiktok_comments(
    url: str,
    keyword: Optional[str] = None,
    max_scrolls: int = 20,
    output_file: str = "comments.csv",
    solvetime: int = 10,
):
    """
    Scrape comments from a TikTok video URL using Playwright.

    :param url: The TikTok video URL.
    :param keyword: Optional keyword to filter comments.
    :param max_scrolls: Number of times to scroll down to load more comments.
    :param output_file: Path to the output CSV file.
    :param solvetime: Seconds to wait for manual CAPTCHA solving.
    """
    logger.info(f"Starting scraper for URL: {url}")
    if keyword:
        logger.info(f"Filtering by keyword: '{keyword}'")

    comments_data = []

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir="./playwright_user_data",
            headless=False,
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )

        page = context.pages[0] if context.pages else context.new_page()

        try:
            page.goto(url, wait_until="networkidle")
            logger.info(
                f"Page loaded. Please solve CAPTCHA and manually open the 'Comments' section. Waiting {solvetime} seconds..."
            )
            page.wait_for_timeout(solvetime * 1000)

            logger.info("Scrolling to load comments...")
            for i in range(max_scrolls):
                # Try to find the last comment and scroll it into view
                page.evaluate("""() => {
                    const comments = document.querySelectorAll('[data-e2e="comment-level-1"]');
                    if (comments.length > 0) {
                        comments[comments.length - 1].scrollIntoView();
                    } else {
                        window.scrollBy(0, 2000);
                    }
                }""")
                page.wait_for_timeout(1500)
                logger.info(f"Scroll {i + 1}/{max_scrolls} completed.")

            logger.info("Extracting comments from the DOM...")
            extracted = page.evaluate("""() => {
                const commentNodes = document.querySelectorAll('[data-e2e="comment-level-1"]');
                const results = [];

                commentNodes.forEach(node => {
                    const text = node.innerText || '';

                    // The username is usually in an anchor tag right above the comment text
                    // We traverse up to find the common container and extract the username
                    const container = node.closest('[class*="DivCommentItemContainer"]') || node.parentElement.parentElement;
                    let author = "Unknown";
                    if (container) {
                        const authorNode = container.querySelector('[data-e2e="comment-username-1"]') || container.querySelector('a');
                        if (authorNode) {
                            author = authorNode.innerText || "Unknown";
                        }
                    }

                    results.push({ author: author.trim(), text: text.trim() });
                });
                return results;
            }""")

            for item in extracted:
                author = item.get("author", "Unknown")
                text = item.get("text", "")

                if not text:
                    continue

                if keyword:
                    if keyword.lower() not in text.lower():
                        continue

                comments_data.append({"author": author, "text": text})

            logger.info(f"Successfully extracted {len(comments_data)} comments.")

        except Exception as e:
            logger.error(f"An error occurred during scraping: {e}")
        finally:
            context.close()

    if comments_data:
        try:
            with open(output_file, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["author", "text"])
                writer.writeheader()
                writer.writerows(comments_data)
            logger.info(f"Data successfully exported to {output_file}")
        except Exception as e:
            logger.error(f"Failed to write CSV file: {e}")
    else:
        logger.warning("No comments found or matched the filter.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TikTok Comment Scraper")
    parser.add_argument("url", help="TikTok video URL to scrape")
    parser.add_argument(
        "-k", "--keyword", help="Filter comments by a specific keyword", default=None
    )
    parser.add_argument(
        "-s",
        "--scrolls",
        help="Number of times to scroll down (default: 10)",
        type=int,
        default=10,
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output CSV filename (default: comments.csv)",
        default="comments.csv",
    )
    parser.add_argument(
        "-t",
        "--solvetime",
        help="Seconds to wait for manual CAPTCHA solving (default: 10)",
        type=int,
        default=10,
    )

    args = parser.parse_args()

    scrape_tiktok_comments(
        url=args.url,
        keyword=args.keyword,
        max_scrolls=args.scrolls,
        output_file=args.output,
        solvetime=args.solvetime,
    )
