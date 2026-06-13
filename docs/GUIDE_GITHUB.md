# Guide GitHub — CoiffParis

## Étape 1 — Créer le repo sur GitHub

1. Va sur **github.com** et connecte-toi
2. Clique sur le bouton **"New"** (en haut à gauche)
3. Remplis :
   - **Repository name** : `coiffparis`
   - **Description** : `Site interactif pour trouver un coiffeur à Paris`
   - **Visibility** : Public (ou Private si tu préfères)
   - ⚠️ **Ne coche PAS** "Add a README file" (on en a déjà un)
4. Clique **"Create repository"**

---

## Étape 2 — Initialiser Git sur ton ordinateur

Ouvre le Terminal et tape ces commandes une par une :

```bash
# 1. Aller dans le dossier du projet
cd ~/Documents/Claude/Website/App

# 2. Initialiser Git
git init

# 3. Ajouter tous les fichiers
git add .

# 4. Premier commit
git commit -m "init: structure de base du projet CoiffParis"

# 5. Renommer la branche principale en "main"
git branch -M main

# 6. Connecter au repo GitHub (remplace TON_USERNAME par ton pseudo GitHub)
git remote add origin https://github.com/TON_USERNAME/coiffparis.git

# 7. Envoyer sur GitHub
git push -u origin main
```

---

## Étape 3 — Workflow au quotidien

### Pour chaque nouvelle fonctionnalité :

```bash
# 1. Créer une nouvelle branche
git checkout -b feature/nom-de-la-fonctionnalite

# Exemples :
git checkout -b feature/panneau-lateral-coiffeur
git checkout -b feature/filtre-ouvert-maintenant
git checkout -b feature/geolocalisation

# 2. Faire tes modifications (avec l'aide de Claude)

# 3. Sauvegarder sur GitHub
git add .
git commit -m "feat: description de ce que tu as fait"
git push origin feature/nom-de-la-fonctionnalite
```

### Pour un bug à corriger :

```bash
git checkout -b fix/description-du-bug
# ... corriger avec Claude ...
git add .
git commit -m "fix: correction bug affichage mobile"
git push origin fix/description-du-bug
```

### Quand une fonctionnalité est terminée et testée :

```bash
git checkout main
git merge feature/nom-de-la-fonctionnalite
git push origin main
```

---

## Étape 4 — Commandes utiles à connaître

| Commande | Ce que ça fait |
|---|---|
| `git status` | Voir les fichiers modifiés |
| `git log --oneline` | Voir l'historique des commits |
| `git diff` | Voir les changements non sauvegardés |
| `git stash` | Mettre de côté des changements temporairement |
| `git checkout main` | Revenir sur la branche principale |

---

## Étape 5 — Déployer avec GitHub Pages (optionnel)

Pour que le site soit accessible en ligne gratuitement :

1. Sur GitHub, va dans **Settings** de ton repo
2. Section **Pages** (dans le menu gauche)
3. Source : **Deploy from a branch**
4. Branch : **main**, dossier : **/ (root)**
5. Clique **Save**

Ton site sera accessible à : `https://TON_USERNAME.github.io/coiffparis`

---

## Rappel — Préfixes de commits

| Préfixe | Usage |
|---|---|
| `init:` | Initialisation du projet |
| `feat:` | Nouvelle fonctionnalité |
| `fix:` | Correction de bug |
| `docs:` | Documentation |
| `style:` | Changement visuel / CSS |
| `refactor:` | Réécriture sans changer le comportement |
