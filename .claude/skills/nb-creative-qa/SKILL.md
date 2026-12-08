---
name: nb-creative-qa
description: Contrôle qualité créatif indépendant : chercher images fantômes, coupes, collisions de texte, mauvaise scène, mémoire, mobile, retour arrière. À utiliser avant toute livraison.
---

# nb-creative-qa

## Protocole (script `captures_paliers.js`)
1. Captures à des temps précis de la timeline, bureau 1600×900 et mobile 390×844 (dsf 2).
2. Aller puis retour : mêmes images, titre et menu présents au retour.
3. Interactions réelles cliquées : changement de vin, réservation remplie, configurateur.
4. Planche de toutes les captures, regardée vraiment.
## Défauts trouvés cette nuit (à rechercher en priorité)
- Mots de scènes suivantes visibles trop tôt (pas de masque).
- Mauvaise scène affichée après un saut de défilement (scène calée sur le scroll brut).
- Légende posée sur le produit.
- Bouton de menu illisible quand la couleur du menu change.
- Bord de cadre visible sur mobile (fond de page ≠ fond de la vidéo).
- Reflet rectangulaire dur dans le verre de la montre (début de l'éclaté).
- Mémoire : décodage de toutes les images → plantage.
