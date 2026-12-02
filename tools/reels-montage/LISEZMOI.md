# Montage des Reels

- `tpl.html` : gabarit 1080×1920 (thèmes conseil / temoignage / avis, couverture, sous-titres karaoké, carton final).
- `frames.js` : rend les états en PNG avec Playwright.
- `build.py spec.json sortie/` : assemble couverture (1,6 s) + extraits audio + sous-titres mot à mot + carton final (2,6 s), ajoute la musique lo-fi (`jingle_intro.wav` / `jingle_outro.wav`) et produit `<id>.mp4` + couverture 4:5 `<id>.jpg`.
- Spec : `id, theme, q, who, whosub, people[{emoji,cand}], speakers{clé:{emoji,name,role,cand}}, src, clips[{s,e,spk,words:[[mot,début,fin]]}]` (temps dans le fichier source).
- Transcription mot à mot : faster-whisper `medium` (fr, word_timestamps) — à lancer via une branche temporaire GitHub Actions avec l'audio chiffré (le dépôt est public).
- `safezone.py entree.mp4 sortie.mp4` : recadre un Reel pour que rien ne passe sous l'interface Instagram (haut ≈ 250 px, bas ≈ 480 px, colonne de droite ≈ 150 px). `build.py` l'applique automatiquement ; ne pas l'appliquer deux fois à la même vidéo.
- `paysage.py entree.mp4 sortie.mp4 clip.mp4@début ...` : habillage « avis sur Workin » sur fond vidéo (Pexels, en lien avec le métier ou le sujet + plans du Québec) — avis : fond vidéo depuis novembre 2026. `paysage.py couverture.jpg sortie.jpg photo.jpg` pour la couverture.
- `fond_temoignage.py entree.mp4 sortie.mp4 FIN_FOND clip.mp4@début:durée ...` : fond vidéo pour un Reel « témoignage » (le marine devient transparent, plans assombris d'un voile marine, carton final intact ; FIN_FOND = début du carton final). `fond_temoignage.py couverture.jpg sortie.jpg clip.mp4@t` pour la couverture. Les clips Pexels (videos.pexels.com) se téléchargent directement depuis le conteneur. Crédits dans `tools/credits/`.
- `bornes.py` : `fix_clip(src, clip)` recale le début et la fin d'un extrait sur le vrai silence (les fins de mots de Whisper arrivent souvent trop tôt et coupaient la dernière syllabe). À appliquer à chaque extrait avant `build.py`, puis vérifier en re-transcrivant le Reel monté (fin de chaque extrait = fin de phrase attendue).
