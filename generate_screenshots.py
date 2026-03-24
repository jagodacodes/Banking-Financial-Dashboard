"""
Generate static dashboard screenshots for outputs/ folder.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('/home/claude/banking-financial-dashboard/data/banking_kpis.csv')

BANKS = ['ING', 'BNP Paribas', 'Deutsche Bank']
YEARS = sorted(df['Year'].unique())
COLORS = {
    'ING':           '#FF6200',
    'BNP Paribas':   '#00965E',
    'Deutsche Bank': '#0018A8',
    'bg':            '#f4f6f9',
    'dark':          '#1a1a2e',
    'light':         'white',
}

plt.rcParams.update({
    'font.family': 'sans-serif',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'figure.facecolor': COLORS['bg'],
})

OUT = '/home/claude/banking-financial-dashboard/outputs'

# ─────────────────────────────────────────────────────────────
# SCREENSHOT 1: KPI Scorecard Overview
# ─────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(16, 9), facecolor=COLORS['bg'])

# Header
ax_header = fig.add_axes([0, 0.88, 1, 0.12])
ax_header.set_facecolor(COLORS['dark'])
ax_header.axis('off')
ax_header.text(0.03, 0.55, '🏦  European Banking Dashboard',
               color='white', fontsize=20, fontweight='800', va='center')
ax_header.text(0.03, 0.2, 'Financial KPI Analysis — ING · BNP Paribas · Deutsche Bank · 2018–2023',
               color='white', fontsize=10, alpha=0.7, va='center')

# KPI Cards
kpis = [
    ('ROE (%)',            'ROE_pct',            '{:.1f}%'),
    ('Cost-to-Income (%)', 'Cost_to_Income_pct', '{:.1f}%'),
    ('CET1 Ratio (%)',     'CET1_Ratio_pct',     '{:.1f}%'),
    ('NPL Ratio (%)',      'NPL_Ratio_pct',       '{:.1f}%'),
]
good = {'ROE_pct': 'high', 'Cost_to_Income_pct': 'low',
        'CET1_Ratio_pct': 'high', 'NPL_Ratio_pct': 'low'}

for bi, bank in enumerate(BANKS):
    y_top = 0.82 - bi * 0.26
    # Bank label
    ax_b = fig.add_axes([0.01, y_top - 0.04, 0.10, 0.22])
    ax_b.axis('off')
    ax_b.text(0.5, 0.5, bank, color=COLORS[bank], fontsize=11,
              fontweight='800', ha='center', va='center')

    for ki, (label, col, fmt) in enumerate(kpis):
        x_left = 0.12 + ki * 0.215
        ax_c = fig.add_axes([x_left, y_top - 0.02, 0.19, 0.20])
        ax_c.set_facecolor('white')
        ax_c.axis('off')
        for spine in ax_c.spines.values():
            spine.set_visible(False)

        val = df[(df['Bank']==bank) & (df['Year']==2023)][col].values[0]
        prev = df[(df['Bank']==bank) & (df['Year']==2022)][col].values[0]
        delta = val - prev
        is_good = (delta > 0 and good[col] == 'high') or (delta < 0 and good[col] == 'low')
        delta_color = '#27ae60' if is_good else '#e74c3c'
        arrow = '▲' if delta > 0 else '▼'

        # Top color bar
        ax_c.add_patch(FancyBboxPatch((0.0, 0.85), 1.0, 0.12,
                                      boxstyle="square,pad=0",
                                      facecolor=COLORS[bank], transform=ax_c.transAxes))
        ax_c.text(0.5, 0.62, fmt.format(val),
                  color=COLORS[bank], fontsize=18, fontweight='800',
                  ha='center', va='center', transform=ax_c.transAxes)
        ax_c.text(0.5, 0.38, label,
                  color='#555', fontsize=8, ha='center', va='center',
                  transform=ax_c.transAxes)
        ax_c.text(0.5, 0.18, f'{arrow} {abs(delta):.2f} vs 2022',
                  color=delta_color, fontsize=8, ha='center', va='center',
                  transform=ax_c.transAxes, fontweight='600')

# Section title
ax_t = fig.add_axes([0.01, 0.84, 0.5, 0.04])
ax_t.axis('off')
ax_t.text(0.02, 0.5, '2023 KPI SNAPSHOT VS 2022',
          color='#2B2D42', fontsize=10, fontweight='700', va='center',
          )

plt.savefig(f'{OUT}/dashboard_kpi_scorecard.png', dpi=150, bbox_inches='tight',
            facecolor=COLORS['bg'])
plt.close()
print("✓ KPI Scorecard saved")

# ─────────────────────────────────────────────────────────────
# SCREENSHOT 2: Trend Chart — ROE + Radar-style comparison
# ─────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=COLORS['bg'])
fig.patch.set_facecolor(COLORS['bg'])

# LEFT: ROE Trend
ax = axes[0]
ax.set_facecolor('white')
for bank in BANKS:
    bdf = df[df['Bank']==bank].sort_values('Year')
    ax.plot(bdf['Year'], bdf['ROE_pct'], marker='o', linewidth=2.5,
            color=COLORS[bank], label=bank, markersize=6)
    ax.fill_between(bdf['Year'], bdf['ROE_pct'], alpha=0.05, color=COLORS[bank])

ax.axhline(10, color='#F4A261', linewidth=1.5, linestyle='--', alpha=0.8, label='10% benchmark')
ax.axvspan(2019.5, 2020.5, alpha=0.08, color='grey')
ax.text(2020, ax.get_ylim()[0] if ax.get_ylim()[0] > -15 else -12,
        'COVID', fontsize=8, color='grey', ha='center')
ax.set_title('Return on Equity (%) — 2018–2023', fontsize=13, fontweight='700',
             color='#2B2D42', pad=10)
ax.set_ylabel('ROE (%)')
ax.set_xticks(YEARS)
ax.legend(fontsize=9)
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# RIGHT: Cost-to-Income trend
ax2 = axes[1]
ax2.set_facecolor('white')
for bank in BANKS:
    bdf = df[df['Bank']==bank].sort_values('Year')
    ax2.plot(bdf['Year'], bdf['Cost_to_Income_pct'], marker='s', linewidth=2.5,
             color=COLORS[bank], label=bank, markersize=6)

ax2.axhline(60, color='#F4A261', linewidth=1.5, linestyle='--', alpha=0.8, label='60% efficiency target')
ax2.axvspan(2019.5, 2020.5, alpha=0.08, color='grey')
ax2.set_title('Cost-to-Income Ratio (%) — 2018–2023', fontsize=13, fontweight='700',
              color='#2B2D42', pad=10)
ax2.set_ylabel('Cost-to-Income (%)')
ax2.set_xticks(YEARS)
ax2.legend(fontsize=9)
ax2.grid(axis='y', alpha=0.3, linestyle='--')
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

plt.suptitle('Trend Analysis — Profitability & Efficiency', fontsize=14,
             fontweight='800', color='#2B2D42', y=1.01)
plt.tight_layout()
plt.savefig(f'{OUT}/dashboard_trend_charts.png', dpi=150, bbox_inches='tight',
            facecolor=COLORS['bg'])
plt.close()
print("✓ Trend charts saved")

# ─────────────────────────────────────────────────────────────
# SCREENSHOT 3: Net Profit Waterfall (bar-style per bank)
# ─────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5), facecolor=COLORS['bg'])
fig.patch.set_facecolor(COLORS['bg'])

for i, bank in enumerate(BANKS):
    ax = axes[i]
    ax.set_facecolor('white')
    bdf = df[df['Bank']==bank].sort_values('Year')
    colors_bar = ['#27ae60' if v >= 0 else '#e74c3c' for v in bdf['Net_Profit_BnEUR']]
    bars = ax.bar(bdf['Year'].astype(str), bdf['Net_Profit_BnEUR'],
                  color=colors_bar, alpha=0.85, edgecolor='white', linewidth=1.5)
    for bar, val in zip(bars, bdf['Net_Profit_BnEUR']):
        ypos = val + 0.1 if val >= 0 else val - 0.4
        ax.text(bar.get_x() + bar.get_width()/2, ypos,
                f'{val:.1f}B', ha='center', fontsize=8, fontweight='700',
                color='#333')
    ax.axhline(0, color='#333', linewidth=0.8)
    ax.set_title(bank, fontsize=12, fontweight='800', color=COLORS[bank], pad=8)
    ax.set_ylabel('€ Billion' if i == 0 else '')
    ax.tick_params(axis='x', labelsize=8)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

plt.suptitle('Net Profit Trajectory (€Bn) — 2018–2023', fontsize=14,
             fontweight='800', color='#2B2D42', y=1.01)
plt.tight_layout()
plt.savefig(f'{OUT}/dashboard_net_profit.png', dpi=150, bbox_inches='tight',
            facecolor=COLORS['bg'])
plt.close()
print("✓ Net profit saved")

# ─────────────────────────────────────────────────────────────
# SCREENSHOT 4: KPI Heatmap — Cost-to-Income
# ─────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 4), facecolor=COLORS['bg'])
fig.patch.set_facecolor(COLORS['bg'])
ax.set_facecolor('white')

pivot = df.pivot_table(index='Bank', columns='Year', values='Cost_to_Income_pct')
cmap = plt.cm.RdYlGn_r
norm = plt.Normalize(pivot.values.min(), pivot.values.max())

for i, bank in enumerate(pivot.index):
    for j, year in enumerate(pivot.columns):
        val = pivot.loc[bank, year]
        color = cmap(norm(val))
        ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color=color))
        text_color = 'white' if norm(val) > 0.7 or norm(val) < 0.25 else 'black'
        ax.text(j, i, f'{val:.1f}%', ha='center', va='center',
                fontsize=11, fontweight='700', color=text_color)

ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns, fontsize=11)
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels(pivot.index, fontsize=11, fontweight='600')
ax.set_xlim(-0.5, len(pivot.columns)-0.5)
ax.set_ylim(-0.5, len(pivot.index)-0.5)
ax.set_title('KPI Heatmap — Cost-to-Income Ratio (%) · Lower is Better',
             fontsize=13, fontweight='800', color='#2B2D42', pad=12)
sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
sm.set_array([])
plt.colorbar(sm, ax=ax, label='Cost-to-Income (%)', shrink=0.8)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.spines['bottom'].set_visible(False)

plt.tight_layout()
plt.savefig(f'{OUT}/dashboard_heatmap.png', dpi=150, bbox_inches='tight',
            facecolor=COLORS['bg'])
plt.close()
print("✓ Heatmap saved")

print("\nAll 4 screenshots saved to outputs/")
