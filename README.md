# 💈 Dashboard de Desempenho de Barbearia — Power BI + Python

Projeto de portfólio de **Lucas Toledo**, estudante de Análise e Desenvolvimento de Sistemas (UFBRA) e ex-subgerente de barbearia. A ideia: transformar a experiência real de gestão de uma barbearia em um dashboard de dados — o tipo de análise que vagas de estágio em dados/BI pedem.

> ⚠️ Os dados são **fictícios**, gerados por script em Python com padrões realistas (sábado lota, domingo fecha, dezembro bomba, janeiro é fraco). Nenhum dado real de cliente ou empresa foi usado.

## O que o projeto mostra

- Faturamento total e mensal de 2025, com sazonalidade
- Ticket médio e lucro bruto
- Serviço/produto mais vendido
- Desempenho por barbeiro
- Formas de pagamento (Pix lidera)

## KPIs (dados gerados)

| KPI | Valor |
|---|---|
| Faturamento total (2025) | R$ 79.002,20 |
| Lucro bruto | R$ 63.053,20 |
| Atendimentos | 1.527 |
| Ticket médio | R$ 51,74 |
| Melhor mês | 12/2025 · R$ 8.453,30 |
| Item mais vendido | Corte social (376x) |
| Melhor barbeiro | Rafael · R$ 25.204,68 |
| Pagamento principal | Pix (43,9%) |
| Serviços no faturamento | 89,5% |

## Estrutura

```
dashboard-barbearia-powerbi/
├── gerar_dados.py            # gera o dataset sintético (seed fixa)
├── analise.py                # calcula KPIs, gera gráficos e o dashboard.html
├── dashboard.html            # dashboard visual (abrir no navegador)
├── kpis.json                 # KPIs calculados
├── dados/
│   └── vendas_barbearia.csv  # 1.527 linhas · data, item, categoria, barbeiro, forma_pagamento, valor, custo
└── imagens/                  # gráficos PNG (tema escuro roxo)
```

Para regenerar tudo:

```bash
python3 gerar_dados.py
python3 analise.py
```

## Como replicar no Power BI Desktop

1. Abra o **Power BI Desktop** → **Obter dados** → **Texto/CSV** → selecione `dados/vendas_barbearia.csv` → **Carregar**.
2. Confira os tipos no Power Query: `data` como **Data**, `valor` e `custo` como **Número decimal**. Se o separador decimal vier errado, troque a localidade para Inglês (EUA) na importação.
3. Crie uma tabela calendário (para as medidas de tempo funcionarem):
   **Modelagem → Nova tabela** e cole:
   ```DAX
   Calendario = CALENDAR(DATE(2025,1,1), DATE(2025,12,31))
   ```
   Depois, na visão de modelo, relacione `Calendario[Date]` com `vendas_barbearia[data]`.
4. Crie as medidas abaixo (**Modelagem → Nova medida**, uma de cada vez):

```DAX
Faturamento Total = SUM(vendas_barbearia[valor])
```

```DAX
Qtd Atendimentos = COUNTROWS(vendas_barbearia)
```

```DAX
Ticket Médio = DIVIDE([Faturamento Total], [Qtd Atendimentos])
```

```DAX
Lucro Bruto = SUMX(vendas_barbearia, vendas_barbearia[valor] - vendas_barbearia[custo])
```

```DAX
Faturamento Mês Anterior =
CALCULATE([Faturamento Total], DATEADD(Calendario[Date], -1, MONTH))
```

```DAX
Crescimento % =
DIVIDE([Faturamento Total] - [Faturamento Mês Anterior], [Faturamento Mês Anterior])
```
(Formate `Crescimento %` como porcentagem.)

5. Monte a página do relatório:
   - **Cartões** (visual Cartão): Faturamento Total, Ticket Médio, Qtd Atendimentos, Lucro Bruto
   - **Gráfico de linhas**: eixo `Calendario[Date]` (mês) × `Faturamento Total`
   - **Gráfico de barras**: `item` × `Qtd Atendimentos`
   - **Gráfico de colunas**: `barbeiro` × `Faturamento Total`
   - **Gráfico de rosca**: `forma_pagamento` × `Faturamento Total`
   - **Segmentações** (filtros): `categoria` e `barbeiro`
6. Tema escuro roxo: **Exibir → Temas → Personalizar tema atual** — fundo `#12081f`, cor principal `#a855f7`.

## Como mostrar no LinkedIn

1. Abra o `dashboard.html` no navegador (ou o relatório no Power BI) e tire um print da tela inteira.
2. Poste contando a história: experiência como subgerente → dados fictícios gerados em Python → KPIs e o que eles revelam (sazonalidade de dezembro, Pix liderando, corte social como carro-chefe).
3. Linke o repositório do GitHub quando publicar o projeto.

## Tecnologias

Python (pandas, matplotlib) · Power BI · DAX · HTML/CSS
