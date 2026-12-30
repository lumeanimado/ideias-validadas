#!/usr/bin/env python3
"""Acha os vídeos fora da curva de um ou mais canais do YouTube.

  python fora_da_curva.py @canal1 @canal2            lê a lista pública (precisa do yt-dlp)
  python fora_da_curva.py lista.csv                  lê um arquivo: canal,titulo,views (do mais novo ao mais velho)
  python fora_da_curva.py lista.json                 idem, em JSON (também aceita a saída -J do yt-dlp)

  --min 3        só mostra quem fez 3x a mediana ou mais (padrão 3)
  --ultimos 90   quantos vídeos ler por canal (padrão 90)
  --pular 3      ignora os N mais novos, que ainda estão ganhando views (padrão 3)
  --json saida   grava os vídeos fora da curva (com --tudo, grava todos)

A nota é: visualizações do vídeo / mediana dos vizinhos (até 10 antes e 10 depois).
Comparar com os vizinhos evita dois enganos: o canal que cresceu e o vídeo velho que teve
anos para juntar visualizações. É mediana, e não média, porque um sucesso só já estraga a média.
A nota mostra QUE o vídeo passou do normal do canal. Ela não prova POR QUE passou.
"""
import csv, json, os, re, shutil, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8")
JANELA, MINIMO = 10, 8          # vizinhos de cada lado; menos de 8 vizinhos = sem nota


def opcao(a, nome, padrao, tipo):
    if nome not in a: return padrao
    i = a.index(nome)
    try: v = tipo(a[i + 1])
    except (IndexError, ValueError): sys.exit(f"{nome} precisa de um valor")
    del a[i:i + 2]
    return v


def do_ytdlp(d):
    canal = d.get("channel") or d.get("title") or "?"
    return [dict(canal=canal, titulo=e.get("title") or "", views=e.get("view_count"),
                 url=e.get("url") or "", duracao=e.get("duration")) for e in d.get("entries") or [] if e]


def baixar(canal, quantos):
    exe = shutil.which("yt-dlp")
    if not exe: sys.exit("Não achei o yt-dlp. Instale, ou passe um arquivo canal,titulo,views.")
    base = canal.rstrip("/")
    if base.startswith("@") or base.startswith("channel/"): base = "https://www.youtube.com/" + base
    if not base.startswith("https://www.youtube.com/"): sys.exit(f"Não entendi o canal: {canal}")
    if not base.endswith("/videos"): base += "/videos"
    # Duas leituras: em inglês vêm os números certos, em português vêm os títulos originais.
    # Na página em português o YouTube escreve "876 mil", e o yt-dlp lê 876. Foi assim que este
    # script já errou uma lista inteira: nunca use os números da leitura em português.
    def ler(lang):
        return subprocess.run([exe, "--encoding", "utf-8", "--flat-playlist", "--playlist-end", str(quantos),
                               "--no-warnings", "--extractor-args", f"youtube:lang={lang}", "-J", "--", base],
                              capture_output=True, timeout=120)
    with ThreadPoolExecutor(2) as ex: num, tit = ex.map(ler, ("en", "pt"))
    if num.returncode: return canal, [], num.stderr.decode("utf8", "ignore").strip()[-200:]
    d = json.loads(num.stdout.decode("utf8"))
    if not tit.returncode:
        nomes = {e["id"]: e.get("title") for e in json.loads(tit.stdout.decode("utf8")).get("entries") or [] if e}
        for e in d.get("entries") or []: e["title"] = nomes.get(e["id"]) or e.get("title")
    return canal, do_ytdlp(d), ""


def numero(v):
    """aceita 5400, '5.400', '5,4 mil', '1,2 mi de visualizações', '12K', '1.2M'"""
    if v is None or isinstance(v, (int, float)): return v
    t = re.sub(r"(\bde\b)?\s*(visualiza\w*|views?)\b", "", str(v).lower().replace("\xa0", " ")).strip()   # "2,7 mi de visualizações"
    if t in ("nenhuma", "sem", "no"): return 0
    for fim, f in (("mil", 1e3), ("mi", 1e6), ("k", 1e3), ("m", 1e6)):
        if t.endswith(fim):
            try: return float(t[:-len(fim)].strip().replace(",", ".")) * f
            except ValueError: return None
    t = t.replace(".", "").replace(",", "").replace(" ", "")
    return float(t) if t.isdigit() else None


def de_arquivo(p):
    if p.lower().endswith(".json"):
        d = json.load(open(p, encoding="utf-8-sig"))
        if isinstance(d, dict) and "entries" in d: return do_ytdlp(d)
        linhas = d.get("videos", []) if isinstance(d, dict) else d
    else:
        with open(p, encoding="utf-8-sig", newline="") as f:
            txt = f.read()
        linhas = list(csv.DictReader(txt.splitlines(), delimiter=";" if txt.split("\n")[0].count(";") else ","))
    pega = lambda l, *n: next((l[k] for k in n if l.get(k) not in (None, "")), None)
    return [dict(canal=pega(l, "canal", "channel") or "?", titulo=pega(l, "titulo", "título", "title") or "",
                 views=numero(pega(l, "views", "visualizacoes", "visualizações")), url=pega(l, "url") or "") for l in linhas]


def ponto(n): return f"{int(n):,}".replace(",", ".")


def dar_nota(videos, pular):
    """videos do mesmo canal, do mais novo ao mais velho"""
    v = [x for x in videos if x.get("views") is not None]
    for i, x in enumerate(v):
        viz = [y["views"] for y in v[max(0, i - JANELA):i] + v[i + 1:i + 1 + JANELA]]
        med = statistics.median(viz) if len(viz) >= MINIMO else 0
        x["normal"], x["vizinhos"] = int(med), len(viz)
        x["nota"] = round(x["views"] / med, 1) if med else None
        x["novo_demais"] = i < pular
    return v


def main():
    a = sys.argv[1:]
    if not a or "-h" in a or "--help" in a: print(__doc__); return
    lo, ult, pular = opcao(a, "--min", 3.0, float), opcao(a, "--ultimos", 90, int), opcao(a, "--pular", 3, int)
    saida = opcao(a, "--json", None, str)
    tudo = "--tudo" in a; a = [x for x in a if x != "--tudo"]
    arqs, canais = [x for x in a if os.path.isfile(x)], [x for x in a if not os.path.isfile(x)]
    todos, falhas = [], []
    for p in arqs: todos += de_arquivo(p)
    sem = [v["titulo"] or "?" for v in todos if v["views"] is None]      # número que não deu para ler: avisa, não some calado
    with ThreadPoolExecutor(4) as ex:
        for c, vs, erro in ex.map(lambda c: baixar(c, ult), canais):
            if vs: todos += vs
            else: falhas.append(f"{c}: {erro or 'nenhum vídeo longo público'}")
    por = {}
    for v in todos: por.setdefault(v["canal"], []).append(v)
    bons, poucos = [], []
    print()
    for c, vs in por.items():
        n = dar_nota(vs, pular)
        if len(n) <= MINIMO: poucos.append(f"{c} ({len(n)})"); continue
        fora = [x for x in n if x["nota"] and x["nota"] >= lo and not x["novo_demais"]]
        bons += fora
        print(f"  {c}: {len(n)} vídeos, normal {ponto(statistics.median(x['views'] for x in n))} views, {len(fora)} fora da curva")
    bons.sort(key=lambda x: -x["nota"])
    print(f"\n  FORA DA CURVA ({lo:g}x ou mais)\n")
    for x in bons[:30]:
        print(f"  {x['nota']:6.1f}x  {ponto(x['views']):>11}  normal {ponto(x['normal']):>9}  {x['canal'][:20]:<20}  {x['titulo']}")
    if not bons: print("  ninguém passou. Traga mais canais ou baixe o --min.")
    if poucos: print(f"\n  sem nota, menos de {MINIMO + 1} vídeos: " + ", ".join(poucos))
    for f in falhas: print("\n  não li " + f)
    if sem: print(f"\n  ficaram de fora {len(sem)} vídeos sem número legível: " + "; ".join(sem[:8]))
    if saida:
        with open(saida, "w", encoding="utf-8") as f: json.dump(todos if tudo else bons, f, ensure_ascii=False, indent=1)


if __name__ == "__main__": main()
