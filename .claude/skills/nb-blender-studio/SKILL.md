---
name: nb-blender-studio
description: Blender en Python (bpy) sans interface : modélisation procédurale d'objets rigides, studio d'éclairage, rendu Cycles de séquences et de variantes. À utiliser pour montres, bouteilles, objets techniques.
---

# nb-blender-studio

## Installé et testé
`pip install --break-system-packages bpy==5.3.0` (Python 3.13). Cycles CPU, débruitage OpenImageDenoise. ~30 à 60 s par image 1280×720 à 24 échantillons sur 2 cœurs ; sur le MacBook M5 avec Metal, nettement plus rapide (non testé ici).
## Scripts
- `build_watch.py` : montre complète en pièces nommées (boîte tournée au profil, cornes extrudées, couronne cannelée, aiguilles facettées, rouages à dents calculées, spiral, ponts, rubis, vis bleuies, 3 bracelets). Export GLB + .blend.
- `scene.py` : studio noir à bandes lumineuses (reflets nets sur le métal), cadran soleillé et côtes de Genève en matériaux procéduraux, caméra 85 mm avec profondeur de champ.
- `render_seq.py A|B|C|D i0 i1 spp` : apparition + rotation, éclaté le long de l'axe, plongée vers le balancier, 27 variantes du configurateur. Recadrage automatique sur la boîte englobante. Reprend là où il s'est arrêté (saute les images existantes).
## Leçons
- Toujours rendre 4 à 6 images tests à bas échantillonnage avant une série longue.
- Les tâches en arrière-plan sont coupées à 2 h : découper la file de rendu, rendre reprenable.
- Une grande source rectangulaire se reflète en « quart blanc » dans un verre plat : déplacer la lumière ou baisser le spéculaire du verre.
- Le Three.js temps réel rendu en logiciel (sans GPU) paraissait bon marché ; les séquences Cycles précalculées ont été bien plus crédibles.
