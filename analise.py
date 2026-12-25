"""Calcula KPIs, gera gráficos PNG (tema escuro roxo) e o dashboard.html.

Uso: python3 analise.py   (rode gerar_dados.py antes)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

BASE = Path(__file__).parent
IMG = BASE / "imagens"
IMG.mkdir(exist_ok=True)

# Identidade visual: escuro + roxo
FUNDO = "#12081f"
CARD = "#1d0f33"
ROXO = "#a855f7"
ROXO_CLARO = "#c084fc"
VIOLETA = "#7c3aed"
TEXTO = "#f3e8ff"
CINZA = "#b8a6d9"
PALETA = ["#a855f7", "#7c3aed", "#c084fc", "#6d28d9", "#e9d5ff", "#8b5cf6"]

plt.rcParams.update({
    "figure.facecolor": FUNDO, "axes.facecolor": FUNDO,
    "savefig.facecolor": FUNDO, "text.color": TEXTO,
    "axes.edgecolor": "#3b2160", "axes.labelcolor": TEXTO,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.grid": True, "grid.color": "#2c1850", "grid.linewidth": 0.6,
    "font.family": "DejaVu Sans",
})
MOEDA = mticker.FuncFormatter(lambda v, _: f"R$ {v:,.0f}".replace(",", "."))


def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(IMG / nome, dpi=150)
    plt.close(fig)
    print("imagem:", nome)


def main() -> None:
    df = pd.read_csv(BASE / "dados" / "vendas_barbearia.csv", parse_dates=["data"])
    df["mes"] = df["data"].dt.to_period("M").dt.to_timestamp()
    df["lucro"] = df["valor"] - df["custo"]

    mensal = df.groupby("mes").agg(faturamento=("valor", "sum"),
                                   atendimentos=("valor", "size")).reset_index()
    por_item = df.groupby("item").agg(qtd=("valor", "size"),
                                      faturamento=("valor", "sum")).sort_values("qtd", ascending=True)
    por_barbeiro = df.groupby("barbeiro").agg(
        faturamento=("valor", "sum"), atendimentos=("valor", "size")).sort_values("faturamento")
    por_pagamento = df.groupby("forma_pagamento")["valor"].sum().sort_values(ascending=False)
    por_categoria = df.groupby("categoria")["valor"].sum()

    kpis = {
        "faturamento_total": round(df["valor"].sum(), 2),
        "lucro_bruto": round(df["lucro"].sum(), 2),
        "atendimentos": int(len(df)),
        "ticket_medio": round(df["valor"].mean(), 2),
        "melhor_mes": mensal.loc[mensal["faturamento"].idxmax(), "mes"].strftime("%m/%Y"),
        "faturamento_melhor_mes": round(mensal["faturamento"].max(), 2),
        "item_mais_vendido": por_item.index[-1],
        "qtd_item_mais_vendido": int(por_item["qtd"].iloc[-1]),
        "melhor_barbeiro": por_barbeiro.index[-1],
        "faturamento_melhor_barbeiro": round(por_barbeiro["faturamento"].iloc[-1], 2),
        "pagamento_principal": por_pagamento.index[0],
        "pct_pagamento_principal": round(100 * por_pagamento.iloc[0] / por_pagamento.sum(), 1),
        "pct_servicos": round(100 * por_categoria.get("Serviço", 0) / por_categoria.sum(), 1),
    }
    (BASE / "kpis.json").write_text(json.dumps(kpis, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(kpis, ensure_ascii=False, indent=2))

    # 1) Faturamento mensal (linha + área)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(mensal["mes"], mensal["faturamento"], color=ROXO, lw=2.5, marker="o", ms=5)
    ax.fill_between(mensal["mes"], mensal["faturamento"], color=VIOLETA, alpha=0.35)
    ax.yaxis.set_major_formatter(MOEDA)
    ax.set_title("Faturamento mensal — 2025", fontsize=14, fontweight="bold")
    fig.autofmt_xdate(rotation=0)
    ax.set_xticks(mensal["mes"])
    ax.set_xticklabels(mensal["mes"].dt.strftime("%b"), fontsize=9)
    salvar(fig, "faturamento_mensal.png")

    # 2) Itens mais vendidos (barras horizontais)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(por_item.index, por_item["qtd"], color=PALETA[::-1] * 2)
    for i, v in enumerate(por_item["qtd"]):
        ax.text(v + 4, i, str(v), va="center", fontsize=9)
    ax.set_title("Quantidade vendida por serviço/produto", fontsize=14, fontweight="bold")
    ax.set_xlim(0, por_item["qtd"].max() * 1.15)
    salvar(fig, "itens_mais_vendidos.png")

    # 3) Faturamento por barbeiro
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(por_barbeiro.index, por_barbeiro["faturamento"], color=PALETA)
    ax.yaxis.set_major_formatter(MOEDA)
    ax.set_title("Faturamento por barbeiro", fontsize=14, fontweight="bold")
    salvar(fig, "faturamento_barbeiro.png")

    # 4) Formas de pagamento (pizza)
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.pie(por_pagamento, labels=por_pagamento.index, colors=PALETA,
           autopct="%1.1f%%", pctdistance=0.78,
           wedgeprops={"width": 0.42, "edgecolor": FUNDO, "linewidth": 2},
           textprops={"fontsize": 10})
    ax.set_title("Faturamento por forma de pagamento", fontsize=14, fontweight="bold")
    salvar(fig, "formas_pagamento.png")

    gerar_dashboard(kpis)


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_dashboard(k: dict) -> None:
    cards = [
        ("Faturamento total (2025)", brl(k["faturamento_total"])),
        ("Lucro bruto", brl(k["lucro_bruto"])),
        ("Atendimentos", f"{k['atendimentos']:,}".replace(",", ".")),
        ("Ticket médio", brl(k["ticket_medio"])),
        ("Melhor mês", f"{k['melhor_mes']} · {brl(k['faturamento_melhor_mes'])}"),
        ("Mais vendido", f"{k['item_mais_vendido']} ({k['qtd_item_mais_vendido']}x)"),
        ("Melhor barbeiro", f"{k['melhor_barbeiro']} · {brl(k['faturamento_melhor_barbeiro'])}"),
        ("Pagamento principal", f"{k['pagamento_principal']} ({str(k['pct_pagamento_principal']).replace('.', ',')}%)"),
    ]
    cards_html = "\n".join(
        f'<div class="card"><span>{t}</span><strong>{v}</strong></div>' for t, v in cards)
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard Barbearia — Desempenho 2025</title>
<style>
  * {{ box-sizing: border-box; margin: 0; }}
  body {{ background: #12081f; color: #f3e8ff; font-family: system-ui, sans-serif; padding: 24px; }}
  h1 {{ font-size: clamp(1.4rem, 4vw, 2.2rem); }}
  h1 span {{ color: #a855f7; }}
  p.sub {{ color: #b8a6d9; margin: 6px 0 20px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 20px; }}
  .card {{ background: #1d0f33; border: 1px solid #3b2160; border-radius: 14px; padding: 16px; }}
  .card span {{ display: block; color: #b8a6d9; font-size: .85rem; margin-bottom: 6px; }}
  .card strong {{ font-size: 1.35rem; color: #e9d5ff; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; }}
  .grafico {{ background: #1d0f33; border: 1px solid #3b2160; border-radius: 14px; padding: 10px; }}
  .grafico.largo {{ grid-column: 1 / -1; }}
  img {{ width: 100%; height: auto; border-radius: 8px; display: block; }}
  footer {{ color: #b8a6d9; margin-top: 20px; font-size: .9rem; }}
</style>
</head>
<body>
<h1>💈 Dashboard <span>Barbearia</span> — Desempenho 2025</h1>
<p class="sub">Projeto de portfólio de Lucas Toledo · dados fictícios gerados em Python · análise replicável no Power BI (ver README)</p>
<section class="cards">
{cards_html}
</section>
<section class="grid">
  <div class="grafico largo"><img src="imagens/faturamento_mensal.png" alt="Faturamento mensal"></div>
  <div class="grafico"><img src="imagens/itens_mais_vendidos.png" alt="Itens mais vendidos"></div>
  <div class="grafico"><img src="imagens/faturamento_barbeiro.png" alt="Faturamento por barbeiro"></div>
  <div class="grafico"><img src="imagens/formas_pagamento.png" alt="Formas de pagamento"></div>
</section>
<footer>Serviços representam {str(k['pct_servicos']).replace('.', ',')}% do faturamento. Código e dados: gerar_dados.py · analise.py · dados/vendas_barbearia.csv</footer>
</body>
</html>
"""
    (BASE / "dashboard.html").write_text(html, encoding="utf-8")
    print("dashboard.html gerado")


if __name__ == "__main__":
    main()
