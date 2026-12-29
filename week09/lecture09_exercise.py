# Lecture 9 - Class Exercise
# World Happiness dashboard + a chart with a diverging colour scale
# Run locally with:  streamlit run week09/lecture09_exercise.py

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data ingestion: path relative to this file, so it works locally and on Community Cloud
DATA = Path(__file__).resolve().parent.parent / 'data' / 'world_happiness_2023.csv'
df = pd.read_csv(DATA)
df.columns = ['Country', 'Region', 'Score', 'GDP', 'Social_Support',
              'Life_Expectancy', 'Freedom', 'Generosity', 'Corruption']

# The meaningful midpoint of the diverging chart: the average of all countries
global_avg = df['Score'].mean()
df['Diff'] = df['Score'] - global_avg

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)

# Filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean() - global_avg:+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1, 'Score')['Country'].values[0])

st.divider()

# Chart 1: top N countries (from the lecture)
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white',
             title=f'Happiest {len(top)} Countries in 2023 - {selected_region}',
             height=600)
fig.update_layout(title_font=dict(family='Arial', size=16, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))
st.plotly_chart(fig, width='stretch')

st.divider()

# Chart 2 (exercise): difference from the global average, diverging colour scale
# All regions -> one bar per region; one region -> one bar per country in it
if selected_region == 'All Regions':
    level, diff = 'Region', df.groupby('Region', as_index=False)['Diff'].mean()
    limit = diff['Diff'].abs().max()
else:
    level, diff = 'Country', filtered[['Country', 'Diff']]
    limit = df['Diff'].abs().max()      # same colour range for every region, so they compare
diff = diff.sort_values('Diff')

above = int((diff['Diff'] > 0).sum())
group = 'regions' if level == 'Region' else f'countries in {selected_region}'

fig_diff = px.bar(diff, x='Diff', y=level, orientation='h',
                  color='Diff',
                  color_continuous_scale='RdBu',        # red = below, blue = above (CVD-safe)
                  color_continuous_midpoint=0,          # white = global average
                  range_color=[-limit, limit],
                  text='Diff',
                  labels={'Diff': 'Points above / below the global average', level: ''},
                  template='plotly_white',
                  title=f'{above} of {len(diff)} {group} score above the global average',
                  height=max(320, 120 + 34 * len(diff)))
fig_diff.update_traces(texttemplate='%{x:+.2f}', textposition='outside', cliponaxis=False,
                       marker_line=dict(color='#888888', width=0.5),
                       hovertemplate='%{y}: %{x:+.2f}<extra></extra>')

# Label the midpoint (no fixed text colour, so it stays readable in light and dark mode)
fig_diff.add_vline(x=0, line_color='grey', line_width=2)
fig_diff.add_annotation(x=0, y=1, yref='paper', yanchor='bottom', showarrow=False,
                        text=f'<b>Midpoint = global average ({global_avg:.2f})</b>',
                        font=dict(family='Arial', size=13))

fig_diff.update_layout(title_font=dict(family='Arial', size=16, color='slategrey'),
                       margin=dict(t=90),
                       xaxis=dict(range=[-limit * 1.2, limit * 1.2], zeroline=False),
                       coloraxis_colorbar=dict(title='vs global<br>average', thickness=15))
st.plotly_chart(fig_diff, width='stretch')

st.divider()
st.caption("Built with Streamlit + Plotly")
