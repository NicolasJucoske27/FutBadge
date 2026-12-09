import json
import re
import sys
import unicodedata


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def lista(pergunta):
    bruto = input(pergunta).strip()
    return [x.strip() for x in bruto.split(";") if x.strip()]


def sim(pergunta):
    return input(pergunta).strip().lower() == "s"


with open("curiosidades.json", encoding="utf-8") as f:
    dados = json.load(f)

nome = input("Nome que vai aparecer na tela (ex.: Nossa Turma): ").strip()
pasta = slug(nome)
if not sim(f"A pasta vai se chamar '{pasta}'. Pode ser? (s/n): "):
    pasta = slug(input("Digite o nome da pasta (sem acento e sem espaço): "))
if not pasta or pasta in dados:
    sys.exit(f"Nome de pasta inválido ou já existe: '{pasta}'. Rode de novo com outro nome.")

easter = sim("Esse é o easter egg? (s/n): ")
clube = {"nome": nome}
clube["fundacao"] = input("Data de fundação (ex.: 10/02/2026): ").strip()
clube["como_foi_fundado"] = input("Como nasceu: ").strip()
clube["titulos"] = lista("Títulos, separados por ponto e vírgula (;): ")
clube["idolos"] = lista("Ídolos, separados por ponto e vírgula (;): ")
clube["jogadores_destaque"] = lista("Principais jogadores, separados por ponto e vírgula (;): ")

if easter:
    clube["easter_egg"] = True
    clube["oculto"] = True
    clube["mensagem_secreta"] = input("Mensagem secreta que aparece ao reconhecer: ").strip()
elif sim("Esconder esse clube na gaveta de outras possibilidades? (s/n): "):
    clube["oculto"] = True

dados[pasta] = clube
with open("curiosidades.json", "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=1)

print(f"\nSalvo! Pasta do clube: {pasta}")
print("Próximos passos:")
print(f"  python capturar.py {pasta} train")
print(f"  python capturar.py {pasta} val")
print("  python treinar.py")
print(f"Salve uma imagem normal do escudo em: escudos/{pasta}.png")
print("Para escolher as cores da página, adicione o clube na lista CORES do tema.py")
