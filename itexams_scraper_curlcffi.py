#!/usr/bin/env python3
"""
Scraper avec curl-cffi - impersonate Chrome parfaitement au niveau TLS
curl-cffi peut contourner les détections basées sur TLS fingerprinting
"""

from curl_cffi import requests
from bs4 import BeautifulSoup
import json
import time
import random
from typing import List, Dict, Optional

class CurlCffiITExamsScraper:
    def __init__(self, exam_code: str = "500-442"):
        self.exam_code = exam_code
        self.base_url = f"https://www.itexams.com/exam/{exam_code}"
        self.questions = []
        # curl-cffi peut impersonate différents navigateurs
        self.impersonate = "chrome120"  # Ou: chrome110, chrome99, safari15_5, etc.

    def fetch_page(self, page_num: int, retry_count: int = 5) -> Optional[str]:
        """Fetch avec curl-cffi qui imite parfaitement Chrome"""
        url = f"{self.base_url}/{page_num}"

        for attempt in range(retry_count):
            try:
                print(f"📄 Fetching page {page_num} (attempt {attempt + 1}/{retry_count})...")

                # Délai aléatoire
                wait_time = random.uniform(2, 5) if attempt == 0 else random.uniform(5, 10)
                time.sleep(wait_time)

                # Utiliser curl-cffi avec impersonate
                response = requests.get(
                    url,
                    impersonate=self.impersonate,
                    timeout=30,
                    allow_redirects=True,
                )

                print(f"📡 Status: {response.status_code}, Size: {len(response.text)} bytes")

                if response.status_code == 200:
                    # Vérifier que ce n'est pas une page d'erreur
                    if len(response.text) > 1000:
                        if 'Access denied' not in response.text and 'Just a moment' not in response.text[:1000]:
                            print(f"✅ Page {page_num} SUCCESS!")
                            return response.text
                        else:
                            print(f"⚠️  Cloudflare challenge detected")
                            # Attendre plus longtemps
                            if attempt < retry_count - 1:
                                wait_time = random.uniform(10, 15)
                                print(f"⏳ Long wait: {wait_time:.2f}s...")
                                time.sleep(wait_time)
                    else:
                        print(f"⚠️  Page too short ({len(response.text)} bytes)")

                elif response.status_code == 403:
                    print(f"⚠️  403 Forbidden")
                    if attempt < retry_count - 1:
                        # Essayer avec un autre impersonate
                        browsers = ["chrome120", "chrome110", "chrome99", "safari15_5", "edge99"]
                        self.impersonate = browsers[(attempt + 1) % len(browsers)]
                        print(f"🔄 Switching to {self.impersonate}")
                        time.sleep(random.uniform(8, 15))

                elif response.status_code == 429:
                    print(f"⚠️  Rate limited (429)")
                    time.sleep(random.uniform(20, 30))

                else:
                    print(f"⚠️  Status: {response.status_code}")

            except Exception as e:
                print(f"❌ Error: {e}")
                if attempt < retry_count - 1:
                    time.sleep(random.uniform(5, 10))

        return None

    def parse_question(self, html: str, page_num: int) -> Optional[Dict]:
        """Parse la question du HTML avec extraction flexible"""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Debug - sauvegarder les premières pages
            if page_num <= 5:
                with open(f'debug_curlcffi_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html)
                print(f"💾 Saved debug_curlcffi_{page_num}.html")

            question_text = ""
            answers = []
            correct_answer = None
            explanation = None

            # Patterns de recherche multiples pour la question
            search_patterns = [
                ('div', {'class': 'exam-body'}),
                ('div', {'class': 'question-body'}),
                ('div', {'class': 'exam-question'}),
                ('div', {'class': 'question'}),
                ('article', {}),
                ('div', {'class': 'content'}),
                ('div', {'id': 'question'}),
                ('main', {}),
            ]

            question_container = None
            for tag, attrs in search_patterns:
                if attrs:
                    question_container = soup.find(tag, **attrs)
                else:
                    question_container = soup.find(tag)

                if question_container:
                    print(f"✅ Found container: <{tag}>")
                    break

            # Si pas trouvé, chercher le plus grand bloc de texte
            if not question_container:
                print("🔍 Searching for largest text block...")
                all_containers = soup.find_all(['div', 'article', 'main', 'section'])
                max_length = 0
                for container in all_containers:
                    text_length = len(container.get_text(strip=True))
                    if text_length > max_length and text_length > 200:
                        max_length = text_length
                        question_container = container

                if question_container:
                    print(f"✅ Found largest block ({max_length} chars)")

            if question_container:
                # Extraire la question
                question_candidates = question_container.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'div'], limit=10)
                question_texts = []

                for elem in question_candidates:
                    text = elem.get_text(strip=True)
                    # Filtrer les éléments trop courts ou qui ressemblent à du menu
                    if len(text) > 30 and 'cookie' not in text.lower() and 'login' not in text.lower():
                        question_texts.append(text)

                if question_texts:
                    # Prendre les 1-2 premiers paragraphes comme question
                    question_text = ' '.join(question_texts[:2])
                    print(f"✅ Question extracted ({len(question_text)} chars)")

                # Chercher les réponses
                # Pattern 1: Liste <ul> ou <ol>
                answer_lists = question_container.find_all(['ul', 'ol'])
                for answer_list in answer_lists:
                    list_items = answer_list.find_all('li')
                    if len(list_items) >= 2:  # Au moins 2 options
                        temp_answers = [li.get_text(strip=True) for li in list_items]
                        # Filtrer les éléments vides ou trop courts
                        temp_answers = [a for a in temp_answers if len(a) > 2]
                        if len(temp_answers) >= 2:
                            answers = temp_answers
                            print(f"✅ Found {len(answers)} answers in list")
                            break

                # Pattern 2: Divs avec class answer/option
                if not answers:
                    answer_divs = question_container.find_all(['div', 'li'], class_=lambda x: x and ('answer' in x.lower() or 'option' in x.lower()) if x else False)
                    if answer_divs:
                        answers = [div.get_text(strip=True) for div in answer_divs if len(div.get_text(strip=True)) > 2]
                        if answers:
                            print(f"✅ Found {len(answers)} answers in divs")

                # Chercher la réponse correcte
                correct_selectors = [
                    ('div', lambda x: x and 'correct' in x.lower() if x else False),
                    ('span', lambda x: x and 'correct' in x.lower() if x else False),
                    ('p', lambda x: x and 'correct' in x.lower() if x else False),
                    ('strong', lambda x: x and 'answer' in x.lower() if x else False),
                ]

                for tag, class_filter in correct_selectors:
                    correct_elem = soup.find(tag, class_=class_filter)
                    if correct_elem:
                        correct_answer = correct_elem.get_text(strip=True)
                        print(f"✅ Found correct answer")
                        break

                # Chercher l'explication
                explanation_selectors = [
                    ('div', lambda x: x and 'explanation' in x.lower() if x else False),
                    ('div', lambda x: x and 'discussion' in x.lower() if x else False),
                    ('p', lambda x: x and 'explanation' in x.lower() if x else False),
                ]

                for tag, class_filter in explanation_selectors:
                    exp_elem = soup.find(tag, class_=class_filter)
                    if exp_elem:
                        explanation = exp_elem.get_text(strip=True)
                        print(f"✅ Found explanation")
                        break

                # Créer l'objet question si on a au moins du contenu
                if question_text or answers:
                    result = {
                        'page': page_num,
                        'question': question_text if question_text else "Question text not extracted",
                        'answers': answers,
                        'correct_answer': correct_answer,
                        'explanation': explanation,
                        'url': f"{self.base_url}/{page_num}"
                    }
                    print(f"✅ Question object created")
                    return result
                else:
                    print(f"⚠️  No question or answers found")
                    return None

            else:
                print(f"⚠️  No suitable container found on page {page_num}")
                return None

        except Exception as e:
            print(f"❌ Parse error on page {page_num}: {e}")
            import traceback
            traceback.print_exc()
            return None

    def scrape_all(self, total_questions: int = 20, start_page: int = 1):
        """Scrape toutes les questions"""
        print(f"\n{'='*70}")
        print(f"🚀 curl-cffi Scraper - Impersonating {self.impersonate}")
        print(f"📊 Target: {total_questions} questions (starting from page {start_page})")
        print(f"{'='*70}\n")

        success_count = 0

        for page_num in range(start_page, start_page + total_questions):
            print(f"\n{'='*60}")
            print(f"📄 Question {page_num - start_page + 1}/{total_questions} (page {page_num})")
            print(f"{'='*60}")

            html = self.fetch_page(page_num)

            if html:
                question_data = self.parse_question(html, page_num)

                if question_data:
                    self.questions.append(question_data)
                    success_count += 1
                    print(f"\n🎉 SUCCESS! Total scraped: {success_count}/{page_num - start_page + 1}")

                    # Afficher un aperçu
                    if question_data['question']:
                        preview = question_data['question'][:80].replace('\n', ' ')
                        print(f"📝 Preview: {preview}...")
                else:
                    print(f"\n⚠️  Parse failed for page {page_num}")
            else:
                print(f"\n❌ Fetch failed for page {page_num}")

            # Afficher la progression
            if page_num - start_page + 1 > 0:
                success_rate = (success_count / (page_num - start_page + 1)) * 100
                print(f"\n📊 Progress: {success_count}/{page_num - start_page + 1} ({success_rate:.1f}% success rate)")

                # Si on a déjà 20+ questions, on peut s'arrêter
                if success_count >= 20:
                    print(f"\n🎯 TARGET REACHED! Got {success_count} questions!")
                    break

        print(f"\n{'='*70}")
        print(f"✨ Scraping session completed!")
        print(f"📊 Total scraped: {success_count} questions")
        print(f"{'='*70}\n")

        return success_count

    def save_results(self):
        """Sauvegarde les résultats"""
        if not self.questions:
            print("❌ No questions to save")
            return False

        # JSON
        json_file = f"{self.exam_code}_questions_final.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump({
                'exam_code': self.exam_code,
                'total_questions': len(self.questions),
                'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                'method': 'curl-cffi',
                'impersonate': self.impersonate,
                'questions': self.questions
            }, f, ensure_ascii=False, indent=2)

        # Markdown
        md_file = f"{self.exam_code}_questions_final.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(f"# Exam {self.exam_code} - Questions\n\n")
            f.write(f"**Total Questions:** {len(self.questions)}\n")
            f.write(f"**Scraped:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Method:** curl-cffi ({self.impersonate})\n\n")
            f.write("---\n\n")

            for i, q in enumerate(self.questions, 1):
                f.write(f"## Question {i} (Page {q['page']})\n\n")
                f.write(f"### Question:\n{q['question']}\n\n")

                if q['answers']:
                    f.write(f"### Answer Options ({len(q['answers'])} options):\n\n")
                    for j, ans in enumerate(q['answers'], 1):
                        f.write(f"{chr(64+j)}. {ans}\n")
                    f.write("\n")

                if q['correct_answer']:
                    f.write(f"### ✅ Correct Answer:\n{q['correct_answer']}\n\n")

                if q['explanation']:
                    f.write(f"### 📖 Explanation:\n{q['explanation']}\n\n")

                f.write(f"**Source URL:** {q['url']}\n\n")
                f.write("---\n\n")

        print(f"\n💾 Results saved:")
        print(f"   📄 {json_file}")
        print(f"   📄 {md_file}")

        return True


def main():
    print("\n" + "="*70)
    print("🔥 ITExams Scraper - curl-cffi Edition")
    print("="*70)

    scraper = CurlCffiITExamsScraper(exam_code="500-442")
    success_count = scraper.scrape_all(total_questions=25, start_page=1)  # Viser 25 pour être sûr d'avoir 20

    if success_count > 0:
        scraper.save_results()

        if success_count >= 20:
            print(f"\n{'='*70}")
            print(f"🎉🎉🎉 SUCCESS! 🎉🎉🎉")
            print(f"✅ Scraped {success_count} questions (target: 20)")
            print(f"{'='*70}\n")
            return 0
        else:
            print(f"\n⚠️  Only got {success_count} questions (target: 20)")
            return 1
    else:
        print(f"\n❌ FAILED - No questions scraped")
        print("\n💡 Check debug_curlcffi_*.html files to see what was received")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
