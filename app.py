"""Energia solar nas lojas de Goiás - Atividade Extensionista II."""
import altair as alt
import pandas as pd
import streamlit as st

GASTOS = {2019: 70656.76, 2020: 69908.84, 2021: 82674.21, 2022: 43699.78,
          2023: 10542.30, 2024: 41418.07, 2025: 43146.38, 2026: 126632.71}
INVESTIMENTO = 180000.0 + 100000.0  # instalação (30/05/2022) + expansão (22/03/2024)
MEDIA_ANTES = sum(GASTOS[a] for a in (2019, 2020, 2021)) / 3
# 2026 fica fora da estimativa: ano atípico por causa da reforma
ECONOMIA_PADRAO = sum(MEDIA_ANTES - GASTOS[a] for a in range(2022, 2026)) / 4


def reais(valor):
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


st.set_page_config(page_title="Energia solar nas lojas", page_icon="☀️")
st.title("☀️ Energia solar nas lojas de Goiás")
st.write("Veja quanto foi gasto com energia elétrica antes e depois dos painéis solares.")

aba1, retorno, aba2, aba3 = st.tabs(["Gastos", "Retorno", "Simulador", "Meio ambiente"])

with aba1:
    st.metric("Investimento total", reais(INVESTIMENTO))
    st.metric("Média anual antes dos painéis (2019–2021)", reais(MEDIA_ANTES))
    for rotulo, ultimo in (("2022–2026", 2026), ("2022–2025, sem o ano da reforma", 2025)):
        media = sum(GASTOS[x] for x in range(2022, ultimo + 1)) / (ultimo - 2021)
        st.metric(f"Média anual depois dos painéis ({rotulo})", reais(media),
                  delta=f"{media / MEDIA_ANTES - 1:.1%} em relação a antes".replace(".", ","),
                  delta_color="inverse")
    dados = pd.DataFrame({
        "Ano": [str(a) for a in GASTOS],
        "Gasto (R$)": list(GASTOS.values()),
        "Período": ["Antes" if a < 2022 else "Depois" for a in GASTOS],
    })
    st.altair_chart(alt.Chart(dados).mark_bar().encode(
        x=alt.X("Ano:O", axis=alt.Axis(labelAngle=0)), y="Gasto (R$):Q",
        color="Período:N", tooltip=["Ano", "Gasto (R$)"]), width="stretch")
    st.table(pd.DataFrame({
        "Ano": dados["Ano"],
        "Gasto": [reais(v) for v in GASTOS.values()],
    }).set_index("Ano"))
    st.info("Em 2022 os painéis foram instalados no fim de maio. Em 2026 o gasto "
            "subiu por causa da reforma para ampliar e modernizar a loja.")

with retorno:
    st.write("Quanto da diferença de gastos já cobre o investimento?")
    incluir = st.toggle("Incluir 2026 (ano da reforma)", value=True)
    anos_depois = [a for a in GASTOS if a >= 2022 and (incluir or a != 2026)]
    acumulado, total = [], 0.0
    for a in anos_depois:
        total += MEDIA_ANTES - GASTOS[a]
        acumulado.append(total)
    proporcao = total / INVESTIMENTO
    st.metric("Diferença acumulada", reais(total))
    st.progress(min(max(proporcao, 0.0), 1.0),
                text=f"{proporcao:.0%} do investimento total")
    linhas = pd.DataFrame({
        "Ano": [str(a) for a in anos_depois],
        "Diferença acumulada": acumulado,
        "Investimento": [180000.0 if a < 2024 else INVESTIMENTO for a in anos_depois],
    }).melt("Ano", var_name="Série", value_name="Valor (R$)")
    st.altair_chart(alt.Chart(linhas).mark_line(point=True).encode(
        x=alt.X("Ano:O", axis=alt.Axis(labelAngle=0)), y="Valor (R$):Q",
        color=alt.Color("Série:N", legend=alt.Legend(orient="bottom")),
        tooltip=["Ano", "Série", "Valor (R$)"]), width="stretch")
    st.caption("Compara cada ano com a média de 2019 a 2021, em valores nominais. "
               "Não separa efeitos de tarifa, consumo ou reforma.")

with aba2:
    st.write("Em quanto tempo o investimento se paga? Mude os valores para testar.")
    investimento = st.number_input("Investimento (R$)", min_value=0.0,
                                   value=INVESTIMENTO, step=10000.0)
    economia = st.number_input("Economia esperada por ano (R$)", min_value=0.0,
                               value=round(ECONOMIA_PADRAO, 2), step=1000.0)
    if investimento <= 0 or economia <= 0:
        st.warning("Informe valores maiores que zero.")
    else:
        anos = investimento / economia
        st.metric("Tempo estimado de retorno", f"{anos:.1f} anos".replace(".", ","))
    st.caption("Estimativa simples: não considera juros, manutenção, mudanças de "
               "tarifa ou de consumo. A economia sugerida é a média de 2022 a 2025, "
               "comparada com 2019 a 2021.")

with aba3:
    st.header("🌱 Energia solar e meio ambiente")
    st.success("A luz do sol é uma fonte renovável: os painéis geram eletricidade "
               "sem queimar combustível e sem fazer barulho.")

    def cartoes(itens):
        for inicio in range(0, len(itens), 2):
            for coluna, (icone, titulo, texto) in zip(st.columns(2), itens[inicio:inicio + 2]):
                with coluna.container(border=True):
                    st.subheader(f"{icone} {titulo}")
                    st.write(texto)

    st.subheader("Benefícios")
    cartoes([
        ("♻️", "Fonte renovável", "O sol não se esgota com o uso."),
        ("🌍", "Menos emissões", "Pode reduzir a necessidade de usinas que queimam combustível."),
        ("💧", "Pouca água", "Gerar energia não consome água; só a limpeza usa um pouco."),
        ("🔌", "Perto do consumo", "Gerar no local reduz perdas no transporte da energia."),
        ("🏢", "Aproveita o telhado", "Painéis no telhado não precisam ocupar novas áreas."),
        ("💡", "Exemplo para a cidade", "Clientes e colaboradores conhecem a tecnologia."),
    ])

    st.subheader("Pontos de atenção")
    st.warning("Nenhuma fonte é livre de impacto. A fabricação dos painéis usa materiais "
               "e energia, a geração cai em dias nublados e para à noite, e os "
               "equipamentos precisam de descarte correto no fim da vida útil.")

    st.subheader("Como aproveitar melhor")
    cartoes([
        ("🧽", "Limpeza e manutenção", "Contrate profissionais para limpar e revisar os painéis."),
        ("📈", "Acompanhe a geração", "Quedas sem explicação podem indicar falhas."),
        ("❄️", "Use sem desperdício", "Regule o ar-condicionado e desligue o que não estiver usando."),
        ("🔆", "Iluminação eficiente", "Prefira lâmpadas LED e aproveite a luz natural."),
    ])

    st.caption("Objetivos de Desenvolvimento Sustentável da ONU relacionados: "
               "7 (Energia limpa), 12 (Consumo responsável) e 13 (Ação climática).")
