"""Gera dataset sintético de vendas de uma barbearia fictícia (2025).

Seed fixa: rodar de novo gera exatamente o mesmo CSV.
Uso: python3 gerar_dados.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

SAIDA = Path(__file__).parent / "dados" / "vendas_barbearia.csv"

# (item, categoria, preço base, custo aprox., peso de popularidade)
ITENS = [
    ("Corte social", "Serviço", 45, 8, 30),
    ("Corte degradê", "Serviço", 55, 9, 26),
    ("Barba", "Serviço", 40, 6, 18),
    ("Corte + Barba", "Serviço", 85, 14, 14),
    ("Pigmentação", "Serviço", 70, 22, 4),
    ("Sobrancelha", "Serviço", 25, 3, 6),
    ("Pomada modeladora", "Produto", 49.90, 24, 5),
    ("Óleo para barba", "Produto", 39.90, 18, 4),
    ("Shampoo masculino", "Produto", 34.90, 16, 3),
    ("Balm pós-barba", "Produto", 44.90, 20, 2),
]
BARBEIROS = ["Rafael", "Diego", "Thiago", "Lucas"]
PESOS_BARBEIROS = [32, 28, 22, 18]
PAGAMENTOS = ["Pix", "Cartão de crédito", "Cartão de débito", "Dinheiro"]
PESOS_PAGAMENTOS = [45, 25, 20, 10]


def atendimentos_no_dia(d: date) -> int:
    """Sábado lota, domingo fecha, dezembro bomba, janeiro é fraco."""
    if d.weekday() == 6:  # domingo
        return 0
    base = {0: 2, 1: 3, 2: 4, 3: 5, 4: 7, 5: 9}[d.weekday()]
    if d.month == 12:
        base = int(base * 1.5)
    elif d.month == 1:
        base = int(base * 0.7)
    return max(0, base + random.randint(-2, 2))


def main() -> None:
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    linhas = []
    dia = date(2025, 1, 1)
    while dia.year == 2025:
        for _ in range(atendimentos_no_dia(dia)):
            item, categoria, preco, custo, _ = random.choices(
                ITENS, weights=[i[4] for i in ITENS]
            )[0]
            # pequena variação de preço (desconto/pacote)
            valor = round(preco * random.choice([0.9, 1.0, 1.0, 1.0, 1.1]), 2)
            linhas.append({
                "data": dia.isoformat(),
                "item": item,
                "categoria": categoria,
                "barbeiro": random.choices(BARBEIROS, weights=PESOS_BARBEIROS)[0],
                "forma_pagamento": random.choices(PAGAMENTOS, weights=PESOS_PAGAMENTOS)[0],
                "valor": f"{valor:.2f}",
                "custo": f"{custo:.2f}",
            })
        dia += timedelta(days=1)

    with SAIDA.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        writer.writeheader()
        writer.writerows(linhas)
    print(f"{len(linhas)} linhas geradas em {SAIDA}")


if __name__ == "__main__":
    main()
