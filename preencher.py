import json
import sys
from datetime import datetime


def ler():
    with open("curiosidades.json", encoding="utf-8") as f:
        return json.load(f)


def salvar(dados):
    with open("curiosidades.json", "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def preencher(dados, clube):
    d = dados[clube]
    print(f"\n--- {d.get('nome', clube)} ---")
    atual = d.get("proximo_jogo")
    if atual:
        print(f"Jogo atual: {atual['jogo']} ({atual['quando']})")
    jogo = input("Próximo jogo (ex.: Arsenal x Chelsea · Premier League · Emirates Stadium). Enter mantém, - apaga: ").strip()
    if jogo == "-":
        d.pop("proximo_jogo", None)
    elif jogo:
        quando = input("Data e hora (ex.: 08/11/2026 16:00): ").strip()
        try:
            d["proximo_jogo"] = {"jogo": jogo,
                                 "quando": datetime.strptime(quando, "%d/%m/%Y %H:%M").isoformat()}
        except ValueError:
            print("Data inválida. Use o formato 08/11/2026 16:00. Esse clube não foi alterado.")


dados = ler()
clubes = [k for k in dados if not k.startswith("_")]

if len(sys.argv) > 1:
    if sys.argv[1] not in clubes:
        sys.exit(f"Clube '{sys.argv[1]}' não existe no curiosidades.json")
    preencher(dados, sys.argv[1])
    salvar(dados)
else:
    for i, k in enumerate(clubes, 1):
        print(f"{i:>2}. {k}")
    while True:
        escolha = input("\nNúmero ou nome da pasta do clube (Enter para sair): ").strip()
        if not escolha:
            break
        clube = clubes[int(escolha) - 1] if escolha.isdigit() and 0 < int(escolha) <= len(clubes) else escolha
        if clube not in clubes:
            print("Clube não encontrado.")
            continue
        preencher(dados, clube)
        salvar(dados)
print("Pronto!")
