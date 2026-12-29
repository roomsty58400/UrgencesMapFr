# 🏥 Vigie Urgences France

**Vigie Urgences France** est une application web locale (*local-first*, sans base de données complexe) permettant de visualiser et suivre la disponibilité des services d'urgences en France sur une carte interactive à l'aide de feux tricolores :
- 🟢 **Vert** : Service ouvert / flux normal
- 🟠 **Orange** : Accès régulé (appel au 15 obligatoire) / forte tension
- 🔴 **Rouge** : Fermeture temporaire / accueil suspendu

> ⚠️ **Avertissement important (Santé publique)** : Les données affichées par défaut ou issues du croisement automatisé (RSS / Bluesky) sont fournies **à titre indicatif et de démonstration**. En situation d'urgence médicale ou de doute, le réflexe officiel reste d'appeler le **15 (SAMU)** ou le **112**, ou de consulter la carte officielle sur [Santé.fr](https://www.sante.fr).

---

## ✨ Fonctionnalités

- **Carte interactive *zero-scroll* (100vh)** basée sur Leaflet.
- **Fonds de carte sans clé API** : Esri Gris sombre (par défaut), Esri Rues clair, Relief OpenTopoMap et mode Grille sobre (hors-ligne).
- **Couverture nationale & Zoom par département** : Intégration de l'API publique `geo.api.gouv.fr` pour zoomer sur les contours officiels des 101 départements français.
- **Import / Export JSON & sauvegarde locale** (`localStorage`).
- **Veille & croisement de sources (Live)** :
  - **Directement dans le navigateur** : Scan live sur l'API publique **Bluesky** avec détection des mots-clés (*fermeture, régulation, appel au 15, réouverture*) et garde-fou anti-faux-positifs.
  - **Via script Python** : Croisement des flux **RSS Google Actualités** (presse locale et communiqués officiels ARS/CHU) et de **Bluesky**, avec calcul d'un **score de confiance** (0 à 100) et horodatage.

---

## 📁 Structure du projet

```text
vigie-urgences-france/
├── carte-urgences-france.html   # Application web autonome (HTML/CSS/JS)
├── generer_base_france.py       # Génère urgences-base.json via OpenStreetMap Overpass
├── collecte_urgences.py         # Croise RSS presse + Bluesky -> statuts-live.json
├── urgences-base.json           # Base des établissements générée (à importer ou enrichir)
├── statuts-live.json            # Sortie enrichie du script de veille live
└── README.md                    # Documentation du projet
```

---

## 🚀 Installation et prise en main

### Prérequis
- Un navigateur web récent (Chrome, Firefox, Edge, Safari).
- **Python 3.10+** (aucune bibliothèque externe requise : les scripts utilisent uniquement la bibliothèque standard Python).

### Étape 1 : Générer la base complète des hôpitaux de France
Pour remplacer les 5 établissements de démonstration par l'ensemble des hôpitaux et services d'urgences français référencés dans OpenStreetMap :

```bash
python generer_base_france.py
```

Cela crée le fichier `urgences-base.json` (environ 15 à 30 secondes).

### Étape 2 : Lancer la collecte et le croisement des actualités (optionnel)
Pour interroger les flux RSS d'actualités françaises et Bluesky, puis produire `statuts-live.json` :

```bash
python collecte_urgences.py
```

### Étape 3 : Ouvrir la carte
- **Utilisation simple** : Ouvrez directement `carte-urgences-france.html` dans votre navigateur, puis cliquez sur **Importer** pour charger `urgences-base.json` ou `statuts-live.json`.
- **Pour activer la synchronisation automatique (`Sync JSON`)** : Lancez un mini-serveur HTTP local dans le dossier du projet afin d'éviter les restrictions `file://` du navigateur :

```bash
python -m http.server 8080
```

Ouvrez ensuite [http://localhost:8080/carte-urgences-france.html](http://localhost:8080/carte-urgences-france.html).

---

## ⚙️ Logique de scoring et de fiabilité

Le moteur de règles (`collecte_urgences.py` et scan live navigateur) attribue un badge de confiance à chaque établissement :

| Badge | Signification |
| :--- | :--- |
| **Officiel** | Source identifiée comme ARS, Préfecture, CHU/CH ou compte institutionnel. |
| **Vérifié (croisé)** | Plusieurs sources concordantes (ex. presse locale + réseau social) avec un score $\ge 65/100$. |
| **Signalement à vérifier** | Signalement isolé sur un réseau social (ne force jamais un passage au rouge à lui seul). |
| **À vérifier** | Aucun signal récent détecté (fenêtre de 72 h par défaut). |
| **Manuel** | Statut modifié directement par l'utilisateur via les boutons *Vert / Orange / Rouge*. |

---

## 🕒 Automatisation (optionnel)

Pour actualiser `statuts-live.json` automatiquement toutes les 30 minutes :

**Linux / macOS (`crontab -e`)** :
```cron
*/30 * * * * /usr/bin/python3 /chemin/vers/collecte_urgences.py
```

**Windows** : Utilisez le *Planificateur de tâches* en pointant vers `python.exe` avec en argument `collecte_urgences.py`.

---

## 🔒 Confidentialité & Licences
- **RGPD** : Aucune donnée personnelle n'est collectée ni transmise. Toutes les modifications manuelles et le cache des départements restent stockés localement dans le `localStorage` de votre navigateur.
- **Données cartographiques** : © OpenStreetMap contributors, © Esri, © OpenTopoMap, et `geo.api.gouv.fr` (Licence Ouverte).