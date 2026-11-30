# Publication automatique — audit des API (29/11/2026)

Vérifié sur les documentations officielles. Coût direct des API : 0 € partout ; X passe par Typefully (abonnement Creator déjà payé, 1 000 publications/mois, 44 utilisées).

| Plateforme | Accès | Blocage pour l'autonomie | Ce que fait le moteur | Statistiques |
|---|---|---|---|---|
| Instagram Reels | Compte professionnel + app Meta (Instagram Login), permission `instagram_business_content_publish`. App en mode développement suffisante pour son propre compte. | Aucun une fois l'app créée. Limite : 25 publications/24 h, Reels 5-90 s. Pas de programmation native par l'API. | Envoi « resumable » direct des octets (pas besoin d'héberger la vidéo), attente du traitement, publication à l'heure prévue, lien permanent récupéré. Jeton long prolongé automatiquement. | `/insights` : vues, portée, enregistrements, partages, durée moyenne de visionnage |
| TikTok | App développeur + Content Posting API. | Tant que l'app n'est pas **auditée**, tout contenu publié directement est **privé** et le compte doit être privé. | Mode « Upload » : la vidéo arrive dans la boîte de réception TikTok, un geste dans l'app termine la publication. Bascule en « Direct Post » public après audit (case « TikTok audité »). | Après audit (scope video.list) |
| YouTube Shorts | Projet Google Cloud + YouTube Data API v3, OAuth. Quota : 100 envois/jour, 10 000 unités. | Les vidéos envoyées par un projet **non vérifié** restent **privées** jusqu'à l'audit de conformité (formulaire gratuit). | Envoi en privé, puis publication programmée (`publishAt`) dès que la case « YouTube audité » est cochée. | `videos.list` : vues, likes, commentaires |
| X | Typefully (partenaire officiel, déjà connecté) | Aucun. Jamais de publication « immédiate » : toujours une heure future. | Vidéo native jointe au post, programmée la veille ; même vidéo sur LinkedIn Aktior. Confirmation quand Typefully renvoie l'URL publiée. | Bilan réseaux du dimanche (Typefully) |

## Solutions intermédiaires écartées
- **Make** : déjà payé mais facturé à l'opération, et chaque envoi vidéo consomme plusieurs opérations ; aucun avantage sur un script.
- **n8n** : gratuit en auto-hébergement, mais il faut un serveur (coût, maintenance). GitHub Actions fait le même travail sans serveur.
- **Agrégateurs payants** (Ayrshare, Blotato, Publora…) : leur seul vrai avantage est d'avoir déjà passé l'audit TikTok ; à reconsidérer seulement si l'audit est refusé (dépense = accord de Stanislas).
- **Automatisation de navigateur / sessions** : exclue (contraire aux conditions des plateformes, fragile).

## Ce que Stanislas doit faire (≈ 1 h en tout, une seule fois)
1. **Instagram** : passer le compte Aktior en compte professionnel ; créer une app sur developers.facebook.com (cas d'usage « Gérer les messages et le contenu sur Instagram »), ajouter le compte Instagram comme testeur, générer le jeton, lancer `autoriser instagram`. Secret `IG_USER_ID`.
2. **YouTube** : console.cloud.google.com → projet « aktior-studio » → activer YouTube Data API v3 → écran de consentement (externe, test, soi-même comme testeur) → identifiant OAuth « Application de bureau ». Secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, puis `autoriser youtube` → `YT_REFRESH_TOKEN`. Ensuite, demander l'audit (formulaire « YouTube API Services — Audit and Quota Extension »).
3. **TikTok** : developers.tiktok.com → app → Login Kit + Content Posting API (Upload activé, Direct Post demandé) → `autoriser tiktok`. Puis soumettre l'audit.
4. Cocher les plateformes dans « Studio — Pilotage » au fur et à mesure.

Sources : documentation Instagram Platform (Content Publishing, IG User Media, resumable uploads) ; TikTok for Developers (Direct Post, Upload, Content Sharing Guidelines) ; YouTube Data API (videos.insert, Quota and Compliance Audits) ; Typefully (formats pris en charge, API v2) ; X API (media upload).
