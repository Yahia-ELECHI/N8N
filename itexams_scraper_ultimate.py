#!/usr/bin/env python3
"""
Scraper ultime avec httpx, HTTP/2, et toutes les techniques de bypass
"""

import httpx
import asyncio
from bs4 import BeautifulSoup
import json
import time
import random
from typing import List, Dict, Optional
from fake_useragent import UserAgent

class UltimateITExamsScraper:
    def __init__(self, exam_code: str = "500-442"):
        self.exam_code = exam_code
        self.base_url = f"https://www.itexams.com/exam/{exam_code}"
        self.questions = []
        self.ua = UserAgent()

    def get_headers(self, referer=None):
        """Génère des headers ultra-réalistes"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none' if not referer else 'same-origin',
            'Sec-Fetch-User': '?1',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Cache-Control': 'max-age=0',
        }

        if referer:
            headers['Referer'] = referer

        return headers

    async def fetch_with_httpx(self, page_num: int, client: httpx.AsyncClient, retry_count: int = 3) -> Optional[str]:
        """Fetch avec httpx et HTTP/2"""
        url = f"{self.base_url}/{page_num}"
        referer = f"{self.base_url}/{page_num-1}" if page_num > 1 else None

        for attempt in range(retry_count):
            try:
                print(f"📄 Fetching page {page_num} (attempt {attempt + 1}/{retry_count})...")

                await asyncio.sleep(random.uniform(2, 5))

                response = await client.get(
                    url,
                    headers=self.get_headers(referer),
                    timeout=30.0,
                    follow_redirects=True
                )

                print(f"📡 Status: {response.status_code}, Size: {len(response.text)} bytes")

                if response.status_code == 200 and len(response.text) > 1000:
                    if 'Access denied' not in response.text and 'Cloudflare' not in response.text[:500]:
                        print(f"✅ Page {page_num} fetched successfully")
                        return response.text
                    else:
                        print(f"⚠️  Cloudflare detected on page {page_num}")

                elif response.status_code == 403:
                    print(f"⚠️  403 Forbidden")

            except Exception as e:
                print(f"❌ Error: {e}")

        return None

    def parse_question(self, html: str, page_num: int) -> Optional[Dict]:
        """Parse la question du HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Sauvegarder pour debug
            if page_num <= 5:
                with open(f'debug_ultimate_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html)

            # Extraction flexible
            question_text = ""
            answers = []
            correct_answer = None
            explanation = None

            # Chercher le contenu principal
            main_content = soup.find('div', class_='exam-body') or soup.find('div', class_='question') or soup.find('article')

            if main_content:
                # Question
                question_elem = main_content.find(['h2', 'h3', 'p', 'div'], class_=lambda x: x and 'question' in x.lower() if x else False)
                if question_elem:
                    question_text = question_elem.get_text(strip=True)
                else:
                    # Prendre le premier bloc de texte substantiel
                    for elem in main_content.find_all(['p', 'div']):
                        text = elem.get_text(strip=True)
                        if len(text) > 50:
                            question_text = text
                            break

                # Réponses
                answer_list = main_content.find('ul') or main_content.find('ol')
                if answer_list:
                    answers = [li.get_text(strip=True) for li in answer_list.find_all('li')]

                # Réponse correcte
                correct_elem = main_content.find(['div', 'span', 'p'], class_=lambda x: x and 'correct' in x.lower() if x else False)
                if correct_elem:
                    correct_answer = correct_elem.get_text(strip=True)

                # Explication
                exp_elem = main_content.find(['div', 'p'], class_=lambda x: x and 'explanation' in x.lower() if x else False)
                if exp_elem:
                    explanation = exp_elem.get_text(strip=True)

            if question_text or answers:
                return {
                    'page': page_num,
                    'question': question_text or "Question not extracted",
                    'answers': answers,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'url': f"{self.base_url}/{page_num}"
                }
            else:
                print(f"⚠️  No content found on page {page_num}")
                return None

        except Exception as e:
            print(f"❌ Parse error: {e}")
            return None

    async def scrape_async(self, total_questions: int = 20, start_page: int = 1):
        """Scrape asynchrone"""
        print(f"\n🚀 Ultimate scraper starting...")
        print(f"📊 Target: {total_questions} questions\n")

        # Client httpx avec HTTP/2
        async with httpx.AsyncClient(http2=True, verify=False) as client:
            for page_num in range(start_page, start_page + total_questions):
                print(f"\n{'='*60}")
                print(f"Question {page_num - start_page + 1}/{total_questions} (page {page_num})")
                print(f"{'='*60}")

                html = await self.fetch_with_httpx(page_num, client)

                if html:
                    question_data = self.parse_question(html, page_num)
                    if question_data:
                        self.questions.append(question_data)
                        print(f"✅ Success! Total: {len(self.questions)}")
                    else:
                        print(f"⚠️  Parse failed")
                else:
                    print(f"❌ Fetch failed")

                # Progress
                if len(self.questions) > 0:
                    progress = (len(self.questions) / (page_num - start_page + 1)) * 100
                    print(f"\n📈 Progress: {len(self.questions)}/{page_num - start_page + 1} ({progress:.1f}%)")

        print(f"\n{'='*60}")
        print(f"✨ Scraping completed!")
        print(f"📊 Total scraped: {len(self.questions)}/{total_questions}")
        print(f"{'='*60}\n")

    def save_results(self):
        """Sauvegarde les résultats"""
        if self.questions:
            # JSON
            with open(f"{self.exam_code}_questions.json", 'w', encoding='utf-8') as f:
                json.dump({
                    'exam_code': self.exam_code,
                    'total_questions': len(self.questions),
                    'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'method': 'ultimate_httpx',
                    'questions': self.questions
                }, f, ensure_ascii=False, indent=2)

            # Markdown
            with open(f"{self.exam_code}_questions.md", 'w', encoding='utf-8') as f:
                f.write(f"# Exam {self.exam_code} - Questions\n\n")
                f.write(f"Total: {len(self.questions)}\n")
                f.write(f"Scraped: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n---\n\n")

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

            print(f"💾 Saved to {self.exam_code}_questions.json and .md")
            return True
        return False


async def main():
    scraper = UltimateITExamsScraper(exam_code="500-442")
    await scraper.scrape_async(total_questions=20, start_page=1)
    scraper.save_results()

    if len(scraper.questions) >= 20:
        print(f"\n✅ SUCCESS! Got {len(scraper.questions)} questions!")
        return 0
    else:
        print(f"\n⚠️  Only got {len(scraper.questions)} questions (target: 20)")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
