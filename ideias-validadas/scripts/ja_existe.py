#!/usr/bin/env python3
"""Confere se um título já existe no YouTube, antes de você gravar.

  python ja_existe.py "Assim que seu pão murchar, corrija essas 5 coisas" ["outro título" ...]

Mostra os vídeos com o título mais parecido e quantas visualizações eles têm.
Parecido demais (70 ou mais) = você entra na fila de um vídeo que já existe, a não ser que o assunto seja outro.
A busca vê só os primeiros resultados: "não achei" quer dizer "não achei ali", não "não existe".
"""
import json, re, shutil, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8")


def limpo(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).split()


def parecido(a, b):
    """junta a ordem das palavras e quantas são iguais, de 0 a 100"""
    a, b = limpo(a), limpo(b)
    if not a or not b: return 0
    igual = 2 * len(set(a) & set(b)) / (len(set(a)) + len(set(b)))
    return round(100 * (igual + SequenceMatcher(None, a, b).ratio()) / 2)


def buscar(titulo, lang):
    r = subprocess.run([shutil.which("yt-dlp"), "--encoding", "utf-8", "--flat-playlist", "--no-warnings", "--extractor-args",
                        f"youtube:lang={lang}", "-J", "--", "ytsearch15:" + titulo], capture_output=True, timeout=90)
    return [] if r.returncode else [e for e in json.loads(r.stdout.decode("utf8")).get("entries") or [] if e]


def um(titulo):
    with ThreadPoolExecutor(2) as ex: pt, en = ex.map(lambda l: buscar(titulo, l), ("pt", "en"))
    # números da leitura em inglês: em português "876 mil" vira 876
    views = {e["id"]: e.get("view_count") for e in en}
    achados = [(parecido(titulo, e.get("title") or ""), views.get(e["id"]), e.get("channel") or "?", e.get("title") or "") for e in pt]
    return titulo, sorted(achados, key=lambda x: -x[0])[:3], bool(pt)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit()
    if not shutil.which("yt-dlp"): sys.exit("Não achei o yt-dlp. Sem ele, pesquise o título no YouTube e me mande o print.")
    with ThreadPoolExecutor(3) as ex:
        for titulo, tres, leu in ex.map(um, sys.argv[1:]):
            topo = tres[0][0] if tres else 0
            veredito = "NÃO LI A BUSCA" if not leu else "JÁ EXISTE um quase igual: só siga se o seu assunto for outro" if topo >= 70 else "parecido, compare" if topo >= 50 else "livre nos primeiros resultados"
            print(f"\n  {titulo}\n  -> {veredito}")
            for n, v, c, t in tres: print(f"     {n:3d}  {'?' if v is None else f'{int(v):,}'.replace(',', '.'):>11}  {c[:22]:<22}  {t}")
