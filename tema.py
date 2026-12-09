import base64
import html
import io
import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image

SECRETOS = {"golden", "golden-wings", "genesis", "omega", "2-min"}
EXTENSOES = {".png", ".jpg", ".jpeg", ".webp", ".svg"}

CORES = {
    "athletico-pr": ("#C8102E", "#111111"),
    "atletico-mg": ("#111111", "#333333"),
    "bahia": ("#0A3A9C", "#082D79"),
    "botafogo": ("#111111", "#333333"),
    "chapecoense": ("#0B8F4D", "#064E26"),
    "corinthians": ("#111111", "#333333"),
    "coritiba": ("#0B7A4B", "#053B23"),
    "cruzeiro": ("#0B3D91", "#051D48"),
    "flamengo": ("#C8102E", "#29050B"),
    "fluminense": ("#7A0026", "#00843D"),
    "fortaleza": ("#0B3C91", "#09285F"),
    "gremio": ("#0D80BF", "#064060"),
    "internacional": ("#E5050F", "#720207"),
    "mirassol": ("#F2C300", "#969901"),
    "palmeiras": ("#006437", "#00321B"),
    "remo": ("#0A2A5E", "#051530"),
    "bragantino": ("#D91E2A", "#A3161F"),
    "santos": ("#111111", "#333333"),
    "sao-paulo": ("#E30613", "#710309"),
    "vasco": ("#111111", "#333333"),
    "vitoria": ("#D4111E", "#6A080F"),
    "barcelona": ("#004D98", "#A50044"),
    "real-madrid": ("#0B2A5B", "#C4C2BE"),
    "arsenal": ("#EF0107", "#AF0207"),
    "liverpool": ("#C8102E", "#5E0715"),
    "manchester-city": ("#6CABDD", "#1C2C5B"),
    "manchester-united": ("#DA291C", "#6D140E"),
    "bayern-de-munique": ("#DC052D", "#AA0422"),
    "borussia-dortmund": ("#FDE100", "#7E7000"),
    "psg": ("#004170", "#01233B"),
    "inter-de-milao": ("#0068A8", "#003454"),
    "milan": ("#E30613", "#710309"),
    "juventus": ("#111111", "#333333"),
    "napoli": ("#12A0D7", "#003C82"),
    "chelsea": ("#034694", "#012855"),
    "tottenham": ("#132257", "#09102B"),
    "2-min": ("#5B21B6", "#2D105B"),
    "golden": ("#0B0B0B", "#D4AF37"),
    "golden-wings": ("#0B0B0B", "#D4AF37"),
    "omega": ("#141414", "#3F3F46"),
    "genesis": ("#141414", "#3F3F46"),
}
PADRAO = ("#1E7B34", "#0F3D1A")


def carregar_dados(arquivo="curiosidades.json"):
    with open(arquivo, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


def atualizado_em(arquivo="curiosidades.json"):
    with open(arquivo, encoding="utf-8") as f:
        return json.load(f).get("_atualizado_em", "")


def proximo_jogo(info):
    candidatos = list(info.get("proximos_jogos") or [])
    if info.get("proximo_jogo"):
        candidatos.append(info["proximo_jogo"])
    agora = datetime.now()
    futuros = []
    for j in candidatos:
        try:
            quando = datetime.fromisoformat(j["quando"])
            texto = f"{j['jogo']} · {quando:%d/%m/%Y às %H:%M}"
        except (TypeError, KeyError, ValueError):
            continue
        if quando > agora:
            futuros.append((quando, texto))
    return min(futuros)[1] if futuros else None


@lru_cache(maxsize=8)
def asset_uri(nome):
    caminho = Path("assets") / nome
    if not caminho.is_file():
        return None
    return "data:image/png;base64," + base64.b64encode(caminho.read_bytes()).decode()


def eh_easter(clube, info):
    return clube in SECRETOS or bool(info.get("easter_egg"))


def oculto_na_gaveta(clube, info):
    return eh_easter(clube, info) or bool(info.get("oculto")) or bool(info.get("sem_api"))


def nome_do_clube(clube, dados):
    return dados.get(clube, {}).get("nome") or clube.replace("-", " ").title()


def cores_do_clube(clube):
    c = CORES.get(clube, PADRAO)
    return c[0], c[1], (c[2] if len(c) > 2 else escurecer(c[0], 0.5))


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(v))) for v in rgb)


def escurecer(h, fator):
    return rgb_hex(tuple(v * fator for v in hex_rgb(h)))


def rgba(h, alfa):
    r, g, b = hex_rgb(h)
    return f"rgba({r},{g},{b},{alfa})"


def luminancia(h):
    r, g, b = hex_rgb(h)
    return (0.299 * r + 0.587 * b + 0.114 * b) / 255


def texto_sobre(h):
    return "#111111" if luminancia(h) > 0.6 else "#FFFFFF"


def analisar(probs, classes, dados):
    ordem = sorted(range(len(classes)), key=lambda i: probs[i], reverse=True)
    melhor = ordem[0]
    visiveis = [i for i in ordem if not oculto_na_gaveta(classes[i], dados.get(classes[i], {}))]
    outros = [(nome_do_clube(classes[i], dados), probs[i]) for i in visiveis[:3]]
    return classes[melhor], probs[melhor], outros


def _data_uri(caminho):
    if caminho.suffix.lower() == ".svg":
        return "data:image/svg+xml;base64," + base64.b64encode(caminho.read_bytes()).decode()
    im = Image.open(caminho)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        formato, mime = "PNG", "image/png"
    else:
        im = im.convert("RGB")
        formato, mime = "JPEG", "image/jpeg"
    im.thumbnail((360, 360))
    buf = io.BytesIO()
    im.save(buf, formato)
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def imagem_escudo(clube):
    candidatos = [Path("escudos") / f"{clube}{ext}" for ext in sorted(EXTENSOES)]
    candidatos += [Path("dataset/train") / clube / n for n in ("api_logo.png", "logo.png")]
    for c in candidatos:
        if c.is_file():
            try:
                return _data_uri(c)
            except Exception:
                continue
    return None


ICONES = {
    "calendario": "<rect x='3' y='4' width='18' height='18' rx='2'/><line x1='16' y1='2' x2='16' y2='6'/><line x1='8' y1='2' x2='8' y2='6'/><line x1='3' y1='10' x2='21' y2='10'/>",
    "livro": "<path d='M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z'/><path d='M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z'/>",
    "taca": "<path d='M8 21h8'/><path d='M12 17v4'/><path d='M7 4h10v5a5 5 0 0 1-10 0z'/><path d='M17 5h3v2a3 3 0 0 1-3 3'/><path d='M7 5H4v2a3 3 0 0 0 3 3'/>",
    "estrela": "<polygon points='12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2'/>",
    "jogadores": "<path d='M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2'/><circle cx='9' cy='7' r='4'/><path d='M23 21v-2a4 4 0 0 0-3-3.87'/><path d='M16 3.13a4 4 0 0 1 0 7.75'/>",
    "lupa": "<circle cx='11' cy='11' r='8'/><line x1='21' y1='21' x2='16.65' y2='16.65'/>",
}


def icone(nome):
    return f"<svg class='ic' viewBox='0 0 24 24'>{ICONES[nome]}</svg>"


def _compacta(css):
    return "".join(linha.strip() for linha in css.strip().splitlines())


COMUM = """
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&family=Archivo+Black&display=swap');
.stApp { font-family: 'Archivo','Segoe UI',Arial,sans-serif; color: #fff; }
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer { display: none !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
.block-container { max-width: 860px !important; padding-top: 1.4rem !important; position: relative; z-index: 1; }
.marca { text-align: center; margin: 0 0 18px; }
.marca img { width: 100%; max-width: 520px; height: auto; }
.marca .nome-marca { font-family: 'Archivo Black','Arial Black',sans-serif; font-size: 2.4rem; letter-spacing: .04em; }
.marca p { margin: 10px 0 0; color: rgba(255,255,255,.9); font-size: 1.02rem; }
[data-testid="stCameraInput"] { background: rgba(0,0,0,.3); border: 1px solid rgba(255,255,255,.5); border-radius: 8px; padding: 12px; }
.passos { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 18px 0; }
.passo { border-top: 3px solid #F39322; padding-top: 10px; color: #fff; font-size: .98rem; line-height: 1.35; }
.passo b { display: block; font-family: 'Archivo Black','Arial Black',sans-serif; font-size: 1.5rem; color: #F39322; }
.aviso { background: #fff; color: #1a1a1a; border-left: 6px solid #F39322; border-radius: 6px; padding: 14px 18px; margin: 14px 0; font-size: 1.05rem; }
.hero { display: flex; gap: 24px; align-items: center; color: var(--txt); background: rgba(0, 0, 0, 0.45); padding: 20px 24px; border-radius: 10px; border-bottom: 4px solid var(--c2); margin-bottom: 20px; }
.escudo { flex: 0 0 140px; width: 140px; height: 140px; border-radius: 10px; background: #fff; display: flex; align-items: center; justify-content: center; border: 3px solid var(--c2); }
.escudo img { width: 82%; height: 82%; object-fit: contain; }
.escudo.sem span { font-family: 'Archivo Black','Arial Black',sans-serif; font-size: 2.6rem; color: #9a9a9a; }
.kicker { text-transform: uppercase; letter-spacing: .18em; font-size: .78rem; font-weight: 800; opacity: .8; }
.nome { font-family: 'Archivo Black','Arial Black',sans-serif; font-size: 2.7rem; line-height: 1.05; text-transform: uppercase; margin: 4px 0 8px; }
.meta { font-size: 1rem; }
.meta span + span { margin-left: 14px; padding-left: 14px; border-left: 1px solid currentColor; }
.segredo { background: var(--c2); color: var(--txt2); font-weight: 800; text-align: center; border-radius: 6px; padding: 14px; margin-bottom: 18px; font-size: 1.15rem; }
.grade { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-bottom: 16px; }
.cartao { background: #fff; color: #1a1a1a; border-radius: 6px; border-left: 6px solid var(--aba); padding: 14px 18px 16px; margin-bottom: 16px; }
.grade .cartao { margin-bottom: 0; }
.ct { display: flex; align-items: center; text-transform: uppercase; letter-spacing: .1em; font-size: .85rem; font-weight: 800; color: var(--acc); margin-bottom: 8px; }
.ic { width: 20px; height: 20px; stroke: currentColor; fill: none; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; margin-right: 8px; flex: 0 0 auto; }
.cartao p { margin: 0; font-size: 1.05rem; line-height: 1.5; color: #1a1a1a; }
.jogo span { color: #555; font-size: .98rem; }
.lista { list-style: none; margin: 0; padding: 0; }
.lista li { padding: 7px 0 7px 18px; border-bottom: 1px solid #e6e6e6; position: relative; font-size: 1.02rem; color: #1a1a1a; }
.lista li:last-child { border-bottom: 0; }
.lista li::before { content: ''; position: absolute; left: 0; top: 14px; width: 8px; height: 8px; background: var(--aba); }
.gaveta { background: #fff; color: #1a1a1a; border-radius: 6px; padding: 12px 18px; margin: 16px 0; }
.gaveta summary { cursor: pointer; list-style: none; display: flex; align-items: center; font-weight: 800; text-transform: uppercase; letter-spacing: .1em; font-size: .85rem; color: var(--acc); }
.gaveta summary::-webkit-details-marker { display: none; }
.gaveta summary::after { content: '+'; margin-left: auto; font-size: 1.2rem; }
.gaveta[open] summary::after { content: '-'; }
.barra { display: flex; align-items: center; gap: 10px; margin-top: 10px; font-size: .98rem; }
.barra span { flex: 0 0 160px; }
.barra .trilho { flex: 1; height: 8px; background: #e3e3e3; border-radius: 4px; overflow: hidden; }
.barra .trilho i { display: block; height: 100%; background: var(--aba); }
.barra b { flex: 0 0 48px; text-align: right; }
.rodape { text-align: center; color: rgba(255,255,255,.8); font-size: .85rem; margin: 10px 0 24px; }
"""

ESTILO_CAMPO = """
:root { --c1: #1D6B34; --c2: #F39322; --txt: #ffffff; --txt2: #111111; --acc: #1D6B34; --aba: #F39322; }
.stApp { background: repeating-linear-gradient(0deg, #1F7436 0 80px, #1C6A32 80px 160px) !important; background-attachment: fixed !important; }
.stApp::before { content: ''; position: fixed; inset: 14px; border: 2px solid rgba(255,255,255,.4); pointer-events: none; z-index: 0; }
"""

ESTILO_CLUBE = """
:root { --c1: __C1__; --c2: __C2__; --txt: __TXT__; --txt2: __TXT2__; --acc: __ACC__; --aba: __ABA__; }
.stApp { background: linear-gradient(180deg, rgba(0,0,0,0.15) 0%, rgba(0,0,0,0.55) 100%), repeating-linear-gradient(90deg, __C1__ 0 60px, __C2__ 60px 120px) !important; background-attachment: fixed !important; }
.marca { text-align: left; }
.marca img { max-width: 240px; }
.marca p { display: none; }
"""


def css_campo():
    return "<style>" + _compacta(COMUM) + _compacta(ESTILO_CAMPO) + "</style>"


def css_clube(c1, c2, c3=None):
    c3 = c3 or escurecer(c1, 0.5)
    lum = luminancia(c1)
    valores = {
        "__C1__": c1,
        "__C2__": c2,
        "__C3__": c3,
        "__TXT__": texto_sobre(c1),
        "__TXT2__": texto_sobre(c2),
        "__ACC__": c1 if lum < 0.55 else escurecer(c1, 0.5),
        "__ABA__": c2 if luminancia(c2) < 0.8 else c1,
    }
    css = ESTILO_CLUBE
    for chave, valor in valores.items():
        css = css.replace(chave, valor)
    return "<style>" + _compacta(COMUM) + _compacta(css) + "</style>"


def _e(texto):
    return html.escape(str(texto))


def _lista(itens):
    return "<ul class='lista'>" + "".join(f"<li>{_e(i)}</li>" for i in itens) + "</ul>"


def _cartao(titulo, nome_icone, corpo):
    return f"<div class='cartao'><div class='ct'>{icone(nome_icone)}{titulo}</div>{corpo}</div>"


def _jogo(texto):
    partes = texto.split(" · ")
    resto = f"<br><span>{_e(' · '.join(partes[1:]))}</span>" if len(partes) > 1 else ""
    return f"<p class='jogo'><b>{_e(partes[0])}</b>{resto}</p>"


def gaveta(outros):
    if not outros:
        return ""
    linhas = "".join(
        f"<div class='barra'><span>{_e(n)}</span><div class='trilho'><i style='width:{p * 100:.0f}%'></i></div><b>{p * 100:.0f}%</b></div>"
        for n, p in outros)
    return f"<details class='gaveta'><summary>{icone('lupa')}Outras possibilidades</summary>{linhas}</details>"


def html_topo():
    logo = asset_uri("logo.png")
    marca = f"<img src='{logo}' alt='FutBadge'>" if logo else "<div class='nome-marca'>FUTBADGE</div>"
    return f"<div class='marca'>{marca}<p>Mostre o escudo de um time para a câmera e descubra a história dele.</p></div>"


def html_ajuda():
    return ("<div class='passos'>"
            "<div class='passo'><b>01</b>Segure o escudo bem perto da câmera</div>"
            "<div class='passo'><b>02</b>Clique no botão para tirar a foto</div>"
            "<div class='passo'><b>03</b>Veja o clube, os títulos e o próximo jogo</div></div>")


def html_incerto(conf, outros):
    return (f"<div class='aviso'><b>Não tenho certeza</b> ({conf * 100:.0f}% de confiança). "
            "Aproxime o escudo da câmera, deixe ele bem grande na imagem e tente de novo.</div>" + gaveta(outros))


def html_resultado(clube, info, conf, jogo, atualizado="", easter=False, outros=None):
    nome = info.get("nome") or clube.replace("-", " ").title()
    src = imagem_escudo(clube)
    if src:
        escudo = f"<div class='escudo'><img src='{src}'></div>"
    else:
        iniciais = "".join(p[0] for p in nome.split()[:2]).upper()
        escudo = f"<div class='escudo sem'><span>{_e(iniciais)}</span></div>"
    meta = []
    if info.get("fundacao"):
        meta.append(f"<span>Fundado em {_e(info['fundacao'])}</span>")
    meta.append(f"<span>{conf * 100:.0f}% de confiança</span>")
    kicker = "Easter egg encontrado" if easter else "Clube identificado"
    partes = [f"<div class='hero'>{escudo}<div><div class='kicker'>{kicker}</div>"
              f"<div class='nome'>{_e(nome)}</div><div class='meta'>{''.join(meta)}</div></div></div>"]
    if easter and info.get("mensagem_secreta"):
        partes.append(f"<div class='segredo'>{_e(info['mensagem_secreta'])}</div>")
    topo = []
    if info.get("como_foi_fundado"):
        topo.append(_cartao("Como nasceu", "livro", f"<p>{_e(info['como_foi_fundado'])}</p>"))
    if jogo:
        topo.append(_cartao("Próximo jogo", "calendario", _jogo(jogo)))
    if topo:
        partes.append("<div class='grade'>" + "".join(topo) + "</div>")
    if info.get("titulos"):
        partes.append(_cartao("Principais títulos", "taca", _lista(info["titulos"])))
    meio = []
    if info.get("idolos"):
        meio.append(_cartao("Ídolos", "estrela", _lista(info["idolos"])))
    if info.get("jogadores_destaque"):
        meio.append(_cartao("Principais jogadores", "jogadores", _lista(info["jogadores_destaque"])))
    if meio:
        partes.append("<div class='grade'>" + "".join(meio) + "</div>")
    partes.append(gaveta(outros))
    if atualizado and info.get("jogadores_destaque"):
        partes.append(f"<div class='rodape'>Jogadores conferidos em {_e(atualizado)}. Elencos mudam durante a temporada.</div>")
    return "".join(partes)
