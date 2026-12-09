import json

JOGOS = {
    "athletico-pr": ("Mirassol x Athletico-PR · Brasileirão · Estádio Maião, Mirassol", "2026-11-29T18:30:00"),
    "atletico-mg": ("Atlético-MG x Vasco · Brasileirão · Arena MRV, Belo Horizonte", "2026-11-29T19:30:00"),
    "bahia": ("Botafogo x Bahia · Brasileirão · Nilton Santos, Rio de Janeiro", "2026-11-28T21:00:00"),
    "botafogo": ("Botafogo x Bahia · Brasileirão · Nilton Santos, Rio de Janeiro", "2026-11-28T21:00:00"),
    "chapecoense": ("Flamengo x Chapecoense · Brasileirão · Maracanã, Rio de Janeiro", "2026-12-02T21:30:00"),
    "corinthians": ("Corinthians x Grêmio · Brasileirão · Neo Química Arena, São Paulo", "2026-11-29T18:30:00"),
    "coritiba": ("Coritiba x Flamengo · Brasileirão · Couto Pereira, Curitiba", "2026-11-29T16:00:00"),
    "cruzeiro": ("Fluminense x Cruzeiro · Brasileirão · Maracanã, Rio de Janeiro", "2026-11-27T20:00:00"),
    "flamengo": ("Coritiba x Flamengo · Brasileirão · Couto Pereira, Curitiba", "2026-11-29T16:00:00"),
    "fluminense": ("Fluminense x Cruzeiro · Brasileirão · Maracanã, Rio de Janeiro", "2026-11-27T20:00:00"),
    "fortaleza": ("Fortaleza x Criciúma · Série B (playoff de acesso) · Arena Castelão, Fortaleza", "2026-11-28T20:00:00"),
    "gremio": ("Corinthians x Grêmio · Brasileirão · Neo Química Arena, São Paulo", "2026-11-29T18:30:00"),
    "internacional": ("Internacional x Red Bull Bragantino · Brasileirão · Beira-Rio, Porto Alegre", "2026-11-29T18:30:00"),
    "mirassol": ("Mirassol x Athletico-PR · Brasileirão · Estádio Maião, Mirassol", "2026-11-29T18:30:00"),
    "palmeiras": ("Palmeiras x Estudiantes · Final da Libertadores · Estádio Centenário, Montevidéu", "2026-11-28T17:00:00"),
    "remo": ("São Paulo x Remo · Brasileirão · Morumbis, São Paulo", "2026-11-26T20:00:00"),
    "bragantino": ("Internacional x Red Bull Bragantino · Brasileirão · Beira-Rio, Porto Alegre", "2026-11-29T18:30:00"),
    "santos": ("Vitória x Santos · Brasileirão · Barradão, Salvador", "2026-11-29T16:00:00"),
    "sao-paulo": ("São Paulo x Remo · Brasileirão · Morumbis, São Paulo", "2026-11-26T20:00:00"),
    "vasco": ("Atlético-MG x Vasco · Brasileirão · Arena MRV, Belo Horizonte", "2026-11-29T19:30:00"),
    "vitoria": ("Vitória x Santos · Brasileirão · Barradão, Salvador", "2026-11-29T16:00:00"),
    "barcelona": ("Deportivo La Coruña x Barcelona · La Liga · Riazor, A Coruña", "2026-11-29T12:15:00"),
    "real-madrid": ("Real Madrid x Alavés · La Liga · Santiago Bernabéu, Madri", "2026-11-28T17:00:00"),
    "arsenal": ("Arsenal x Manchester City · Premier League · Emirates Stadium, Londres", "2026-11-29T13:30:00"),
    "manchester-city": ("Arsenal x Manchester City · Premier League · Emirates Stadium, Londres", "2026-11-29T13:30:00"),
    "liverpool": ("Everton x Liverpool · Premier League · Hill Dickinson Stadium, Liverpool", "2026-11-29T09:00:00"),
    "manchester-united": ("Manchester United x Brentford · Premier League · Old Trafford, Manchester", "2026-11-28T12:00:00"),
    "chelsea": ("Nottingham Forest x Chelsea · Premier League · City Ground, Nottingham", "2026-11-27T17:00:00"),
    "tottenham": ("Sunderland x Tottenham · Premier League · Stadium of Light, Sunderland", "2026-11-29T11:05:00"),
    "bayern-de-munique": ("Hamburgo x Bayern de Munique · Bundesliga · Volksparkstadion, Hamburgo", "2026-11-28T11:30:00"),
    "borussia-dortmund": ("Borussia Dortmund x Bayer Leverkusen · Bundesliga · Signal Iduna Park, Dortmund", "2026-11-29T15:30:00"),
    "psg": ("PSG x Lorient · Ligue 1 · Parc des Princes, Paris", "2026-11-28T16:45:00"),
    "inter-de-milao": ("Inter x Genoa · Serie A · San Siro, Milão", "2026-11-28T16:45:00"),
    "milan": ("Cagliari x Milan · Serie A · Unipol Domus, Cagliari", "2026-11-30T16:45:00"),
    "juventus": ("Como x Juventus · Serie A · Stadio Sinigaglia, Como", "2026-11-29T16:45:00"),
    "napoli": ("Sassuolo x Napoli · Serie A · Mapei Stadium, Reggio Emilia", "2026-11-29T11:00:00"),
}

with open("curiosidades.json", encoding="utf-8") as f:
    dados = json.load(f)

aplicados = []
ausentes = []
for clube, (jogo, quando) in JOGOS.items():
    if clube in dados:
        dados[clube]["proximo_jogo"] = {"jogo": jogo, "quando": quando}
        aplicados.append(clube)
    else:
        ausentes.append(clube)

with open("curiosidades.json", "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=1)

print(f"{len(aplicados)} clubes atualizados.")
if ausentes:
    print("Não existem no seu curiosidades.json:", ", ".join(ausentes))
