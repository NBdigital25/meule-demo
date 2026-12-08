---
name: nb-cinematic-scroll
description: Sites pilotés au défilement : GSAP ScrollTrigger, scènes épinglées, lecteur de séquences canvas nb-seq.js, transitions par l'objet, retour arrière propre. À utiliser pour tout site cinématique.
---

# nb-cinematic-scroll

## Composants testés
- `scripts/nb-seq.js` : lecteur de séquence (préchargement 1/16→1/1, fichiers gardés compressés, décodage seulement ±30 images autour de la tête de lecture, image la plus proche si pas prête, jamais de fondu). Supporte les planches 2×2 (`planche.webp#0..3`) : 4× moins de fichiers, indispensable pour publier en artefact (511 fichiers max).
- `examples/meule_v3.html` : 4 séquences + coulée de fromage dessinée au canvas (transition 1) + plongée par zoom/flou dans le fromage (transition 2) + cave (41 angles Blender par vin, glisser/clic/clavier) + réservation de démonstration.
- `examples/varel.html` : une seule séquence A→B→C puis lecture inverse pour l'assemblage, configurateur à 27 rendus.
## Règles apprises (bugs réels)
- Construire la timeline APRÈS l'animation d'entrée, sinon le retour en haut laisse le titre invisible.
- Les changements de scène se calent sur `tl.eventCallback('onUpdate')`, jamais sur l'onUpdate du ScrollTrigger (il précède le lissage : mauvaise scène affichée).
- Un mot qui « entre » doit être dans un conteneur `overflow:hidden`, et masqué (autoAlpha) hors de sa scène.
- Décoder toutes les images d'un coup = plus de 3 Go de mémoire : le conteneur a planté. D'où la fenêtre de décodage.
- Mobile : séquences verticales 9:16 dédiées (générées à part) ; à défaut, `fit:'width'` avec zoom et fondu des bords.
- `prefers-reduced-motion` : affiches fixes, aucune animation.
- Contrôle : captures à des temps de timeline précis (`scrollTo(st.start+(st.end-st.start)*t/tl.duration())`).
