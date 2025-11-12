# 🚀 Guide Rapide - Scraper ITExams

## ⚡ Démarrage Ultra-Rapide

### Option 1: Auto-détection (Recommandé)
Le script teste automatiquement toutes les méthodes et choisit la meilleure:

```bash
python itexams_scraper_auto.py
```

### Option 2: Playwright (Plus fiable)
Pour les meilleurs résultats avec un vrai navigateur Chrome:

```bash
# Installation (une seule fois)
pip install playwright beautifulsoup4
playwright install chromium

# Exécution
python itexams_scraper_playwright.py
```

### Option 3: Cloudscraper (Plus rapide)
Si Playwright est trop lourd:

```bash
# Installation
pip install cloudscraper beautifulsoup4

# Exécution
python itexams_scraper_advanced.py
```

## 📁 Résultats

Après exécution, vous obtiendrez:
- **500-442_questions.json** - Format JSON structuré
- **500-442_questions.md** - Format Markdown lisible

## ⚙️ Configuration

Pour modifier l'examen ou le nombre de questions, éditez le script:

```python
EXAM_CODE = "500-442"     # Code de l'examen
TOTAL_QUESTIONS = 60      # Nombre de questions
START_PAGE = 1            # Page de départ
```

## 🔧 En cas de problème

### Erreur 403 (Bloqué)
```bash
# Solution 1: Utiliser Playwright (recommandé)
python itexams_scraper_playwright.py

# Solution 2: Vérifier si votre IP est bloquée
# Essayez avec un VPN ou une autre connexion
```

### Pas de contenu trouvé
Les fichiers `debug_*.html` montrent ce qui a été reçu.
Vous pouvez modifier les sélecteurs CSS dans le script selon la structure réelle.

### Rate limiting
Le script attend automatiquement entre les requêtes (2-4 secondes).
Pour aller plus lentement, modifiez les délais dans le code.

## 📚 Documentation complète

Voir **README_SCRAPER.md** pour:
- Documentation détaillée de chaque méthode
- Résolution de problèmes avancée
- Structure des données
- Configuration avancée

## 💡 Astuces

1. **Test rapide**: Modifiez `TOTAL_QUESTIONS = 3` pour tester
2. **Mode visible**: Dans le script Playwright, mettez `HEADLESS = False` pour voir le navigateur
3. **Pause entre pages**: Ajustez `time.sleep()` dans le code pour aller plus lentement

## 📋 Checklist

- [ ] Installer les dépendances Python (`pip install ...`)
- [ ] Pour Playwright: `playwright install chromium`
- [ ] Tester avec 3 questions d'abord (`TOTAL_QUESTIONS = 3`)
- [ ] Vérifier les fichiers de sortie (.json et .md)
- [ ] Lancer le scraping complet

## ⚖️ Important

Ces scripts sont à usage éducatif. Respectez:
- Les conditions d'utilisation du site
- Un taux de requêtes raisonnable
- Les lois sur le web scraping
