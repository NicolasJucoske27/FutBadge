import json
from pathlib import Path

import streamlit as st
import torch
from PIL import Image
from torchvision import models, transforms as T

import tema

ICONE = Path("assets/favicon.png")
st.set_page_config(page_title="FutBadge", page_icon=Image.open(ICONE) if ICONE.is_file() else None, layout="centered")
Path("escudos").mkdir(exist_ok=True)


@st.cache_resource
def carregar():
    classes = json.load(open("classes.json", encoding="utf-8"))
    m = models.mobilenet_v3_small()
    m.classifier[-1] = torch.nn.Linear(m.classifier[-1].in_features, len(classes))
    m.load_state_dict(torch.load("modelo.pt", map_location="cpu"))
    return m.eval(), classes


modelo, classes = carregar()
prep = T.Compose([T.Resize((224, 224)), T.ToTensor(),
                  T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
dados = tema.carregar_dados()

estilo = st.empty()
estilo.markdown(st.session_state.get("css") or tema.css_campo(), unsafe_allow_html=True)


def aplicar(css):
    estilo.markdown(css, unsafe_allow_html=True)
    st.session_state["css"] = css


st.markdown(tema.html_topo(), unsafe_allow_html=True)
foto = st.camera_input("Mostre o escudo para a câmera", label_visibility="collapsed")

if not foto:
    aplicar(tema.css_campo())
    st.markdown(tema.html_ajuda(), unsafe_allow_html=True)
    st.stop()

img = Image.open(foto).convert("RGB")
with torch.no_grad():
    probs = torch.softmax(modelo(prep(img).unsqueeze(0)), 1)[0].tolist()
clube, conf, outros = tema.analisar(probs, classes, dados)
info = dados.get(clube, {})

if conf < 0.6:
    aplicar(tema.css_campo())
    st.markdown(tema.html_incerto(conf, outros), unsafe_allow_html=True)
    st.stop()

easter = tema.eh_easter(clube, info)
aplicar(tema.css_clube(*tema.cores_do_clube(clube)))
if easter:
    st.balloons()
st.markdown(
    tema.html_resultado(clube, info, conf, tema.proximo_jogo(info), tema.atualizado_em(), easter,
                        None if easter else outros),
    unsafe_allow_html=True)
