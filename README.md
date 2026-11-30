# Aktior Studio

Studio vidéo d'Aktior : des vidéos courtes verticales (Reels, TikTok, Shorts, X) produites et publiées
sans tournage, sans IA payante et sans ordinateur allumé.

```
Agents Claude (cloud, tâches planifiées)          Code (GitHub Actions, 0 €)                 Plateformes (API officielles)
Producteur : sujets, recherche, storyboard  ─┐
Vérificateur : faits, chiffres, veto         ├─► Airtable « Studio — Vidéos »  ─► rendu (voix Kokoro, SVG, FFmpeg)
Directeur artistique : images clés           ─┘        │                           ─► publication ─► YouTube, Instagram, TikTok,
CEO : pilotage, pause, mode autonome                    └─ « Studio — Publications » ◄─ confirmation      X et LinkedIn (Typefully)
                                                                                    ─► statistiques
```

## Ce qui tourne où
| Étape | Qui | Où |
|---|---|---|
| Idées, sélection, recherche, storyboard | Agent Producteur (Claude) | tâche planifiée cloud |
| Vérification des faits (veto) | Agent Vérificateur (Claude) | tâche planifiée cloud |
| Rendu vidéo | `distribution/rendu.py` + `studio/studio.py` | `studio-rendu.yml`, chaque nuit |
| Revue visuelle | Directeur artistique (Claude) | images clés dans Airtable |
| Métadonnées, couverture, contrôle, publication, confirmation | `distribution/publier.py` | `studio-publication.yml`, toutes les 30 min |
| Statistiques | `distribution/statistiques.py` | `studio-statistiques.yml`, chaque matin |

Aucun appel IA dans le code : la voix (Kokoro), la transcription de contrôle (faster-whisper), les
animations et les métadonnées sont locales et déterministes.

## Modes
- **Validation humaine** (par défaut) : rien ne part sans la case « Validé par Stanislas » dans Airtable.
- **Autonome** : une vidéo part si Vérification = OK et DA = OK. Activation par Stanislas dans « Studio — Pilotage ».
- **Pause générale** dans « Studio — Pilotage » ou case « Suspendre » sur une vidéo : rien ne part.

## Mise en route (Stanislas, une fois)
1. Publier ce dossier sur GitHub en dépôt **public** `aktior-studio` (GitHub Desktop → Add existing repository → Publish, décocher « Keep this code private ») : minutes Actions illimitées et URL des vidéos lisibles par Airtable. Aucun secret dans le dépôt.
2. Secrets GitHub (Settings → Secrets → Actions) : `AIRTABLE_API_KEY` (la même que le site), `TYPEFULLY_API_KEY` (Typefully → Settings → API), `STUDIO_COFFRE_CLE` (une phrase longue au hasard, gardée dans votre gestionnaire de mots de passe).
3. Lancer « Studio — rendu des vidéos » (Actions → Run workflow) : les 3 vidéos tests sont rendues dans le cloud et hébergées.
4. Plateformes, au fil de l'eau (voir docs/benchmark-publication.md) : YouTube (projet Google Cloud), Instagram (app Meta), TikTok (app développeur). Puis `python3 -m distribution.autoriser <plateforme>` sur le Mac.

## Tests
`python3 -m unittest tests/test_studio.py` (sans réseau).
