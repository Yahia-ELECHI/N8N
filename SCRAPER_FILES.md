# 📦 Fichiers du Scraper ITExams

## 🎯 Scripts Principaux

### itexams_scraper_auto.py ⭐ RECOMMANDÉ
**Script intelligent avec auto-détection**
- Teste automatiquement toutes les méthodes
- Choisit la meilleure approche qui fonctionne
- Guide interactif

**Usage:** `python itexams_scraper_auto.py`

---

### itexams_scraper_playwright.py ⭐ PLUS FIABLE
**Scraper avec navigateur Chrome réel (Playwright)**
- Simule un vrai navigateur
- Contourne la plupart des protections anti-bot
- Plus lent mais plus robuste

**Dépendances:**
```bash
pip install playwright beautifulsoup4
playwright install chromium
```

**Usage:** `python itexams_scraper_playwright.py`

---

### itexams_scraper_advanced.py
**Scraper avancé avec Cloudscraper**
- Contourne Cloudflare automatiquement
- Plus rapide que Playwright
- Bon compromis vitesse/fiabilité

**Dépendances:**
```bash
pip install cloudscraper beautifulsoup4
```

**Usage:** `python itexams_scraper_advanced.py`

---

### itexams_scraper.py
**Scraper basique avec requests**
- Version simple
- Peut être bloqué facilement
- Utile pour comprendre la structure

**Dépendances:**
```bash
pip install requests beautifulsoup4
```

**Usage:** `python itexams_scraper.py`

---

## 🧪 Scripts de Test

### test_advanced_scraper.py
Test rapide du scraper avancé sur 3 pages

**Usage:** `python test_advanced_scraper.py`

### test_scraper.py
Test rapide du scraper basique sur 3 pages

**Usage:** `python test_scraper.py`

---

## 📚 Documentation

### QUICKSTART_SCRAPER.md ⭐
**Guide de démarrage rapide**
- Instructions en 2 minutes
- Commandes essentielles
- Troubleshooting rapide

### README_SCRAPER.md
**Documentation complète**
- Toutes les méthodes expliquées
- Configuration avancée
- Résolution de problèmes détaillée
- Structure des données

### SCRAPER_FILES.md (ce fichier)
**Index de tous les fichiers**
- Liste tous les scripts
- Explique leur fonction
- Guide d'utilisation

---

## 📦 Fichiers de Configuration

### requirements_scraper.txt
Liste des dépendances Python basiques:
```
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
```

**Installation:** `pip install -r requirements_scraper.txt`

---

## 📤 Fichiers de Sortie

Après exécution réussie, vous obtiendrez:

### 500-442_questions.json
Format JSON structuré avec toutes les questions:
```json
{
  "exam_code": "500-442",
  "total_questions": 60,
  "questions": [...]
}
```

### 500-442_questions.md
Format Markdown lisible avec toutes les questions formatées.

### debug_*.html
Fichiers de débogage contenant le HTML brut des premières pages.
Utiles pour comprendre la structure du site.

---

## 🎯 Quel Script Utiliser?

### Si vous voulez la simplicité
→ `python itexams_scraper_auto.py`

### Si vous voulez la fiabilité maximale
→ `python itexams_scraper_playwright.py`

### Si vous voulez la rapidité
→ `python itexams_scraper_advanced.py`

### Si vous voulez comprendre le code
→ `python itexams_scraper.py`

### Si vous voulez juste tester
→ `python test_advanced_scraper.py`

---

## 🔄 Workflow Recommandé

1. **Première fois:**
   ```bash
   # Installation
   pip install playwright beautifulsoup4
   playwright install chromium

   # Test
   python itexams_scraper_auto.py
   ```

2. **Scraping régulier:**
   ```bash
   python itexams_scraper_playwright.py
   ```

3. **Debug:**
   - Modifier `TOTAL_QUESTIONS = 3` dans le script
   - Exécuter
   - Vérifier `debug_*.html`
   - Ajuster les sélecteurs CSS si nécessaire

---

## 📊 Comparaison des Méthodes

| Méthode | Fiabilité | Vitesse | Facilité | Installation |
|---------|-----------|---------|----------|--------------|
| Playwright | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | Moyenne |
| Cloudscraper | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Facile |
| Requests | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Très facile |
| Auto | ⭐⭐⭐⭐⭐ | Variable | ⭐⭐⭐⭐⭐ | Variable |

---

## 💾 Sauvegarde des Résultats

Tous les scripts sauvegardent automatiquement:
1. Format JSON (pour traitement automatique)
2. Format Markdown (pour lecture humaine)

Les fichiers sont nommés selon le code de l'examen:
- `{EXAM_CODE}_questions.json`
- `{EXAM_CODE}_questions.md`

Exemple: `500-442_questions.json`, `500-442_questions.md`
