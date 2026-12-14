#!/usr/bin/env python3
"""Joue le jeu sans fenêtre avec le cœur libretro Beetle PCE (aucune touche envoyée au bureau).
  sansfenetre.py jeu.ccd dossier_sortie "commande;commande;..."
  commandes : wN (attendre N s) | run, I, II, up, down, left, right [xN] | shot NOM | save NOM | load NOM
"""
import ctypes as C, os, struct, sys, zlib

JEU, SORTIE, SCRIPT = sys.argv[1], sys.argv[2], sys.argv[3]
COEUR = os.path.expanduser("~/.var/app/org.libretro.RetroArch/config/retroarch/cores/mednafen_pce_libretro.so")
os.makedirs(SORTIE, exist_ok=True)
SYSTEME = C.create_string_buffer(os.path.expanduser("~/Emulation/bios").encode())
SAUVE = C.create_string_buffer(SORTIE.encode())
BOUTONS = {"II": 0, "run": 3, "up": 4, "down": 5, "left": 6, "right": 7, "I": 8}
appuye, image, fmt, vus = set(), [None], [0], {}

ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
LOT = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL = C.CFUNCTYPE(None)
ETAT = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)

def env(cmd, data):
    if cmd == 10:
        fmt[0] = C.cast(data, C.POINTER(C.c_int))[0]
        return True
    if cmd in (9, 31):
        C.cast(data, C.POINTER(C.c_char_p))[0] = C.cast(SYSTEME if cmd == 9 else SAUVE, C.c_char_p)
        return True
    if cmd == 3:
        C.cast(data, C.POINTER(C.c_bool))[0] = True
        return True
    return False

def video(data, w, h, pitch):
    if data:
        image[0] = (C.string_at(data, pitch * h), w, h, pitch)

def etat(port, dev, idx, i):
    vus[(port, dev, i)] = vus.get((port, dev, i), 0) + 1
    return 1 if port == 0 and dev & 0xFF == 1 and i in appuye else 0

cb = [ENV(env), VIDEO(video), AUDIO(lambda g, d: None), LOT(lambda d, n: n), POLL(lambda: None),
      ETAT(etat)]

class Jeu(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]

c = C.CDLL(COEUR)
for nom, f in zip(("environment", "video_refresh", "audio_sample", "audio_sample_batch", "input_poll", "input_state"), cb):
    getattr(c, "retro_set_" + nom)(f)
c.retro_init()
c.retro_load_game.restype = C.c_bool
assert c.retro_load_game(C.byref(Jeu(os.path.abspath(JEU).encode(), None, 0, None))), "chargement impossible"
c.retro_set_controller_port_device(0, 1)
c.retro_serialize_size.restype = C.c_size_t
c.retro_serialize.argtypes = c.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]

def tourner(n):
    for _ in range(n):
        c.retro_run()

def png(nom):
    d, w, h, pitch = image[0]
    lignes = bytearray()
    for y in range(h):
        lignes.append(0)
        l = d[y * pitch:y * pitch + pitch]
        for x in range(w):
            if fmt[0] == 1:
                b, g, r = l[x * 4], l[x * 4 + 1], l[x * 4 + 2]
            else:
                v = l[x * 2] | l[x * 2 + 1] << 8
                if fmt[0] == 2:
                    r, g, b = (v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31
                else:
                    r, g, b = (v >> 10 & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v & 31) * 255 // 31
            lignes += bytes((r, g, b))
    def bloc(t, x):
        return struct.pack(">I", len(x)) + t + x + struct.pack(">I", zlib.crc32(t + x))
    open(f"{SORTIE}/{nom}.png", "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + bloc(b"IDAT", zlib.compress(bytes(lignes))) + bloc(b"IEND", b""))

for cmd in filter(None, (x.strip() for x in SCRIPT.split(";"))):
    mot, _, arg = cmd.partition(" ")
    if mot == "shot":
        png(arg)
    elif mot == "save":
        n = c.retro_serialize_size()
        tampon = C.create_string_buffer(n)
        assert c.retro_serialize(tampon, n)
        open(f"{SORTIE}/{arg}.etat", "wb").write(tampon.raw)
    elif mot == "load":
        brut = open(f"{SORTIE}/{arg}.etat", "rb").read()
        tourner(1)
        assert c.retro_unserialize(brut, len(brut))
    elif mot[0] == "w" and mot[1:].isdigit():
        tourner(int(mot[1:]) * 60)
    else:
        for _ in range(int(arg[1:]) if arg else 1):
            appuye.add(BOUTONS[mot])
            tourner(6)
            appuye.clear()
            tourner(24)
if os.environ.get('DIAG'):
    print('format', fmt[0], 'lectures', vus)
c.retro_unload_game()
c.retro_deinit()
