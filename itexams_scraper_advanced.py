#!/usr/bin/env python3
"""
Script avancé pour scraper les questions d'examen depuis itexams.com
Utilise plusieurs techniques pour contourner les protections anti-bot
Usage: python itexams_scraper_advanced.py
"""

import json
import time
import sys
import random
from typing import List, Dict, Optional

# Essayer d'importer cloudscraper (meilleur pour Cloudflare)
try:
    import cloudscraper
    USE_CLOUDSCRAPER = True
    print("✅ Using cloudscraper for better anti-bot bypass")
except ImportError:
    import requests
    USE_CLOUDSCRAPER = False
    print("ℹ️  Install cloudscraper for better results: pip install cloudscraper")

from bs4 import BeautifulSoup


class AdvancedITExamsScraper:
    def __init__(self, exam_code: str = "500-442"):
        self.exam_code = exam_code
        self.base_url = f"https://www.itexams.com/exam/{exam_code}"

        if USE_CLOUDSCRAPER:
            # Cloudscraper peut contourner Cloudflare automatiquement
            self.scraper = cloudscraper.create_scraper(
                browser={
                    'browser': 'chrome',
                    'platform': 'windows',
                    'desktop': True
                }
            )
        else:
            self.scraper = requests.Session()

        # Headers encore plus réalistes
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.google.com/',
        }

        if not USE_CLOUDSCRAPER:
            self.scraper.headers.update(self.headers)

        self.questions = []

    def fetch_page(self, page_num: int, retry_count: int = 3) -> Optional[str]:
        """Récupère le contenu HTML d'une page avec retry logic avancée"""
        url = f"{self.base_url}/{page_num}"

        for attempt in range(retry_count):
            try:
                print(f"📄 Fetching page {page_num} (attempt {attempt + 1}/{retry_count})...")

                # Ajouter un délai aléatoire pour simuler un comportement humain
                if attempt > 0:
                    wait_time = random.uniform(3, 7)
                    print(f"⏳ Waiting {wait_time:.2f}s before retry...")
                    time.sleep(wait_time)
                else:
                    # Délai entre les requêtes normales
                    time.sleep(random.uniform(2, 4))

                # Mise à jour du referer pour simuler la navigation
                if page_num > 1:
                    self.headers['Referer'] = f"{self.base_url}/{page_num - 1}"

                if USE_CLOUDSCRAPER:
                    response = self.scraper.get(url, headers=self.headers, timeout=30)
                else:
                    response = self.scraper.get(url, timeout=30)

                print(f"📡 Response status: {response.status_code}")

                if response.status_code == 200:
                    # Vérifier si c'est vraiment du contenu (pas une page d'erreur HTML)
                    if len(response.text) > 500:  # Page trop courte = probablement erreur
                        print(f"✅ Page {page_num} fetched successfully ({len(response.text)} bytes)")
                        return response.text
                    else:
                        print(f"⚠️  Page too short ({len(response.text)} bytes), might be an error page")

                elif response.status_code == 403:
                    print(f"⚠️  403 Forbidden on page {page_num}")
                    if attempt < retry_count - 1:
                        # Réinitialiser le scraper
                        if USE_CLOUDSCRAPER:
                            self.scraper = cloudscraper.create_scraper(
                                browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True}
                            )
                        else:
                            self.scraper = requests.Session()
                            self.scraper.headers.update(self.headers)
                        continue

                elif response.status_code == 429:
                    print(f"⚠️  Rate limited (429) on page {page_num}")
                    wait_time = random.uniform(10, 20)
                    print(f"⏳ Waiting {wait_time:.2f}s for rate limit...")
                    time.sleep(wait_time)
                    continue

                else:
                    print(f"⚠️  Status code {response.status_code} on page {page_num}")

            except Exception as e:
                print(f"❌ Error fetching page {page_num}: {e}")
                if attempt < retry_count - 1:
                    continue

        return None

    def parse_question_flexible(self, html: str, page_num: int) -> Optional[Dict]:
        """Parse une question avec une approche flexible pour différentes structures HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Sauvegarder le HTML brut pour analyse si nécessaire
            if page_num <= 3:  # Sauvegarder seulement les 3 premières pour debug
                with open(f'debug_page_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html[:5000])  # Premiers 5000 caractères

            # Recherche flexible du contenu de la question
            question_text = None
            answers = []
            correct_answer = None
            explanation = None

            # Pattern 1: Chercher par classes courantes
            selectors = [
                'div.question-body', 'div.exam-question', 'div#question',
                'div.question', 'article', 'div.content', 'div.question-text',
                'div.exam-content', 'div.main-content', 'div.qa-content'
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
                else:
                    question_container = soup.find(tag)

                if question_container:
                    print(f"✅ Found question container with selector: {selector}")
                    break

            # Si toujours pas trouvé, chercher le plus grand bloc de texte
            if not question_container:
                all_divs = soup.find_all(['div', 'article', 'section'])
                max_text_length = 0
                for div in all_divs:
                    text_length = len(div.get_text(strip=True))
                    if text_length > max_text_length:
                        max_text_length = text_length
                        question_container = div

            if question_container:
                # Extraire le texte de la question principale
                # Chercher un paragraphe ou h1-h6 qui contient la question
                question_elem = question_container.find(['p', 'h1', 'h2', 'h3', 'h4', 'div'])
                if question_elem:
                    question_text = question_elem.get_text(strip=True)

                # Si pas trouvé, prendre tout le texte du container
                if not question_text:
                    question_text = question_container.get_text(strip=True)[:500]  # Limiter à 500 chars

                # Chercher les réponses (patterns multiples)
                answer_selectors = [
                    ('li', 'answer'), ('div', 'answer'), ('li', 'option'),
                    ('div', 'option'), ('li', None), ('div', 'choice')
                ]

                for tag, class_name in answer_selectors:
                    if class_name:
                        answer_elements = question_container.find_all(tag, class_=class_name)
                    else:
                        answer_elements = question_container.find_all(tag)

                    if answer_elements and len(answer_elements) >= 2:  # Au moins 2 réponses
                        answers = [elem.get_text(strip=True) for elem in answer_elements]
                        print(f"✅ Found {len(answers)} answers with {tag}.{class_name}")
                        break

                # Chercher la réponse correcte
                correct_selectors = [
                    ('div', 'correct-answer'), ('div', 'answer-key'),
                    ('span', 'correct'), ('div', 'correct'), ('strong', 'correct')
                ]

                for tag, class_name in correct_selectors:
                    correct_elem = soup.find(tag, class_=class_name)
                    if correct_elem:
                        correct_answer = correct_elem.get_text(strip=True)
                        break

                # Chercher l'explication
                explanation_selectors = [
                    ('div', 'explanation'), ('div', 'answer-explanation'),
                    ('div', 'discussion'), ('p', 'explanation')
                ]

                for tag, class_name in explanation_selectors:
                    explanation_elem = soup.find(tag, class_=class_name)
                    if explanation_elem:
                        explanation = explanation_elem.get_text(strip=True)
                        break

            # Créer l'objet question même si toutes les données ne sont pas présentes
            if question_text or answers:
                question_data = {
                    'page': page_num,
                    'question': question_text or "Question text not found",
                    'answers': answers,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'url': f"{self.base_url}/{page_num}",
                    'raw_html_snippet': html[:1000]  # Garder un extrait pour référence
                }
                return question_data
            else:
                print(f"⚠️  No question content found on page {page_num}")
                return None

        except Exception as e:
            print(f"❌ Error parsing page {page_num}: {e}")
            import traceback
            traceback.print_exc()
            return None

    def scrape_all_questions(self, total_questions: int = 60, start_page: int = 1):
        """Scrape toutes les questions"""
        print(f"\n🚀 Starting advanced scraper for exam {self.exam_code}")
        print(f"📊 Total questions to scrape: {total_questions} (starting from page {start_page})\n")

        for page_num in range(start_page, start_page + total_questions):
            print(f"\n{'='*60}")
            print(f"Processing question {page_num - start_page + 1}/{total_questions} (page {page_num})")
            print(f"{'='*60}")

            html = self.fetch_page(page_num)

            if html:
                question_data = self.parse_question_flexible(html, page_num)
                if question_data:
                    self.questions.append(question_data)
                    print(f"✅ Question {page_num} parsed successfully")
                    if question_data['question']:
                        preview = question_data['question'][:100].replace('\n', ' ')
                        print(f"📝 Question preview: {preview}...")
                else:
                    print(f"⚠️  Failed to parse question {page_num}")
            else:
                print(f"❌ Failed to fetch page {page_num}")

            # Afficher la progression
            if page_num - start_page + 1 > 0:
                success_rate = (len(self.questions) / (page_num - start_page + 1)) * 100
                print(f"\n📈 Progress: {len(self.questions)}/{page_num - start_page + 1} questions scraped ({success_rate:.1f}% success rate)")

        print(f"\n{'='*60}")
        print(f"✨ Scraping completed!")
        print(f"📊 Total questions scraped: {len(self.questions)}/{total_questions}")
        print(f"{'='*60}\n")

    def save_to_json(self, filename: str = "itexams_questions.json"):
        """Sauvegarde les questions dans un fichier JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'exam_code': self.exam_code,
                    'total_questions': len(self.questions),
                    'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'questions': self.questions
                }, f, ensure_ascii=False, indent=2)

            print(f"💾 Questions saved to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving to JSON: {e}")
            return False

    def save_to_markdown(self, filename: str = "itexams_questions.md"):
        """Sauvegarde les questions dans un fichier Markdown"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# Exam {self.exam_code} - Questions\n\n")
                f.write(f"Total questions: {len(self.questions)}\n")
                f.write(f"Scraped at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("---\n\n")

                for i, q in enumerate(self.questions, 1):
                    f.write(f"## Question {i} (Page {q['page']})\n\n")
                    f.write(f"{q['question']}\n\n")

                    if q['answers']:
                        f.write("### Answers:\n\n")
                        for j, answer in enumerate(q['answers'], 1):
                            f.write(f"{j}. {answer}\n")
                        f.write("\n")

                    if q['correct_answer']:
                        f.write(f"**Correct Answer:** {q['correct_answer']}\n\n")

                    if q['explanation']:
                        f.write(f"**Explanation:** {q['explanation']}\n\n")

                    f.write(f"**Source:** {q['url']}\n\n")
                    f.write("---\n\n")

            print(f"💾 Questions saved to {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving to Markdown: {e}")
            return False


def main():
    # Paramètres
    EXAM_CODE = "500-442"
    TOTAL_QUESTIONS = 60
    START_PAGE = 1

    print("\n" + "="*60)
    print("ITExams Advanced Scraper")
    print("="*60)

    if not USE_CLOUDSCRAPER:
        print("\n⚠️  WARNING: cloudscraper not installed!")
        print("For better results, install it with:")
        print("   pip install cloudscraper")
        print("\nContinuing with basic requests...\n")

    # Créer le scraper
    scraper = AdvancedITExamsScraper(exam_code=EXAM_CODE)

    # Scraper toutes les questions
    scraper.scrape_all_questions(total_questions=TOTAL_QUESTIONS, start_page=START_PAGE)

    # Sauvegarder les résultats
    if scraper.questions:
        scraper.save_to_json(f"{EXAM_CODE}_questions.json")
        scraper.save_to_markdown(f"{EXAM_CODE}_questions.md")

        print(f"\n✅ Successfully scraped {len(scraper.questions)} questions!")
        print(f"\n📁 Output files:")
        print(f"   - {EXAM_CODE}_questions.json")
        print(f"   - {EXAM_CODE}_questions.md")
        print(f"\n💡 Tip: Check debug_page_*.html files to understand the page structure")
    else:
        print("\n❌ No questions were scraped.")
        print("\n🔍 Troubleshooting:")
        print("   1. The site might be using advanced bot protection (Cloudflare, etc.)")
        print("   2. Try installing cloudscraper: pip install cloudscraper")
        print("   3. Check debug_page_*.html files to see what was received")
        print("   4. You may need to use a browser automation tool like Playwright/Selenium")
        print("   5. Consider using a proxy or VPN if the site blocks your IP")
        sys.exit(1)


if __name__ == "__main__":
    main()
