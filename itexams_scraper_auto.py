#!/usr/bin/env python3
"""
Script intelligent qui essaie automatiquement différentes méthodes de scraping
jusqu'à en trouver une qui fonctionne.

Usage: python itexams_scraper_auto.py
"""

import sys
import os

def try_playwright():
    """Essaye avec Playwright (navigateur réel)"""
    print("\n" + "="*60)
    print("🎭 MÉTHODE 1: PLAYWRIGHT (Navigateur Chrome)")
    print("="*60 + "\n")

    try:
        import playwright
        from playwright.sync_api import sync_playwright
        print("✅ Playwright est installé")

        # Import et test
        print("\n🚀 Lancement du scraper Playwright...")
        print("⚠️  Cela peut prendre du temps la première fois...\n")

        # Créer un mini-test
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            try:
                page.goto("https://www.itexams.com/exam/500-442/1", timeout=30000)
                html = page.content()

                if len(html) > 1000 and '403' not in html:
                    print("✅ Playwright fonctionne! Le site est accessible.\n")
                    browser.close()
                    return 'playwright'
                else:
                    print(f"⚠️  Page reçue mais suspecte ({len(html)} bytes)\n")
                    browser.close()
                    return None

            except Exception as e:
                print(f"❌ Erreur avec Playwright: {e}\n")
                browser.close()
                return None

    except ImportError:
        print("❌ Playwright n'est pas installé")
        print("\n📦 Installation:")
        print("   pip install playwright")
        print("   playwright install chromium\n")
        return None


def try_cloudscraper():
    """Essaye avec Cloudscraper"""
    print("\n" + "="*60)
    print("☁️  MÉTHODE 2: CLOUDSCRAPER (Contournement Cloudflare)")
    print("="*60 + "\n")

    try:
        import cloudscraper
        print("✅ Cloudscraper est installé")

        scraper = cloudscraper.create_scraper()
        response = scraper.get("https://www.itexams.com/exam/500-442/1", timeout=30)

        if response.status_code == 200 and len(response.text) > 1000:
            print(f"✅ Cloudscraper fonctionne! ({response.status_code})\n")
            return 'cloudscraper'
        else:
            print(f"⚠️  Statut: {response.status_code}, Taille: {len(response.text)} bytes\n")
            return None

    except ImportError:
        print("❌ Cloudscraper n'est pas installé")
        print("\n📦 Installation:")
        print("   pip install cloudscraper\n")
        return None
    except Exception as e:
        print(f"❌ Erreur: {e}\n")
        return None


def try_requests():
    """Essaye avec requests basique"""
    print("\n" + "="*60)
    print("📡 MÉTHODE 3: REQUESTS (Basique)")
    print("="*60 + "\n")

    try:
        import requests

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

        response = requests.get("https://www.itexams.com/exam/500-442/1",
                              headers=headers, timeout=30)

        if response.status_code == 200 and len(response.text) > 1000:
            print(f"✅ Requests fonctionne! ({response.status_code})\n")
            return 'requests'
        else:
            print(f"⚠️  Statut: {response.status_code}, Taille: {len(response.text)} bytes\n")
            return None

    except Exception as e:
        print(f"❌ Erreur: {e}\n")
        return None


def show_manual_instructions():
    """Affiche les instructions manuelles"""
    print("\n" + "="*60)
    print("📖 INSTRUCTIONS MANUELLES")
    print("="*60 + "\n")

    print("""
Toutes les méthodes automatiques ont échoué. Le site itexams.com a une
protection anti-bot très stricte.

🔧 SOLUTIONS POSSIBLES:

1. UTILISER PLAYWRIGHT (RECOMMANDÉ)
   Playwright simule un vrai navigateur Chrome et est la meilleure option:

   Installation:
   $ pip install playwright beautifulsoup4
   $ playwright install chromium

   Exécution:
   $ python itexams_scraper_playwright.py

2. UTILISER UN PROXY/VPN
   Votre IP pourrait être bloquée. Essayez avec:
   - Un VPN
   - Un proxy résidentiel
   - Une connexion différente

3. SCRAPING MANUEL
   Si rien ne fonctionne automatiquement:
   - Accédez manuellement à chaque page
   - Copiez le contenu
   - Sauvegardez dans un fichier

4. VÉRIFIER LE SITE
   Assurez-vous que:
   - Le site est accessible depuis votre navigateur
   - Vous n'êtes pas bloqué par IP
   - Il n'y a pas de CAPTCHA

📁 FICHIERS DISPONIBLES:

- itexams_scraper_playwright.py  ← MEILLEURE OPTION
- itexams_scraper_advanced.py    ← Avec cloudscraper
- itexams_scraper.py              ← Version basique
- README_SCRAPER.md               ← Documentation complète

🔍 DEBUG:

Vérifiez les fichiers debug_*.html pour voir ce qui a été reçu du serveur.
""")


def run_selected_scraper(method, total_questions=60):
    """Lance le scraper approprié"""
    print("\n" + "="*60)
    print(f"🚀 LANCEMENT DU SCRAPER: {method.upper()}")
    print("="*60 + "\n")

    if method == 'playwright':
        print("⚠️  Le scraper Playwright va se lancer...")
        print("📝 Vous pouvez suivre la progression en temps réel.\n")
        os.system("python itexams_scraper_playwright.py")

    elif method == 'cloudscraper':
        print("⚠️  Le scraper Cloudscraper va se lancer...\n")
        os.system("python itexams_scraper_advanced.py")

    elif method == 'requests':
        print("⚠️  Le scraper basique va se lancer...\n")
        os.system("python itexams_scraper.py")


def main():
    print("\n" + "="*70)
    print("🤖 ITEXAMS AUTO-SCRAPER - Détection automatique de la meilleure méthode")
    print("="*70 + "\n")

    print("Ce script va tester différentes méthodes de scraping et choisir")
    print("automatiquement celle qui fonctionne le mieux.\n")

    # Tester les méthodes dans l'ordre de fiabilité
    methods = [
        ('playwright', try_playwright),
        ('cloudscraper', try_cloudscraper),
        ('requests', try_requests),
    ]

    working_method = None

    print("🔍 PHASE DE DÉTECTION\n")
    print("Test de différentes méthodes pour contourner les protections...\n")

    for method_name, test_func in methods:
        result = test_func()
        if result:
            working_method = result
            break

    if working_method:
        print("\n" + "="*60)
        print(f"✅ MÉTHODE TROUVÉE: {working_method.upper()}")
        print("="*60 + "\n")

        response = input("Voulez-vous lancer le scraping complet des 60 questions? (o/n): ")

        if response.lower() in ['o', 'oui', 'y', 'yes']:
            run_selected_scraper(working_method)
        else:
            print("\n📝 Pour lancer manuellement:")
            if working_method == 'playwright':
                print("   python itexams_scraper_playwright.py")
            elif working_method == 'cloudscraper':
                print("   python itexams_scraper_advanced.py")
            elif working_method == 'requests':
                print("   python itexams_scraper.py")

    else:
        print("\n" + "="*60)
        print("❌ AUCUNE MÉTHODE AUTOMATIQUE N'A FONCTIONNÉ")
        print("="*60)
        show_manual_instructions()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Arrêt par l'utilisateur")
        sys.exit(0)
