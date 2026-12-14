#!/usr/bin/env python3
"""Extrait la piste 2 d'un dump CloneCD (.img) et la réinjecte avec EDC/ECC recalculés.
  disque.py extraire jeu.img piste2.iso
  disque.py injecter jeu.img piste2.iso sortie.img
"""
import shutil, sys

DEBUT, FIN = 3596, 66568          # piste 2 : secteurs [DEBUT, FIN[
BRUT, UTILE = 2352, 2048

_f = [((i << 1) ^ (0x11D if i & 0x80 else 0)) & 0xFF for i in range(256)]
_b = [0] * 256
for i in range(256):
    _b[i ^ _f[i]] = i
_edc = []
for i in range(256):
    v = i
    for _ in range(8):
        v = (v >> 1) ^ (0xD8018001 if v & 1 else 0)
    _edc.append(v)

def edc(d):
    v = 0
    for c in d:
        v = (v >> 8) ^ _edc[(v ^ c) & 0xFF]
    return v.to_bytes(4, "little")

def ecc(s, majeurs, mineurs, mult, inc, dest):
    taille = majeurs * mineurs
    for maj in range(majeurs):
        i = (maj >> 1) * mult + (maj & 1)
        a = b = 0
        for _ in range(mineurs):
            c = s[12 + i]
            i += inc
            if i >= taille:
                i -= taille
            a = _f[a ^ c]
            b ^= c
        a = _b[_f[a] ^ b]
        s[dest + maj] = a
        s[dest + maj + majeurs] = a ^ b

def refaire(s):
    s[0x810:0x814] = edc(s[:0x810])
    s[0x814:0x81C] = bytes(8)
    ecc(s, 86, 24, 2, 86, 0x81C)
    ecc(s, 52, 43, 86, 88, 0x8C8)

def extraire(img, iso):
    with open(img, "rb") as f, open(iso, "wb") as o:
        for n in range(DEBUT, FIN):
            f.seek(n * BRUT + 16)
            o.write(f.read(UTILE))

def injecter(img, iso, sortie):
    donnees = open(iso, "rb").read()
    assert len(donnees) == (FIN - DEBUT) * UTILE, "taille de piste inattendue"
    shutil.copyfile(img, sortie)
    modifies = 0
    with open(sortie, "r+b") as f:
        for k in range(FIN - DEBUT):
            f.seek((DEBUT + k) * BRUT)
            s = bytearray(f.read(BRUT))
            neuf = donnees[k * UTILE:(k + 1) * UTILE]
            if s[16:16 + UTILE] != neuf:
                s[16:16 + UTILE] = neuf
                refaire(s)
                f.seek((DEBUT + k) * BRUT)
                f.write(s)
                modifies += 1
    print(f"{modifies} secteurs modifiés")

def verifier(img):
    """Contrôle : recalculer l'EDC/ECC d'origine doit redonner les mêmes octets."""
    with open(img, "rb") as f:
        for n in range(DEBUT, FIN, 977):
            f.seek(n * BRUT)
            s = f.read(BRUT)
            t = bytearray(s)
            refaire(t)
            assert bytes(t) == s, f"EDC/ECC différent au secteur {n}"
    print("EDC/ECC conforme")

if __name__ == "__main__":
    {"extraire": extraire, "injecter": injecter, "verifier": verifier}[sys.argv[1]](*sys.argv[2:])
