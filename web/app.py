import os
import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# --- DEFINIÇÃO DE CAMINHOS ABSOLUTOS ---
BASE_DIR = "/home/mardio/arbitragem_bot"
DB_PATH = os.path.join(BASE_DIR, "database/arbitragem.db")
ENV_PATH = os.path.join(BASE_DIR, ".env")
# Carregar variáveis do .env (para pegar a BANCA_INICIAL)
load_dotenv(ENV_PATH)
BANCA_INICIAL = float(os.getenv("BANCA_INICIAL", 50.0))

# Configuração da Página
st.set_page_config(
    page_title="Arbitragem Bot - Torre de Controle", layout="wide")


# --- SISTEMA DE AUTENTICAÇÃO ---
def check_password():
    """Retorna True se o usuário inseriu a senha correta."""
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    if st.session_state["password_correct"]:
        return True

    st.title("🔒 Acesso Restrito")
    password = st.text_input(
        "Digite a senha para acessar o Robô:", type="password")

    # Busca a senha definida no seu secrets.toml
    if st.button("Entrar"):
        if password == st.secrets["credentials"]["password"]:
            st.session_state["password_correct"] = True
            st.rerun()
        else:
            st.error("😕 Senha incorreta.")
    return False


if not check_password():
    st.stop()


# --- FUNÇÕES DE DADOS ---
def get_data(table):
    try:
        # Usando o caminho absoluto definido acima
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(
            f"SELECT * FROM {table} ORDER BY timestamp DESC", conn)
        conn.close()
        return df
    except Exception as e:
        # Opcional: st.sidebar.error(f"Erro ao ler {table}: {e}")
        return pd.DataFrame()


# --- CÁLCULOS FINANCEIROS ---
df_trades = get_data("trade_logs")
lucro_acumulado = df_trades["profit_estimated"].sum(
) if not df_trades.empty else 0.0
banca_atual = BANCA_INICIAL + lucro_acumulado

# --- DASHBOARD ---
st.title("📊 Monitor de Arbitragem de Funding")

# --- PAINEL FINANCEIRO (BANCA) ---
st.subheader("💰 Resumo Financeiro")
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Banca Inicial", f"${BANCA_INICIAL:.2f}")
with c2:
    st.metric(
        "Lucro Acumulado",
        f"${lucro_acumulado:.4f}",
        delta=f"{((lucro_acumulado/BANCA_INICIAL)*100):.2f}%",
    )
with c3:
    st.metric("Banca Atual (Patrimônio)", f"${banca_atual:.4f}")

st.divider()

# --- PAINEL DE SEGURANÇA (O PARAQUEDAS) ---
st.subheader("🛡️ Gerenciamento de Risco")
col1, col2, col3 = st.columns(3)

with col1:
    distancia_liq = 15.4  # Em real, aqui puxaríamos o menor valor de distância do log
    st.metric("Distância p/ Liquidação", f"{distancia_liq}%", delta="Seguro")
    st.progress(min(distancia_liq / 100, 1.0))

with col2:
    status_margem = "EQUILIBRADO"
    st.metric("Status da Margem", status_margem)
    st.info("Monitorando Binance & Bybit")

with col3:
    st.metric("Modo de Operação", "SIMULATED", delta="Teste")

st.divider()

# --- GRÁFICOS E TABELAS ---
st.subheader("📈 Histórico de Spreads")
df_history = get_data("funding_history")
if not df_history.empty:
    df_history["timestamp"] = pd.to_datetime(df_history["timestamp"])
    st.line_chart(df_history.set_index("timestamp")[["spread"]].head(100))

st.subheader("📋 Últimas Operações")
if not df_trades.empty:
    st.dataframe(df_trades.head(20), use_container_width=True)
else:
    st.write("Aguardando o primeiro trade...")

if st.sidebar.button("🔄 Atualizar"):
    st.rerun()
