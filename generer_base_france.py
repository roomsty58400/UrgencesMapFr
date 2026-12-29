import json
import urllib.request
from pathlib import Path

OUTPUT = Path(__file__).parent / "urgences-base.json"

# Requête Overpass ciblant les hôpitaux et services d'urgences en France
QUERY = """
[out:json][timeout:60];
area["ISO3166-1"="FR"]["admin_level"=2]->.fr;
(
  nwr["amenity"="hospital"](area.fr);
  nwr["emergency"="yes"]["healthcare"="hospital"](area.fr);
);
out center tags;
"""

def main():
    print("Interrogation d'Overpass API pour la France entière (patiente 15 à 30 s)...")
    req = urllib.request.Request(
        "https://overpass-api.de/api/interpreter",
        data=QUERY.encode("utf-8"),
        headers={"User-Agent": "VigieUrgencesFrance/1.0"}
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    hospitals = []
    seen = set()
    next_id = 1

    for el in data.get("elements", []):
        tags = el.get("tags", {})
        name = tags.get("name") or tags.get("name:fr")
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")

        if not name or lat is None or lon is None:
            continue

        # Déduction du département depuis le code postal si présent
        postcode = tags.get("addr:postcode", "")
        dept = postcode[:2] if len(postcode) >= 2 and postcode[:2].isdigit() else ""
        city = tags.get("addr:city") or (f"Département {dept}" if dept else "France")

        key = (name.lower(), round(lat, 3), round(lon, 3))
        if key in seen:
            continue
        seen.add(key)

        is_emergency = tags.get("emergency") == "yes" or "urgence" in name.lower() or "chu" in name.lower()

        hospitals.append({
            "id": next_id,
            "dept": dept,
            "name": name,
            "city": f"{city} ({dept})" if dept else city,
            "lat": round(lat, 5),
            "lng": round(lon, 5),
            "status": "orange" if is_emergency else "green",
            "note": "Base nationale OpenStreetMap (statut à vérifier).",
            "confidence_score": 25,
            "confidence_label": "À vérifier",
            "sources": []
        })
        next_id += 1

    OUTPUT.write_text(json.dumps(hospitals, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Terminé : {len(hospitals)} établissements enregistrés dans {OUTPUT}")

if __name__ == "__main__":
    main()