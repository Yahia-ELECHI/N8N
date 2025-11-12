#!/usr/bin/env python3
"""
Script utilisant Playwright pour scraper les questions d'examen
Playwright simule un vrai navigateur, ce qui contourne la plupart des protections anti-bot
Installation: pip install playwright && playwright install chromium
Usage: python itexams_scraper_playwright.py
"""

import json
import time
import sys
import asyncio
import random
from typing import List, Dict, Optional

try:
    from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("❌ Playwright not installed!")
    print("Install it with: pip install playwright && playwright install chromium")
    sys.exit(1)

from bs4 import BeautifulSoup


class PlaywrightITExamsScraper:
    def __init__(self, exam_code: str = "500-442", headless: bool = True):
        self.exam_code = exam_code
        self.base_url = f"https://www.itexams.com/exam/{exam_code}"
        self.headless = headless
        self.questions = []
        self.browser = None
        self.context = None
        self.page = None

    async def setup(self):
        """Initialise le navigateur Playwright"""
        print("🌐 Setting up Playwright browser...")
        self.playwright = await async_playwright().start()

        # Lancer le navigateur avec des options qui le rendent plus "humain"
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
            ]
        )

        # Créer un contexte avec un viewport et user-agent réalistes
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
        )

        # Masquer les signes d'automatisation
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
        """)

        self.page = await self.context.new_page()
        print("✅ Browser ready!")

    async def cleanup(self):
        """Ferme le navigateur"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
        print("🔒 Browser closed")

    async def fetch_page(self, page_num: int, retry_count: int = 3) -> Optional[str]:
        """Récupère le contenu HTML d'une page avec Playwright"""
        url = f"{self.base_url}/{page_num}"

        for attempt in range(retry_count):
            try:
                print(f"📄 Fetching page {page_num} (attempt {attempt + 1}/{retry_count})...")

                # Délai aléatoire pour simuler comportement humain
                if attempt > 0:
                    wait_time = random.uniform(3, 7)
                    print(f"⏳ Waiting {wait_time:.2f}s before retry...")
                    await asyncio.sleep(wait_time)
                else:
                    await asyncio.sleep(random.uniform(1, 3))

                # Naviguer vers la page
                response = await self.page.goto(url, wait_until='domcontentloaded', timeout=30000)

                if response and response.status == 200:
                    # Attendre que le contenu se charge
                    try:
                        await self.page.wait_for_load_state('networkidle', timeout=10000)
                    except:
                        # Si networkidle timeout, continuer quand même
                        pass

                    # Simuler un comportement humain (scroll aléatoire)
                    await self.page.evaluate("""
                        window.scrollTo(0, Math.floor(Math.random() * 500));
                    """)
                    await asyncio.sleep(random.uniform(0.5, 1.5))

                    # Récupérer le HTML
                    html = await self.page.content()

                    if len(html) > 500:
                        print(f"✅ Page {page_num} fetched successfully ({len(html)} bytes)")
                        return html
                    else:
                        print(f"⚠️  Page too short ({len(html)} bytes)")

                elif response:
                    print(f"⚠️  Status code {response.status} on page {page_num}")
                    if response.status == 403:
                        print("⚠️  Access forbidden - the site might have detected automation")
                        # Essayer de faire une pause plus longue
                        if attempt < retry_count - 1:
                            wait_time = random.uniform(10, 15)
                            print(f"⏳ Long pause: {wait_time:.2f}s...")
                            await asyncio.sleep(wait_time)
                            continue
                else:
                    print(f"❌ No response received for page {page_num}")

            except PlaywrightTimeout:
                print(f"⏱️  Timeout while loading page {page_num}")
                if attempt < retry_count - 1:
                    continue

            except Exception as e:
                print(f"❌ Error fetching page {page_num}: {e}")
                if attempt < retry_count - 1:
                    continue

        return None

    def parse_question_flexible(self, html: str, page_num: int) -> Optional[Dict]:
        """Parse une question avec une approche flexible"""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Sauvegarder pour debug
            if page_num <= 3:
                with open(f'debug_playwright_page_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html)

            question_text = None
            answers = []
            correct_answer = None
            explanation = None

            # Recherche par patterns multiples
            selectors = [
                'div.question-body', 'div.exam-question', 'div#question',
                'div.question', 'article.question', 'div.content',
                'div.question-text', 'div.exam-content', 'div.main-content',
                'div.qa-content', 'div.exam-body', 'div.problem'
            ]

            question_container = None
            for selector in selectors:
                parts = selector.split('.')
                tag = parts[0].split('#')[0]
                class_name = parts[1] if len(parts) > 1 else None
                id_name = parts[0].split('#')[1] if '#' in parts[0] else None

                if class_name:
                    question_container = soup.find(tag, class_=class_name)
                elif id_name:
                    question_container = soup.find(tag, id=id_name)

                if question_container:
                    print(f"✅ Found question container: {selector}")
                    break

            # Chercher le plus grand bloc de texte si pas trouvé
            if not question_container:
                all_containers = soup.find_all(['div', 'article', 'section'])
                max_length = 0
                for container in all_containers:
                    text = container.get_text(strip=True)
                    if len(text) > max_length and len(text) > 100:
                        max_length = len(text)
                        question_container = container

            if question_container:
                # Extraire le texte de la question
                question_paragraphs = question_container.find_all(['p', 'h1', 'h2', 'h3', 'div'], limit=5)
                if question_paragraphs:
                    question_texts = [p.get_text(strip=True) for p in question_paragraphs if len(p.get_text(strip=True)) > 20]
                    if question_texts:
                        question_text = ' '.join(question_texts[:2])  # Prendre les 2 premiers paragraphes

                if not question_text:
                    question_text = question_container.get_text(strip=True)[:1000]

                # Chercher les réponses
                answer_patterns = [
                    ('li', 'answer'), ('div', 'answer'), ('li', 'option'),
                    ('div', 'option'), ('label', None), ('li', None),
                    ('div', 'choice'), ('p', 'option')
                ]

                for tag, class_name in answer_patterns:
                    if class_name:
                        elements = question_container.find_all(tag, class_=class_name)
                    else:
                        # Chercher dans des listes ul/ol
                        lists = question_container.find_all(['ul', 'ol'])
                        elements = []
                        for lst in lists:
                            elements.extend(lst.find_all(tag))

                    if elements and len(elements) >= 2:
                        answers = [el.get_text(strip=True) for el in elements if len(el.get_text(strip=True)) > 1]
                        if len(answers) >= 2:
                            print(f"✅ Found {len(answers)} answers")
                            break

                # Chercher la réponse correcte
                correct_patterns = [
                    ('div', 'correct-answer'), ('div', 'answer-key'),
                    ('span', 'correct'), ('div', 'correct'), ('strong', 'correct'),
                    ('p', 'correct-answer')
                ]

                for tag, class_name in correct_patterns:
                    elem = soup.find(tag, class_=class_name)
                    if elem:
                        correct_answer = elem.get_text(strip=True)
                        print(f"✅ Found correct answer")
                        break

                # Chercher l'explication
                explanation_patterns = [
                    ('div', 'explanation'), ('div', 'answer-explanation'),
                    ('div', 'discussion'), ('p', 'explanation'),
                    ('div', 'rationale')
                ]

                for tag, class_name in explanation_patterns:
                    elem = soup.find(tag, class_=class_name)
                    if elem:
                        explanation = elem.get_text(strip=True)
                        print(f"✅ Found explanation")
                        break

            if question_text or answers:
                return {
                    'page': page_num,
                    'question': question_text or "Question text not extracted",
                    'answers': answers,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'url': f"{self.base_url}/{page_num}"
                }
            else:
                print(f"⚠️  No content found on page {page_num}")
                return None

        except Exception as e:
            print(f"❌ Error parsing page {page_num}: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def scrape_all_questions(self, total_questions: int = 60, start_page: int = 1):
        """Scrape toutes les questions"""
        print(f"\n🚀 Starting Playwright scraper for exam {self.exam_code}")
        print(f"📊 Questions to scrape: {total_questions} (from page {start_page})\n")

        await self.setup()

        try:
            for page_num in range(start_page, start_page + total_questions):
                print(f"\n{'='*60}")
                print(f"Question {page_num - start_page + 1}/{total_questions} (page {page_num})")
                print(f"{'='*60}")

                html = await self.fetch_page(page_num)

                if html:
                    question_data = self.parse_question_flexible(html, page_num)
                    if question_data:
                        self.questions.append(question_data)
                        print(f"✅ Question {page_num} parsed")
                        if question_data['question']:
                            preview = question_data['question'][:100].replace('\n', ' ')
                            print(f"📝 Preview: {preview}...")
                    else:
                        print(f"⚠️  Failed to parse page {page_num}")
                else:
                    print(f"❌ Failed to fetch page {page_num}")

                # Progress
                if page_num - start_page + 1 > 0:
                    success_rate = (len(self.questions) / (page_num - start_page + 1)) * 100
                    print(f"\n📈 Progress: {len(self.questions)}/{page_num - start_page + 1} ({success_rate:.1f}%)")

        finally:
            await self.cleanup()

        print(f"\n{'='*60}")
        print(f"✨ Scraping completed!")
        print(f"📊 Total: {len(self.questions)}/{total_questions} questions")
        print(f"{'='*60}\n")

    def save_to_json(self, filename: str = "itexams_questions.json"):
        """Sauvegarde en JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'exam_code': self.exam_code,
                    'total_questions': len(self.questions),
                    'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'scraper': 'playwright',
                    'questions': self.questions
                }, f, ensure_ascii=False, indent=2)
            print(f"💾 Saved to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving JSON: {e}")
            return False

    def save_to_markdown(self, filename: str = "itexams_questions.md"):
        """Sauvegarde en Markdown"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# Exam {self.exam_code} - Questions\n\n")
                f.write(f"Total: {len(self.questions)}\n")
                f.write(f"Scraped: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Method: Playwright\n\n---\n\n")

                for i, q in enumerate(self.questions, 1):
                    f.write(f"## Question {i} (Page {q['page']})\n\n")
                    f.write(f"{q['question']}\n\n")

                    if q['answers']:
                        f.write("### Answers:\n\n")
                        for j, ans in enumerate(q['answers'], 1):
                            f.write(f"{j}. {ans}\n")
                        f.write("\n")

                    if q['correct_answer']:
                        f.write(f"**Correct:** {q['correct_answer']}\n\n")

                    if q['explanation']:
                        f.write(f"**Explanation:** {q['explanation']}\n\n")

                    f.write(f"[Source]({q['url']})\n\n---\n\n")

            print(f"💾 Saved to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving Markdown: {e}")
            return False


async def main():
    EXAM_CODE = "500-442"
    TOTAL_QUESTIONS = 60
    START_PAGE = 1
    HEADLESS = True  # Mettre False pour voir le navigateur

    print("\n" + "="*60)
    print("ITExams Playwright Scraper")
    print("="*60 + "\n")

    scraper = PlaywrightITExamsScraper(exam_code=EXAM_CODE, headless=HEADLESS)

    await scraper.scrape_all_questions(total_questions=TOTAL_QUESTIONS, start_page=START_PAGE)

    if scraper.questions:
        scraper.save_to_json(f"{EXAM_CODE}_questions.json")
        scraper.save_to_markdown(f"{EXAM_CODE}_questions.md")

        print(f"\n✅ Success! Scraped {len(scraper.questions)} questions")
        print(f"\n📁 Files:")
        print(f"   - {EXAM_CODE}_questions.json")
        print(f"   - {EXAM_CODE}_questions.md")
        print(f"\n💡 Check debug_playwright_page_*.html for structure")
    else:
        print("\n❌ No questions scraped")
        print("\n🔍 Debug files: debug_playwright_page_*.html")
        sys.exit(1)


if __name__ == "__main__":
    if not PLAYWRIGHT_AVAILABLE:
        sys.exit(1)

    asyncio.run(main())
