#!/usr/bin/env python3
"""Traduction par lots, un seul passage par texte anglais identique.
  lot.py suivant NOM N      affiche N textes non traduits (« n|anglais », ¶ = retour forcé)
  lot.py importer FICHIER   lit des lignes « n|français » du dernier lot et complète traduction/NOM.csv
"""
import collections, csv, glob, json, os, re, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LOT = P + "/build/lot.json"

def source(nom):
    return [r for r in csv.reader(open(f"{P}/outils/tenmatools/tenma/script/script_{nom}.csv", encoding="utf-8"))
            if r and r[0] == "string" and r[5].strip()]

def lire(nom):
    try:
        return {r["id"]: r["fr"] for r in csv.DictReader(open(f"{P}/traduction/{nom}.csv", encoding="utf-8"))}
    except FileNotFoundError:
        return {}

def compact(en):
    t = en.replace("\\n", "¶")
    return re.sub(r"\s*\n\s*", " ", t).replace("¶ ", "¶").strip()

def deja():
    """anglais -> français pour tout ce qui est traduit, tous fichiers confondus."""
    m = {}
    for f in glob.glob(P + "/traduction/*.csv"):
        nom = os.path.basename(f)[:-4]
        fr = lire(nom)
        for r in source(nom):
            if r[1] in fr:
                m.setdefault(r[5], fr[r[1]])
    return m

def ecrire(nom, fr):
    ordre = [r[1] for r in source(nom)]
    w = csv.writer(open(f"{P}/traduction/{nom}.csv", "w", encoding="utf-8", newline=""), lineterminator="\n")
    w.writerow(["id", "fr"])
    w.writerows([i, fr[i]] for i in ordre if i in fr)

def corriger(nom, fichier):
    """lignes « id|français » ; appliqué à tous les id de même texte anglais."""
    fr, lignes = lire(nom), source(nom)
    par_id = {r[1]: r[5] for r in lignes}
    for l in open(fichier, encoding="utf-8"):
        if "|" not in l:
            continue
        i, t = l.rstrip("\n").split("|", 1)
        for r in lignes:
            if r[5] == par_id[i]:
                fr[r[1]] = t.replace("¶", "\n\n")
    ecrire(nom, fr)

def suivant(nom, n):
    connu, fr, lignes = deja(), lire(nom), source(nom)
    # recopier d'abord les doublons déjà traduits
    for r in lignes:
        if r[1] not in fr and r[5] in connu:
            fr[r[1]] = connu[r[5]]
    ecrire(nom, fr)
    lot, vus, carte = [], set(), None
    for r in lignes:
        if r[1] in fr or r[5] in vus:
            continue
        vus.add(r[5])
        lot.append(r[5])
        c = r[1].rsplit("-", 1)[0]
        if c != carte and r[1].startswith("map-"):
            print("@" + c[4:])
            carte = c
        print(f"{len(lot)}|{compact(r[5])}")
        if len(lot) == n:
            break
    json.dump({"nom": nom, "en": lot}, open(LOT, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"--- {len(lot)} textes ; restant {len({r[5] for r in lignes if r[1] not in fr})}")

# --- contrôle de largeur (même découpage que le jeu : 216 px, 3 lignes)
def largeurs():
    w = open(P + "/build/tenma/out/font/fontwidth.bin", "rb").read()
    d = {}
    for l in open(P + "/build/tenma/table/tenma_std_en.tbl", encoding="utf-8"):
        k, v = l.rstrip("\n").split("=", 1)
        if len(v) == 1 and 8 <= int(k, 16) < 8 + len(w):
            d[v] = w[int(k, 16) - 8]
    return d

def lignes_occupees(texte, d):
    total = 0
    for para in texte.split("\n\n"):
        x, n = 0, 1
        for mot in re.sub(r" ([?!:;»])", r"~\1", para.replace("\n", " ")).replace("« ", "«~").split():
            m = re.sub(r"\[(string|number)\]", "0000000000", mot)
            m = re.sub(r"\[[^\]]*\]|<[^>]*>", "", m)
            l = sum(d.get(c, d.get(" ", 4)) for c in m.replace("~", " ").replace("«", "{").replace("»", "}"))
            if x and x + d.get(" ", 4) + l > 216:
                x, n = l, n + 1
            else:
                x += l + (d.get(" ", 4) if x else 0)
        total += n
    return total

def importer(fichier):
    lot = json.load(open(LOT, encoding="utf-8"))
    nom, en = lot["nom"], lot["en"]
    rep = {}
    for l in open(fichier, encoding="utf-8"):
        m = re.match(r"(\d+)\|(.*)$", l.rstrip("\n"))
        if m:
            rep[int(m[1])] = m[2].strip()
    d = largeurs()
    ok = set(d) | set(" \n’…«»")
    fr, pb = lire(nom), []
    trad = {}
    for i, e in enumerate(en, 1):
        if i not in rep:
            pb.append(f"{i}: manquant")
            continue
        t = rep[i].replace("¶", "\n\n").replace("§", "\n")
        jetons = lambda s: collections.Counter(x for x in re.findall(r"\[[^\]]*\]|<[^>]*>", s) if x not in ("[br4]", "[space8px]"))
        if jetons(t) != jetons(e):
            pb.append(f"{i}: variables {dict(jetons(e))}")
        absents = set(re.sub(r"\[[^\]]*\]|<[^>]*>|#[A-Z]+[^\n]*", "", t)) - ok
        if absents:
            pb.append(f"{i}: caractères {''.join(absents)}")
        elif "[br4]" not in t and lignes_occupees(t.strip(), d) > max(3, lignes_occupees_en(e, d)):
            pb.append(f"{i}: trop long ({lignes_occupees(t.strip(), d)} lignes)")
        trad[e] = t
    for r in source(nom):
        if r[5] in trad:
            fr[r[1]] = trad[r[5]]
    ecrire(nom, fr)
    # indiquer l'id de chaque texte à reprendre
    ids = {}
    for r in source(nom):
        ids.setdefault(r[5], r[1])
    pb = [x + "  [" + ids.get(en[int(x.split(":")[0]) - 1], "?") + "]" for x in pb]
    print(f"{len(trad)} textes importés dans {nom}.csv")
    print("\n".join(pb) if pb else "contrôles OK")

def lignes_occupees_en(e, d):
    return lignes_occupees(compact(e).replace("¶", "\n\n").strip(), d)

if __name__ == "__main__":
    if sys.argv[1] == "suivant":
        suivant(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "corriger":
        corriger(sys.argv[2], sys.argv[3])
    else:
        importer(sys.argv[2])
