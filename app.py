"""
Banking Financial Dashboard
Comparing ING, BNP Paribas & Deutsche Bank — 2018–2023
Author: Jagoda Leszczynska
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, callback
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────
df = pd.read_csv('data/banking_kpis.csv')

BANKS = df['Bank'].unique().tolist()
YEARS = sorted(df['Year'].unique().tolist())

BANK_COLORS = {
    'ING':            '#FF6200',   # ING orange
    'BNP Paribas':    '#00965E',   # BNP green
    'Deutsche Bank':  '#0018A8',   # DB blue
}

KPI_META = {
    'ROE_pct':            {'label': 'Return on Equity (%)',      'format': '{:.1f}%', 'good': 'high', 'suffix': '%'},
    'ROA_pct':            {'label': 'Return on Assets (%)',      'format': '{:.2f}%', 'good': 'high', 'suffix': '%'},
    'CET1_Ratio_pct':     {'label': 'CET1 Capital Ratio (%)',    'format': '{:.1f}%', 'good': 'high', 'suffix': '%'},
    'NPL_Ratio_pct':      {'label': 'NPL Ratio (%)',             'format': '{:.1f}%', 'good': 'low',  'suffix': '%'},
    'Cost_to_Income_pct': {'label': 'Cost-to-Income Ratio (%)',  'format': '{:.1f}%', 'good': 'low',  'suffix': '%'},
    'NIM_pct':            {'label': 'Net Interest Margin (%)',   'format': '{:.2f}%', 'good': 'high', 'suffix': '%'},
    'Net_Profit_BnEUR':   {'label': 'Net Profit (€Bn)',          'format': '{:.1f}B', 'good': 'high', 'suffix': 'B'},
    'Total_Assets_BnEUR': {'label': 'Total Assets (€Bn)',        'format': '{:.0f}B', 'good': 'high', 'suffix': 'B'},
}

# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────
def make_kpi_card(bank, metric, latest_year=2023):
    row = df[(df['Bank'] == bank) & (df['Year'] == latest_year)]
    prev = df[(df['Bank'] == bank) & (df['Year'] == latest_year - 1)]
    if row.empty:
        return html.Div('N/A')
    val = row[metric].values[0]
    prev_val = prev[metric].values[0] if not prev.empty else val
    delta = val - prev_val
    meta = KPI_META[metric]
    good = meta['good']
    delta_color = '#27ae60' if (delta > 0 and good == 'high') or (delta < 0 and good == 'low') else '#e74c3c'
    arrow = '▲' if delta > 0 else '▼'
    return html.Div([
        html.Div(meta['label'], style={'fontSize': '11px', 'color': '#888', 'marginBottom': '4px'}),
        html.Div(meta['format'].format(val),
                 style={'fontSize': '22px', 'fontWeight': '700', 'color': BANK_COLORS[bank]}),
        html.Div(f'{arrow} {abs(delta):.2f}{meta["suffix"]} vs {latest_year-1}',
                 style={'fontSize': '11px', 'color': delta_color, 'marginTop': '2px'}),
    ], style={
        'background': 'white',
        'borderRadius': '10px',
        'padding': '14px 18px',
        'boxShadow': '0 2px 8px rgba(0,0,0,0.07)',
        'borderTop': f'3px solid {BANK_COLORS[bank]}',
        'minWidth': '140px',
        'flex': '1',
    })


def trend_chart(banks, metric):
    fig = go.Figure()
    meta = KPI_META[metric]
    for bank in banks:
        bdf = df[df['Bank'] == bank].sort_values('Year')
        fig.add_trace(go.Scatter(
            x=bdf['Year'], y=bdf[metric],
            mode='lines+markers',
            name=bank,
            line=dict(color=BANK_COLORS[bank], width=2.5),
            marker=dict(size=7),
            hovertemplate=f'<b>{bank}</b><br>Year: %{{x}}<br>{meta["label"]}: %{{y:.2f}}{meta["suffix"]}<extra></extra>'
        ))
    # COVID annotation
    fig.add_vrect(x0=2019.5, x1=2020.5, fillcolor='rgba(200,200,200,0.15)',
                  line_width=0, annotation_text='COVID-19', annotation_position='top left',
                  annotation_font_size=10, annotation_font_color='#999')
    fig.update_layout(
        title=dict(text=meta['label'], font=dict(size=14, color='#2B2D42'), x=0),
        plot_bgcolor='white', paper_bgcolor='white',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=40, r=20, t=50, b=40),
        hovermode='x unified',
        xaxis=dict(showgrid=False, tickvals=YEARS),
        yaxis=dict(gridcolor='#f0f0f0'),
        font=dict(family='Inter, sans-serif'),
    )
    return fig


def radar_chart(year):
    # Normalize metrics to 0-1 for radar
    metrics = ['ROE_pct', 'ROA_pct', 'CET1_Ratio_pct', 'NIM_pct']
    inverted = ['NPL_Ratio_pct', 'Cost_to_Income_pct']
    all_metrics = metrics + inverted
    labels = [KPI_META[m]['label'].replace(' (%)', '').replace(' (€Bn)', '') for m in all_metrics]

    ydf = df[df['Year'] == year]
    fig = go.Figure()

    for bank in BANKS:
        brow = ydf[ydf['Bank'] == bank]
        if brow.empty:
            continue
        vals = []
        for m in all_metrics:
            col_min = df[m].min()
            col_max = df[m].max()
            raw = brow[m].values[0]
            norm = (raw - col_min) / (col_max - col_min + 1e-9)
            if m in inverted:
                norm = 1 - norm
            vals.append(round(norm, 3))
        vals_closed = vals + [vals[0]]
        labels_closed = labels + [labels[0]]
        fig.add_trace(go.Scatterpolar(
            r=vals_closed, theta=labels_closed,
            fill='toself', name=bank,
            line=dict(color=BANK_COLORS[bank], width=2),
            fillcolor=BANK_COLORS[bank],
            opacity=0.2,
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1], tickfont=dict(size=9))),
        title=dict(text=f'Overall Health Score — {year}', font=dict(size=14), x=0.5),
        showlegend=True,
        legend=dict(orientation='h', y=-0.15, x=0.5, xanchor='center'),
        paper_bgcolor='white',
        margin=dict(l=40, r=40, t=50, b=60),
        font=dict(family='Inter, sans-serif'),
    )
    return fig


def waterfall_profitability(bank):
    bdf = df[df['Bank'] == bank].sort_values('Year')
    fig = go.Figure(go.Waterfall(
        name='Net Profit',
        orientation='v',
        x=bdf['Year'].astype(str).tolist(),
        y=bdf['Net_Profit_BnEUR'].tolist(),
        connector=dict(line=dict(color='#ccc', width=1)),
        increasing=dict(marker_color='#27ae60'),
        decreasing=dict(marker_color='#e74c3c'),
        totals=dict(marker_color=BANK_COLORS[bank]),
        texttemplate='%{y:.1f}B',
        textposition='outside',
    ))
    fig.update_layout(
        title=dict(text=f'{bank} — Net Profit (€Bn)', font=dict(size=14), x=0),
        plot_bgcolor='white', paper_bgcolor='white',
        yaxis=dict(title='€ Billion', gridcolor='#f0f0f0'),
        xaxis=dict(showgrid=False),
        margin=dict(l=40, r=20, t=50, b=40),
        font=dict(family='Inter, sans-serif'),
    )
    return fig


# ─────────────────────────────────────────────
# LAYOUT
# ─────────────────────────────────────────────
app = dash.Dash(__name__, title='Banking KPI Dashboard')

STYLE_PAGE = {
    'fontFamily': 'Inter, Segoe UI, sans-serif',
    'backgroundColor': '#f4f6f9',
    'minHeight': '100vh',
    'padding': '0',
}

STYLE_HEADER = {
    'background': 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
    'color': 'white',
    'padding': '28px 40px',
    'marginBottom': '0',
}

STYLE_SECTION = {
    'background': 'white',
    'borderRadius': '12px',
    'padding': '24px 28px',
    'marginBottom': '20px',
    'boxShadow': '0 2px 8px rgba(0,0,0,0.06)',
}

STYLE_LABEL = {
    'fontSize': '12px',
    'fontWeight': '600',
    'color': '#555',
    'marginBottom': '6px',
    'textTransform': 'uppercase',
    'letterSpacing': '0.5px',
}

app.layout = html.Div(style=STYLE_PAGE, children=[

    # ── HEADER ──────────────────────────────
    html.Div(style=STYLE_HEADER, children=[
        html.Div([
            html.H1('🏦 European Banking Dashboard',
                    style={'margin': '0 0 6px 0', 'fontSize': '26px', 'fontWeight': '700'}),
            html.P('Financial KPI Analysis — ING · BNP Paribas · Deutsche Bank · 2018–2023',
                   style={'margin': 0, 'opacity': '0.75', 'fontSize': '14px'}),
        ]),
        html.Div([
            html.Span('Data source: Annual Reports (ING Group, BNP Paribas, Deutsche Bank)',
                      style={'fontSize': '11px', 'opacity': '0.5'}),
        ], style={'marginTop': '10px'}),
    ]),

    html.Div(style={'padding': '24px 40px'}, children=[

        # ── CONTROLS ────────────────────────
        html.Div(style={**STYLE_SECTION, 'display': 'flex', 'gap': '32px', 'alignItems': 'flex-end'}, children=[
            html.Div([
                html.Div('Select Banks', style=STYLE_LABEL),
                dcc.Checklist(
                    id='bank-filter',
                    options=[{'label': html.Span(b, style={'color': BANK_COLORS[b], 'fontWeight': '600',
                                                            'marginLeft': '6px'}), 'value': b} for b in BANKS],
                    value=BANKS,
                    inline=True,
                    style={'display': 'flex', 'gap': '20px'},
                    inputStyle={'marginRight': '4px'},
                ),
            ]),
            html.Div([
                html.Div('Select Metric', style=STYLE_LABEL),
                dcc.Dropdown(
                    id='metric-selector',
                    options=[{'label': v['label'], 'value': k} for k, v in KPI_META.items()],
                    value='ROE_pct',
                    clearable=False,
                    style={'width': '260px', 'fontSize': '13px'},
                ),
            ]),
            html.Div([
                html.Div('Radar Year', style=STYLE_LABEL),
                dcc.Slider(
                    id='year-slider',
                    min=min(YEARS), max=max(YEARS), step=1,
                    value=2023,
                    marks={y: str(y) for y in YEARS},
                    tooltip={'placement': 'bottom', 'always_visible': False},
                ),
            ], style={'flex': '1', 'minWidth': '260px'}),
        ]),

        # ── KPI SCORECARDS ───────────────────
        html.Div(id='kpi-cards-section'),

        # ── MAIN CHARTS ROW 1 ───────────────
        html.Div(style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '20px', 'marginBottom': '20px'}, children=[
            html.Div(style=STYLE_SECTION, children=[dcc.Graph(id='trend-chart', config={'displayModeBar': False})]),
            html.Div(style=STYLE_SECTION, children=[dcc.Graph(id='radar-chart', config={'displayModeBar': False})]),
        ]),

        # ── PROFITABILITY WATERFALL ──────────
        html.Div(style=STYLE_SECTION, children=[
            html.Div('Net Profit Trajectory by Bank', style={'fontSize': '13px', 'fontWeight': '700',
                                                               'color': '#2B2D42', 'marginBottom': '16px',
                                                               'textTransform': 'uppercase', 'letterSpacing': '0.5px'}),
            html.Div(style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr 1fr', 'gap': '16px'}, children=[
                dcc.Graph(id=f'waterfall-{bank.lower().replace(" ", "-")}',
                          figure=waterfall_profitability(bank),
                          config={'displayModeBar': False})
                for bank in BANKS
            ]),
        ]),

        # ── HEATMAP ─────────────────────────
        html.Div(style=STYLE_SECTION, children=[
            html.Div('KPI Heatmap — All Banks & Years', style={'fontSize': '13px', 'fontWeight': '700',
                                                                  'color': '#2B2D42', 'marginBottom': '16px',
                                                                  'textTransform': 'uppercase', 'letterSpacing': '0.5px'}),
            html.Div([
                html.Div('Select KPI for heatmap:', style={**STYLE_LABEL, 'display': 'inline-block', 'marginRight': '12px'}),
                dcc.Dropdown(
                    id='heatmap-metric',
                    options=[{'label': v['label'], 'value': k} for k, v in KPI_META.items()],
                    value='Cost_to_Income_pct',
                    clearable=False,
                    style={'width': '260px', 'display': 'inline-block', 'fontSize': '13px', 'verticalAlign': 'middle'},
                ),
            ], style={'marginBottom': '12px'}),
            dcc.Graph(id='heatmap-chart', config={'displayModeBar': False}),
        ]),

        # ── FOOTER ──────────────────────────
        html.Div(style={'textAlign': 'center', 'padding': '20px', 'color': '#aaa', 'fontSize': '11px'}, children=[
            html.P('Data sourced from ING Group, BNP Paribas, and Deutsche Bank Annual Reports 2018–2023. '
                   'All figures in € billions unless stated. For analytical purposes only.'),
        ]),
    ]),
])


# ─────────────────────────────────────────────
# CALLBACKS
# ─────────────────────────────────────────────

@app.callback(
    Output('kpi-cards-section', 'children'),
    Input('bank-filter', 'value'),
)
def update_kpi_cards(selected_banks):
    if not selected_banks:
        return html.Div('Select at least one bank.', style={'color': '#aaa'})
    key_metrics = ['ROE_pct', 'Cost_to_Income_pct', 'CET1_Ratio_pct', 'NPL_Ratio_pct']
    rows = []
    for bank in selected_banks:
        row = html.Div([
            html.Div(bank, style={'fontSize': '13px', 'fontWeight': '700', 'color': BANK_COLORS[bank],
                                   'marginBottom': '8px', 'width': '120px', 'alignSelf': 'center'}),
            *[make_kpi_card(bank, m) for m in key_metrics],
        ], style={'display': 'flex', 'gap': '12px', 'marginBottom': '10px', 'alignItems': 'stretch'})
        rows.append(row)
    return html.Div(style={**STYLE_SECTION, 'marginBottom': '20px'}, children=[
        html.Div('2023 KPI Snapshot vs 2022', style={'fontSize': '13px', 'fontWeight': '700',
                                                       'color': '#2B2D42', 'marginBottom': '16px',
                                                       'textTransform': 'uppercase', 'letterSpacing': '0.5px'}),
        *rows,
    ])


@app.callback(
    Output('trend-chart', 'figure'),
    Input('bank-filter', 'value'),
    Input('metric-selector', 'value'),
)
def update_trend(selected_banks, metric):
    banks = selected_banks or BANKS
    return trend_chart(banks, metric)


@app.callback(
    Output('radar-chart', 'figure'),
    Input('year-slider', 'value'),
)
def update_radar(year):
    return radar_chart(year)


@app.callback(
    Output('heatmap-chart', 'figure'),
    Input('heatmap-metric', 'value'),
)
def update_heatmap(metric):
    meta = KPI_META[metric]
    pivot = df.pivot_table(index='Bank', columns='Year', values=metric)
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale='RdYlGn' if meta['good'] == 'high' else 'RdYlGn_r',
        text=[[f'{v:.2f}%' if meta['suffix'] == '%' else f'{v:.1f}B' for v in row] for row in pivot.values],
        texttemplate='%{text}',
        textfont=dict(size=12, color='black'),
        hoverongaps=False,
        colorbar=dict(title=meta['label'], tickfont=dict(size=10)),
    ))
    fig.update_layout(
        plot_bgcolor='white', paper_bgcolor='white',
        margin=dict(l=120, r=40, t=20, b=40),
        xaxis=dict(tickvals=YEARS, showgrid=False),
        yaxis=dict(showgrid=False),
        font=dict(family='Inter, sans-serif', size=12),
        height=220,
    )
    return fig


# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, port=8050)
