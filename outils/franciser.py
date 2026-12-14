#!/usr/bin/env python3
"""Transforme une copie de tenmatools/tenma en version française (lancé dans le conteneur).
  franciser.py <dossier tenma de construction> <dossier traduction>
"""
import csv, json, pathlib, re, sys
from PIL import Image

T, TRAD = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
BASE = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
NOUVEAUX = "éèêëàâçîïôùûœÉÈÊÀÇ"  # 18 au maximum : la banque mémoire des polices est pleine
ACCENTS = dict(zip("éèêëàâîïôùûÉÈÊÀ", "aigu grave circ trema grave circ circ trema circ grave circ aigu grave circ grave".split()))
LETTRE = dict(zip("éèêëàâçîïôùûœÉÈÊÀÇ", "eeeeaaciiouuoEEEAC"))
PREMIER_CODE = 0x68
NB = 96 + len(NOUVEAUX)
DTE_DEBUT = PREMIER_CODE + len(NOUVEAUX)

# formes d'accent sur les lignes 0-1, décalages par rapport au centre de la lettre
FORMES = {
    "std":      {"aigu": [[1], [0]], "grave": [[-1], [0]], "circ": [[0], [-1, 1]], "trema": [[], [-1, 1]]},
    "narrow":   {"aigu": [[1], [0]], "grave": [[0], [1]],  "circ": [[0, 1], [-1, 2]], "trema": [[], [-1, 2]]},
    "narrower": {"aigu": [[1], [0]], "grave": [[-1], [0]], "circ": [[0], [-1, 1]], "trema": [[], [-1, 1]]},
}
OE = [".##.##..", "#..#..#.", "#..####.", "#..#....", "#..#..#.", ".##.##.."]
DESSINS = {  # à partir de la ligne 3
    "std":      {"œ": OE, "«": ["", "..#..#", ".#..#.", "#..#..", ".#..#.", "..#..#"], "»": ["", "#..#..", ".#..#.", "..#..#", ".#..#.", "#..#.."]},
    "narrow":   {"œ": OE, "«": ["", "..#.#", ".#.#.", "#.#..", ".#.#.", "..#.#"], "»": ["", "#.#..", ".#.#.", "..#.#", ".#.#.", "#.#.."]},
    "narrower": {"œ": [".#.#.", "#.#.#", "#.###", "#.#..", "#.#..", ".#.##"], "«": ["", "..#.#", ".#.#.", "#.#..", ".#.#.", "..#.#"], "»": ["", "#.#..", ".#.#.", "..#.#", ".#.#.", "#.#.."]},
}

def polices():
    for nom, dossier in (("std", "font"), ("narrow", "font/narrow"), ("narrower", "font/narrower")):
        d = T / dossier
        im = Image.open(d / "sheet.png").convert("RGBA")
        cw = im.width // 16
        def case(i):
            return i % 16 * cw, i // 16 * 12
        def lire(c):
            x0, y0 = case(BASE.index(c))
            return {(x, y) for y in range(10) for x in range(8) if im.getpixel((x0 + x, y0 + y))[3] > 128}
        index = (d / "index.txt").read_text(encoding="utf-8")
        sections = {int(m[1], 16): m[2] for m in re.finditer(r"^\[char([0-9A-Fa-f]{4})\]\n((?:[^\[#\n][^\n]*\n)+)", index, re.M)}
        ajout = ""
        for k, c in enumerate(NOUVEAUX):
            if c in DESSINS[nom]:
                px = {(x, 3 + y) for y, l in enumerate(DESSINS[nom][c]) for x, p in enumerate(l) if p == "#"}
            else:
                base = LETTRE[c]
                px = lire(base)
                if base == "i":
                    px = {(x, y) for x, y in px if y >= 3}
                if base.isupper() and c != "Ç":  # majuscule raccourcie pour loger l'accent
                    garde = [0, 1, 3, 4, 5, 7, 8]
                    px = {(x, 2 + garde.index(y)) for x, y in px if y in garde}
                xs = [x for x, _ in px]
                centre = (min(xs) + max(xs)) // 2
                if c in "çÇ":
                    px |= {(centre, 9), (centre - 1 if centre else 1, 9)}
                else:
                    for y, decalages in enumerate(FORMES[nom][ACCENTS[c]]):
                        px |= {(centre + dx, y) for dx in decalages if 0 <= centre + dx < 8}
            x0, y0 = case(96 + k)
            im.paste((0, 0, 0, 0), (x0, y0, x0 + cw, y0 + 12))
            for x, y in px:
                im.putpixel((x0 + x, y0 + y), (255, 255, 255, 255))
            # sans section, fontbuild calcule la largeur d'après le dessin
            corps = sections.get(BASE.index(LETTRE[c])) if c in LETTRE and c != "œ" else None
            if corps and LETTRE[c] != "i":
                ajout += f"\n[char{96 + k:04X}]\n{corps}"
        im.save(d / "sheet.png")
        index, n = re.subn(r"^numChars=\d+", f"numChars={NB}", index, flags=re.M)
        assert n == 1
        (d / "index.txt").write_text(index.rstrip("\n") + "\n" + ajout, encoding="utf-8")

def remplacer(fichier, ancien, neuf):
    p = T / fichier
    s = p.read_text(encoding="utf-8", errors="surrogateescape")
    assert s.count(ancien) == 1, (fichier, ancien)
    p.write_text(s.replace(ancien, neuf), encoding="utf-8", errors="surrogateescape")

def code():
    remplacer("asm/main.s", ".define dteEncodingLowerLimit $68", f".define dteEncodingLowerLimit ${DTE_DEBUT:02X}")
    remplacer("asm/main.s", ".define dteDictSize $80", f".define dteDictSize ${0xE8 - DTE_DEBUT:02X}")
    remplacer("src/tenma_scriptbuild.cpp", "textCharsEnd = textCharsStart + 0x60;", f"textCharsEnd = textCharsStart + {NB:#x};")
    p = T / "table/tenma_std_en.tbl"
    s = p.read_text(encoding="utf-8").rstrip("\n") + "\n"
    s += "".join(f"{PREMIER_CODE + k:02X}={c}\n" for k, c in enumerate(NOUVEAUX))
    p.write_text(s, encoding="utf-8")

# police des menus : tuiles 8x8 de interface3.png, codes 0x90 et suivants libres
MENU = {"é": ("e", "aigu"), "É": ("E", "aigu"), "è": ("e", "grave"), "à": ("a", "grave"), "ê": ("e", "circ")}
MENU_BASE = {"a": 0xB1, "e": 0xB5, "E": 0x45}
MENU_ACCENTS = {"aigu": [(3, 0), (2, 1)], "grave": [(2, 0), (3, 1)], "circ": [(2, 0), (3, 0), (1, 1), (4, 1)]}
BLANC = (255, 255, 255, 255)

def menus():
    p = T / "rsrc/grp/interface3.png"
    im = Image.open(p).convert("RGBA")
    def pos(code):
        return code % 16 * 8, code // 16 * 8
    def tuile(code):
        x, y = pos(code)
        return im.crop((x, y, x + 8, y + 8))
    fond = tuile(0x90)
    ajout = ""
    for k, (c, (base, accent)) in enumerate(MENU.items()):
        src = tuile(MENU_BASE[base])
        px = {(x, y) for y in range(8) for x in range(8) if src.getpixel((x, y)) == BLANC}
        if base == "E":  # majuscule raccourcie pour loger l'accent
            garde = [0, 2, 3, 4, 6]
            px = {(x, 2 + garde.index(y)) for x, y in px if y in garde}
        neuf = fond.copy()
        for xy in px | set(MENU_ACCENTS[accent]):
            neuf.putpixel(xy, BLANC)
        im.paste(neuf, pos(0x90 + k))
        ajout += f"{0x90 + k:02X}={c}\n"
    # titre « Équipement » sur les 8 tuiles 0xD0-0xD7
    police = Image.open(T / "font/narrow/sheet.png").convert("RGBA")
    cw = police.width // 16
    titre = Image.new("RGBA", (64, 8))
    for k in range(8):
        titre.paste(fond, (k * 8, 0))
    x0 = 2
    titre.putpixel((x0 + 2, 0), BLANC)  # accent du É
    titre.putpixel((x0 + 3, 0), BLANC)
    for y, ligne in enumerate(["####", "#...", "###.", "#...", "#...", "####"]):
        for x, c in enumerate(ligne):
            if c == "#":
                titre.putpixel((x0 + x, 1 + y), BLANC)
    x0 += 6
    for lettre in "quipement":
        i = BASE.index(lettre)
        pts = [(x, y - 2) for y in range(2, 10) for x in range(8)
               if police.getpixel((i % 16 * cw + x, i // 16 * 12 + y))[3] > 128]
        for x, y in pts:
            titre.putpixel((x0 + x, y), BLANC)
        x0 += max(x for x, _ in pts) + 2
    assert x0 <= 65
    im.paste(titre, pos(0xD0))
    im.save(p)
    t = T / "table/tenma_menu_en.tbl"
    t.write_text(t.read_text(encoding="utf-8").rstrip("\n") + "\n" + ajout, encoding="utf-8")
    remplacements = json.load(open(TRAD / "menu.json", encoding="utf-8"))
    cible = T / "script/script_menu.csv"
    lignes = list(csv.reader(open(cible, encoding="utf-8", newline="")))
    faits = set()
    for r in lignes:
        if r and r[0] == "string" and r[1] in remplacements:
            for ancien, nouveau in remplacements[r[1]]:
                assert ancien in r[5], (r[1], ancien)
                r[5] = r[5].replace(ancien, nouveau)
            faits.add(r[1])
    assert faits == set(remplacements), set(remplacements) - faits
    csv.writer(open(cible, "w", encoding="utf-8", newline=""), lineterminator="\n").writerows(lignes)
    print(f"menus : {len(faits)} écrans")

def signaler_plein():
    """Carte pleine : le noter et continuer, pour avoir la liste complète d'un coup."""
    p = T / "src/tenma_scriptbuild.cpp"
    s = p.read_text(encoding="utf-8", errors="surrogateescape")
    s, n = re.subn(r'throw TGenericException\(T_SRCANDLINE,\s*"redirectMap\(\)",.*?\);',
                   'std::cerr << "PLEIN " << str.id << " " << neededSize << std::endl; continue;', s, flags=re.S)
    assert n == 1
    p.write_text(s, encoding="utf-8", errors="surrogateescape")

VERSION = "0.9"

def ecran_titre():
    """Mention de version sur l'écran titre (deux lignes)."""
    p = T / "src/tenma_patch.cpp"
    s = p.read_text(encoding="utf-8", errors="surrogateescape")
    assert "#define ADD_BUILD_STAMP 0" in s
    s = s.replace("#define ADD_BUILD_STAMP 0", "#define ADD_BUILD_STAMP 1")
    # un mot à la fois : la tuile « espace » de cet écran n'est pas vide
    lignes = ((4, 13, "PATCH"), (4, 19, "FR"), (4, 22, "v" + VERSION), (5, 15, "by"), (5, 18, "nnnns75"))
    ecritures = "".join(f'    writeBuildString(ofs, {base} + ({l} * 0x80) + ({c} * 2), "{t}");\n'
                        for base in ("0x5990388", "0x6D01B88") for l, c, t in lignes)
    s, n = re.subn(r'  #if ADD_BUILD_STAMP\n  \{.*?\n  \}\n  #endif', lambda m: "  {\n" + ecritures + "  }", s, flags=re.S)
    assert n == 1
    p.write_text(s, encoding="utf-8", errors="surrogateescape")

def typographie(t):
    # ligne vide dans la traduction = retour forcé (« \\n » littéral du format d'origine)
    t = t.replace("\n\n", "\\n\n")
    t = t.replace("’", "'").replace("…", "...")
    t = re.sub(r"«\s*", "{", t)   # { } affichent “ ” dans la police du jeu
    t = re.sub(r"\s*»", "}", t)
    return re.sub(r" ([?!:;])", r"[nbsp]\1", t)

def textes():
    for f in sorted(TRAD.glob("*.csv")):
        fr = {r["id"]: r["fr"] for r in csv.DictReader(open(f, encoding="utf-8"))}
        cible = T / "script" / f"script_{f.stem}.csv"
        lignes = list(csv.reader(open(cible, encoding="utf-8", newline="")))
        faits = set()
        for r in lignes:
            if r and r[0] == "string" and r[1] in fr:
                r[5] = typographie(fr[r[1]])
                faits.add(r[1])
        assert faits == set(fr), (f.name, set(fr) - faits)
        csv.writer(open(cible, "w", encoding="utf-8", newline=""), lineterminator="\n").writerows(lignes)
        print(f"{f.name} : {len(faits)} textes")

menus(); polices(); code(); signaler_plein(); ecran_titre(); textes()
