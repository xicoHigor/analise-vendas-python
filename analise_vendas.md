# Análise de Vendas — empresa de soluções digitais

**Período analisado:** 01/07/2026 a 08/12/2026 · **Base:** `base_vendas_500_linhas_2_vozq.csv` (500 linhas) → base limpa com **485 pedidos** e **110 clientes**
**Faturamento real (só pedidos com status Pago): R$ 129.616,95**

> **Nota sobre os dados:** a base analisada é de um cliente real. O nome da empresa foi removido a pedido do cliente e os clientes aparecem apenas como códigos anônimos (CLI_xxx). A base completa não acompanha este repositório — só os agregados e uma amostra anonimizada. Margem de lucro não foi calculada porque a base não tem coluna de custo.


> **Limite importante:** o CSV não tem coluna de custo. **Margem de lucro não pode ser calculada.** Usamos desconto e valor líquido como proxy, e isso está marcado em todo o relatório. Dezembro é mês parcial (dados só até 08/12) e não deve ser comparado diretamente com os meses cheios.

---

## Resumo executivo — os 3 achados mais importantes

### 1. Quase metade do dinheiro some antes de entrar: 42,7% dos pedidos são cancelados ou estornados
De 485 pedidos, **145 foram cancelados (29,9%) e 62 estornados (12,8%)**. Em valor líquido, **R$ 72.104,45 cancelados + R$ 48.300,00 estornados = R$ 120.404,45 perdidos** — quase o mesmo que todo o faturamento pago (R$ 129.616,95). Do valor líquido total de todos os pedidos (R$ 268.174,24), só **48,3% virou receita paga**. Isso não é sazonal: a taxa de perda fica entre 36,4% e 49,5% em todos os meses.

### 2. O gargalo é a madrugada: pedidos das 22h às 05h cancelam/estornam 2,4× mais
Entre os pedidos com hora registrada, os das **22h às 05h têm 67,4% de perda (87 de 129)**, contra **27,5% entre 06h e 21h (66 de 240)**. São **R$ 43.778,43 perdidos só na madrugada**. Se a madrugada convertesse como o dia, ~52 pedidos a mais teriam virado receita — cerca de **R$ 26 mil** no período. Por dia da semana, segunda (50,7%) e sexta (50,0%) são os piores; domingo (35,1%) é o melhor. Atenção: 116 pedidos não têm hora registrada (data sem hora no arquivo) e foram excluídos deste cálculo — o gargalo foi medido só nos 369 pedidos com hora.

### 3. O Plano Anual Pro é o maior motor de receita — e o maior vazamento
É o produto que mais fatura: **R$ 50.741,15 pagos (39,1% da receita)**, ticket médio de **R$ 2.670,59**. Mas metade dos pedidos dele se perde (23 de 46, taxa de 50,0%): **R$ 32.528,30 cancelados + R$ 28.630,90 estornados = R$ 61.159,20**. E ainda carrega o maior desconto: **R$ 10.717,85 de desconto só nos pagos (17,4%)**, incluindo 5 pedidos com 35% ou 50% de desconto. No geral, **43 pedidos tiveram desconto de 35% ou 50%** e o desconto total do período foi de **R$ 26.716,56 (9,1% do bruto)** — com pico de 22,4% em dezembro (parcial).

---

## 1. Limpeza e organização — o que foi feito

| Problema encontrado | Quantidade | Regra aplicada |
|---|---|---|
| Datas em 3 formatos misturados (AAAA-MM-DD HH:MM; DD/MM/AAAA HH:MM; AAAA/MM/DD sem hora) | 285 + 96 + 119 linhas | Padronizado para data/hora única; datas sem hora ficaram 00:00. Nenhuma data inválida (0 descartes por data) |
| `id_pedido` duplicado (linhas idênticas em todos os campos) | 15 pedidos (30 linhas) | Removidas as cópias, mantida a 1ª ocorrência |
| Categoria vazia | 88 linhas (após dedup) | Preenchida pelo produto (ver mapa abaixo) |
| Categoria com erro de caixa/typo ("assinatura", "Servicos") | 80 linhas | Padronizado por produto |
| Canal com caixa inconsistente ("site" × "Site") | 103 linhas | Padronizado (Site, Instagram, WhatsApp, Indicação) |
| Status com caixa inconsistente ("pago" × "Pago") | 50 linhas | Padronizado (Pago, Pendente, Cancelado, Estornado) |
| `valor_liquido` vazio | 20 linhas | Recalculado como bruto − desconto (identidade válida em 100% das demais linhas, diferença 0,00) |

**Mapa de padronização de categoria (por produto — cada produto mapeia para 1 categoria em 100% das linhas preenchidas):** Plano Mensal Pro, Plano Anual Pro e Add-on Relatórios → **Assinatura** · Consultoria Express e Treinamento Equipe → **Serviço** · Kit Onboarding → **Produto Físico**.

**Base limpa:** 485 linhas, salva em `base_limpa.csv` (colunas originais + `pct_desconto`). Nada foi inventado: nenhum valor foi estimado, só corrigido por regra explícita ou recalculado pela identidade bruto − desconto = líquido.

**Status após a limpeza (485 pedidos):** Pago 230 (47,4%) · Cancelado 145 (29,9%) · Estornado 62 (12,8%) · Pendente 48 (9,9%).

---

## 2. Diagnóstico de receita

### Faturamento real por mês (só Pago)

| Mês | Pedidos pagos | Faturamento líquido | Bruto | Desconto | % desconto | Ticket médio |
|---|---|---|---|---|---|---|
| 2026-07 | 42 | R$ 19.384,71 | R$ 20.483,30 | R$ 1.098,59 | 5,4% | R$ 461,54 |
| 2026-08 | 38 | R$ 12.871,75 | R$ 13.784,70 | R$ 912,95 | 6,6% | R$ 338,73 |
| 2026-09 | 44 | R$ 23.039,29 | R$ 24.850,10 | R$ 1.810,81 | 7,3% | R$ 523,62 |
| 2026-10 | 49 | R$ 28.712,40 | R$ 32.784,30 | R$ 4.071,90 | 12,4% | R$ 585,97 |
| 2026-11 | 45 | R$ 33.662,88 | R$ 37.880,20 | R$ 4.217,32 | 11,1% | R$ 748,06 |
| 2026-12* | 12 | R$ 11.945,92 | R$ 15.394,00 | R$ 3.448,08 | 22,4% | R$ 995,49 |
| **Total** | **230** | **R$ 129.616,95** | **R$ 145.176,60** | **R$ 15.559,65** | **10,7%** | **R$ 563,55** |

\* Dezembro parcial (até 08/12). Ticket médio geral R$ 563,55; mediana R$ 242,73 (poucos pedidos grandes puxam a média para cima).
A receita cresce de julho a novembro, mas o desconto acompanha: subiu de 5,4% (jul) para 11–12% (out/nov) e 22,4% (dez, parcial).

### Receita por produto (só Pago)

| Produto | Pedidos pagos | Faturamento | % da receita | Ticket médio | Desconto (R$) | % desconto |
|---|---|---|---|---|---|---|
| Plano Anual Pro | 19 | R$ 50.741,15 | 39,1% | R$ 2.670,59 | R$ 10.717,85 | 17,4% |
| Treinamento Equipe | 22 | R$ 32.752,00 | 25,3% | R$ 1.488,73 | R$ 1.068,00 | 3,2% |
| Consultoria Express | 55 | R$ 26.950,00 | 20,8% | R$ 490,00 | R$ 1.750,00 | 6,1% |
| Plano Mensal Pro | 43 | R$ 9.616,09 | 7,4% | R$ 223,63 | R$ 1.026,81 | 9,6% |
| Kit Onboarding | 41 | R$ 6.009,80 | 4,6% | R$ 146,58 | R$ 552,90 | 8,4% |
| Add-on Relatórios | 50 | R$ 3.547,91 | 2,7% | R$ 70,96 | R$ 444,09 | 11,1% |

### Receita por categoria (só Pago)

| Categoria | Pedidos pagos | Faturamento | % da receita | Ticket médio | % desconto |
|---|---|---|---|---|---|
| Assinatura | 112 | R$ 63.905,15 | 49,3% | R$ 570,58 | 16,0% |
| Serviço | 77 | R$ 59.702,00 | 46,1% | R$ 775,35 | 4,5% |
| Produto Físico | 41 | R$ 6.009,80 | 4,6% | R$ 146,58 | 8,4% |

Assinatura e Serviço praticamente empatam em receita, mas Assinatura dá **16,0% de desconto** contra 4,5% de Serviço — o vazamento de desconto está concentrado na assinatura (Plano Anual).

### Receita por canal (só Pago)

| Canal | Pedidos pagos | Faturamento | % da receita | Ticket médio | Taxa de perda (canc.+est.) |
|---|---|---|---|---|---|
| Site | 95 | R$ 54.017,34 | 41,7% | R$ 568,60 | 44,8% |
| Instagram | 45 | R$ 30.962,84 | 23,9% | R$ 688,06 | 46,4% |
| Indicação | 49 | R$ 28.922,04 | 22,3% | R$ 590,25 | 34,5% |
| WhatsApp | 41 | R$ 15.714,73 | 12,1% | R$ 383,29 | 41,8% |

Indicação é o canal mais saudável (menor perda, 34,5%); Instagram tem a maior perda (46,4%) apesar do ticket alto; WhatsApp é o menor em receita e com o menor ticket.

### Descontos — onde a margem vaza (proxy, sem custo)

- Desconto total no período (todos os pedidos): **R$ 26.716,56 (9,1% do bruto)**; 62,5% dos pedidos tiveram algum desconto.
- Descontos aplicados: 0% (182 pedidos), 5% (113), 10% (94), 15% (53), **35% (25), 50% (18)**.
- **43 pedidos com desconto de 35% ou 50%** — fora de qualquer padrão comercial dos demais (0–15%).
- Plano Anual Pro concentra o problema: R$ 14.390,40 de desconto em todos os pedidos; R$ 10.717,85 só nos pagos.

### Valores por status (líquido)

| Status | Pedidos | Valor líquido |
|---|---|---|
| Pago | 230 | R$ 129.616,95 |
| Pendente | 48 | R$ 18.152,84 |
| Cancelado | 145 | R$ 72.104,45 |
| Estornado | 62 | R$ 48.300,00 |

---

## 3. Retenção e comportamento

- **110 clientes únicos.** Com pedidos pagos: **46 compraram 2+ vezes (41,8% — recorrentes)**, 33 compraram 1 vez (30,0%) e **31 nunca pagaram nada (28,2%)** — só geraram pedidos cancelados, estornados ou pendentes.
- **64 dos 110 clientes (58,2%) pagaram 0 ou 1 vez.** A base depende de poucos: os **10 maiores clientes concentram 43,4% da receita paga** (o maior, CLI_035, R$ 8.819,15 em 6 pedidos; CLI_032 fez 9 pedidos pagos).
- **Recorrência por categoria** (clientes com 2+ compras pagas): Serviço 46,7% (21 de 45) · Assinatura 40,7% (24 de 59) · Produto Físico 18,8% (6 de 32). O Kit Onboarding quase não gera retorno — é porta de entrada, não fideliza sozinho.
- **Intervalo médio entre compras pagas: 26,1 dias** (151 intervalos observados); em Assinatura, 34,8 dias — ritmo mensal, coerente com renovação de plano.
- **Pendentes parados:** 48 pedidos pendentes somam **R$ 18.152,84**; **40 deles têm mais de 30 dias (R$ 16.919,77)** e 33 têm mais de 60 dias (R$ 8.724,14). Idade mediana: 103,5 dias. Pendente aqui não é "em andamento" — é venda esquecida. Por produto, o maior pendente é o Plano Anual Pro (R$ 7.120,25) e por mês, novembro (R$ 6.031,33).

## 4. Gargalos — cancelamento e estorno

**Por faixa de horário (só os 369 pedidos com hora registrada):**

| Faixa | Pedidos | Perdas | Taxa de perda |
|---|---|---|---|
| 00h–05h | 103 | 69 | 67,0% |
| 06h–11h | 99 | 28 | 28,3% |
| 12h–17h | 74 | 24 | 32,4% |
| 18h–23h | 93 | 32 | 34,4% |

Agrupando: **22h–05h = 67,4% de perda (87 de 129) vs 06h–21h = 27,5% (66 de 240)**. Picos por hora: 04h (82,4%), 02h (75,0%), 23h (70,0%), 22h (68,8%), 05h (68,4%). Horas comerciais ficam entre 17,6% e 35,7%.

**Por dia da semana (todos os pedidos):** segunda 50,7% · sexta 50,0% · quarta 45,2% · terça 41,1% · quinta 40,3% · sábado 38,0% · domingo 35,1%.

**Por produto (taxa de perda):** Plano Anual Pro 50,0% (23 de 46) · Kit Onboarding 46,9% (46 de 98) · Treinamento Equipe 45,5% (20 de 44) · Plano Mensal Pro 42,6% (40 de 94) · Add-on Relatórios 39,0% (41 de 105) · Consultoria Express 37,8% (37 de 98).

**Por canal (taxa de perda):** Instagram 46,4% · Site 44,8% · WhatsApp 41,8% · Indicação 34,5%.

---

## 5. Ações práticas para a semana que vem

### Ação 1 — Travar a sangria da madrugada (22h–05h)
**Problema:** 67,4% dos pedidos da madrugada se perdem, contra 27,5% no horário comercial — R$ 43.778,43 perdidos no período.
**Fazer nesta semana:** para compras feitas entre 22h e 05h, exigir pagamento confirmado na hora (PIX) antes de processar o pedido, ou segurar a confirmação para contato na manhã seguinte antes de liberar o acesso/entrega. Se a madrugada convertesse como o dia, seriam ~52 pedidos a mais — cerca de R$ 26 mil no período analisado.
**Medir:** taxa de perda da faixa 22h–05h na próxima semana (meta: abaixo de 40%).

### Ação 2 — Cobrar os pendentes antigos e pôr teto no desconto do Plano Anual
**Problema:** R$ 16.919,77 em pendentes com mais de 30 dias (40 pedidos) e R$ 10.717,85 de desconto dado no Plano Anual pago, com 5 pedidos a 35–50% off.
**Fazer nesta semana:** ligar/mandar WhatsApp para os 40 clientes com pendente há mais de 30 dias (começar pelos de maior valor: Plano Anual Pro, R$ 7.120,25) com prazo para pagar ou cancelar; e definir teto de desconto de 15% — acima disso, só com aprovação. Revisar os 5 pedidos de Plano Anual com 35–50% para entender quem autorizou.
**Medir:** R$ recuperado dos pendentes antigos; % de desconto do Plano Anual no mês (meta: abaixo de 10%).

### Ação 3 — Reativar quem comprou 1 vez ou nunca pagou, e proteger os 10 maiores
**Problema:** 64 de 110 clientes (58,2%) pagaram 0 ou 1 vez; 31 nunca pagaram nada. Ao mesmo tempo, 10 clientes respondem por 43,4% da receita.
**Fazer nesta semana:** campanha direta (WhatsApp) para os 33 clientes de compra única com oferta de retorno por tempo limitado, e contato para entender por que os 31 sem nenhum pagamento desistiram; em paralelo, contato pessoal com os 10 maiores clientes (CLI_035, CLI_014, CLI_009, CLI_032, CLI_024, CLI_030, CLI_113, CLI_019, CLI_015, CLI_023) para garantir renovação e pedir indicação — Indicação é o canal com menor perda (34,5%).
**Medir:** quantos dos 33 voltaram a comprar; renovações confirmadas dos top 10.

---

## Observações para o painel

- Usar **só status Pago** como "faturamento real" em todos os gráficos de receita; Cancelado/Estornado entram como "receita perdida" e Pendente como "a receber em risco".
- **Não mostrar margem de lucro** até a empresa enviar a coluna de custo por produto.
- Dezembro deve aparecer marcado como parcial (até 08/12).
- A análise de horário deve usar **só os pedidos com hora registrada** (369); os 116 sem hora não entram no gráfico por hora.
- Arquivos desta análise: `dados/base_limpa.csv` (base limpa, gerada por `scripts/limpar.py`), `analise/resultados.json` (todos os números), `scripts/limpar.py` e `scripts/analisar.py` (código reproduzível). A base completa (485 pedidos) **não** está neste repositório — em `dados/` há apenas uma amostra anonimizada de 40 linhas para testar o código (ver `dados/README.md`).
