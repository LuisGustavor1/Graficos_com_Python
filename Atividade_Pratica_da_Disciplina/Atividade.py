# PROJETO - VISUALIZAÇÃO DA INFORMAÇÃO
# Dataset: Steam Games

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import plotly.express as px

# CARREGAMENTO DOS DADOS
dados = pd.read_csv("games.csv", index_col=False)

# Tratamento inicial de datas e criação da coluna Ano
dados["Release date"] = pd.to_datetime(dados["Release date"], errors="coerce")
dados["Ano"] = dados["Release date"].dt.year



# GRÁFICO 1: ANÁLISE TEMPORAL (LANÇAMENTOS vs PREÇO MÉDIO)

# Filtro para análise de preços (remove gratuitos e foca em anos com dados consolidados)
dados_preço = dados[(dados["Price"] > 0) & (dados["Ano"] >= 2006) & (dados["Ano"] <= 2024)].copy()
dados_preço["Preço_BRL"] = dados_preço["Price"] * 5.50

# Agrupamentos por ano
lançamentos_por_ano = dados_preço.groupby("Ano").size()
preço_medio_por_ano = dados_preço.groupby("Ano")["Preço_BRL"].mean()

# Criação do gráfico com dois eixos Y (Duplo Eixo)
fig, ax1 = plt.subplots(figsize=(16, 8))

# Primeiro eixo (Esquerda): Volume de lançamentos pagos
cor_barras = "#4A90E2"
barras = ax1.bar(lançamentos_por_ano.index, lançamentos_por_ano.values, color=cor_barras, alpha=0.6, label="Jogos Lançados")
ax1.set_xlabel("Ano de Lançamento", fontsize=14)
ax1.set_ylabel("Quantidade de Jogos Lançados", color=cor_barras, fontsize=16)
ax1.tick_params(axis="y", labelcolor=cor_barras, labelsize=12)
ax1.set_xticks(range(int(lançamentos_por_ano.index.min()), int(lançamentos_por_ano.index.max()) + 1, 2))
ax1.tick_params(axis="x", labelsize=12)
ax1.grid(True, alpha=0.2)

# ---- RÓTULOS PARA AS BARRAS (Quantidade de Lançamentos) ----
for ano, qtd in zip(lançamentos_por_ano.index, lançamentos_por_ano.values):
    # Mostra o valor apenas se for maior que zero para não poluir
    if qtd > 0:
        # ax1.text(X, Y, texto) -> coloca o texto logo acima do topo da barra (qtd + margem)
        ax1.text(ano, qtd + (max(lançamentos_por_ano.values) * 0.01),
                 f"{qtd:,}".replace(",", "."),
                 ha="center", va="bottom", fontsize=11, color="#1F4E79", fontweight="bold")

# Segundo eixo (Direita): Evolução do preço médio
ax2 = ax1.twinx()
cor_linha = "#D0021B"
ax2.plot(preço_medio_por_ano.index, preço_medio_por_ano.values, color=cor_linha, marker="o", linewidth=3, label="Preço Médio (R$)")
ax2.set_ylabel("Preço Médio (R$)", color=cor_linha, fontsize=16)
ax2.tick_params(axis="y", labelcolor=cor_linha, labelsize=14)

# ---- RÓTULOS PARA A LINHA (Preço Médio em R$) ----
for ano, preco in zip(preço_medio_por_ano.index, preço_medio_por_ano.values):
    # ax2.text garante que ele use a escala de preços da direita
    # Adiciona o texto um pouco acima do ponto da linha (preco + margem)
    ax2.text(ano, preco + (max(preço_medio_por_ano.values) * 0.015),
             f"R${preco:.1f}", # Formata como R$ com uma casa decimal para não ocupar espaço demais
             ha="center", va="bottom", fontsize=11, color=cor_linha, fontweight="bold")

# Ajuste extra no limite do eixo Y da direita para os textos do topo não sumirem
ax2.set_ylim(0, max(preço_medio_por_ano.values) * 1.1)
ax1.set_ylim(0, max(lançamentos_por_ano.values) * 1.1)

plt.title("Evolução do Mercado Steam: Lançamentos vs. Aumento de Preços (Jogos Pagos)", fontsize=20, fontweight="bold", pad=20)
fig.tight_layout()
plt.show()



# GRÁFICO 2: TOP 10 GÊNEROS DA STEAM

generos = dados["Tags"].dropna().str.split(",")
contagem = {}

for lista in generos:
    for genero in lista:
        genero = genero.strip()
        if genero in contagem:
            contagem[genero] += 1
        else:
            contagem[genero] = 1

top10 = pd.Series(contagem).sort_values(ascending=False).head(10)
generos_nomes = top10.index
quantidade = top10.values

y_pos = np.arange(start=len(generos_nomes), stop=0, step=-1)

plt.figure(figsize=(15, 7))
plt.barh(y_pos, quantidade, edgecolor="black", color="#2ECC71", alpha=0.8)

# Exibe o texto completo sem usar quebras de linha
plt.yticks(y_pos, generos_nomes, fontsize=12)
plt.xticks(fontsize=12)

plt.title("Top 10 Categorias da Steam", fontsize=18, fontweight="bold", pad=15)
plt.xlabel("Quantidade de Jogos", fontsize=14)
plt.ylabel("Categoria", fontsize=14)
plt.grid(axis="x", alpha=0.3)

# Adiciona os rótulos de dados na ponta das barras
for i, valor in enumerate(quantidade):
    plt.text(valor + (max(quantidade) * 0.01), y_pos[i], f"{valor:,}".replace(",", "."), va="center", fontsize=11, fontweight="bold")

# O tight_layout garante que o texto longo do eixo Y não seja cortado para fora da imagem
plt.tight_layout()
plt.show()



# GRÁFICO 3: TREEMAP HIERÁRQUICO COMBINADO
# Hierarquia: Ano de Lançamento -> Tag Principal -> Faixa de Preço

# Filtrando os dados para manter o gráfico leve, focando nos anos recentes e dados preenchidos
dados_hierarquia = dados[(dados["Ano"] >= 2018) & (dados["Ano"] <= 2024)].dropna(subset=["Tags", "Price"]).copy()

# Extrai apenas a Tag principal (a primeira da lista)
dados_hierarquia["Tag_Principal"] = dados_hierarquia["Tags"].apply(lambda x: x.split(",")[0].strip())

# Converte preço para real e cria categorias lógicas de faixas de preço
dados_hierarquia["Preço_BRL"] = dados_hierarquia["Price"] * 5.50

def categorizar_preço(preço):
    if preço == 0: return "Gratuito"
    elif preço <= 20: return "Até R$ 20"
    elif preço <= 50: return "R$ 20 a R$ 50"
    elif preço <= 100: return "R$ 50 a R$ 100"
    else: return "Acima de R$ 100"

dados_hierarquia["Faixa_Preço"] = dados_hierarquia["Preço_BRL"].apply(categorizar_preço)

# Agrupando os dados para o formato do Plotly usando as Tags
df_treemap = dados_hierarquia.groupby(["Ano", "Tag_Principal", "Faixa_Preço"]).size().reset_index(name="Quantidade")

# Gerando o gráfico interativo
fig = px.treemap(
    df_treemap,
    path=["Ano", "Tag_Principal", "Faixa_Preço"],
    values="Quantidade",
    title="Visão Geral Dinâmica: Distribuição de Jogos por Ano, Tag e Faixa de Preço (2018-2024)",
    color="Ano",
    color_continuous_scale="Viridis"
)

# Ajuste do tamanho das fontes do Treemap
fig.update_layout(
    title_font_size=20,
    font_size=14
)
fig.update_traces(textfont_size=13)

fig.show()
