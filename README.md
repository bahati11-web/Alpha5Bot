<div align="center">

# Alpha5Bot

**Un bot Pywikibot pour automatiser la maintenance de Vikidia**

<p>
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white&style=for-the-badge" alt="Python 3">
  <img src="https://img.shields.io/badge/Pywikibot-11.8-2ea44f?logo=wikipedia&logoColor=white&style=for-the-badge" alt="Pywikibot 11.8">
  <img src="https://img.shields.io/badge/Licence-MIT-F7C948?style=for-the-badge" alt="Licence MIT">
  <img src="https://img.shields.io/badge/Statut-Actif-brightgreen?style=for-the-badge" alt="Statut Actif">
</p>

</div>

---

## Aperçu

Alpha5Bot est un projet de bot pour les wikis MediaWiki, développé avec [Pywikibot](https://www.mediawiki.org/wiki/Manual:Pywikibot) et utilisé notamment sur [Vikidia](https://www.vikidia.org), l'encyclopédie collaborative destinée aux jeunes.

---

## Vikidia

### Prérequis

- **Python 3**
- **Pywikibot 11.8+**
- **Bot autorisé** sur le wiki cible

### Utilisation

**1. Collecte des pages**

```bash
python collect.py
```

**2. Traitement des pages**

```bash
python process.py
```

---

## Tests

### Deadlinks

> [!NOTE]
> Ce module est en phase de test. Vérifiez toujours le résultat avant toute publication.

#### Prérequis

- **Python 3**
- **Pywikibot 11.8+**
- **Bot autorisé**
- **Clé API Gemini**

#### Utilisation

**1. Configurer Gemini**

```bash
export GEMINI_API_KEY="VOTRE_CLE_API"
```

**2. Lancer le test**

```bash
python modules/fr/test-deadlinks.py
```

**3. Publier les modifications**

```bash
python modules/fr/test-deadlinks.py --publier
```

> [!TIP]
> Sans l'option `--publier`, le script ne publie rien : c'est idéal pour contrôler le résultat avant de passer à l'action.

---

## Liens externes

- [Page utilisateur sur Vikidia en français](https://fr.vikidia.org/wiki/Utilisateur:Alpha5Bot)
- [Page utilisateur sur Vikidia in English](https://en.vikidia.org/wiki/User:Alpha5Bot)

---

## Licence

Distribué sous licence **MIT**.

---

<div align="center">

&copy; 2026 Bahati11. Tous droits réservés.

Contact : [contact@bahati11.is-a.dev](mailto:contact@bahati11.is-a.dev)

</div>
