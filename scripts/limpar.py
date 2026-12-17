"""Limpeza da base de vendas de uma empresa de soluções digitais.

Regras de limpeza (documentadas, sem inventar valores):
  R1 Datas: 3 formatos encontrados (AAAA-MM-DD HH:MM; DD/MM/AAAA HH:MM; AAAA/MM/DD
     sem hora). Todos parseáveis. Datas sem hora recebem 00:00. Nenhuma data inválida.
  R2 Duplicidades: id_pedido repetido com TODOS os campos idênticos -> manter 1ª ocorrência.
  R3 Categoria: padronizada pelo produto (cada produto mapeia para 1 categoria em
     100% das linhas não vazias): Plano Mensal/Anual Pro e Add-on Relatórios -> Assinatura;
     Consultoria Express e Treinamento Equipe -> Serviço; Kit Onboarding -> Produto Físico.
     Corrige "Servicos"->Serviço, "assinatura"->Assinatura e preenche 88 vazias.
  R4 Canal: "site" -> "Site" (caixa). Demais canais já padronizados.
  R5 Status: "pago" -> "Pago" (caixa).
  R6 valor_liquido vazio (20 linhas): recalculado como valor_bruto - desconto, identidade
     válida em 100% das 480 linhas preenchidas (diferença máxima 0,00).
"""
import pandas as pd
import numpy as np
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SRC = BASE_DIR / "dados" / "base_vendas.csv"
OUT = BASE_DIR / "dados" / "base_limpa.csv"
LOG = BASE_DIR / "analise" / "log_limpeza.json"

raw = pd.read_csv(SRC, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
n_raw = len(raw)
log = {"linhas_originais": n_raw}

# ---------- R1 datas ----------
def parse_dt(s):
    for f in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%Y/%m/%d"):
        try:
            return pd.to_datetime(s, format=f)
        except Exception:
            pass
    return pd.NaT

raw["data_venda_dt"] = raw["data_venda"].map(parse_dt)
log["datas_formato_iso_com_hora"] = int(raw["data_venda"].str.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$").sum())
log["datas_formato_br_com_hora"] = int(raw["data_venda"].str.match(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$").sum())
log["datas_formato_iso_sem_hora"] = int(raw["data_venda"].str.match(r"^\d{4}/\d{2}/\d{2}$").sum())
log["datas_invalidas"] = int(raw["data_venda_dt"].isna().sum())

# ---------- numéricos ----------
for c in ["quantidade", "valor_bruto", "desconto", "valor_liquido"]:
    raw[c] = pd.to_numeric(raw[c], errors="coerce")

# ---------- R2 duplicidades (antes de contar correções, para não contar 2x) ----------
dup_mask = raw.duplicated(subset=["id_pedido"], keep="first")
log["duplicatas_removidas"] = int(dup_mask.sum())
# checagem: duplicatas eram idênticas em todos os campos?
dups = raw[raw.duplicated("id_pedido", keep=False)]
identicas = dups.groupby("id_pedido").nunique().max().max() == 1
log["duplicatas_identicas_em_todos_os_campos"] = bool(identicas)
df = raw[~dup_mask].copy()
log["linhas_apos_dedup"] = len(df)

# ---------- R3 categoria pelo produto ----------
MAP_CAT = {
    "Plano Mensal Pro": "Assinatura",
    "Plano Anual Pro": "Assinatura",
    "Add-on Relatórios": "Assinatura",
    "Consultoria Express": "Serviço",
    "Treinamento Equipe": "Serviço",
    "Kit Onboarding": "Produto Físico",
}
antes_cat = df["categoria"].copy()
df["categoria"] = df["produto"].map(MAP_CAT)
log["categoria_corrigida_caixa_ou_erro"] = int(((antes_cat != df["categoria"]) & (antes_cat != "")).sum())
log["categoria_preenchida_vazia"] = int((antes_cat == "").sum())

# ---------- R4 canal (mapa explícito, sem title() que quebraria "WhatsApp") ----------
antes_canal = df["canal_venda"].copy()
MAP_CANAL = {"site": "Site", "instagram": "Instagram", "whatsapp": "WhatsApp", "indicação": "Indicação"}
df["canal_venda"] = df["canal_venda"].str.strip().str.lower().map(MAP_CANAL)
assert df["canal_venda"].isna().sum() == 0, "canal sem mapeamento!"
log["canal_corrigido_caixa"] = int((antes_canal != df["canal_venda"]).sum())

# ---------- R5 status ----------
antes_status = df["status"].copy()
df["status"] = df["status"].str.strip().str.title()
log["status_corrigido_caixa"] = int((antes_status != df["status"]).sum())

# ---------- R6 valor_liquido vazio ----------
vazio_liq = df["valor_liquido"].isna()
log["valor_liquido_recalculado"] = int(vazio_liq.sum())
df.loc[vazio_liq, "valor_liquido"] = df.loc[vazio_liq, "valor_bruto"] - df.loc[vazio_liq, "desconto"]
# validação final da identidade
chk = (df["valor_bruto"] - df["desconto"] - df["valor_liquido"]).abs()
log["valor_liquido_inconsistente_apos_limpeza"] = int((chk > 0.01).sum())

# ---------- colunas derivadas ----------
df["data_venda"] = df["data_venda_dt"]
df["mes"] = df["data_venda"].dt.to_period("M").astype(str)
df["dia_semana"] = df["data_venda"].dt.day_name()
df["hora"] = df["data_venda"].dt.hour
df["faixa_horario"] = pd.cut(df["hora"], bins=[-1, 5, 11, 17, 23],
                              labels=["00h-05h", "06h-11h", "12h-17h", "18h-23h"])
df["pct_desconto"] = (df["desconto"] / df["valor_bruto"] * 100).round(2)
df["dia_semana_pt"] = df["data_venda"].dt.dayofweek.map(
    {0: "segunda", 1: "terça", 2: "quarta", 3: "quinta", 4: "sexta", 5: "sábado", 6: "domingo"})

cols = ["id_pedido", "data_venda", "cliente_id", "produto", "categoria", "canal_venda",
        "quantidade", "valor_bruto", "desconto", "valor_liquido", "pct_desconto", "status"]
df[cols].sort_values("data_venda").to_csv(OUT, sep=";", index=False, encoding="utf-8-sig")
log["linhas_base_limpa"] = len(df)

with open(LOG, "w", encoding="utf-8") as f:
    json.dump(log, f, indent=2, ensure_ascii=False)
print(json.dumps(log, indent=2, ensure_ascii=False))
print("Base limpa salva:", OUT)
