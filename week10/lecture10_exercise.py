# Lecture 10 - Class Exercise
# CO2 dashboard with filters + a KPI row above the charts
# Run locally with:  streamlit run week10/lecture10_exercise.py

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --- Page configuration and title -------------------------------------------
st.set_page_config(page_title="CO2 Emissions Dashboard", page_icon="🌱", layout="wide")
st.title("🌱 CO2 Emissions Explorer")
st.caption("Source: [Our World in Data — CO₂ emissions](https://ourworldindata.org/co2-emissions)")


# --- Data ingestion (cached, so the CSV is not re-read on every interaction) --
@st.cache_data
def load_data():
    path = Path(__file__).resolve().parent.parent / 'data' / 'co2_emissions.csv'
    return pd.read_csv(path)


df = load_data()

# --- Sidebar filters ---------------------------------------------------------
with st.sidebar:
    st.header("Filters")

    regions = ['All regions'] + sorted(df['Region'].unique())
    selected_region = st.selectbox("Region", regions)

    # chained filter: the region narrows the country list
    if selected_region == 'All regions':
        country_options = sorted(df['Country'].unique())
    else:
        country_options = sorted(df[df['Region'] == selected_region]['Country'].unique())

    selected_countries = st.multiselect("Countries", country_options, default=country_options[:3])
    if not selected_countries:
        st.warning("Select at least one country.")
        st.stop()

    year_range = st.slider("Year range", int(df['Year'].min()), int(df['Year'].max()), (2000, 2022))

    st.divider()
    metric = st.radio("Metric", ["Total CO2 (Mt)", "CO2 per capita"])

# --- Filter the data ---------------------------------------------------------
first_year, last_year = year_range
filtered = df[df['Country'].isin(selected_countries) & df['Year'].between(first_year, last_year)]

y_col = 'CO2_Mt' if metric == "Total CO2 (Mt)" else 'CO2_per_capita'
y_label = 'CO2 Emissions (Mt)' if y_col == 'CO2_Mt' else 'CO2 per Capita'

st.caption(f"{len(selected_countries)} countries | {selected_region} | "
           f"{first_year}–{last_year} | {metric}")

# --- KPI row (exercise) ------------------------------------------------------
# The KPIs always use total CO2 (Mt): per-capita values cannot be summed across countries
last = filtered[filtered['Year'] == last_year]
total_last = last['CO2_Mt'].sum()
total_first = filtered.loc[filtered['Year'] == first_year, 'CO2_Mt'].sum()
top = last.loc[last['CO2_Mt'].idxmax()]

# Horizontal container: each card is as wide as its value needs, so long names are not cut off
card = dict(border=True, width='content', height='stretch')
with st.container(horizontal=True):
    st.metric(f"Total CO2 in {last_year}", f"{total_last:,.0f} Mt", **card)

    if first_year == last_year:         # one year only: there is no change to show
        st.metric("Change over the period", "n/a", help="Select a range of at least two years.", **card)
    else:
        st.metric(f"Change {first_year}–{last_year}", f"{total_last / total_first - 1:+.1%}",
                  delta=f"{total_last - total_first:+,.0f} Mt",
                  delta_color='inverse',  # rising emissions are bad, so an increase is red
                  **card)

    st.metric(f"Highest emitter in {last_year}", top['Country'],
              delta=f"{top['CO2_Mt']:,.0f} Mt", delta_color='off', delta_arrow='off',  # a value, not a change
              **card)

# --- Charts ------------------------------------------------------------------
col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(filtered, x='Year', y=y_col, color='Country',
                   markers=first_year == last_year,       # a single year needs a visible point
                   labels={y_col: y_label},
                   title=f'{metric} over time',
                   template='plotly_white',
                   hover_name='Country', hover_data={'Country': False},
                   color_discrete_sequence=px.colors.qualitative.Safe)
    fig1.update_layout(font=dict(family='Arial'),
                       xaxis=dict(title='', tickformat='d'),
                       yaxis=dict(rangemode='tozero'),
                       legend=dict(orientation='h', title='', y=-0.15))
    st.plotly_chart(fig1, width='stretch')

with col2:
    latest = last.sort_values(y_col)
    fig2 = px.bar(latest, x=y_col, y='Country', orientation='h',
                  color_discrete_sequence=['#2E75B6'], labels={y_col: y_label, 'Country': ''},
                  title=f"{last_year} ranking",
                  template='plotly_white')
    fig2.update_layout(font=dict(family='Arial'),
                       xaxis=dict(range=[0, latest[y_col].max() * 1.15]))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, width='stretch')
