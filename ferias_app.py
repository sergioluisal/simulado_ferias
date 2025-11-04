import streamlit as st
import plotly.express as px

# ============================================================
# Função principal de cálculo (mantida intacta)
# ============================================================
def calcular_ferias(salario_base, media_ferias=0):
    um_terco = salario_base / 3
    total_bruto = salario_base + um_terco + media_ferias

    # --- INSS ---
    faixas_inss = [
        (1412.00, 0.075),
        (2666.68, 0.09),
        (4000.03, 0.12),
        (7786.02, 0.14)
    ]

    def calcular_inss(valor):
        restante = valor
        inss = 0
        teto_anterior = 0
        for teto, aliquota in faixas_inss:
            if valor > teto:
                inss += (teto - teto_anterior) * aliquota
                teto_anterior = teto
            else:
                inss += (restante - teto_anterior) * aliquota
                break
        return round(inss, 2)

    inss = calcular_inss(total_bruto)

    # --- IRRF ---
    base_irrf = total_bruto - inss
    deducao_dependente = 0  # pode ajustar se tiver dependentes
    base_irrf -= deducao_dependente

    faixas_irrf = [
        (2112.00, 0.00, 0.00),
        (2826.65, 0.075, 158.40),
        (3751.05, 0.15, 370.40),
        (4664.68, 0.225, 651.73),
        (999999.00, 0.275, 884.96)
    ]

    def calcular_irrf(base):
        for teto, aliquota, deducao in faixas_irrf:
            if base <= teto:
                return round(base * aliquota - deducao, 2) if aliquota > 0 else 0.0
        return 0.0

    irrf = max(calcular_irrf(base_irrf), 0)
    liquido = total_bruto - inss - irrf

    return total_bruto, inss, irrf, liquido

# ============================================================
# Interface Streamlit (com campo de dias e gráfico de pizza)
# ============================================================
st.set_page_config(page_title="Cálculo de Férias", page_icon="🌴", layout="centered")

st.title("🌴 Cálculo de Férias - Simulador Interativo")
st.write("Informe os dados abaixo para calcular automaticamente o valor líquido de férias.")

col1, col2 = st.columns(2)
with col1:
    salario_base = st.number_input("💵 Salário base das férias (R$)", min_value=0.0, value=2848.47, step=100.0)
with col2:
    media_ferias = st.number_input("📊 Média de férias (R$)", min_value=0.0, value=215.20, step=50.0)

# Campo adicional para dias de férias
dias_ferias = st.slider("🗓️ Quantidade de dias de férias", min_value=1, max_value=30, value=30, step=1)
proporcao_dias = dias_ferias / 30

if st.button("Calcular Férias"):
    total_bruto, inss, irrf, liquido = calcular_ferias(salario_base, media_ferias)

    # Ajuste proporcional pelo número de dias
    total_bruto *= proporcao_dias
    inss *= proporcao_dias
    irrf *= proporcao_dias
    liquido *= proporcao_dias

    st.success("✅ Cálculo realizado com sucesso!")
    st.markdown("---")

    st.markdown(f"**📆 Dias de Férias:** {dias_ferias} dias")
    st.markdown(f"**💰 Total Bruto:** R$ {total_bruto:,.2f}")
    st.markdown(f"**🧾 INSS:** R$ {inss:,.2f}")
    st.markdown(f"**💸 IRRF:** R$ {irrf:,.2f}")
    st.markdown(f"**💵 Valor Líquido a Receber:** R$ **{liquido:,.2f}**")

    # ============================================================
    # Gráfico de pizza: distribuição Bruto × Descontos × Líquido
    # ============================================================
    descontos = inss + irrf
    fig = px.pie(
        values=[liquido, descontos],
        names=["Líquido", "Descontos (INSS + IRRF)"],
        title="Distribuição do Valor das Férias",
        hole=0.4
    )
    fig.update_traces(textinfo="label+percent", textfont_size=14)
    fig.update_layout(showlegend=True)

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.caption("Baseado na tabela progressiva de INSS e IRRF 2025.")
