#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════╗
║  CoiffParis — Google Places API Fetcher                                  ║
║  Récupère les coiffeurs parisiens via Text Search + Place Details        ║
║  Output : coiffeurs_google.json                                          ║
╚══════════════════════════════════════════════════════════════════════════╝

Usage :
  python3 fetch_google_places.py

Pré-requis : Python 3.6+ (aucune dépendance externe)
Coût API estimé : ~200 Text Search + ~200 Place Details = ~$5-8 USD
"""

import json, time, re, sys
import urllib.request, urllib.parse, urllib.error

# ── Config ──────────────────────────────────────────────────────────────────
API_KEY  = "AIzaSyAlo2nQXwE_BDCkVIwWfAoaITBoHODPHoQ"
OUTPUT   = "coiffeurs_google.json"
MAX_PLACES = 200     # Limite haute (dédoublonnage en cours de route)
DELAY_SEARCH  = 0.5  # secondes entre requêtes Text Search
DELAY_DETAILS = 0.2  # secondes entre requêtes Place Details

# Requêtes variées pour couvrir tous les types et arrondissements
QUERIES = [
    # Termes généraux
    "salon de coiffure Paris",
    "coiffeur Paris centre",
    "hair salon Paris",
    # Barbers
    "barbershop Paris",
    "barber Paris",
    "coiffeur homme Paris",
    # Types spéciaux
    "salon coiffure afro Paris",
    "coiffeur cheveux naturels Paris",
    "salon coiffure tresses Paris",
    "coiffeur bio Paris",
    "salon coiffure éco-responsable Paris",
    "salon coiffure luxe Paris",
    "salon coiffure prestige Paris",
    # Par quartier (pour répartir sur les 20 arrondissements)
    "coiffeur Marais Paris 4",
    "coiffeur Saint-Germain-des-Prés Paris 6",
    "coiffeur Pigalle Paris 9",
    "coiffeur République Paris 10",
    "coiffeur Oberkampf Paris 11",
    "coiffeur Nation Paris 12",
    "coiffeur Montparnasse Paris 14",
    "coiffeur Trocadéro Paris 16",
    "coiffeur Batignolles Paris 17",
    "coiffeur Montmartre Paris 18",
    "coiffeur Belleville Paris 20",
    "coiffeur Bastille Paris",
    "coiffeur Châtelet Paris",
    "coiffeur Opéra Paris",
]

# ── Utilitaires HTTP ─────────────────────────────────────────────────────────

def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "CoiffParis-Fetcher/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def text_search(query: str, page_token: str = None) -> dict:
    # Google exige qu'on n'envoie QUE key+pagetoken quand on pagine
    if page_token:
        params = {
            "pagetoken": page_token,
            "key":       API_KEY,
        }
    else:
        params = {
            "query":    query,
            "key":      API_KEY,
            "language": "fr",
            "region":   "fr",
            "type":     "hair_care",
            "location": "48.8566,2.3522",
            "radius":   "15000",
        }
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json?" + urllib.parse.urlencode(params)
    return fetch_json(url)


def place_details(place_id: str) -> dict:
    fields = ",".join([
        "name", "formatted_address", "geometry", "rating",
        "user_ratings_total", "opening_hours", "formatted_phone_number",
        "website", "price_level", "types", "reviews",
    ])
    params = {
        "place_id": place_id,
        "key":      API_KEY,
        "language": "fr",
        "fields":   fields,
    }
    url = "https://maps.googleapis.com/maps/api/place/details/json?" + urllib.parse.urlencode(params)
    return fetch_json(url)

# ── Détection de type / services ─────────────────────────────────────────────

def detect_type(name: str, google_types: list) -> list:
    n = name.lower()
    if re.search(r'barber|barbershop|barbier|rasoir', n):
        return ['barber']
    if re.search(r'afro|curl|naturel|natur|tress|locks|dread|kinky|crépu', n):
        return ['afro']
    if re.search(r'\bbio\b|éco|eco|\bvert\b|organic|végétal', n):
        return ['eco']
    if re.search(r'prestige|luxe|privé|prive|maison|haute|atelier|studio privé', n):
        return ['prive']
    return ['classique']


def detect_services(name: str) -> list:
    n = name.lower()
    services = ['coupe']
    is_barber = bool(re.search(r'barber|barbier|barbershop|rasage', n))
    if is_barber:
        services.append('barbe')
        services.append('forfait')
    if re.search(r'color|teinture|coloration', n):
        services.append('coloration')
    if re.search(r'lissage|kérat|kerat|brésil|bresil|tanin', n):
        services.append('lissage')
    if re.search(r'soin|traitement|olaplex|inkarami|botox capillaire', n):
        services.append('soin')
    if re.search(r'balayage|mèch|meche|ombr|techniqu|patine', n):
        services.append('technique')
    if re.search(r'mariage|événem|evenem|chignon|mariée', n):
        services.append('evenementiel')
    return services


# ── Conversion des horaires ───────────────────────────────────────────────────

DAYS_FR = {
    "Monday": "Lun", "Tuesday": "Mar", "Wednesday": "Mer",
    "Thursday": "Jeu", "Friday": "Ven", "Saturday": "Sam", "Sunday": "Dim",
}

def format_hours(weekday_text: list) -> str:
    """Compresse la liste des jours en une chaîne lisible."""
    if not weekday_text:
        return "Horaires non renseignés"

    lines = []
    for raw in weekday_text:
        for en, fr in DAYS_FR.items():
            raw = raw.replace(en, fr)
        lines.append(raw)

    # Tentative de compression "Lun–Sam" si même horaire
    return "  ·  ".join(lines[:4])   # 4 premières lignes max


def check_monday(weekday_text: list) -> bool:
    for line in weekday_text:
        if "Monday" in line or "Lun" in line:
            return "Closed" not in line and "Fermé" not in line
    return False


def check_nocturnal(oh: dict) -> bool:
    """Retourne True si au moins une fermeture est à 20h ou après."""
    for period in oh.get("periods", []):
        close_time = period.get("close", {}).get("time", "0000")
        try:
            if int(close_time) >= 2000:
                return True
        except ValueError:
            pass
    return False


# ── Formatage des avis ────────────────────────────────────────────────────────

def format_reviews(reviews: list) -> list:
    result = []
    for r in (reviews or [])[:3]:
        author = r.get("author_name", "Anonyme")
        parts  = author.strip().split()
        if len(parts) >= 2:
            fmt = f"{parts[0]} {parts[-1][0]}."
        elif parts:
            fmt = parts[0][:10]
        else:
            fmt = "Anonyme"

        text = r.get("text", "")
        if len(text) > 220:
            text = text[:217].rsplit(' ', 1)[0] + "…"

        result.append({
            "auteur": fmt,
            "note":   r.get("rating", 5),
            "texte":  text,
        })
    return result


# ── Conversion d'un résultat Place Details → objet CoiffParis ────────────────

def convert_to_coiffparis(detail_result: dict, idx: int) -> dict:
    r   = detail_result.get("result", {})
    geo = r.get("geometry", {}).get("location", {})
    oh  = r.get("opening_hours", {})
    wdt = oh.get("weekday_text", [])

    name        = r.get("name", "Coiffeur")
    price_level = r.get("price_level")

    # price_level Google (0-4) → priceCategory CoiffParis (1-4)
    # 0 = gratuit (rare) → 1, 1 = abordable → 1, 2 = modéré → 2,
    # 3 = cher → 3, 4 = très cher → 4
    if price_level is None:
        price_cat = 2
    elif price_level <= 1:
        price_cat = 1
    elif price_level == 2:
        price_cat = 2
    elif price_level == 3:
        price_cat = 3
    else:
        price_cat = 4

    address = (r.get("formatted_address", "")
               .replace(", France", "")
               .replace(", Paris", ", Paris"))

    website_raw = r.get("website", "")
    website = (re.sub(r'^https?://(www\.)?', '', website_raw)
               .split('/')[0]) if website_raw else ""

    return {
        "id":                idx,
        "nom":               name,
        "adresse":           address,
        "lat":               round(geo.get("lat", 0), 6),
        "lng":               round(geo.get("lng", 0), 6),
        "type":              detect_type(name, r.get("types", [])),
        "priceCategory":     price_cat,
        "isNonGendered":     bool(re.search(r'mixte|unisex|non.genr', name.lower())),
        "hasStudentDiscount":False,
        "services":          detect_services(name),
        "servicePrices":     {},
        "horaires":          format_hours(wdt),
        "rating":            r.get("rating"),
        "reviewCount":       r.get("user_ratings_total", 0),
        "acceptsWalkIn":     False,
        "openMonday":        check_monday(wdt),
        "isNocturnal":       check_nocturnal(oh),
        "phone":             r.get("formatted_phone_number", ""),
        "website":           website,
        "avis":              format_reviews(r.get("reviews", [])),
        "_source":           "google",
    }


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║   CoiffParis — Google Places API Fetcher                 ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    # ── Phase 1 : collecter les place_id uniques ──────────────────────────
    seen_ids  = set()
    place_ids = []

    for q_idx, query in enumerate(QUERIES, 1):
        print(f"[{q_idx:02d}/{len(QUERIES)}] {query}")
        page_token = None
        pages_done = 0

        while pages_done < 3:   # max 3 pages (60 résultats) par requête
            try:
                if page_token:
                    time.sleep(2)   # Google exige un délai avant d'utiliser next_page_token
                data = text_search(query, page_token)
            except Exception as e:
                print(f"         ✗ Erreur : {e}")
                break

            status = data.get("status")
            if status == "ZERO_RESULTS":
                break
            if status != "OK":
                print(f"         ✗ Status : {status} — {data.get('error_message', '')}")
                if status == "REQUEST_DENIED":
                    print("\n  🔑 Vérifiez la clé API et les droits activés dans Google Cloud Console.")
                    sys.exit(1)
                break

            new = 0
            for r in data.get("results", []):
                pid = r.get("place_id")
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    place_ids.append(pid)
                    new += 1

            print(f"         +{new:3d} nouveaux  (total = {len(place_ids)})")

            page_token = data.get("next_page_token")
            if not page_token:
                break
            pages_done += 1
            time.sleep(DELAY_SEARCH)

        if len(place_ids) >= MAX_PLACES:
            print(f"\n  Limite de {MAX_PLACES} atteinte — arrêt des recherches.")
            break

    print(f"\n{len(place_ids)} place_id uniques collectés\n")

    # ── Phase 2 : récupérer les détails ──────────────────────────────────
    coiffeurs  = []
    errors     = 0

    for i, pid in enumerate(place_ids[:MAX_PLACES], 1):
        bar = "█" * int(20 * i / min(len(place_ids), MAX_PLACES))
        bar = bar.ljust(20, "░")
        pct = int(100 * i / min(len(place_ids), MAX_PLACES))
        print(f"  [{bar}] {pct:3d}%  {i}/{min(len(place_ids), MAX_PLACES)}", end="\r")

        try:
            details = place_details(pid)
            if details.get("status") == "OK":
                obj = convert_to_coiffparis(details, i)
                # Filtrer les établissements hors Paris
                if not obj["lat"] or obj["lat"] < 48.8 or obj["lat"] > 48.92:
                    continue
                if not obj["lng"] or obj["lng"] < 2.22 or obj["lng"] > 2.47:
                    continue
                coiffeurs.append(obj)
        except Exception as e:
            errors += 1
            # Pas d'affichage pour ne pas casser la barre de progression

        time.sleep(DELAY_DETAILS)

    print(f"\n\n  ✓ {len(coiffeurs)} coiffeurs retenus  ({errors} erreurs ignorées)")

    # Statistiques rapides
    types_count = {}
    for h in coiffeurs:
        t = h["type"][0] if h["type"] else "classique"
        types_count[t] = types_count.get(t, 0) + 1
    print("  Types :", "  ".join(f"{k}:{v}" for k, v in sorted(types_count.items())))

    # ── Phase 3 : sauvegarder ─────────────────────────────────────────────
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(coiffeurs, f, ensure_ascii=False, indent=2)

    print(f"\n  → {OUTPUT} créé ({len(coiffeurs)} entrées)")
    print("  → Placer ce fichier dans le même dossier que CoiffParis_filtres.html\n")


if __name__ == "__main__":
    main()
