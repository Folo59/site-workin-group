# Habillage des Reels Workin (hooks, appel, cartes de fin, conseils)

Scripts Python (ffmpeg, OpenCV, Pillow, polices Poppins et Inter). Ils supposent le dépôt cloné dans /home/claude/site-workin-group et écrivent leurs fichiers de travail dans /tmp.

## Fichiers
- hook.py : fonctions de base. cut() découpe et recolle des segments, text_layer() dessine le texte du hook (Poppins Bold blanc, mots en rose #ea346f), render() assombrit en marine avec flou, zoom d'entrée et whoosh.
- make.py : les tests de hooks. Tout ce qui est avant « tests=[ » se réutilise (LOGO = logo Workin blanc, 300 px, centré à y=300).
- endcard.py : remplace la carte de fin par une des 8 variantes de phrase. Usage : python3 endcard.py source.mp4 sortie.mp4 numéro_de_variante.
- call.py : écran d'appel iPhone « Claire » (copié sur une capture d'iPhone de Faustine) pour les avis en version SMS. Remplace 5,6–22,6 s du Reel 15-08 Florian, garde la voix de Claire, sous-titres mot par mot.
- fullsms.py : version tout en SMS, refusée par Faustine. Gardée pour mémoire.
- restyle.py et tampon.png : restyle des conseils façon Notes (tampon « Un conseil de Workin », dézoom, lignes aérées, tic sonore à chaque case cochée).

## Décisions validées par Faustine (28 et 29 décembre 2026)
- Logo Workin obligatoire sur chaque hook.
- Styles simples et directs. Les styles chargés (tests 5 et 6, encadrés) sont refusés.
- Avis version SMS : hook = phrase choc entre guillemets, l'idée reçue du candidat. Exemple validé : « De toute façon, les agences de recrutement, c'est tous des arnaqueurs », « arnaqueurs » en rose, 2,4 s.
- La vidéo ne démarre qu'après le hook : le hook passe sur la première image figée (sans son sauf le whoosh), puis le Reel part du début. Méthode : image figée de 2,4 s + Reel complet, concaténés, puis render() avec le hook de 0 à 2,4 s.
- Avis : la partie témoignage est remplacée par l'écran d'appel iPhone avec la voix de Claire (pas de SMS seul, pas de paysage).
- Fin de chaque Reel : carte de fin avec une phrase différente à chaque fois (variantes dans endcard.py).

## Reste à faire
- Écrire une phrase choc pour chaque avis, la faire valider, appliquer.
- Appliquer hook + carte de fin variée aux Reels non publiés (tools/reels.txt).
- 7 conseils signalés dans reels.txt (dernier point caché par la pastille) : attente de la décision de Faustine.
