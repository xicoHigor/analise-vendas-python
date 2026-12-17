"""Análise sobre a base limpa. Salva os resultados em JSON."""
import pandas as pd
import numpy as np
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "dados" / "base_limpa.csv", sep=";", encoding="utf-8-sig",
                 parse_dates=["data_venda"])
df["mes"] = df["data_venda"].dt.to_period("M").astype(str)
df["dia_semana_pt"] = df["data_venda"].dt.dayofweek.map(
    {0: "segunda", 1: "terça", 2: "quarta", 3: "quinta", 4: "sexta", 5: "sábado", 6: "domingo"})
df["hora"] = df["data_venda"].dt.hour
df["faixa_horario"] = pd.cut(df["hora"], bins=[-1, 5, 11, 17, 23],
                              labels=["00h-05h", "06h-11h", "12h-17h", "18h-23h"])
df["pct_desconto"] = (df["desconto"] / df["valor_bruto"] * 100)

R = {}
pago = df[df["status"] == "Pago"]
R["periodo"] = {"inicio": str(df["data_venda"].min()), "fim": str(df["data_venda"].max()),
                "linhas": len(df), "clientes_unicos": int(df["cliente_id"].nunique())}

# --- status ---
st = df["status"].value_counts()
R["status"] = {k: int(v) for k, v in st.items()}
R["status_pct"] = {k: round(v / len(df) * 100, 1) for k, v in st.items()}
R["taxa_cancelamento_pct"] = round(st.get("Cancelado", 0) / len(df) * 100, 1)
R["taxa_estorno_pct"] = round(st.get("Estornado", 0) / len(df) * 100, 1)
R["taxa_perda_cancel_estorno_pct"] = round((st.get("Cancelado", 0) + st.get("Estornado", 0)) / len(df) * 100, 1)

# --- faturamento real (Pago) ---
R["faturamento_pago_total"] = round(pago["valor_liquido"].sum(), 2)
R["faturamento_bruto_pago"] = round(pago["valor_bruto"].sum(), 2)
R["desconto_total_pago"] = round(pago["desconto"].sum(), 2)
R["ticket_medio_pago"] = round(pago["valor_liquido"].mean(), 2)
R["ticket_mediano_pago"] = round(pago["valor_liquido"].median(), 2)
R["n_pedidos_pagos"] = len(pago)

# valores por status (líquido)
for s in ["Pago", "Pendente", "Cancelado", "Estornado"]:
    sub = df[df["status"] == s]
    R[f"valor_liquido_{s.lower()}"] = round(sub["valor_liquido"].sum(), 2)
    R[f"n_{s.lower()}"] = len(sub)

# --- por mês (Pago) ---
mes = pago.groupby("mes").agg(pedidos=("id_pedido", "count"),
                               faturamento=("valor_liquido", "sum"),
                               bruto=("valor_bruto", "sum"),
                               desconto=("desconto", "sum"),
                               ticket_medio=("valor_liquido", "mean")).round(2)
mes["pct_desconto"] = (mes["desconto"] / mes["bruto"] * 100).round(1)
R["por_mes_pago"] = mes.reset_index().to_dict("records")
# todos os pedidos por mês (para perda)
mes_all = df.groupby("mes").agg(pedidos=("id_pedido", "count"),
                                 cancelados=("status", lambda x: (x == "Cancelado").sum()),
                                 estornados=("status", lambda x: (x == "Estornado").sum()))
mes_all["taxa_perda_pct"] = ((mes_all["cancelados"] + mes_all["estornados"]) / mes_all["pedidos"] * 100).round(1)
R["por_mes_todos"] = mes_all.reset_index().to_dict("records")

# --- por produto (Pago) ---
prod = pago.groupby("produto").agg(pedidos=("id_pedido", "count"),
                                    faturamento=("valor_liquido", "sum"),
                                    bruto=("valor_bruto", "sum"),
                                    desconto=("desconto", "sum"),
                                    ticket_medio=("valor_liquido", "mean")).round(2)
prod["pct_desconto"] = (prod["desconto"] / prod["bruto"] * 100).round(1)
prod["share_receita_pct"] = (prod["faturamento"] / prod["faturamento"].sum() * 100).round(1)
R["por_produto_pago"] = prod.sort_values("faturamento", ascending=False).reset_index().to_dict("records")

# desconto por produto (todos os pedidos, p/ ver excesso)
prod_all = df.groupby("produto").agg(pedidos=("id_pedido", "count"),
                                      bruto=("valor_bruto", "sum"),
                                      desconto=("desconto", "sum"),
                                      pct_desconto_medio=("pct_desconto", "mean")).round(2)
prod_all["pct_desconto_total"] = (prod_all["desconto"] / prod_all["bruto"] * 100).round(1)
R["desconto_por_produto_todos"] = prod_all.sort_values("pct_desconto_total", ascending=False).reset_index().to_dict("records")

# --- por categoria (Pago) ---
cat = pago.groupby("categoria").agg(pedidos=("id_pedido", "count"),
                                     faturamento=("valor_liquido", "sum"),
                                     bruto=("valor_bruto", "sum"),
                                     desconto=("desconto", "sum"),
                                     ticket_medio=("valor_liquido", "mean")).round(2)
cat["pct_desconto"] = (cat["desconto"] / cat["bruto"] * 100).round(1)
cat["share_receita_pct"] = (cat["faturamento"] / cat["faturamento"].sum() * 100).round(1)
R["por_categoria_pago"] = cat.sort_values("faturamento", ascending=False).reset_index().to_dict("records")

# --- por canal (Pago) ---
can = pago.groupby("canal_venda").agg(pedidos=("id_pedido", "count"),
                                       faturamento=("valor_liquido", "sum"),
                                       ticket_medio=("valor_liquido", "mean")).round(2)
can["share_receita_pct"] = (can["faturamento"] / can["faturamento"].sum() * 100).round(1)
R["por_canal_pago"] = can.sort_values("faturamento", ascending=False).reset_index().to_dict("records")
# taxa de cancelamento por canal (todos)
can_all = df.groupby("canal_venda").agg(pedidos=("id_pedido", "count"),
                                          cancelados=("status", lambda x: (x == "Cancelado").sum()),
                                          estornados=("status", lambda x: (x == "Estornado").sum()))
can_all["taxa_perda_pct"] = ((can_all["cancelados"] + can_all["estornados"]) / can_all["pedidos"] * 100).round(1)
R["perda_por_canal"] = can_all.sort_values("taxa_perda_pct", ascending=False).reset_index().to_dict("records")

# --- retenção ---
cli = df.groupby("cliente_id").agg(pedidos=("id_pedido", "count"),
                                    pagos=("status", lambda x: (x == "Pago").sum()),
                                    primeira=("data_venda", "min"),
                                    ultima=("data_venda", "max"),
                                    gasto_pago=("valor_liquido", lambda x: 0))  # placeholder
# gasto pago por cliente
gasto = pago.groupby("cliente_id")["valor_liquido"].sum()
cli["gasto_pago"] = cli.index.map(gasto).fillna(0).round(2)
cli["categorias"] = df.groupby("cliente_id")["categoria"].apply(lambda s: sorted(set(s)))
R["clientes_unicos"] = int(df["cliente_id"].nunique())
dist = cli["pagos"].value_counts().sort_index()
R["dist_pedidos_pagos_por_cliente"] = {str(k): int(v) for k, v in dist.items()}
R["clientes_1_pedido_pago"] = int((cli["pagos"] == 1).sum())
R["clientes_2mais_pedidos_pagos"] = int((cli["pagos"] >= 2).sum())
R["clientes_0_pedidos_pagos"] = int((cli["pagos"] == 0).sum())
R["clientes_1_pedido_total"] = int((cli["pedidos"] == 1).sum())
R["clientes_2mais_total"] = int((cli["pedidos"] >= 2).sum())
R["pct_clientes_recorrentes_pagos"] = round(R["clientes_2mais_pedidos_pagos"] / R["clientes_unicos"] * 100, 1)
R["pct_receita_top10_clientes"] = round(
    gasto.sort_values(ascending=False).head(10).sum() / gasto.sum() * 100, 1)
R["top10_clientes"] = [{"cliente": k, "gasto_pago": round(v, 2), "pedidos_pagos": int(cli.loc[k, "pagos"])}
                       for k, v in gasto.sort_values(ascending=False).head(10).items()]

# recorrência por categoria (clientes com 2+ pagos na categoria)
rec_cat = {}
for cat_name in ["Assinatura", "Serviço", "Produto Físico"]:
    sub = pago[pago["categoria"] == cat_name]
    c = sub.groupby("cliente_id").size()
    rec_cat[cat_name] = {"clientes_com_pago": int(len(c)),
                         "clientes_2mais": int((c >= 2).sum()),
                         "pct_recorrentes": round((c >= 2).sum() / len(c) * 100, 1) if len(c) else 0}
R["recorrencia_por_categoria"] = rec_cat

# intervalo médio entre compras (clientes com 2+ pedidos pagos)
intervals = []
for cid, g in pago.sort_values("data_venda").groupby("cliente_id"):
    ds = g["data_venda"].drop_duplicates()
    if len(ds) >= 2:
        intervals.extend(ds.diff().dt.days.dropna().tolist())
R["intervalo_medio_dias_entre_compras_pagas"] = round(float(np.mean(intervals)), 1) if intervals else None
R["n_intervalos_observados"] = len(intervals)
# intervalo por categoria assinatura
intervals_ass = []
suba = pago[pago["categoria"] == "Assinatura"].sort_values("data_venda")
for cid, g in suba.groupby("cliente_id"):
    ds = g["data_venda"].drop_duplicates()
    if len(ds) >= 2:
        intervals_ass.extend(ds.diff().dt.days.dropna().tolist())
R["intervalo_medio_dias_assinatura"] = round(float(np.mean(intervals_ass)), 1) if intervals_ass else None

# --- gargalos: cancelamento/estorno por dia da semana e faixa de horário ---
perda = df[df["status"].isin(["Cancelado", "Estornado"])]
ordem_dias = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
tab_dia = df.groupby("dia_semana_pt").agg(total=("id_pedido", "count"),
                                           perdas=("status", lambda x: x.isin(["Cancelado", "Estornado"]).sum()))
tab_dia["taxa_perda_pct"] = (tab_dia["perdas"] / tab_dia["total"] * 100).round(1)
tab_dia = tab_dia.reindex(ordem_dias)
R["perda_por_dia_semana"] = tab_dia.reset_index().to_dict("records")

tab_hora = df.groupby("faixa_horario", observed=True).agg(total=("id_pedido", "count"),
                                                          perdas=("status", lambda x: x.isin(["Cancelado", "Estornado"]).sum()))
tab_hora["taxa_perda_pct"] = (tab_hora["perdas"] / tab_hora["total"] * 100).round(1)
R["perda_por_faixa_horario"] = tab_hora.reset_index().to_dict("records")

# cancelamento por hora exata (para achar pico)
tab_h = df.groupby("hora").agg(total=("id_pedido", "count"),
                                perdas=("status", lambda x: x.isin(["Cancelado", "Estornado"]).sum()))
tab_h["taxa_perda_pct"] = (tab_h["perdas"] / tab_h["total"] * 100).round(1)
R["perda_por_hora"] = tab_h.reset_index().to_dict("records")

# produtos com mais cancelamento/estorno
tab_p = df.groupby("produto").agg(total=("id_pedido", "count"),
                                   cancelados=("status", lambda x: (x == "Cancelado").sum()),
                                   estornados=("status", lambda x: (x == "Estornado").sum()))
tab_p["perdas"] = tab_p["cancelados"] + tab_p["estornados"]
tab_p["taxa_perda_pct"] = (tab_p["perdas"] / tab_p["total"] * 100).round(1)
R["perda_por_produto"] = tab_p.sort_values("taxa_perda_pct", ascending=False).reset_index().to_dict("records")

# pendente em aberto (valor a receber em risco)
pend = df[df["status"] == "Pendente"]
R["pendente_total_liquido"] = round(pend["valor_liquido"].sum(), 2)
R["pendente_por_mes"] = pend.groupby("mes")["valor_liquido"].sum().round(2).to_dict()
R["pendente_por_produto"] = pend.groupby("produto")["valor_liquido"].sum().round(2).to_dict()
R["estornado_total_liquido"] = round(df[df["status"] == "Estornado"]["valor_liquido"].sum(), 2)
R["cancelado_total_liquido"] = round(df[df["status"] == "Cancelado"]["valor_liquido"].sum(), 2)

# desconto: distribuição
R["desconto_total_todos"] = round(df["desconto"].sum(), 2)
R["desconto_total_bruto_pct"] = round(df["desconto"].sum() / df["valor_bruto"].sum() * 100, 1)
R["pedidos_com_desconto"] = int((df["desconto"] > 0).sum())
R["pct_pedidos_com_desconto"] = round((df["desconto"] > 0).mean() * 100, 1)
R["desconto_max_pct"] = round(df["pct_desconto"].max(), 1)
R["pedidos_desconto_acima_20pct"] = int((df["pct_desconto"] > 20).sum())
R["pedidos_desconto_acima_30pct"] = int((df["pct_desconto"] > 30).sum())

with open(BASE_DIR / "analise" / "resultados.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
print("OK — resultados salvos.")
print(json.dumps({k: R[k] for k in ["faturamento_pago_total", "ticket_medio_pago", "n_pedidos_pagos",
      "taxa_cancelamento_pct", "taxa_estorno_pct", "taxa_perda_cancel_estorno_pct",
      "clientes_unicos", "clientes_1_pedido_pago", "clientes_2mais_pedidos_pagos",
      "clientes_0_pedidos_pagos", "intervalo_medio_dias_entre_compras_pagas",
      "pendente_total_liquido", "estornado_total_liquido", "cancelado_total_liquido"]}, indent=2, ensure_ascii=False))
