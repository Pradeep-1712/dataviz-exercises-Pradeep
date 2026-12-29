# app_pages/discounts.py — Diagnose: "How do discounts affect profit?"
# Squiggle level 3: one level DOWN from products — from sub-categories to order lines
import streamlit as st
from utils import load_data, kpis

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"

discounted = df[df['discount'] > 0]
full_price = df[df['discount'] == 0]
disc, full = kpis(discounted), kpis(full_price)

sales_share = disc['sales'] / df['sales'].sum()
margin_gap = (disc['margin'] - full['margin']) * 100        # percentage points
loss_lines = df['profit'].lt(0).sum()

st.title('How do discounts affect profit?')
st.caption(f'All Superstore order lines, {period}. '
           'Discounted = any discount above 0%; full price = no discount.')

# KPI band — the page's question in three numbers
c1, c2, c3 = st.columns(3)
c1.metric('Share of sales sold at a discount', f'{sales_share:.1%}',
          border=True, height='stretch')
# blue = good, orange = needs attention (same rule as the Overview)
c2.metric('Margin on discounted lines', f"{disc['margin']:.1%}",
          f'{margin_gap:+.1f} pts vs full price',
          delta_color='blue' if margin_gap >= 0 else 'orange',
          border=True, height='stretch')
c3.metric('Loss-making order lines', f'{loss_lines:,} of {len(df):,}',
          border=True, height='stretch')
