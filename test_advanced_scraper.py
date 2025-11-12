#!/usr/bin/env python3
"""Test du scraper avancé sur quelques pages"""

import sys
sys.path.insert(0, '/home/user/N8N')

from itexams_scraper_advanced import AdvancedITExamsScraper

def main():
    print("🧪 Testing advanced scraper on first 3 pages...\n")

    scraper = AdvancedITExamsScraper(exam_code="500-442")
    scraper.scrape_all_questions(total_questions=3, start_page=1)

    if scraper.questions:
        print(f"\n✅ Test successful! Scraped {len(scraper.questions)} questions")
        scraper.save_to_json("test_advanced_questions.json")
        scraper.save_to_markdown("test_advanced_questions.md")

        # Afficher un aperçu
        print("\n" + "="*60)
        print("PREVIEW OF SCRAPED DATA")
        print("="*60)
        for i, q in enumerate(scraper.questions, 1):
            print(f"\nQuestion {i}:")
            print(f"  Text: {q['question'][:100]}...")
            print(f"  Answers: {len(q['answers'])} options")
            print(f"  Correct: {q['correct_answer'] or 'Not found'}")
    else:
        print("\n❌ Test failed - no questions scraped")
        print("\n💡 Tips:")
        print("  1. Try with Playwright instead (more reliable)")
        print("  2. Check if your IP is blocked")
        print("  3. Review debug files: debug_page_*.html")

if __name__ == "__main__":
    main()
