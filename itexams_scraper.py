#!/usr/bin/env python3
"""
Script pour scraper les questions d'examen depuis itexams.com
Usage: python itexams_scraper.py
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import sys
from typing import List, Dict, Optional
import random

class ITExamsScraper:
    def __init__(self, exam_code: str = "500-442"):
        self.exam_code = exam_code
        self.base_url = f"https://www.itexams.com/exam/{exam_code}"
        self.session = requests.Session()

        # Headers pour simuler un navigateur réel
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        }

        self.session.headers.update(self.headers)
        self.questions = []

    def fetch_page(self, page_num: int, retry_count: int = 3) -> Optional[str]:
        """Récupère le contenu HTML d'une page avec retry logic"""
        url = f"{self.base_url}/{page_num}"

        for attempt in range(retry_count):
            try:
                print(f"📄 Fetching page {page_num} (attempt {attempt + 1}/{retry_count})...")

                # Ajouter un délai aléatoire pour simuler un comportement humain
                if attempt > 0:
                    wait_time = random.uniform(2, 5)
                    print(f"⏳ Waiting {wait_time:.2f}s before retry...")
                    time.sleep(wait_time)
                else:
                    # Délai entre les requêtes normales
                    time.sleep(random.uniform(1, 3))

                response = self.session.get(url, timeout=30)

                if response.status_code == 200:
                    print(f"✅ Page {page_num} fetched successfully")
                    return response.text
                elif response.status_code == 403:
                    print(f"⚠️  403 Forbidden on page {page_num}")
                    if attempt < retry_count - 1:
                        # Essayer de rafraîchir la session
                        self.session = requests.Session()
                        self.session.headers.update(self.headers)
                        continue
                else:
                    print(f"⚠️  Status code {response.status_code} on page {page_num}")

            except requests.exceptions.RequestException as e:
                print(f"❌ Error fetching page {page_num}: {e}")
                if attempt < retry_count - 1:
                    continue

        return None

    def parse_question(self, html: str, page_num: int) -> Optional[Dict]:
        """Parse une question depuis le HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Trouver la question (adaptation selon la structure réelle du site)
            question_div = soup.find('div', class_='question-body') or \
                          soup.find('div', class_='exam-question') or \
                          soup.find('div', {'id': 'question'}) or \
                          soup.find('article') or \
                          soup.find('div', class_='content')

            if not question_div:
                # Essayer de trouver tout div qui contient du texte substantiel
                all_divs = soup.find_all('div')
                for div in all_divs:
                    text = div.get_text(strip=True)
                    if len(text) > 100:  # Question probablement longue
                        question_div = div
                        break

            if not question_div:
                print(f"⚠️  Could not find question content on page {page_num}")
                # Sauvegarder le HTML pour debug
                with open(f'debug_page_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html)
                return None

            # Extraire le texte de la question
            question_text = question_div.get_text(strip=True)

            # Chercher les options de réponse
            answers = []

            # Plusieurs patterns possibles pour les réponses
            answer_patterns = [
                {'tag': 'li', 'class': 'answer'},
                {'tag': 'div', 'class': 'answer'},
                {'tag': 'li'},  # Toutes les listes
                {'tag': 'div', 'class': 'option'},
            ]

            for pattern in answer_patterns:
                answer_elements = question_div.find_all(pattern['tag'],
                                                        class_=pattern.get('class'))
                if answer_elements:
                    answers = [elem.get_text(strip=True) for elem in answer_elements]
                    break

            # Chercher la réponse correcte
            correct_answer = None
            correct_elem = soup.find('div', class_='correct-answer') or \
                          soup.find('div', class_='answer-key') or \
                          soup.find('span', class_='correct')

            if correct_elem:
                correct_answer = correct_elem.get_text(strip=True)

            # Chercher l'explication
            explanation = None
            explanation_elem = soup.find('div', class_='explanation') or \
                              soup.find('div', class_='answer-explanation')

            if explanation_elem:
                explanation = explanation_elem.get_text(strip=True)

            question_data = {
                'page': page_num,
                'question': question_text,
                'answers': answers,
                'correct_answer': correct_answer,
                'explanation': explanation,
                'url': f"{self.base_url}/{page_num}"
            }

            return question_data

        except Exception as e:
            print(f"❌ Error parsing page {page_num}: {e}")
            return None

    def scrape_all_questions(self, total_questions: int = 60):
        """Scrape toutes les questions"""
        print(f"\n🚀 Starting scraper for exam {self.exam_code}")
        print(f"📊 Total questions to scrape: {total_questions}\n")

        for page_num in range(1, total_questions + 1):
            print(f"\n{'='*60}")
            print(f"Processing question {page_num}/{total_questions}")
            print(f"{'='*60}")

            html = self.fetch_page(page_num)

            if html:
                question_data = self.parse_question(html, page_num)
                if question_data:
                    self.questions.append(question_data)
                    print(f"✅ Question {page_num} parsed successfully")
                    print(f"📝 Question preview: {question_data['question'][:100]}...")
                else:
                    print(f"⚠️  Failed to parse question {page_num}")
            else:
                print(f"❌ Failed to fetch page {page_num}")
                # Continuer malgré les erreurs
                continue

            # Afficher la progression
            success_rate = (len(self.questions) / page_num) * 100
            print(f"\n📈 Progress: {len(self.questions)}/{page_num} questions scraped ({success_rate:.1f}% success rate)")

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

    # Créer le scraper
    scraper = ITExamsScraper(exam_code=EXAM_CODE)

    # Scraper toutes les questions
    scraper.scrape_all_questions(total_questions=TOTAL_QUESTIONS)

    # Sauvegarder les résultats
    if scraper.questions:
        scraper.save_to_json(f"{EXAM_CODE}_questions.json")
        scraper.save_to_markdown(f"{EXAM_CODE}_questions.md")

        print(f"\n✅ Successfully scraped {len(scraper.questions)} questions!")
        print(f"\n📁 Output files:")
        print(f"   - {EXAM_CODE}_questions.json")
        print(f"   - {EXAM_CODE}_questions.md")
    else:
        print("\n❌ No questions were scraped. Please check the debug files.")
        sys.exit(1)


if __name__ == "__main__":
    main()
