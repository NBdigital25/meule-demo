---
name: nb-reels-production
description: Production des Reels Instagram 1080×1920 à partir de captures natives des sites, musique originale synthétisée, couvertures et légendes. À utiliser après chaque démo.
---

# nb-reels-production

## Scripts testés
- `capture_scroll.js W H dsf dossier secAller secRetour mobile` : capture image par image d'un vrai défilement (Playwright), 30 i/s, puis `ffmpeg -framerate 30 -i f_%05d.jpg`.
  Vertical natif : viewport 540×960, deviceScaleFactor 2, isMobile → 1080×1920 sans recadrage.
- `make_music.py sortie.wav durée bpm chaud|froid "repères"` : musique originale synthétisée en Python (aucun échantillon), donc libre d'usage commercial ; montées de bruit et impacts calés sur les transitions.
## Montage (ffmpeg)
Accroche de 1 s (le moment le plus fort, ex. la coulée) → parcours complet accéléré ×1,1 à ×1,15 → carte de fin 2,4 s (nbdigital.ch). 26 à 30 s.
## Refusé par Bernardo
Faux MacBook dessiné. Si un MacBook est utilisé, il doit être un vrai rendu Blender photoréaliste, sinon capture native verticale.
