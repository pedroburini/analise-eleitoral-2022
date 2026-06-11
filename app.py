import pandas as pd
import plotly.express as px
import streamlit as st

# Configuração da página
st.set_page_config(
    page_title="Eleições 2022 — Análise de Candidatos",
    page_icon="🗳️",
    layout="wide"
)

# Carrega os dados
@st.cache_data
def load_data():
    df = pd.read_csv(
        'data/consulta_cand_2022_BRASIL.csv',
        sep=';',
        encoding='latin-1'
    )
    df['DT_NASCIMENTO'] = pd.to_datetime(df['DT_NASCIMENTO'], format='%d/%m/%Y', errors='coerce')
    df['IDADE'] = (pd.Timestamp('2022-10-02') - df['DT_NASCIMENTO']).dt.days // 365
    df = df[df['DS_SIT_TOT_TURNO'] != '#NULO']
    df = df[df['DS_GENERO'] != 'NÃO DIVULGÁVEL']
    df['RESULTADO'] = df['DS_SIT_TOT_TURNO'].apply(
        lambda x: 'ELEITO' if 'ELEITO' in x else ('2º TURNO' if '2º TURNO' in x else 'NÃO ELEITO')
    )
    return df

df = load_data()

# Título
st.title("🗳️ Eleições 2022 — Análise de Candidatos")
st.markdown("Análise exploratória dos candidatos às eleições brasileiras de 2022.")

# Filtro de estado
estados = ['BRASIL'] + sorted(df['SG_UF'].unique().tolist())
estado_selecionado = st.sidebar.selectbox("Selecione o estado", estados)

if estado_selecionado != 'BRASIL':
    df = df[df['SG_UF'] == estado_selecionado]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**{len(df):,}** candidatos selecionados")

# Métricas
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Candidatos", f"{len(df):,}")
col2.metric("Eleitos", f"{(df['RESULTADO'] == 'ELEITO').sum():,}")
col3.metric("% Mulheres", f"{(df['DS_GENERO'] == 'FEMININO').mean()*100:.1f}%")
col4.metric("Idade Média", f"{df['IDADE'].mean():.0f} anos")

st.markdown("---")

# Gráfico 1 — Candidatos por cargo
fig1 = px.bar(
    df['DS_CARGO'].value_counts().reset_index(),
    x='count', y='DS_CARGO', orientation='h',
    title='Candidatos por Cargo',
    labels={'count': 'Quantidade', 'DS_CARGO': 'Cargo'}
)
fig1.update_layout(yaxis={'categoryorder': 'total ascending'})

# Gráfico 2 — Resultado por gênero
genero_resultado = df.groupby(['DS_GENERO', 'RESULTADO']).size().reset_index(name='count')
fig2 = px.bar(
    genero_resultado,
    x='DS_GENERO', y='count', color='RESULTADO', barmode='group',
    title='Resultado por Gênero',
    labels={'count': 'Quantidade', 'DS_GENERO': 'Gênero'}
)

col1, col2 = st.columns(2)
col1.plotly_chart(fig1, use_container_width=True)
col2.plotly_chart(fig2, use_container_width=True)

# Gráfico 3 — Top 15 partidos que mais elegeram
eleitos = df[df['RESULTADO'] == 'ELEITO']
top_partidos = eleitos['SG_PARTIDO'].value_counts().head(15).reset_index()
fig3 = px.bar(
    top_partidos,
    x='count', y='SG_PARTIDO', orientation='h',
    title='Top 15 Partidos que Mais Elegeram',
    labels={'count': 'Eleitos', 'SG_PARTIDO': 'Partido'}
)
fig3.update_layout(yaxis={'categoryorder': 'total ascending'})

# Gráfico 4 — Escolaridade
escolaridade = df['DS_GRAU_INSTRUCAO'].value_counts().reset_index()
fig4 = px.bar(
    escolaridade,
    x='count', y='DS_GRAU_INSTRUCAO', orientation='h',
    title='Escolaridade dos Candidatos',
    labels={'count': 'Quantidade', 'DS_GRAU_INSTRUCAO': 'Grau de Instrução'}
)
fig4.update_layout(yaxis={'categoryorder': 'total ascending'})

col1, col2 = st.columns(2)
col1.plotly_chart(fig3, use_container_width=True)
col2.plotly_chart(fig4, use_container_width=True)

# Gráfico 5 — Idade por cargo
fig5 = px.box(
    df, x='DS_CARGO', y='IDADE',
    title='Distribuição de Idade por Cargo',
    labels={'DS_CARGO': 'Cargo', 'IDADE': 'Idade'}
)
fig5.update_layout(xaxis_tickangle=-45)

# Gráfico 6 — Distribuição racial
raca_resultado = df.groupby(['DS_COR_RACA', 'RESULTADO']).size().reset_index(name='count')
fig6 = px.bar(
    raca_resultado,
    x='DS_COR_RACA', y='count', color='RESULTADO', barmode='group',
    title='Distribuição Racial — Eleitos vs Não Eleitos',
    labels={'count': 'Quantidade', 'DS_COR_RACA': 'Cor/Raça'}
)
fig6.update_layout(xaxis_tickangle=-45)

col1, col2 = st.columns(2)
col1.plotly_chart(fig5, use_container_width=True)
col2.plotly_chart(fig6, use_container_width=True)

# Gráfico 7 — Proporção de mulheres eleitas por estado
mulheres_eleitas = df[df['RESULTADO'] == 'ELEITO'].groupby('SG_UF')['DS_GENERO'].apply(
    lambda x: (x == 'FEMININO').sum() / len(x) * 100
).reset_index(name='PCT_MULHERES')
fig7 = px.bar(
    mulheres_eleitas.sort_values('PCT_MULHERES', ascending=False),
    x='SG_UF', y='PCT_MULHERES',
    title='Proporção de Mulheres Eleitas por Estado',
    labels={'PCT_MULHERES': '% Mulheres Eleitas', 'SG_UF': 'Estado'}
)
st.plotly_chart(fig7, use_container_width=True)

st.markdown("---")
st.caption("Fonte: TSE — Tribunal Superior Eleitoral | Dados abertos eleições 2022")
