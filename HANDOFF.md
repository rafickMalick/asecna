# Handoff : refonte du site de l'ASECNA

| | |
|---|---|
| Projet | Refonte visuelle du site public de l'ASECNA (asecna.aero) |
| Statut | Maquette fonctionnelle, **concept non officiel** |
| Version | v5, 16 décembre 2026 |
| Porteur | Abdul Rafick MALICK |
| Livrable | `dist/web/`, page en français à héberger (servie par Docker) ; `dist/index.html`, la même en fichier unique, hors ligne |
| Stack | HTML, CSS et JavaScript sans framework, GSAP et Lenis, assemblage en Python |

Ce document permet de reprendre le projet sans autre explication. Les deux points à lire en premier : [Démarrer](#1-démarrer) et [Ce qui reste à faire](#14-ce-qui-reste-à-faire).

## 1. Démarrer

### Avec Docker (recommandé)

Prérequis : Docker et Docker Compose. Rien d'autre à installer.

```bash
# Depuis asecna-refonte/
docker-compose up -d --build     # construit puis sert le site sur http://localhost:8080
PORT=9000 docker-compose up -d   # autre port
docker-compose down              # arrête
```

L'image se construit en deux étapes. Une image Python installe `requirements.txt`, télécharge les photos manquantes et lance `build.py`. Une image nginx sert ensuite `dist/web/` : gzip activé, médias en cache un an (leur nom est leur empreinte), HTML toujours revalidé, en-tête `X-Robots-Tag: noindex`. Le fichier unique y est aussi : `http://localhost:8080/hors-ligne.html`. Après une modification de `src/`, `build.py` ou `assets/`, relancer `docker-compose up -d --build`. Avec Docker Compose v2, écrire `docker compose`, sans tiret.

### Sans Docker

Prérequis : Python 3.11 ou plus récent. Les bibliothèques de `requirements.txt` sont facultatives mais conseillées (`pip install -r requirements.txt`). Sans elles, le build marche, mais les images ne sont ni converties ni redimensionnées, la tour et l'avion sont détourés au chargement, et les polices restent entières.

```bash
# Depuis la racine du projet
python3 outils/telecharger_photos.py   # télécharge les photos et le logo, puis reconstruit le site
python3 build.py                       # reconstruit seulement
xdg-open dist/index.html               # ouvre le fichier unique
python3 -m http.server -d dist/web     # sert la version web sur http://localhost:8000
```

**Lancer la première commande une fois, avec internet.** Sans elle, les photos se chargent depuis Wikimedia à chaque visite, et certains aperçus les bloquent.

**Quel fichier utiliser.** `dist/web/` pour un lien en ligne : son HTML pèse 104 Ko (30 Ko compressé), et chaque image arrive à part, à la taille de l'écran, seulement quand elle sert. Déposer tout le dossier sur un hébergement statique (Netlify, Vercel, GitHub Pages) ou utiliser Docker. Ouvert depuis le disque, sans serveur, il perd ses polices : le navigateur bloque les polices externes en `file://`. `dist/index.html` pour une présentation sur place ou un envoi par fichier : il s'ouvre d'un double clic, mais pèse 1,9 Mo.

`build.py` affiche le bilan à chaque passage : taille, photos sur 13, détourage, logo, portraits sur 7, puis taille de `dist/web/`. Les images converties sont gardées dans `.cache/` : le premier build prend environ 15 s, les suivants moins d'une seconde. Supprimer `.cache/` ne fait que les recalculer.

## 2. Arborescence

```
asecna-refonte/
├── HANDOFF.md
├── build.py                    contenus, structure HTML et assemblage
├── medias.py                   images (WebP, tailles, détourage) et polices (allègement)
├── requirements.txt            Pillow, numpy, fontTools, brotli
├── Dockerfile                  build Python puis service nginx
├── docker-compose.yml
├── docker/nginx.conf           compression, cache, en-têtes
├── src/
│   ├── style.css               styles, tokens, adaptation aux écrans
│   └── app.js                  interactions et animations
├── data/geo.json               États, villes et routes, déjà projetés sur la vue satellite
├── assets/
│   ├── rendus/                 vues satellite et images 3D de secours
│   ├── polices/                Archivo et Instrument Sans
│   ├── photos/                 rempli par le script
│   └── portraits/              à remplir à la main
├── vendor/                     GSAP, ScrollTrigger, SplitText, Lenis
├── outils/
│   └── telecharger_photos.py
├── .cache/                     images et polices déjà converties, recalculables
└── dist/                       résultats, ne pas modifier à la main
    ├── index.html              fichier unique, images intégrées
    └── web/                    index.html et media/, images et polices à part
```

| Je veux changer | Où |
|---|---|
| Un texte, un lien, un menu | `build.py` |
| Une couleur, une taille, un espacement | `src/style.css`, variables en haut du fichier |
| Une animation | `src/app.js`, bloc `/* motion */` |
| Une photo | `assets/photos/<clé>.jpg`, voir [section 9](#9-photos-logo-et-portraits) |

## 3. Intention

**Problème.** Le site actuel montre des actualités et des offres d'emploi, mais ne dit pas ce que fait l'agence. Sa colonne est étroite et son visuel a vieilli.

**Réponse.** Montrer la mission avant de l'expliquer : l'Afrique en fond, une tour de contrôle, un avion. Au scroll, l'Afrique floue devient nette et les États membres s'allument.

**Principes à conserver**
- Le contenu est dans le HTML. L'animation le met en scène, elle ne le crée pas.
- Le mouvement reste lent et précis : c'est une agence de sécurité.
- Les professionnels accèdent à l'essentiel dès le premier écran, sans passer par l'animation.
- De vraies photos partout. Les images 3D ne servent que de secours.

## 4. Structure de la page

| Ordre | Ancre | Contenu | Rubrique active |
|---|---|---|---|
| 1 | `#haut` | Nom, slogan, deux boutons, quatre accès rapides | aucune |
| 2 | `#ciel` | 16 127 000 km², 6 régions de vol, création en 1959 | L'Agence |
| 3 | `#etats` | Carte et liste des 19 États | L'Agence |
| 4 | `#agence` | Phrase d'histoire et frise 1959, 1974, 2010, 2024 | L'Agence |
| 5 | `#metiers` | Trafic aérien, météo, CNS, information aéronautique | Métiers |
| 6 | `#expertises` | Calibration, ingénierie, maintenance, aéroports, formation | Expertises |
| 7 | `#anga` | Programme de navigation par satellite | Métiers |
| 8 | `#equipe` | Directeur général, 6 directeurs, 4 responsables d'instances | L'Agence |
| 9 | `#ecoles` | EAMAC, ERNAM, ERSI, centre AVSEC | Écoles |
| 10 | `#actus` | Une actualité principale et quatre autres | Publications |
| 11 | `#ressources` | Emploi, appels d'offres, publications | Emploi |
| 12 | `#contacts` | Siège, représentations, délégations, écoles, crédits | Contacts |

Les menus reprennent les rubriques du site actuel. Les pages de détail ouvrent asecna.aero.

## 5. Design tokens

### Couleurs

| Variable | Jour | Nuit | Rôle |
|---|---|---|---|
| `--bg` | `#EEF3F8` | `#081020` | Fond des sections |
| `--bg2` | `#FFFFFF` | `#0F1B31` | Cartes, recherche |
| `--ink` | `#0A1B33` | `#EAF0F8` | Texte principal |
| `--mute` | `#4A5D78` | `#9DB0CB` | Texte secondaire |
| `--line` | `rgba(10,27,51,.14)` | `rgba(200,220,255,.16)` | Filets |
| `--blue` | `#1557B0` | `#8FC4FF` | Liens |
| `--gold` | `#F5B83D` | identique | Action principale, chiffres, États membres |
| `--focus` | `#1557B0` | `#F5B83D` | Contour de focus |

Couleurs fixes : scène et pied de page `#050C1B`, cartes bleues `#0E3E80`.

**Contrastes calculés**

| Couple | Jour | Nuit |
|---|---|---|
| Texte principal sur fond | 15,5:1 | 16,6:1 |
| Texte secondaire sur fond | 6,0:1 | 8,6:1 |
| Lien sur fond | 6,2:1 | 10,4:1 |
| Texte du bouton or | 9,7:1 | 9,7:1 |

### Typographie

| Usage | Police | Taille | Graisse et largeur |
|---|---|---|---|
| Nom ASECNA | Archivo | `min(10vw, 25svh)`, mobile `min(16.5vw, 150px)` | 800, 125 % |
| Titre de section | Archivo | `clamp(34px, 5.1vw, 84px)` | 650, 112 % |
| Phrase d'histoire | Archivo | `clamp(28px, 4.4vw, 72px)` | 600, 108 % |
| Grand chiffre | Archivo | `clamp(46px, 6.6vw, 112px)` | 750, 100 % |
| Chapeau | Instrument Sans | `clamp(18px, 1.5vw, 23px)` | 400 |
| Texte | Instrument Sans | 17 px, interligne 1,6 | 400 |

### Espacement et formes

| Token | Valeur |
|---|---|
| `--pad`, marge latérale | `clamp(20px, 4.6vw, 88px)` |
| `--sec`, espace vertical de section | `clamp(88px, 12vw, 184px)` |
| Rayon des cartes | 30 px |
| Rayon des portraits | 26 px |
| Boutons | hauteur minimale 52 px, rayon 26 px |
| Barre de navigation | 64 px, puis 56 px après défilement |

### Courbes de mouvement

| Variable | Valeur | Usage |
|---|---|---|
| `--out` | `cubic-bezier(.16,1,.3,1)` | Apparitions |
| `--io` | `cubic-bezier(.65,0,.35,1)` | Ouvertures en cercle |
| `--spring` | fonction `linear()` | Goutte et panneaux de la navigation |

## 6. Composants et états

| Composant | État | Comportement |
|---|---|---|
| Navigation | Sur la scène | Verre transparent, texte blanc (`data-on="dark"`) |
| | Sur fond clair | Verre plus opaque, texte sombre (`data-on="light"`) |
| | Après 80 px de scroll | Plus étroite et plus basse (`.small`) |
| | Survol d'une rubrique | La goutte `.drop` s'y déplace, le panneau s'ouvre |
| | Rubrique en cours | `aria-current="true"`, la goutte s'y repose |
| Menu mobile | Ouvert | Plein écran, ouverture en cercle, rubriques en accordéon |
| Bouton or | Survol, clic | Fond `#FFCE66`, puis réduction à 97 % |
| Bouton de vision | Clic | Bascule jour et nuit, choix mémorisé |
| État membre | Survol, focus ou toucher | Pays surligné, étiquette avec l'année d'adhésion |
| Métiers | Au scroll | La photo fixe change en cercle selon le texte lu |
| Expertises | Survol ou clic | Le panneau s'élargit, les autres se réduisent |
| Portrait | Sans photo | Initiales sur fond bleu |
| | Survol ou focus | « Ajouter la photo » |
| Recherche | Sans résultat | Message avec trois exemples de mots |
| Photos | Bloquées | Images 3D de secours et bandeau jaune explicatif |

**Verre liquide.** Dans les navigateurs Chromium, `lens()` calcule une carte de déformation appliquée par `backdrop-filter: url(#lg)`. Elle est recalculée quand la barre change de taille. Ailleurs, la barre reste un verre flouté.

**Recherche.** Elle indexe les liens du menu, les accès rapides, les contacts et les États. Elle ignore les accents. Pour ajouter des synonymes à un lien, remplir son troisième champ dans `build.py` (attribut `data-k`).

## 7. Animations

### Scène d'ouverture

La scène reste fixe (`position: sticky`) pendant que le contenu défile. Une seule timeline GSAP suit le scroll.

| Part du défilement | Ce qui se passe |
|---|---|
| 0 à 18 % | Le texte d'accueil s'efface |
| 0 à 34 % | La tour sort par la droite |
| 2 à 38 % | L'Afrique se place à droite |
| 14 à 34 % | Le flou disparaît |
| 34 à 60 % | Les États s'allument un par un |
| 56 à 92 % | Les routes se tracent |

### Autres mouvements

| Élément | Déclencheur | Durée |
|---|---|---|
| Arrivée de la scène | Chargement | 1,2 à 2,6 s |
| Avion | Boucle | 24 s, pause de 5 s |
| Titres de section | Entrée à l'écran | 1,15 s, ligne par ligne |
| Phrase d'histoire | Scroll | Mot par mot |
| Chiffre de surface | Entrée à l'écran | 2 s |
| Photo des métiers | Changement de service | 1 s |
| Passage jour et nuit | Clic | environ 1,3 s |
| Fonds des sections claires | Boucle | Avions 38 et 52 s, ondes 9 s |
| Satellite ANGA | Boucle | 46 s par tour |

Les fonds animés sont générés par `deco(n)` dans `build.py`, avec trois dessins alternés. Pour les rendre plus discrets, baisser les opacités de `.rl`, `.rg` et `.jt`.

**Mouvement réduit.** Avec `prefers-reduced-motion`, GSAP et Lenis ne démarrent pas. Les contenus sont visibles et la carte s'affiche sans transition.

### Animations jouées seulement à l'écran

Toutes les boucles s'arrêtent quand leur bloc sort de l'écran (marge de 150 px), quand l'onglet est caché, ou avec le mouvement réduit. Le gestionnaire `boucle(élément, tweens, condition)` est en haut de `app.js`. Il observe l'élément et met en pause ses animations CSS (classe `.paused`), son SMIL et ses tweens GSAP. Pour une nouvelle boucle, l'inscrire avec `boucle()`.

| Boucle | Arrêtée quand |
|---|---|
| Avion, nuages, radar de la scène | La scène sort de l'écran ; l'avion dès 18 % du défilement de la scène |
| Points sur les routes des États | `#etats` sort de l'écran |
| Fonds des sections | Leur section sort de l'écran |
| Satellite ANGA | `#anga` sort de l'écran |
| Globe en canvas (secours) | Il sort de l'écran |

Trois réglages réduisent le travail à chaque image :
- **Fonds des sections.** Leur SMIL est figé, puis avancé à 30 images par seconde par une seule boucle (`smTick`). Le mouvement fait quelques pixels par seconde : la différence ne se voit pas, et le navigateur recompose la page deux fois moins souvent. Les tirets `.rl` sont passés de CSS à SMIL pour suivre le même rythme.
- **Satellite.** Il tourne sur un calque à part (`.spin`), en animation CSS de `transform` : la Terre n'est plus repeinte, la rotation est faite par le compositeur.
- **Points des routes.** Les positions sont calculées une fois au chargement. Avant, `getPointAtLength` à chaque image forçait 11 recalculs de mise en page.

Mesure dans Chrome, page immobile : un seul recalcul de mise en page par image au plus. Avant, il y en avait 6 à 12 par image dans `#etats`.

## 8. Vision jour et nuit

- L'attribut `data-mode` sur `<html>` vaut `day` ou `night`.
- Première visite : jour de 6 h à 18 h selon l'heure de l'appareil, nuit sinon.
- Le choix manuel est gardé dans `localStorage`, clé `vision`.
- La nuit, la même photo de tour est assombrie, et un calque SVG (`.lum`) éclaire les vitres. Si la photo de la tour change, les tracés de `.lum` sont à refaire.

## 9. Photos, logo et portraits

### Remplacer une photo

Déposer un fichier portant la bonne clé dans `assets/photos/`, puis lancer `python3 build.py`. Formats acceptés : jpg, png, webp. Le build produit chaque photo en WebP (qualité 72) en 480, 800, 1200 et 1600 px de large, sans dépasser l'original et sans toucher au fichier déposé. Les balises `<img>` reçoivent un `srcset` et un `sizes` : le navigateur prend la plus petite taille suffisante. Le fichier unique n'intègre qu'une taille, 1200 px. Les portraits suivent la même règle (480 et 900 px).

| Clé | Emplacement | Sujet | Auteur | Licence |
|---|---|---|---|---|
| `tour` | Accueil | Tour de Munich | DALIBRI | CC BY-SA 4.0 |
| `avion` | Accueil | Airbus A350 | N509FZ | CC BY-SA 4.0 |
| `dakar` | Métiers, trafic | Tour de Stockholm-Arlanda | Bene Riobó | CC BY-SA 4.0 |
| `orage` | Métiers, météo | Cumulonimbus vu de l'ISS | NASA | Domaine public |
| `radar` | Métiers, CNS | Antenne radar | FBuHL09 | CC BY-SA 4.0 |
| `nuit` | Métiers, AIM | Atterrissage de nuit | Ken H / @chippyho | CC BY-SA 2.0 |
| `calib` | Expertises | Cessna Citation Sovereign | Acroterion | CC BY-SA 4.0 |
| `cotonou` | Expertises | Aéroport de Cotonou | GuillaumeG | CC BY-SA 4.0 |
| `maint` | Expertises | Radar d'aéroport | WizardOfOz | CC BY-SA 3.0 |
| `bamako` | Expertises | Aéroport de Bamako-Sénou | Lin Diallo | CC BY-SA 4.0 |
| `eamac` | Expertises, écoles | Entrée de l'EAMAC | Barke11 | CC BY-SA 4.0 |
| `feu` | Écoles | Exercice de pompiers | DVIDSHUB | CC BY 2.0 |
| `aibd` | Actualités | Aéroport Blaise-Diagne | Diop Barka | CC BY-SA 4.0 |
| `logo` | Navigation | Emblème officiel | ASECNA | Droits réservés |

La clé `dakar` est un nom hérité : la photo montre Stockholm-Arlanda.

**Après un remplacement,** mettre à jour la liste `CR` dans `build.py`, qui alimente les crédits du pied de page, ainsi que la légende et le texte alternatif.

### Détourage de la tour et de l'avion

Le ciel des deux photos est retiré au build, par `tower()` et `plane()` dans `medias.py`. Elles deviennent des WebP transparents, recadrés au plus près, placés par `md.place()`. Les calculs reprennent exactement les anciens filtres SVG : `#ky` pour la tour, `#kp` pour l'avion, `#rw` pour effacer la marque, ainsi que les `clip-path` de `.photo` et `.liv`. Le navigateur n'a plus de filtre à calculer, et la tour pèse 51 à 100 Ko selon l'écran, contre 387 Ko pour la photo d'origine.

Sans Pillow ou numpy, le build revient aux filtres SVG appliqués dans le navigateur. Ces réglages sont propres à ces deux photos. Pour en changer, fournir un PNG ou un WebP déjà détouré, puis adapter `TOUR_*` et `AV_*` dans `medias.py`.

### Livrée ASECNA de l'avion

La livrée est **fictive**. La marque d'origine est effacée au build (l'équivalent du filtre `#rw`), et un calque SVG ajoute le nom et la queue bleue et or. Le code est dans la variable `AV` de `build.py`.

### Portraits des dirigeants

Déposer les photos officielles dans `assets/portraits/`, au format vertical 4:5, au moins 900 px de large, puis lancer `python3 build.py`.

| Fichier | Personne | Fonction |
|---|---|---|
| `PZ.jpg` | Prosper Zo'o Minto'o | Directeur général |
| `JM.jpg` | Joachim Tchissambou Mboundou | Directeur de Cabinet du Directeur général |
| `SK.jpg` | Sidi Koné | Directeur de l'Exploitation de la Navigation Aérienne |
| `AT.jpg` | Arouna Rahimi Touré | Directeur Technique |
| `MT.jpg` | Mamadou Tall | Directeur des Ressources Humaines |
| `MY.jpg` | Mohamed Yattara | Directeur des Contrôles Internes et des Systèmes de Gestion SSQE |
| `LA.jpg` | Louis Prince Agbodjan | Directeur des Ressources Financières et du Budget |

Un clic sur un portrait permet aussi d'ajouter une photo, mais elle reste dans ce navigateur. **Retirer cette fonction avant une mise en ligne** (champ `data-por` et bloc « portraits » de `app.js`).

## 10. Adaptation aux écrans

| Largeur | Changements |
|---|---|
| 1180 px et plus | Menu complet avec panneaux |
| Moins de 1180 px | Bouton de menu et menu plein écran |
| 900 px et moins | Une colonne, texte en haut et tour au centre, liste des États à faire glisser, photo des métiers fixée en haut |
| 900 px et moins, contenu | Textes secondaires masqués (classe `dk` dans `build.py`) : détails des métiers, phrase sur la surface, fin du texte ANGA, biographie du DG, description des écoles (la ville reste), seconde photo des écoles. Titres et textes réduits d'environ 15 %. Équipe en liste compacte (portrait de 60 px), représentations en ligne |
| 600 à 900 px | Directeurs sur deux colonnes |
| 430 px et moins | Les quatre instances sur une colonne |
| 400 px et moins | Accès rapides et barre de navigation resserrés |
| 350 px et moins | Le mot ASECNA disparaît de la barre, l'emblème reste |

Les cibles tactiles principales font au moins 44 px.

## 11. Accessibilité

- Audit axe-core 4 (WCAG 2.0 et 2.1 A et AA, bonnes pratiques) : **aucune violation** sur les deux versions, de jour et de nuit, en 1440 et 390 px, avec et sans mouvement réduit. Le lien « EN » s'annonce désormais « EN, English version », pour que le nom lu contienne le texte affiché (WCAG 2.5.3).
- Lien d'évitement, un seul H1, textes alternatifs, focus visible.
- Scène décorative en `aria-hidden`. Les informations de la carte existent en texte.
- Clavier : Échap ferme les menus, Ctrl + K ouvre la recherche, les flèches et Entrée parcourent les résultats.

Non fait : essai avec un lecteur d'écran (NVDA, VoiceOver ou TalkBack).

## 12. Contenus à faire valider

Les textes viennent du site public de l'agence, consulté le 16 décembre 2026, puis ont été raccourcis.

| Point | À vérifier |
|---|---|
| Effectif | Le site annonce 4 999 agents, mais son détail donne 2 987 + 1 812 = 4 799. Chiffre non affiché. |
| Présidence du Comité des ministres | Elle tourne chaque année |
| Nom du Directeur général | Écrit « ZO'O MINTO » sur sa page et « Zo'o Minto'o » dans les actualités. La seconde forme est utilisée. |
| ANGA | Le choix du Rwanda pour le centre de contrôle de mission vient d'un communiqué de mai 2026 |
| Actualités | Écrites en dur, à relier à une source réelle |
| Routes sur la carte | Illustratives, signalées comme telles |

**Liens à préciser.** Faute d'adresse exacte, ces éléments ouvrent une page proche ou l'accueil officiel : l'actualité principale, « ICAN 2026 », « Réunions statutaires », « Rwanda Standards Board », « Photothèque », « Stages » et « Espace connexion ». Le service AIM (`ais.asecna.aero`) redirige vers un autre site : mettre l'adresse finale.

## 13. Limites connues

- Page relue en entier avec ses 13 vraies photos, de jour et de nuit : Chrome 158 en 1440 et 390 px, Firefox 125 en 1440 px (menu, recherche, scène, animations et leur arrêt hors écran vérifiés). Safari et les vrais téléphones restent à essayer.
- Compatibilité : chaque unité `svh` est précédée d'une valeur en `vh`, ajoutée par `build.py`. `linear()`, `:has()`, `overflow: clip` et `backdrop-filter` ont chacun un repli. Le verre liquide est réservé à Chromium sur ordinateur, avec au moins 4 cœurs. Le radar du canvas de secours a un repli sans `createConicGradient`.
- Les deux défauts trouvés sur mobile sont corrigés : le texte de la scène passait sur la carte sans contraste (ombre ajoutée sous 900 px) et la pastille « Concept non officiel » masquait des titres (réduite).
- Le site demande `/favicon.ico`, qui n'existe pas. nginx répond 204 ; sur un autre hébergement, c'est une erreur 404 sans effet sur la page.

### Performances

Mesure en laboratoire : mobile 390 px, processeur ralenti 4 fois, 4G lente (1,6 Mb/s, 150 ms). v3 et v4 servies sans compression, v5 par le conteneur Docker (gzip).

| Version | Poids au chargement | Premier affichage | Page utilisable (scripts lancés) |
|---|---|---|---|
| v3, fichier unique | 6,5 Mo | 1,9 s | 33,4 s |
| v4, `dist/index.html` | 3,6 Mo | 1,9 s | 18,5 s |
| v4, `dist/web/` | 1,4 Mo | 0,5 s | 6,3 s |
| v5, `hors-ligne.html` | 1,3 Mo | 0,7 s | 7,6 s |
| v5, `dist/web/` | 450 Ko | 0,6 s | 2,9 s |

En v5, une visite de toute la page télécharge 833 Ko sur ordinateur et 882 Ko sur téléphone, en 28 requêtes. Ce qui a été allégé :
- Photos en quatre tailles (`srcset`, qualité 72).
- Tour et avion détourés au build, sans filtre SVG dans le navigateur.
- Polices réduites aux caractères utilisés. Archivo est limitée aux graisses 600 à 850 et aux largeurs 100 à 125 % : 87 Ko devenus 40 Ko, et Instrument Sans 28 Ko.
- Images 3D de secours non chargées tant que les photos répondent.
- Scripts dans des fichiers à part, en `defer`, avec mise en cache.

Les scripts sont en fin de page : tant que le fichier n'est pas entièrement reçu, le menu, la recherche et le bouton jour et nuit ne répondent pas. C'est sans effet en local, mais **pour un lien en ligne, utiliser `dist/web/`**. Dans `dist/index.html`, chaque image répétée n'est plus intégrée qu'une fois : ses copies la reprennent au chargement (attributs `data-orig` et `data-same`, petit script avant GSAP).
- « EN » ouvre le site officiel : la maquette n'est pas traduite.
- Les scripts Blender qui ont produit `assets/rendus/` ont été retirés : ils dépendaient de leur machine d'origine. Pour changer une image 3D, remplacer directement le fichier WebP, à la même taille.

## 14. Ce qui reste à faire

**Avant de présenter la maquette**
- [x] Lancer `outils/telecharger_photos.py` et relire la page, de jour et de nuit
- [ ] Ajouter les 7 portraits officiels
- [ ] Tester sur un vrai téléphone Android et un iPhone

**Avant une mise en ligne réelle**
- [ ] Obtenir l'accord écrit de l'ASECNA pour le nom, l'emblème, les portraits et la livrée
- [ ] Retirer « Concept non officiel », la balise `noindex` et l'ajout de portraits par clic
- [x] Séparer les images du HTML, avec plusieurs tailles et un chargement différé (`dist/web/` : WebP, `srcset`, chargement différé)
- [x] Préparer un déploiement : `Dockerfile` et `docker-compose.yml` (nginx). Reste à choisir un hébergeur et un nom de domaine
- [ ] Créer une vraie page par métier, expertise, école et actualité, reliées à un CMS
- [ ] Ajouter la version anglaise avec `hreflang`
- [ ] Ajouter adresse canonique, Open Graph, sitemap et données structurées `GovernmentOrganization`
- [ ] Ajouter mentions légales, confidentialité et formulaire de contact
- [ ] Mesurer les Core Web Vitals sur mobile, en connexion lente. Mesure de laboratoire faite (section 13) ; reste la mesure sur de vrais visiteurs, une fois en ligne

**Piste technique.** Laravel avec Blade et un back-office convient bien : les listes de `build.py` (menus, services, équipe, écoles, actualités) deviennent des tables, et `style.css` et `app.js` se reprennent presque tels quels.

## 15. Licences

| Élément | Licence | Obligation |
|---|---|---|
| GSAP 3.15.1 et ses plugins | Licence standard gratuite de GSAP | Conserver les mentions |
| Lenis 1.3.31 | MIT | Conserver la mention |
| Archivo, Instrument Sans | SIL Open Font License | Ne pas les vendre seules |
| Vues satellite | NASA, via le paquet three-globe | Crédit recommandé |
| Contours des pays | world-atlas 2.0.2, licence ISC | Conserver la mention |
| Photos CC BY et CC BY-SA | Voir [section 9](#9-photos-logo-et-portraits) | Citer l'auteur et la licence, signaler les modifications |

**Attention au CC BY-SA.** Les versions modifiées de la tour et de l'avion doivent être partagées sous la même licence. Pour un site officiel, des photos commandées par l'agence sont préférables.
