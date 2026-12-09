import json
import os
import time

import torch
from PIL import Image
from torch import nn
from torch.utils.data import ConcatDataset, DataLoader
from torchvision import datasets, models, transforms as T

TAM, EPOCAS, AMOSTRAS = 224, 8, 3000
NORM = T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])


def abrir(caminho):
    im = Image.open(caminho).convert("RGBA")
    fundo = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(fundo, im).convert("RGB")


treino_tf = T.Compose([
    T.RandomResizedCrop(TAM, scale=(0.5, 1.0)), T.RandomRotation(25),
    T.RandomPerspective(0.4, p=0.6), T.ColorJitter(0.5, 0.5, 0.5, 0.05),
    T.RandomApply([T.GaussianBlur(7)], p=0.4), T.ToTensor(), NORM])
val_tf = T.Compose([T.Resize((TAM, TAM)), T.ToTensor(), NORM])

treino = datasets.ImageFolder("dataset/train", treino_tf, loader=abrir)
classes = treino.classes
json.dump(classes, open("classes.json", "w", encoding="utf-8"), ensure_ascii=False)

repete = max(1, round(AMOSTRAS / len(treino)))
dl = DataLoader(ConcatDataset([treino] * repete), batch_size=32, shuffle=True)

val = None
if os.path.isdir("dataset/val"):
    val = datasets.ImageFolder("dataset/val", val_tf, loader=abrir)
    assert val.classes == classes, "val precisa ter as mesmas pastas de train"

disp = "cuda" if torch.cuda.is_available() else "cpu"
modelo = models.mobilenet_v3_small(weights="DEFAULT")
modelo.classifier[-1] = nn.Linear(modelo.classifier[-1].in_features, len(classes))
modelo.to(disp)
otim = torch.optim.AdamW(modelo.parameters(), lr=3e-4)
perda = nn.CrossEntropyLoss(label_smoothing=0.1)

print(f"{len(classes)} clubes | {len(treino)} fotos | {len(dl.dataset)} amostras por época | {EPOCAS} épocas")
print("Treino iniciado. Não clique na janela e não aperte Ctrl+C até terminar.\n")

for ep in range(EPOCAS):
    modelo.train()
    inicio = time.time()
    for i, (x, y) in enumerate(dl, 1):
        x, y = x.to(disp), y.to(disp)
        otim.zero_grad()
        perda(modelo(x), y).backward()
        otim.step()
        if i % 5 == 0 or i == len(dl):
            print(f"\r  época {ep + 1}/{EPOCAS}: lote {i}/{len(dl)} ({time.time() - inicio:.0f}s)", end="", flush=True)
    msg = f"\r  época {ep + 1}/{EPOCAS} concluída em {time.time() - inicio:.0f}s"
    if val:
        modelo.eval()
        acertos = 0
        with torch.no_grad():
            for x, y in DataLoader(val, batch_size=32):
                acertos += (modelo(x.to(disp)).argmax(1).cpu() == y).sum().item()
        msg += f" | acurácia nas fotos da webcam: {acertos / len(val):.0%}"
    print(msg + " " * 10)

torch.save(modelo.cpu().state_dict(), "modelo.pt")
print("Salvo: modelo.pt e classes.json")
