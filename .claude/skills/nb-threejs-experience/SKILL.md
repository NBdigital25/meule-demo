---
name: nb-threejs-experience
description: Three.js / WebGL pour configurateurs et objets 3D en temps réel (GLB, matériaux physiques, studio PMREM). À utiliser quand l'interaction 3D libre apporte plus qu'une séquence précalculée.
---

# nb-threejs-experience

## Testé cette nuit
- three@0.180 vendorisé (`three.module.min.js` + `three.core.min.js` + importmap), GLB exporté de Blender, studio d'environnement fabriqué en scène (bandes émissives → PMREM), MeshPhysicalMaterial (anisotropie pour le titane brossé, transmission pour le saphir), shaders injectés (cadran soleillé, côtes de Genève).
## Verdict honnête
Sans GPU (rendu logiciel), le verre en transmission produit des artefacts et le métal paraît plastique. Pour une démo Instagram, préférer des séquences Cycles précalculées + configurateur à variantes rendues. Garder Three.js pour un vrai configurateur libre (rotation à la souris) testé sur un appareil avec GPU.
## Règles
- Vérifier la doc à jour avec Context7 avant d'écrire du code three.
- Prévoir une alternative mobile (images) et `prefers-reduced-motion`.
