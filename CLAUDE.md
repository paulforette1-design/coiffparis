# Contexte du projet — CoiffParis

## Description
Site web interactif permettant aux utilisateurs parisiens de trouver le coiffeur idéal.
Carte esthétique de Paris avec marqueurs filtrables en temps réel.

## Stack technique
- HTML / CSS / JavaScript vanilla (pas de framework)
- Mapbox GL JS pour la carte (style épuré, non Google Maps)
- Données sources : API SIRENE (gouvernement) + Google Places API
- Pas de backend pour la v1 — tout côté client

## Structure du projet
```
src/                  → fichiers HTML/CSS/JS de l'interface
data/                 → fichiers JSON des coiffeurs (non versionnés sur GitHub)
scripts/              → scripts Python pour récupérer les données
docs/                 → documents de conception (.docx)
```

## Fonctionnalités de la v1
- Carte interactive avec marqueurs colorés par type
- Filtres : type (barber/femmes/mixte), prix (€/€€/€€€), ouvert maintenant, note
- Barre de recherche par adresse / arrondissement
- Bouton "Me localiser" (GPS)
- Fiche coiffeur en panneau latéral (sans quitter la carte)

## Principes de design
- Mobile-first (priorité téléphone)
- Interface épurée et lisible
- Couleurs : rouge = barber, bleu = salon femmes, vert = mixte
- Style carte : Mapbox Light ou personnalisé

## Conventions de code
- Commits en français avec préfixes : feat:, fix:, docs:, refactor:
- Une branche Git par fonctionnalité (ex: feature/filtre-prix)
- Ne jamais coder directement sur main

## État actuel (juin 2026)
- ✅ Prototype carte (demo_carte.html)
- ✅ Prototype filtres (CoiffParis_filtres.html)
- ✅ Données collectées (SIRENE + Google Places)
- 🔄 En cours : intégration carte + filtres dans une seule page
- ❌ À faire : fiche coiffeur panneau latéral
- ❌ À faire : géolocalisation GPS
- ❌ À faire : déploiement (GitHub Pages ou Netlify)

## Hors scope v1
- Réservation en ligne
- Comptes utilisateurs / connexion
- Application mobile native
- Ajout de coiffeurs par les utilisateurs
