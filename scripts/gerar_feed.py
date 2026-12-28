"""Gera o feed de catálogo da Meta (Facebook/Instagram) a partir de data/produtos.json.

Uso (na raiz do repositório):  python3 scripts/gerar_feed.py
Saída: catalogo-facebook.csv e fotos quadradas em img/feed/*.jpg
"""
import csv, json, os, re, unicodedata
from PIL import Image

SITE = "https://dncscooters.com"
MARCA = "DNC Scooters"


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def foto_quadrada(src, nome):
    os.makedirs("img/feed", exist_ok=True)
    dst = f"img/feed/{nome}.jpg"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    lado = max(w, h)
    bg = Image.new("RGB", (lado, lado), (255, 255, 255))
    bg.paste(im, ((lado - w) // 2, (lado - h) // 2))
    bg.resize((1080, 1080), Image.LANCZOS).save(dst, quality=88)
    return f"{SITE}/{dst}"


def descricao(p):
    partes = [f"{k}: {p[c]}" for k, c in (("Motor", "motor"), ("Autonomia", "autonomia"),
              ("Velocidade", "velocidade"), ("Capacidade", "capacidade")) if p.get(c)]
    txt = p["nome"] + ". " + ". ".join(partes) + "."
    if p.get("outras"):
        txt += " " + p["outras"] + "."
    return txt + " Parcelamos no cartão. Fale com a DNC Scooters pelo WhatsApp."


produtos = json.load(open("data/produtos.json", encoding="utf-8"))["produtos"]
linhas = []
for p in produtos:
    if p.get("ativo") is False or not p.get("avista"):
        continue
    base = slug(p["nome"])
    cores = [c for c in (p.get("cores") or []) if c and c.get("nome")]
    variantes = cores if len(cores) > 1 else [None]
    for c in variantes:
        if c and not c.get("foto"):
            continue  # cor sem foto própria fica fora do feed
        foto = (c or {}).get("foto") or p.get("foto")
        if not foto:
            continue
        vid = base + ("-" + slug(c["nome"]) if c else "")
        linha = {
            "id": vid,
            "title": p["nome"] + (f" - {c['nome']}" if c else ""),
            "description": descricao(p),
            "availability": "in stock",
            "condition": "new",
            "price": f"{float(p.get('precoDe') or p['avista']):.2f} BRL",
            "sale_price": f"{float(p['avista']):.2f} BRL" if float(p.get('precoDe') or 0) > float(p['avista']) else "",
            "link": f"{SITE}/#p-{base}",
            "image_link": foto_quadrada(foto, vid),
            "brand": MARCA,
            "product_type": p.get("categoria", ""),
            "item_group_id": base if c else "",
            "color": c["nome"] if c else "",
        }
        linhas.append(linha)

with open("catalogo-facebook.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)
print(len(linhas), "itens no feed")
