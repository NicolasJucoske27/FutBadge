import base64
import html
import io
import json
import sys
import webbrowser
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image

import tema

LIMITE = 0.6

CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; background: #eef3ee; color: #1a1a1a; margin: 0; }
header { background: #111; color: #fff; padding: 24px 40px; border-bottom: 6px solid #F39322; }
header img { height: 56px; display: block; margin-bottom: 10px; }
header h1 { margin: 0; font-size: 1.8rem; }
header p { margin: 6px 0 0; opacity: .9; }
main { max-width: 980px; margin: 0 auto; padding: 24px; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 24px; }
.card { background: #fff; border-radius: 6px; padding: 16px; border: 1px solid #dfe3e8; text-align: center; }
.card b { display: block; font-size: 2.2rem; color: #111; }
h2 { border-left: 8px solid #F39322; padding-left: 10px; margin-top: 32px; }
table { width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #dfe3e8; }
th, td { padding: 9px 12px; text-align: left; border-bottom: 1px solid #e6e6e6; }
th { background: #111; color: #fff; }
.barra { background: #e3e3e3; border-radius: 8px; height: 14px; width: 160px; display: inline-block; vertical-align: middle; overflow: hidden; }
.barra i { display: block; height: 100%; }
.galeria { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 12px; }
.foto { background: #fff; border-radius: 12px; padding: 8px; font-size: .85rem; box-shadow: 0 3px 10px rgba(0,0,0,.1); }
.foto img { width: 100%; border-radius: 8px; }
.nota { background: #fff8d6; border-left: 6px solid #ffb300; padding: 12px 16px; border-radius: 10px; margin: 16px 0; }
"""


def abrir(caminho):
    im = Image.open(caminho).convert("RGBA")
    fundo = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(fundo, im).convert("RGB")


def avaliar():
    import torch
    from torch import nn
    from torch.utils.data import DataLoader
    from torchvision import datasets, models, transforms as T

    classes = json.load(open("classes.json", encoding="utf-8"))
    modelo = models.mobilenet_v3_small()
    modelo.classifier[-1] = nn.Linear(modelo.classifier[-1].in_features, len(classes))
    modelo.load_state_dict(torch.load("modelo.pt", map_location="cpu"))
    modelo.eval()
    prep = T.Compose([T.Resize((224, 224)), T.ToTensor(),
                      T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
    val = datasets.ImageFolder("dataset/val", prep, loader=abrir)
    resultados = []
    indice = 0
    with torch.no_grad():
        for x, y in DataLoader(val, batch_size=32):
            conf, pred = torch.softmax(modelo(x), 1).max(1)
            for j in range(len(y)):
                caminho = val.samples[indice][0]
                indice += 1
                resultados.append({"arquivo": caminho, "real": val.classes[y[j].item()],
                                   "previsto": classes[pred[j].item()], "conf": conf[j].item()})
    return resultados


def cor_barra(p):
    return "#2E9E4F" if p >= 0.9 else "#E0A800" if p >= 0.7 else "#D64545"


def miniatura(caminho):
    try:
        im = abrir(caminho)
    except Exception:
        return ""
    im.thumbnail((150, 150))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def montar_html(resultados, dados, todos=False):
    def secreto(c):
        return tema.oculto_na_gaveta(c, dados.get(c, {}))

    def nome(c):
        if secreto(c) and not todos:
            return "outro clube"
        return tema.nome_do_clube(c, dados)

    e = html.escape
    publicos = [r for r in resultados if todos or not secreto(r["real"])]
    secretos = [r for r in resultados if not todos and secreto(r["real"])]
    total = len(publicos)
    acertos = sum(r["real"] == r["previsto"] for r in publicos)
    confiantes = sum(r["real"] == r["previsto"] and r["conf"] >= LIMITE for r in publicos)
    incertas = sum(r["conf"] < LIMITE for r in publicos)
    geral = acertos / total if total else 0

    por_clube = defaultdict(list)
    for r in publicos:
        por_clube[r["real"]].append(r)
    linhas = []
    for c, itens in por_clube.items():
        ok = sum(r["real"] == r["previsto"] for r in itens)
        erros = Counter(nome(r["previsto"]) for r in itens if r["real"] != r["previsto"])
        linhas.append((ok / len(itens), nome(c), len(itens), ok, erros.most_common(1)[0][0] if erros else "—"))
    linhas.sort(key=lambda t: (t[0], t[1]))
    tabela = "".join(
        f"<tr><td>{e(n)}</td><td>{t}</td><td>{ok}</td>"
        f"<td><span class='barra'><i style='width:{p * 100:.0f}%;background:{cor_barra(p)}'></i></span> <b>{p:.0%}</b></td>"
        f"<td>{e(conf)}</td></tr>"
        for p, n, t, ok, conf in linhas)

    pares = Counter((nome(r["real"]), nome(r["previsto"])) for r in publicos if r["real"] != r["previsto"])
    confusoes = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{q}</td></tr>" for (a, b), q in pares.most_common(10))
    confusoes = confusoes or "<tr><td colspan='3'>Nenhum erro encontrado.</td></tr>"

    erradas = sorted((r for r in publicos if r["real"] != r["previsto"]), key=lambda r: -r["conf"])[:24]
    galeria = "".join(
        f"<div class='foto'><img src='{miniatura(r['arquivo'])}'><br>Real: <b>{e(nome(r['real']))}</b><br>"
        f"IA disse: <b>{e(nome(r['previsto']))}</b> ({r['conf']:.0%})</div>"
        for r in erradas) or "<p>Nenhuma foto errada.</p>"

    nota_secreta = ""
    if secretos:
        s_ok = sum(r["real"] == r["previsto"] for r in secretos)
        nota_secreta = (f"<div class='nota'>Também foram avaliadas {len(secretos)} fotos de clubes secretos, "
                        f"com {s_ok / len(secretos):.0%} de acerto. Os nomes ficam ocultos.</div>")

    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    logo = tema.asset_uri("logo.png")
    marca = f"<img src='{logo}' alt='FutBadge'>" if logo else ""
    fav = tema.asset_uri("favicon.png")
    icone_html = f"<link rel='icon' href='{fav}'>" if fav else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>FutBadge · Relatório</title>{icone_html}<style>{CSS}</style></head>
<body><header>{marca}<h1>Relatório do detector de escudos</h1><p>Gerado em {agora} · fotos de validação (que a IA nunca viu no treino)</p></header>
<main>
<div class="cards">
<div class="card"><b>{geral:.1%}</b>Acurácia geral</div>
<div class="card"><b>{total}</b>Fotos avaliadas</div>
<div class="card"><b>{len(por_clube)}</b>Clubes avaliados</div>
<div class="card"><b>{confiantes / total if total else 0:.1%}</b>Acertos com confiança de 60% ou mais</div>
<div class="card"><b>{incertas}</b>Fotos em que o app diria “não tenho certeza”</div>
</div>
{nota_secreta}
<h2>Acurácia por clube</h2>
<p>Ordenado do clube mais difícil para o mais fácil. Verde: 90% ou mais. Amarelo: de 70% a 89%. Vermelho: abaixo de 70%.</p>
<table><tr><th>Clube</th><th>Fotos</th><th>Acertos</th><th>Acurácia</th><th>Mais confundido com</th></tr>{tabela}</table>
<h2>Confusões mais comuns</h2>
<table><tr><th>Escudo real</th><th>A IA achou que era</th><th>Vezes</th></tr>{confusoes}</table>
<h2>Fotos que a IA errou</h2>
<p>As 24 com maior confiança errada primeiro.</p>
<div class="galeria">{galeria}</div>
<h2>Como ler este relatório</h2>
<div class="nota"><b>Acurácia</b> é a porcentagem de fotos de validação em que a IA acertou o clube. Essas fotos não foram usadas no treino, então medem se ela aprendeu de verdade ou só decorou.
<b>Confiança</b> é a nota que a IA dá à própria resposta. Abaixo de 60%, o app prefere dizer que não tem certeza.</div>
</main></body></html>"""


def main():
    todos = "--todos" in sys.argv
    if not Path("dataset/val").is_dir():
        sys.exit("Não achei a pasta dataset/val. O relatório precisa das fotos de validação.")
    if not Path("modelo.pt").is_file():
        sys.exit("Não achei o modelo.pt. Rode primeiro: python treinar.py")
    print("Avaliando as fotos de validação, aguarde...")
    resultados = avaliar()
    Path("relatorio.html").write_text(montar_html(resultados, tema.carregar_dados(), todos), encoding="utf-8")
    print("Relatório salvo em relatorio.html")
    webbrowser.open(Path("relatorio.html").resolve().as_uri())


if __name__ == "__main__":
    main()
