#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║  CoiffParis — Import SIRENE                                  ║
║  Source : recherche-entreprises.api.gouv.fr (gratuit, CORS)  ║
║  Filtre : NAF 96.02Z · Paris (75) · Établissements actifs    ║
║  Output : sirene_paris_coiffeurs.json                        ║
╚══════════════════════════════════════════════════════════════╝

Usage :
  python3 fetch_sirene.py

Pré-requis : Python 3.6+ (aucune dépendance externe)
Placer le fichier produit (sirene_paris_coiffeurs.json)
dans le même dossier que CoiffParis_filtres.html.
"""

import json
import time
import sys
import urllib.request
import urllib.parse
import urllib.error

# ── Configuration ──────────────────────────────────────────────
API_BASE   = "https://recherche-entreprises.api.gouv.fr/search"
NAF_CODE   = "96.02Z"   # Coiffure
DEPARTEMENT = "75"      # Paris
PER_PAGE   = 25         # Max autorisé par l'API
DELAY_SEC  = 0.4        # Délai entre requêtes (politesse serveur)
OUTPUT     = "sirene_paris_coiffeurs.json"

# ── Fonctions ───────────────────────────────────────────────────

def build_url(page: int) -> str:
    params = urllib.parse.urlencode({
        "activite_principale": NAF_CODE,
        "departement":         DEPARTEMENT,
        "etat_administratif":  "A",       # A = actif uniquement
        "per_page":            str(PER_PAGE),
        "page":                str(page),
    })
    return f"{API_BASE}?{params}"


def fetch_page(page: int) -> dict:
    url = build_url(page)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "CoiffParis-DataScript/1.0 (contact: hello@coiffparis.fr)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} sur page {page}: {e.reason}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Erreur réseau sur page {page}: {e.reason}")


def parse_etablissement(result: dict) -> dict:
    """Extrait et structure les champs utiles d'un résultat API."""
    siege = result.get("siege", {})
    lat   = siege.get("latitude")
    lon   = siege.get("longitude")

    # Reconstruit l'adresse complète proprement
    adresse_parts = [
        siege.get("numero_voie", ""),
        siege.get("type_voie", ""),
        siege.get("libelle_voie", ""),
    ]
    adresse_voie = " ".join(p for p in adresse_parts if p).strip()
    code_postal  = siege.get("code_postal", "")
    commune      = siege.get("libelle_commune", "Paris")
    adresse_full = ", ".join(p for p in [adresse_voie, f"{code_postal} {commune}"] if p).strip()

    # Tranche d'effectif → label lisible
    tranche_map = {
        "00": "0 salarié", "01": "1-2", "02": "3-5", "03": "6-9",
        "11": "10-19", "12": "20-49", "21": "50-99", "22": "100-199",
        "31": "200-249", "32": "250-499", "41": "500-999", "42": "1000+",
        "51": "2000+", "52": "5000+", "53": "10000+",
    }
    tranche_code = result.get("tranche_effectif_salarie", "")
    tranche_label = tranche_map.get(tranche_code, tranche_code or "N/A")

    return {
        # Identifiants officiels
        "siret":            siege.get("siret", ""),
        "siren":            result.get("siren", ""),
        # Dénomination
        "nom":              result.get("nom_complet", "").title(),
        "nom_enseigne":     siege.get("enseigne_1", ""),
        # Localisation
        "adresse":          adresse_full,
        "adresse_voie":     adresse_voie,
        "code_postal":      code_postal,
        "commune":          commune,
        "lat":              float(lat)  if lat  else None,
        "lng":              float(lon)  if lon  else None,
        # Infos légales
        "date_creation":    result.get("date_creation", ""),
        "date_creation_siege": siege.get("date_debut_activite", ""),
        "forme_juridique":  result.get("forme_juridique", ""),
        "effectif":         tranche_label,
        # Source
        "source":           "sirene",
    }


def main():
    print("╔══════════════════════════════════════════════╗")
    print("║   CoiffParis — Téléchargement SIRENE         ║")
    print("╚══════════════════════════════════════════════╝\n")
    print(f"  API    : {API_BASE}")
    print(f"  Filtre : NAF {NAF_CODE} · Dept {DEPARTEMENT} · Actifs\n")

    all_entries = []
    page        = 1
    total_pages = None
    errors      = 0

    while True:
        try:
            data = fetch_page(page)
        except RuntimeError as e:
            print(f"\n  ⚠  {e}")
            errors += 1
            if errors >= 3:
                print("  Trop d'erreurs consécutives — arrêt.")
                break
            time.sleep(2)
            continue

        errors = 0  # reset compteur si succès

        # Calcul du nombre de pages à la première requête
        if total_pages is None:
            total = data.get("total_results", 0)
            total_pages = max(1, -(-total // PER_PAGE))  # ceil division
            print(f"  {total} établissements actifs trouvés")
            print(f"  → {total_pages} pages à télécharger\n")

        results = data.get("results", [])
        parsed  = [parse_etablissement(r) for r in results]
        all_entries.extend(parsed)

        # Barre de progression simple
        pct = int(100 * page / total_pages)
        bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
        print(f"  [{bar}] {pct:3d}%  page {page}/{total_pages}  "
              f"({len(all_entries)} entrées)", end="\r", flush=True)

        if page >= total_pages:
            break

        page += 1
        time.sleep(DELAY_SEC)

    print(f"\n\n  ✓ {len(all_entries)} établissements récupérés")

    # Statistiques de géocodage
    geocoded = sum(1 for e in all_entries if e["lat"] is not None)
    print(f"  ✓ {geocoded} géocodés ({geocoded*100//len(all_entries) if all_entries else 0}%)"
          f" — {len(all_entries)-geocoded} sans coordonnées GPS")

    # Sauvegarde
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(all_entries, f, ensure_ascii=False, indent=2)

    print(f"\n  → {OUTPUT} sauvegardé")
    print(f"  → Copier ce fichier dans le même dossier que CoiffParis_filtres.html\n")


if __name__ == "__main__":
    main()
