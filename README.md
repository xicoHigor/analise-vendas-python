# Análise de Vendas — empresa de soluções digitais

## Ver o painel interativo

**[Abrir o painel interativo de vendas](https://xicohigor.github.io/analise-vendas-python/painel.html)**

Análise completa das vendas de uma empresa de soluções digitais (planos por assinatura, serviços e produtos físicos), feita com Python (pandas). A base cobre **01/07/2026 a 08/12/2026**, com **485 pedidos** de **110 clientes** — e o achado central é que quase metade do dinheiro se perdia antes de entrar.

> **Privacidade:** a base é de um cliente real. O nome da empresa foi removido a pedido do cliente e os clientes aparecem apenas como códigos anônimos (CLI_xxx). A base completa **não** está neste repositório — só os agregados e uma amostra anonimizada de 40 linhas para testar o código. Ver [`dados/README.md`](dados/README.md).

## O problema

A empresa vendia por assinatura, serviço avulso e produto físico, com os dados espalhados em planilhas e exportações: datas em 3 formatos misturados, valores nulos, cancelamentos misturados com vendas pagas e categorias sem padronização. O dono não conseguia ver onde ganhava ou perdia dinheiro antes do fechamento do mês.

O pedido foi: (1) limpar e organizar a base, (2) diagnosticar receita e margem, (3) entender retenção e gargalos, (4) entregar um resumo executivo com 3 ações práticas.

## Os números principais

| Indicador | Resultado |
|---|---|
| Faturamento real (só pedidos Pagos) | **R$ 129.616,95** (230 pedidos) |
| Ticket médio (pagos) | R$ 563,55 (mediana R$ 242,73) |
| Pedidos perdidos (cancelado + estornado) | **42,7%** — 145 cancelados (29,9%) e 62 estornados (12,8%) |
| Valor perdido | **R$ 120.404,45** (R$ 72.104,45 cancelados + R$ 48.300,00 estornados) |
| Pedidos pendentes | 48 pedidos, R$ 18.152,84 (40 com mais de 30 dias: R$ 16.919,77) |
| Clientes recorrentes (2+ compras pagas) | 46 de 110 (41,8%); 31 clientes (28,2%) nunca pagaram nada |
| Top 10 clientes | Concentram 43,4% da receita paga |

### 3 achados

1. **Quase metade do dinheiro some antes de entrar.** De R$ 268.174,24 em valor líquido total, só 48,3% virou receita paga. A taxa de perda fica entre 36,4% e 49,5% em todos os meses — não é sazonal.
2. **O gargalo é a madrugada.** Pedidos das 22h às 05h têm **67,4% de perda (87 de 129)**, contra 27,5% entre 06h e 21h (66 de 240). São **R$ 43.778,43 perdidos só na madrugada** — se convertesse como o dia, seriam ~52 pedidos a mais, cerca de R$ 26 mil no período. Picos: 04h (82,4%), 02h (75,0%), 23h (70,0%).
3. **O Plano Anual Pro é o maior motor — e o maior vazamento.** Fatura **R$ 50.741,15 (39,1% da receita)**, ticket médio de R$ 2.670,59, mas metade dos pedidos se perde (23 de 46, 50,0%) e ele carrega o maior desconto: **R$ 10.717,85 só nos pagos (17,4%)**. No geral, 43 pedidos tiveram desconto de 35% ou 50% e o desconto total foi de R$ 26.716,56 (9,1% do bruto).

### As 3 ações recomendadas

1. **Travar a sangria da madrugada (22h–05h):** exigir pagamento confirmado na hora (PIX) ou segurar a confirmação para contato na manhã seguinte. Meta: perda da faixa abaixo de 40%.
2. **Cobrar os pendentes antigos e pôr teto no desconto:** contato com os 40 clientes com pendente há mais de 30 dias (começar pelo Plano Anual Pro, R$ 7.120,25) e teto de desconto de 15% — acima disso, só com aprovação.
3. **Reativar quem comprou 1 vez ou nunca pagou, e proteger os 10 maiores:** campanha para os 33 clientes de compra única e contato pessoal com os 10 maiores (43,4% da receita), pedindo indicação — Indicação é o canal com menor perda (34,5%).

O relatório completo, com todas as tabelas, está em [`analise/analise_vendas.md`](analise/analise_vendas.md).

### Limite importante

A base **não tem coluna de custo**, então **a margem de lucro não pôde ser calculada**. Desconto e valor líquido foram usados como proxy, e isso está marcado em todo o relatório. Dezembro é mês parcial (dados só até 08/12).

## Metodologia

### Limpeza (`scripts/limpar.py`)

Base original: 500 linhas. Base limpa: **485 pedidos**.

| Problema | Quantidade | Regra aplicada |
|---|---|---|
| Datas em 3 formatos misturados | 285 + 96 + 119 linhas | Padronizado para data/hora única; datas sem hora ficaram 00:00; 0 datas inválidas |
| `id_pedido` duplicado (linhas idênticas) | 15 pedidos (30 linhas) | Removidas as cópias, mantida a 1ª ocorrência |
| Categoria vazia | 88 linhas | Preenchida pelo produto (cada produto mapeia para 1 categoria) |
| Categoria com erro de caixa/typo | 80 linhas | Padronizado por produto |
| Canal com caixa inconsistente | 103 linhas | Padronizado (Site, Instagram, WhatsApp, Indicação) |
| Status com caixa inconsistente | 50 linhas | Padronizado (Pago, Pendente, Cancelado, Estornado) |
| `valor_liquido` vazio | 20 linhas | Recalculado como bruto − desconto (identidade válida em 100% das demais linhas) |

Nada foi inventado: nenhum valor foi estimado, só corrigido por regra explícita ou recalculado pela identidade bruto − desconto = líquido. O log da limpeza está em [`analise/log_limpeza.json`](analise/log_limpeza.json).

### Análise (`scripts/analisar.py`)

- **Faturamento real = só status Pago.** Cancelado/Estornado entram como "receita perdida" e Pendente como "a receber em risco".
- Receita por mês, produto, categoria e canal; descontos; retenção (recorrência, intervalo médio entre compras de 26,1 dias, concentração nos top 10); gargalos por hora, faixa de horário, dia da semana, produto e canal.
- A análise de horário usa só os 369 pedidos com hora registrada (116 não têm hora e foram excluídos desse cálculo).
- Todos os números estão em [`analise/resultados.json`](analise/resultados.json).

## Como rodar

Pré-requisitos: Python 3.10+.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Limpar a base (gera dados/base_limpa.csv e analise/log_limpeza.json)
python scripts/limpar.py

# 4. Rodar a análise (gera analise/resultados.json)
python scripts/analisar.py
```

> **Atenção:** `dados/base_vendas.csv` é uma **amostra anonimizada de 40 linhas**, incluída só para testar o código. Os números do relatório e de `analise/resultados.json` referem-se à **base completa (485 pedidos)** — rodar os scripts sobre a amostra gera números diferentes. A base completa não está neste repositório (ver [`dados/README.md`](dados/README.md)).

## Estrutura de pastas

```
.
├── README.md                 # este arquivo
├── requirements.txt          # pandas, numpy
├── .gitignore
├── analise/
│   ├── analise_vendas.md     # relatório completo da análise
│   ├── resultados.json       # todos os números (base completa, agregados)
│   └── log_limpeza.json      # log da limpeza (base completa)
├── dados/
│   ├── README.md             # por que a base completa não está aqui
│   └── base_vendas.csv       # amostra anonimizada (40 linhas) para testar o código
└── scripts/
    ├── limpar.py             # limpeza da base bruta -> dados/base_limpa.csv
    └── analisar.py           # análise da base limpa -> analise/resultados.json
```

## Ferramentas

Python 3 · pandas · numpy

## Autor

Francisco Higor Barbosa da Silva — Analista de Dados em formação (Pentecoste/CE).
Projeto feito pela X-Análises para um cliente, publicado com autorização do cliente e com o nome da empresa removido a pedido dele.
