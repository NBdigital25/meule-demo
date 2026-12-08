---
name: nb-food-motion
description: Production de séquences alimentaires réalistes (fonte, nappage, filaments, ingrédients qui tombent) par génération image→vidéo, puis découpe et intégration au scroll. À utiliser pour restaurants, produits alimentaires.
---

# nb-food-motion

## Pipeline qui a marché (MEULE)
1. Image de référence du produit sur fond uni de la couleur de la page (1920×1080), importée dans Canva via une URL publique raw.githubusercontent.
2. Canva create-video (moteur Seedance, 10 s, 16:9 puis 9:16 pour le mobile) avec un storyboard : un seul plan continu, caméra fixe ou lente, matière « opaque, épaisse, crémeuse », aucune main, aucun texte.
3. Continuité entre plans : la dernière image du plan précédent sert de référence « scene » au suivant (ingrédients → nappage = même assiette).
4. Rapatriement : le conteneur ne peut pas télécharger depuis Canva. Relais GitHub Actions (`scripts/relais_github_fetch.yml`) : on ajoute `nom|url` dans `media/urls.txt` sur la branche `fetch-media`, l'action télécharge et commit, on fait `git pull`.
5. `ffmpeg -i plan.mp4 -c:v libwebp -quality 74 seq/%04d.webp` (241 images pour 10 s à 24 i/s, sans doublon).
## Prompts : ce qui compte
Décrire l'action avec sa cause et sa fin, la lumière (source, côté, couleur), la viscosité (« ni eau, ni miel, ni plastique »), la quantité qui augmente, « un seul plan sans coupe ». Un plan qui contient une coupe est inutilisable au scroll (le nappage v1 l'a prouvé).
## Limites
Canva 720p maximum. Le premier essai a produit une meule entière au lieu d'une demi-meule : toujours fournir l'image de référence.
