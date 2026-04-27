from flask import Flask, render_template, request, jsonify
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os

app = Flask(__name__)

# Load and clean data
data_path = 'migration_data.csv'
if os.path.exists(data_path):
    df = pd.read_csv(data_path)
    # Remove aggregate regions for country-specific analysis
    # World Bank codes for regions typically have digits or specific 3-letter codes, but we will filter by those that are not standard countries if needed.
    # A simple way to filter out regions is to look for known region codes or simply use the whole dataset but note that some are regions.
    # For now, let's keep all and maybe filter 'WLD' (World)
    df = df[df['economy'] != 'WLD']
    df.fillna(0, inplace=True)
else:
    df = pd.DataFrame()

# Melt the dataframe to have 'Year' and 'NetMigration' columns
def get_melted_df():
    if df.empty:
        return pd.DataFrame()
    # columns are: economy, Country, YR2000 ... YR2023
    id_vars = ['economy', 'Country']
    value_vars = [col for col in df.columns if col.startswith('YR')]
    melted = df.melt(id_vars=id_vars, value_vars=value_vars, var_name='Year', value_name='NetMigration')
    melted['Year'] = melted['Year'].str.replace('YR', '').astype(int)
    return melted

@app.route('/')
def index():
    countries = sorted(df['Country'].unique().tolist()) if not df.empty else []
    years = [col.replace('YR', '') for col in df.columns if col.startswith('YR')]
    years = sorted([int(y) for y in years]) if years else []
    return render_template('index.html', countries=countries, years=years)

@app.route('/api/trend/<country>')
def get_trend(country):
    melted = get_melted_df()
    if melted.empty:
        return jsonify({})
    
    country_data = melted[melted['Country'] == country]
    fig = px.line(country_data, x='Year', y='NetMigration', title=f'Net Migration Trend for {country}', 
                  template='plotly_dark', line_shape='spline')
    
    fig.update_traces(line=dict(color='#00e5ff', width=3))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color='#e2e8f0'),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return json.loads(fig.to_json())

@app.route('/api/map/<int:year>')
def get_map(year):
    if df.empty:
        return jsonify({})
    
    year_col = f'YR{year}'
    if year_col not in df.columns:
        return jsonify({})

    fig = px.choropleth(df, locations="economy",
                        color=year_col,
                        hover_name="Country",
                        color_continuous_scale=px.colors.diverging.RdYlGn,
                        title=f'Global Net Migration in {year}',
                        template='plotly_dark')
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        geo_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color='#e2e8f0'),
        margin=dict(l=0, r=0, t=60, b=0)
    )
    
    return json.loads(fig.to_json())

@app.route('/api/top/<int:year>')
def get_top_countries(year):
    if df.empty:
        return jsonify({})
    
    year_col = f'YR{year}'
    if year_col not in df.columns:
        return jsonify({})
        
    # Exclude non-country entities (regions) by simple heuristic: regions often have higher absolute values
    # Or just show top 10 and bottom 10 from the dataset
    df_year = df[['Country', year_col]].dropna().sort_values(by=year_col, ascending=False)
    
    # Let's filter out known aggregates manually or just accept them for now
    top_10 = df_year.head(10)
    bottom_10 = df_year.tail(10)
    
    combined = pd.concat([top_10, bottom_10])
    
    fig = px.bar(combined, x='Country', y=year_col, 
                 title=f'Top & Bottom 10 Migration in {year}',
                 color=year_col,
                 color_continuous_scale=px.colors.diverging.RdYlGn,
                 template='plotly_dark')
                 
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color='#e2e8f0'),
        xaxis_tickangle=-45,
        margin=dict(l=40, r=40, t=60, b=80)
    )
    
    return json.loads(fig.to_json())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
