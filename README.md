# CoiffParis 💇

Site web interactif pour trouver le coiffeur idéal à Paris.

## Concept

Une carte esthétique de Paris affichant tous les coiffeurs, filtrables en temps réel selon le type, le budget, les horaires et la note clients.

## Fonctionnalités (v1)

- **Carte interactive** — marqueurs colorés par type (barber 🔴 / salon femmes 🔵 / mixte 🟢)
- **Filtres en temps réel** — type, fourchette de prix, ouvert maintenant, note minimum
- **Géolocalisation** — bouton "Me localiser" pour centrer la carte sur l'utilisateur
- **Fiche coiffeur** — panneau latéral avec nom, adresse, horaires, note, lien Google Maps

## Stack technique

- HTML / CSS / JavaScript (vanilla)
- Mapbox GL JS (carte esthétique personnalisée)
- Données : API SIRENE + Google Places

## Structure du projet

```
coiffparis/
├── src/               # Fichiers de l'interface
│   ├── CoiffParis_filtres.html   # Page avec filtres
│   └── demo_carte.html           # Prototype de la carte
├── data/              # Données coiffeurs (non versionnées)
├── scripts/           # Scripts de récupération des données
│   ├── fetch_sirene.py
│   └── fetch_google_places.py
├── docs/              # Documents de conception
└── README.md
```

## Lancer le projet

Ouvrir `src/CoiffParis_filtres.html` directement dans un navigateur.

## Hors scope (v1)

- Réservation en ligne
- Comptes utilisateurs
- Application mobile native

---

*Projet personnel — Paul Forette · 2026*
