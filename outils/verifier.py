#!/usr/bin/env python3
"""Signale les caractères des traductions absents de la police du jeu."""
import csv, glob, os, re, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = set(" \n’…«»") | set("éèêëàâçîïôùûœÉÈÊÀÇ")
for l in open(P + "/outils/tenmatools/tenma/table/tenma_std_en.tbl", encoding="utf-8"):
    v = l.rstrip("\n").split("=", 1)[1]
    if len(v) == 1:
        ok.add(v)
erreurs = 0
for f in sorted(glob.glob(P + "/traduction/*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        texte = re.sub(r"\[[^\]]*\]|<[^>]*>|#[A-Z]+[^\n]*", "", r["fr"])
        absents = set(texte) - ok
        if absents:
            erreurs += 1
            print(f"{os.path.basename(f)} {r['id']} : {''.join(sorted(absents))}")
sys.exit(1 if erreurs else 0)
