#!/usr/bin/env python3
"""Script de test pour vérifier le scraper sur quelques pages"""

import sys
sys.path.insert(0, '/home/user/N8N')

from itexams_scraper import ITExamsScraper

def main():
    print("🧪 Testing scraper on first 3 pages...\n")

    scraper = ITExamsScraper(exam_code="500-442")

    # Tester seulement 3 pages
    scraper.scrape_all_questions(total_questions=3)

    if scraper.questions:
        print(f"\n✅ Test successful! Scraped {len(scraper.questions)} questions")
        scraper.save_to_json("test_questions.json")
        scraper.save_to_markdown("test_questions.md")
    else:
        print("\n❌ Test failed - no questions scraped")
        print("Check debug_page_*.html files for more information")

if __name__ == "__main__":
    main()
