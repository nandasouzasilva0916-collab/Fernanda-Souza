import streamlit as st
import pandas as pd
from datetime import datetime

# Configuração da página do seu App
st.set_page_config(page_title="Meu Assessor Financeiro", page_icon="💰", layout="centered")

st.title("💰 Meu Plano de Independência")
st.subheader("Gerenciador de Envelopes Digitais")

# 1. ENTRADA FIXA (Sua Realidade)
RENDA_TOTAL = 6000.00

# 2. DEFINIÇÃO DOS LIMITES DOS ENVELOPES (Baseado no nosso plano)
LIMITES = {
    "Contas de Casa": 400.00,
    "Supermercado": 500.00,
    "Gasolina": 300.00,
    "Faculdade": 230.00,
    "Pedro (Variável)": 1000.00,
    "Celular Juliana": 500.00,
    "Celular/Google/Farmácia": 180.00,
    "Parcela Carro (9/24)": 1600.00,
    "Seguro Carro": 260.00,
    "Academia & Semelhantes": 110.00,
    "Lazer (Mês)": 620.00,
    "Boleto da Reserva (Futuro)": 400.00
}

# Inicializar o banco de dados temporário no app para registrar os gastos
if "gastos" not in st.session_state:
    st.session_state.gastos = []

# --- PAINEL PRINCIPAL (DASHBOARD) ---
st.markdown("---")
col1, col2, col3 = st.columns(3)
col1.metric("Sua Renda", f"R$ {RENDA_TOTAL:,.2f}")

# Calcular total gasto até agora
total_gasto = sum([gasto['valor'] for gasto in st.session_state.gastos])
# Adiciona os gastos fixos automáticos que já são debitados
total_gasto_fixos = LIMITES["Parcela Carro (9/24)"] + LIMITES["Seguro Carro"] + LIMITES["Faculdade"] + LIMITES["Celular Juliana"] + LIMITES["Boleto da Reserva (Futuro)"]
total_comprometido = total_gasto + total_gasto_fixos

col2.metric("Total Comprometido", f"R$ {total_comprometido:,.2f}")
saldo_atual = RENDA_TOTAL - total_comprometido
col3.metric("Saldo Livre no Mês", f"R$ {saldo_atual:,.2f}")

# --- BOTÃO FLUTUANTE / ADICIONAR GASTO ---
st.sidebar.header("📥 Lançar Novo Gasto")
categoria_selecionada = st.sidebar.selectbox("Escolha o Envelope:", list(LIMITES.keys()))
valor_gasto = st.sidebar.number_input("Valor (R$):", min_value=0.0, step=10.0)
botao_salvar = st.sidebar.button("Salvar Gasto")

if botao_salvar and valor_gasto > 0:
    st.session_state.gastos.append({
        "data": datetime.now().strftime("%d/%m/%Y"),
        "categoria": categoria_selecionada,
        "valor": valor_gasto
    })
    st.sidebar.success("Gasto computado com sucesso!")
    st.rerun()

# --- VISUALIZAÇÃO DOS ENVELOPES (BARRAS DE PROGRESSO) ---
st.write("### 💳 Seus Envelopes Digitais")

for cat, limite in LIMITES.items():
    # Calcular quanto já gastou nessa categoria específica
    gasto_cat = sum([g['valor'] for g in st.session_state.gastos if g['categoria'] == cat])
    
    # Se for um gasto fixo obrigatório que já começa pago
    if cat in ["Parcela Carro (9/24)", "Seguro Carro", "Faculdade", "Celular Juliana", "Boleto da Reserva (Futuro)"]:
        gasto_cat = limite
        
    porcentagem = min(gasto_cat / limite, 1.0) if limite > 0 else 0.0
    
    # Exibir barra de progresso estilizada
    st.write(f"**{cat}** (Limite: R$ {limite:.2f})")
    st.progress(porcentagem)
    st.write(f"Gasto: R$ {gasto_cat:.2f} | Restam: R$ {(limite - gasto_cat):.2f}")
    
    # Alerta de perigo
    if gasto_cat >= limite and cat not in ["Parcela Carro (9/24)", "Seguro Carro", "Boleto da Reserva (Futuro)"]:
        st.warning(f"⚠️ Você estourou o envelope de {cat}!")
    st.markdown(" ")

# --- EXTRATO DE LANÇAMENTOS ---
st.write("### 📝 Histórico de Compras do Mês")
if st.session_state.gastos:
    df_gastos = pd.DataFrame(st.session_state.gastos)
    st.dataframe(df_gastos, use_container_width=True)
else:
    st.info("Nenhum gasto variável lançado hoje. Seu orçamento está intacto!")
