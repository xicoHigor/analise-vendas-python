# Dados

## Por que a base completa não está aqui

A base analisada é de um **cliente real** e contém o histórico de vendas dele. O cliente autorizou a divulgação do painel e dos números agregados, mas **não** a divulgação da base de pedidos — e pediu que o nome da empresa não aparecesse em material público. Por isso a base completa (500 linhas brutas / 485 limpas) **não** acompanha este repositório.

## O que tem aqui

- **`base_vendas.csv`** — amostra anonimizada de **40 linhas** no formato original da base bruta (separador `;`, com BOM), incluída só para testar o código:
  - Amostra estratificada por status, proporcional à base completa: 19 Pagos, 12 Cancelados, 5 Estornados, 4 Pendentes.
  - Cobre os 6 produtos e os 4 canais de venda.
  - Mantém as "sujeiras" originais de propósito: datas em 3 formatos, 1 par de pedidos duplicados, categorias vazias e com erro de caixa, canais e status com caixa inconsistente, e `valor_liquido` vazio em algumas linhas — para que `scripts/limpar.py` tenha o que limpar.
  - **Anonimização:** `id_pedido` e `cliente_id` foram remapeados para códigos sequenciais novos (PED-0001…, CLI_001…), sem nenhuma ligação com os códigos reais. Não há nome, CPF, e-mail, telefone ou qualquer outro dado pessoal — a base original também não tinha.
  - Os valores (produtos, preços, datas) são reais, mas são só 40 linhas de 500: não dá para reconstruir a base do cliente nem identificar nenhum cliente a partir daqui.

## Como gerar a base limpa a partir da amostra

```bash
python scripts/limpar.py   # gera dados/base_limpa.csv e analise/log_limpeza.json
python scripts/analisar.py # gera analise/resultados.json
```

Os números gerados a partir da amostra **não** são os números do relatório: o relatório e o `analise/resultados.json` que acompanham o repositório referem-se à base completa (485 pedidos). A amostra serve para demonstrar o pipeline e deixar o código executável.

## Se você é o cliente

A base completa continua guardada fora do repositório. Para reproduzir os números do relatório, basta colocar o arquivo original (`base_vendas_500_linhas_2_vozq.csv`) em `dados/base_vendas.csv` e rodar os dois scripts.
