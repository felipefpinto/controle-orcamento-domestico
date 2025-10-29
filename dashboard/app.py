import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime
import os

API_URL = os.environ.get("API_URL", "http://api:8000")

st.set_page_config(page_title="Controle Financeiro", layout="wide")
st.title("💰 Controle de Orçamento Doméstico")

# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================
@st.cache_data(ttl=300)
def carregar_transacoes():
    r = requests.get(f"{API_URL}/transacoes")
    if r.status_code == 200:
        df = pd.DataFrame(r.json())
        if not df.empty:
            df["data"] = pd.to_datetime(df["data"])
        return df
    else:
        st.error("Erro ao carregar transações da API.")
        return pd.DataFrame()

def adicionar_transacao(dados):
    r = requests.post(f"{API_URL}/transacoes", json=dados)
    return r.status_code in (200, 201)

def editar_transacao(id, dados):
    r = requests.put(f"{API_URL}/transacoes/{id}", json=dados)
    return r.status_code in (200, 201)

def excluir_transacao(id):
    r = requests.delete(f"{API_URL}/transacoes/{id}")
    return r.status_code == 200

# ==========================================
# BLOCO PRINCIPAL
# ==========================================
try:
    st.sidebar.button("🔄 Atualizar Dados", on_click=lambda: st.cache_data.clear())
    df = carregar_transacoes()
    tab1, tab2 = st.tabs(["📊 Resumo Financeiro", "➕ Nova / Editar Transação"])

    # ==========================================
    # ABA 1 - RESUMO FINANCEIRO
    # ==========================================
    with tab1:
        st.subheader("Visão Geral do Orçamento")

        if not df.empty:
            # ==========================================
            # FILTROS
            # ==========================================
            st.markdown("### 🔍 Filtros")
            col_f1, col_f2, col_f3 = st.columns(3)

            anos = sorted(df["data"].dt.year.unique(), reverse=True)
            ano_sel = col_f1.selectbox("Ano", anos, index=0)
            mes_sel = col_f2.selectbox("Mês", ["Todos"] + list(range(1, 13)))
            categorias = sorted(df["categoria"].unique())
            cat_sel = col_f3.selectbox("Categoria", ["Todas"] + categorias)

            # FILTRAGEM
            df_filtrado = df[df["data"].dt.year == ano_sel]
            if mes_sel != "Todos":
                df_filtrado = df_filtrado[df_filtrado["data"].dt.month == int(mes_sel)]
            if cat_sel != "Todas":
                df_filtrado = df_filtrado[df_filtrado["categoria"] == cat_sel]

            # RESUMO
            df_ano = df[df["data"].dt.year == ano_sel]
            if mes_sel != "Todos":
                df_mes = df_ano[df_ano["data"].dt.month == int(mes_sel)]
                label_periodo = f"Mês {mes_sel}/{ano_sel}"
            else:
                df_mes = df_ano
                label_periodo = f"Ano {ano_sel}"

            total_entradas = df_mes.loc[df_mes["tipo"] == "entrada", "valor"].sum()
            total_saidas = df_mes.loc[df_mes["tipo"] == "saida", "valor"].sum()
            saldo = total_entradas - total_saidas

            st.markdown(f"### 💡 Resumo Financeiro — {label_periodo}")
            col1, col2, col3 = st.columns(3)
            col1.metric("Entradas", f"R$ {total_entradas:,.2f}")
            col2.metric("Saídas", f"R$ {total_saidas:,.2f}")
            col3.metric("Saldo", f"R$ {saldo:,.2f}")

            # ==========================================
            # GRÁFICOS
            # ==========================================
            graf = df_filtrado.groupby(["categoria", "tipo"])["valor"].sum().reset_index()
            if not graf.empty:
                fig_bar = px.bar(graf, x="categoria", y="valor", color="tipo", barmode="group",
                                 title="💸 Receitas e Despesas por Categoria")
                st.plotly_chart(fig_bar, use_container_width=True)

            df_gastos = df_filtrado[df_filtrado["tipo"] == "saida"]
            if not df_gastos.empty:
                st.markdown("### 🥧 Distribuição de Gastos por Categoria")
                fig_pizza = px.pie(df_gastos, values="valor", names="categoria",
                                   title="Proporção de Despesas por Categoria")
                st.plotly_chart(fig_pizza, use_container_width=True)

            # GRÁFICO DE LINHA - SALDO MENSAL
            df_mensal = (df[df["data"].dt.year == ano_sel]
                         .assign(mes=lambda x: x["data"].dt.month)
                         .groupby(["mes", "tipo"])["valor"]
                         .sum().unstack(fill_value=0).reset_index())
            for col in ["entrada", "saida"]:
                if col not in df_mensal.columns:
                    df_mensal[col] = 0
            df_mensal["saldo"] = df_mensal["entrada"] - df_mensal["saida"]
            fig_line = px.line(df_mensal, x="mes", y=["entrada", "saida", "saldo"], markers=True,
                               title=f"📈 Evolução Financeira - {ano_sel}",
                               labels={"mes": "Mês", "value": "Valor (R$)", "variable": "Tipo"})
            st.plotly_chart(fig_line, use_container_width=True)

            # ==========================================
            # CONFIRMAÇÃO DE EXCLUSÃO
            # ==========================================
            if "confirmar_exclusao" not in st.session_state:
                st.session_state["confirmar_exclusao"] = None

            # ==========================================
            # TABELA COM EDIÇÃO E EXCLUSÃO
            # ==========================================
            st.markdown("### 🧾 Histórico de Transações")

            for _, row in df_filtrado.sort_values(by="data", ascending=False).iterrows():
                cols = st.columns([2, 3, 2, 2, 2, 1, 1])
                cols[0].write(row["data"].date())
                cols[1].write(row["descricao"])
                cols[2].write(row["categoria"])
                cols[3].write(row["tipo"])
                cols[4].write(f"R$ {row['valor']:.2f}")
                editar = cols[5].button("✏️", key=f"edit_{row['id']}")
                deletar = cols[6].button("🗑️", key=f"del_{row['id']}")

                if editar:
                    st.session_state["editando"] = row.to_dict()
                    st.rerun()

                if deletar:
                    st.session_state["confirmar_exclusao"] = row.to_dict()
                    st.rerun()

            # ==========================================
            # CONFIRMAÇÃO VISUAL
            # ==========================================
            if st.session_state["confirmar_exclusao"]:
                trans = st.session_state["confirmar_exclusao"]
                st.warning(f"Tem certeza que deseja excluir **{trans['descricao']}** (R$ {trans['valor']:.2f})?")
                col_conf1, col_conf2 = st.columns(2)
                if col_conf1.button("✅ Confirmar Exclusão"):
                    if excluir_transacao(trans["id"]):
                        st.success("Transação excluída com sucesso!")
                        st.session_state["confirmar_exclusao"] = None
                        st.cache_data.clear()
                        st.rerun()
                if col_conf2.button("❌ Cancelar"):
                    st.session_state["confirmar_exclusao"] = None
                    st.rerun()

        else:
            st.info("Nenhuma transação encontrada. Adicione a primeira na aba ao lado 👈")

    # ==========================================
    # ABA 2 - NOVA OU EDITAR TRANSAÇÃO
    # ==========================================
    with tab2:
        if "editando" in st.session_state:
            st.subheader("✏️ Editar Transação")
            trans = st.session_state["editando"]
            modo_edicao = True
        else:
            st.subheader("➕ Nova Transação")
            trans = {}
            modo_edicao = False

        with st.form("form_transacao"):
            data = st.date_input("Data", datetime.fromisoformat(str(trans.get("data", datetime.now().date()))))
            descricao = st.text_input("Descrição", trans.get("descricao", ""))
            categoria = st.text_input("Categoria", trans.get("categoria", ""))
            tipo = st.radio("Tipo", ["entrada", "saida"], index=0 if trans.get("tipo", "entrada") == "entrada" else 1)
            valor = st.number_input("Valor (R$)", min_value=0.01, value=float(trans.get("valor", 0.01)), format="%.2f")
            submit = st.form_submit_button("💾 Salvar")

            if submit:
                if not descricao or not categoria:
                    st.error("⚠️ Preencha todos os campos!")
                else:
                    nova = {
                        "data": str(data),
                        "descricao": descricao,
                        "categoria": categoria,
                        "tipo": tipo,
                        "valor": valor,
                    }
                    if modo_edicao:
                        if editar_transacao(trans["id"], nova):
                            st.success("✅ Transação atualizada com sucesso!")
                            del st.session_state["editando"]
                    else:
                        if adicionar_transacao(nova):
                            st.success("✅ Transação adicionada com sucesso!")
                    st.cache_data.clear()
                    st.rerun()

except Exception as e:
    st.error(f"Erro ao conectar com a API: {e}")
