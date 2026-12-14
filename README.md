# Tengai Makyou: Ziria — patch français (PC Engine CD)

**PATCH FR v0.9 by nnnns75** — version bêta.

Traduction française de *Far East of Eden: Tengai Makyou: Ziria* (Hudson Soft / Red, 1989), réalisée à partir du patch anglais de LIPEMCO!.

## Captures

| | |
|:-:|:-:|
| <img src="captures/ecran_titre.png" width="384"><br>Écran titre | <img src="captures/sauvegarde.png" width="384"><br>Sauvegardes |
| <img src="captures/intro_masakado.png" width="384"><br>Introduction | <img src="captures/intro_terre.png" width="384"><br>Introduction |
| <img src="captures/intro_paix.png" width="384"><br>Introduction | <img src="captures/intro_ziria.png" width="384"><br>Ziria et l'Ermite |
| <img src="captures/dialogue_ermite.png" width="384"><br>Dialogue | <img src="captures/menu.png" width="384"><br>Menu |
| <img src="captures/statut.png" width="384"><br>Statut | <img src="captures/armes.png" width="384"><br>Armes |
| <img src="captures/options.png" width="384"><br>Réglages | |

## Contenu de la v0.9

| Élément | État |
|---|---|
| Dialogues, combats, boss, boutiques | En français |
| Menus, objets, ennemis, sauvegarde | En français |
| Introduction et fin (texte) | En français |
| Accents (é è ê ë à â ç î ï ô ù û œ É È Ê À Ç) | Ajoutés |
| Sous-titres des scènes, crédits, textes dessinés dans les images | Encore en anglais |

C'est une bêta : la plus grande partie du jeu n'a pas encore été relue en jouant. Les combats, les boutiques et les objets n'ont pas été vus en jeu.

## Il vous faut

1. **Votre propre copie du jeu** (version CD, pas la version Super CD « Hibaihin »), au format CloneCD : trois fichiers `.img`, `.ccd` et `.sub` de même nom.
2. Le `.img` doit faire exactement **370 047 216 octets** avec le SHA-1 `86c4fc7e8fe48729f50f7a2281581707f01ff0a7`. Le patch n'a été essayé qu'avec ce dump.
3. Le BIOS **`syscard3.pce`** (System Card 3.0).

Aucun fichier du jeu ni BIOS n'est fourni ici.

## Installation sur Steam Deck (ou Linux)

1. Passez en **mode Bureau** (bouton Steam → Marche/Arrêt → Passer au Bureau).
2. En haut de cette page, cliquez sur **Code → Download ZIP**, puis extrayez l'archive dans `Téléchargements`.
3. Mettez vos trois fichiers du jeu dans un même dossier.
4. Ouvrez **Konsole** dans le dossier extrait (clic droit → Ouvrir un terminal ici).
5. Lancez, en remplaçant le chemin par le vôtre (vous pouvez glisser le fichier `.img` dans la fenêtre) :

       bash patch/appliquer.sh "/home/deck/Downloads/jeu/Tengai Makyo - Ziria (Japan).img"

   Le script vérifie votre dump avant de le patcher. Sans `xdelta3`, il passe par un conteneur `podman` : il faut alors une connexion Internet et quelques minutes. Votre dump d'origine n'est pas modifié.
6. Le jeu en français est dans le dossier `Tengai Ziria FR`, à côté de votre dump.

### Jouer avec EmuDeck en mode Jeu

1. Copiez `syscard3.pce` dans `Emulation/bios/`.
2. Copiez le dossier `Tengai Ziria FR` dans `Emulation/roms/pcenginecd/`.
3. Ajoutez le jeu avec **Steam ROM Manager**, puis lancez-le avec le cœur **Beetle PCE** de RetroArch (fichier `.ccd`).

## Installation sous Windows ou Mac

Ces méthodes n'ont pas été essayées.

1. Ouvrez **Delta Patcher** (ou Rom Patcher JS dans un navigateur).
2. Fichier d'origine : votre `.img`. Patch : `patch/Tengai_Ziria_FR_v0.9.xdelta`.
3. Nommez le résultat `Tengai Ziria FR.img`.
4. Copiez vos `.ccd` et `.sub` à côté, renommés `Tengai Ziria FR.ccd` et `Tengai Ziria FR.sub`.
5. Ouvrez le `.ccd` dans votre émulateur.

## Comment jouer

| Console | Rôle |
|---|---|
| Run | Start |
| Bouton I | Valider |
| Bouton II | Retour |

- Au premier écran, appuyez sur **Run**, puis choisissez **Jouer** et un emplacement de sauvegarde.
- L'introduction dure environ 5 minutes.
- Juste après, « Parler » à l'Ermite n'affiche rien (c'est pareil avec le patch anglais) : sortez de la maison puis revenez.

## Construire le patch depuis les sources

1. Clonez [tenmatools](https://github.com/suppertails66/tenmatools) dans `outils/tenmatools` (testé avec le commit `73bd4ef`).
2. Placez votre dump dans `dump/`.
3. Construisez le conteneur : `podman build -t tenma-build outils/conteneur`
4. Lancez `./construire_patch.sh`.

Les textes français sont dans `traduction/`, le glossaire dans `traduction/GLOSSAIRE.md`.

## Signaler un problème

Ouvrez une *Issue* avec une capture d'écran et l'endroit du jeu.

Voir [CREDITS.md](CREDITS.md) et [CHANGELOG.md](CHANGELOG.md). Licence des outils : [COPYING](COPYING).
