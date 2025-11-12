# ITExams Scraper - Guide d'utilisation

Ce projet contient plusieurs scripts pour scraper les questions d'examen depuis itexams.com.

## 📋 Scripts disponibles

### 1. **itexams_scraper.py** (Basique)
Script de base utilisant requests. Peut être bloqué par les protections anti-bot.

```bash
python itexams_scraper.py
```

### 2. **itexams_scraper_advanced.py** (Recommandé)
Version améliorée avec support pour cloudscraper (contournement Cloudflare).

```bash
# Installation des dépendances
pip install requests beautifulsoup4 lxml cloudscraper

# Exécution
python itexams_scraper_advanced.py
```

### 3. **itexams_scraper_playwright.py** (Plus robuste)
Utilise un vrai navigateur Chrome via Playwright. **Meilleure option contre les protections avancées**.

```bash
# Installation
pip install playwright beautifulsoup4
playwright install chromium

# Exécution
python itexams_scraper_playwright.py
```

## 🚀 Installation rapide

### Option 1: Cloudscraper (Rapide et léger)
```bash
pip install requests beautifulsoup4 lxml cloudscraper
python itexams_scraper_advanced.py
```

### Option 2: Playwright (Plus fiable mais plus lourd)
```bash
pip install playwright beautifulsoup4 lxml
playwright install chromium
python itexams_scraper_playwright.py
```

## 📁 Fichiers générés

Après l'exécution réussie, vous obtiendrez :

- **`500-442_questions.json`** : Toutes les questions au format JSON
- **`500-442_questions.md`** : Toutes les questions au format Markdown
- **`debug_*.html`** : Fichiers de débogage (premiers 3 pages)

## ⚙️ Configuration

### Modifier l'examen à scraper

Ouvrez le script et modifiez :
```python
EXAM_CODE = "500-442"  # Changez le code de l'examen
TOTAL_QUESTIONS = 60    # Nombre de questions
START_PAGE = 1          # Page de départ
```

### Mode visible (Playwright uniquement)

Pour voir le navigateur en action :
```python
HEADLESS = False  # Dans itexams_scraper_playwright.py
```

## 🔧 Résolution de problèmes

### Erreur 403 Forbidden

Le site bloque l'accès. Solutions :

1. **Utiliser cloudscraper** :
   ```bash
   pip install cloudscraper
   python itexams_scraper_advanced.py
   ```

2. **Utiliser Playwright** (recommandé) :
   ```bash
   pip install playwright
   playwright install chromium
   python itexams_scraper_playwright.py
   ```

3. **Utiliser un proxy/VPN** :
   Modifiez le script pour ajouter un proxy si nécessaire.

### Pas de contenu trouvé

Les fichiers `debug_*.html` vous montrent ce qui a été récupéré. Vous pouvez :

1. Ouvrir ces fichiers dans un navigateur
2. Identifier la structure HTML réelle
3. Modifier les sélecteurs CSS dans la fonction `parse_question_flexible()`

### Rate limiting (429)

Le script attend automatiquement entre 10-20 secondes et réessaye.

## 📊 Structure des données

### Format JSON
```json
{
  "exam_code": "500-442",
  "total_questions": 60,
  "scraped_at": "2025-11-12 15:30:00",
  "questions": [
    {
      "page": 1,
      "question": "Texte de la question...",
      "answers": ["A. Option 1", "B. Option 2", "C. Option 3", "D. Option 4"],
      "correct_answer": "B",
      "explanation": "Explication...",
      "url": "https://www.itexams.com/exam/500-442/1"
    }
  ]
}
```

## 💡 Conseils

1. **Commencez petit** : Testez d'abord avec `TOTAL_QUESTIONS = 3` pour vérifier que ça fonctionne

2. **Soyez patient** : Le script ajoute des délais aléatoires pour simuler un comportement humain (1-3 secondes entre chaque page)

3. **Vérifiez les debug files** : Les fichiers `debug_*.html` montrent exactement ce qui a été récupéré

4. **Playwright est le plus fiable** : Si les autres méthodes échouent, utilisez toujours Playwright

## 📝 Test rapide

Pour tester sur 3 questions seulement :

```bash
python test_scraper.py
```

Ou modifiez `TOTAL_QUESTIONS = 3` dans n'importe quel script principal.

## ⚖️ Avertissement légal

Ces scripts sont fournis à des fins éducatives uniquement. Assurez-vous de respecter :
- Les conditions d'utilisation du site itexams.com
- Les lois sur le scraping dans votre juridiction
- Le taux de requêtes raisonnable pour ne pas surcharger le serveur

## 🐛 Débogage avancé

Si aucun script ne fonctionne :

1. Vérifiez votre connexion internet
2. Essayez d'accéder manuellement à https://www.itexams.com/exam/500-442/1
3. Vérifiez si votre IP est bloquée
4. Regardez les fichiers `debug_*.html` pour voir ce qui est vraiment récupéré
5. Essayez avec un VPN ou proxy

## 📞 Support

En cas de problème :
1. Vérifiez les fichiers de debug
2. Regardez les messages d'erreur dans le terminal
3. Essayez les différents scripts (basique → advanced → playwright)
