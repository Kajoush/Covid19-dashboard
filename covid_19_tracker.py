import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html, callback
from dash.dependencies import Input, Output

app = dash.Dash(__name__)

continent_map = { "Asia": {"lat": 34.0479, "lon": 100.6197, "zoom": 2}, 
                 "Europe": {"lat": 54.5260, "lon": 15.2551, "zoom": 3}, 
                 "Africa": {"lat": 1.6508, "lon": 17.6791, "zoom": 2}, 
                 "North America": {"lat": 54.5260, "lon": -105.2551, "zoom": 2}, 
                 "South America": {"lat": -8.7832, "lon": -55.4915, "zoom": 2}, 
                 "Oceania": {"lat": -22.7359, "lon": 140.0188, "zoom": 2}, 
                 "All": {"lat": 20, "lon": 0, "zoom": 1} }

metrics = {
    "total_cases": "Celkový počet případů",
    "total_deaths": "Celkový počet úmrtí",
    "total_tests": "Celkový počet testů",
    "total_vaccinations": "Celkový počet vakcinací",
    "people_vaccinated": "Celkový počet vakcinovaných osob"
}


df = pd.read_csv('project_1_python.csv')

# --- Funkce pro graf 1 ---
def create_population_chart(df, selection):

    #seskuení
    countries = df.groupby("location", as_index=False)["population"].max()

    if selection == "top10_high":
        top10 = countries.nlargest(10, "population")
    else:
        top10 = countries.nsmallest(10, "population")

    fig = px.bar(
        top10,
        x="location",
        y="population",
        
    )

    fig.update_layout(
        xaxis_title="Země",
        yaxis_title="Populace",
        xaxis_tickangle=30,
        template="plotly_white",
        height=600,
        width=800,
        yaxis_tickformat='.'
    )
    return fig

# --- Funkce pro graf 2 ---
def create_population_life_chart(df, selected_continent):

    # Pokud kontinent není definován, nastav 'Other'
    df['continent'] = df['continent'].fillna('Other')

    # Filtrace podle kontinentu
    if selected_continent != 'All':
        df = df[df['continent'] == selected_continent]

    fig = px.scatter(
        df,
        x='population',
        y='life_expectancy',
        color='continent',
        color_discrete_sequence=px.colors.qualitative.Set1,
        hover_name='location',
        labels={'population': 'Populace', 'life_expectancy': 'Naděje dožití při narození'}
    )

    fig.update_layout(
        xaxis_type='log',  # logaritmická osa X
        template='plotly_white',
        height=600,
        width=800
    )

    return fig

# --- Funkce pro graf 3 ---

def create_new_cases_chart(df, country1, country2):

    df_filtered = df[df['location'].isin([country1, country2])]

    fig = px.line(
        df_filtered,
        x='date',
        y='new_cases',
        color='location',
        labels={'new_cases': 'Nové případy', 'date': 'Datum', 'location': 'Země'},
        color_discrete_sequence=px.colors.qualitative.D3  # integrovaná barevná paleta
    )

    fig.update_layout(
        template='plotly_white',
        height=600,
        width=800
    )

    return fig

# --- Funkce pro graf 4 ---

def create_world_cases_map(df_plot):
    df_plot = df_plot.dropna(subset=['total_cases', 'population', 'latitude', 'longitude', 'continent']) #vyber sloupcu kvuli nulovym hodnotam

    df_plot['continent'] = df_plot['continent'].fillna('Other')
    df_plot['cases_per_population'] = df_plot['total_cases'] / df_plot['population']


    fig = px.scatter_mapbox(
        df_plot,
        lat='latitude',
        lon='longitude',
        size='cases_per_population',
        color='continent',
        hover_name='location',
        hover_data={'total_cases': True, 'cases_per_population': ':.2%'},
        size_max=50,
        zoom=1,
        color_discrete_sequence=px.colors.qualitative.Plotly
    )

    fig.update_layout(
    mapbox_style="carto-darkmatter",
    template="plotly_white",
    height=600,
    width=800)

    return fig


# --- Funkce pro graf 5 ---

def create_country_cases_chart(df, selected_country):
    # Filtr podle vybrané země a seřazení podle data
    df_country = df[df['location'] == selected_country].sort_values('date')

    # graf
    fig = px.line(
        df_country,
        x='date',
        y=['total_cases', 'total_deaths'],
        labels={
            'value': 'Kumulativní počty',
            'date': 'Datum',
            'variable': 'Ukazatel'
        },
        color_discrete_sequence=px.colors.qualitative.Set1
    )

    # linky a body
    fig.update_traces(mode='lines+markers')

    # Styl grafu
    fig.update_layout(
        template="plotly_white",
        height=600,
        width=800,
        xaxis_title="Datum",
        yaxis_title="Počet",
        legend_title="Ukazatel"
    )

    return fig


# --- Funkce pro graf 6 ---

df_last = df.sort_values("date").groupby("location").tail(1)
continents = sorted(df_last["continent"].dropna().unique())

def create_covid_map(df_last, continent, metric):
    df_plot = df_last[df_last["continent"] == continent].dropna(
        subset=[metric, "latitude", "longitude"]
    )
    
    fig = px.scatter_mapbox(
        df_plot,
        lat="latitude",
        lon="longitude",
        size=metric,
        hover_name="location",
        hover_data={metric: True, "latitude": True, "longitude": True},
        size_max=50,
        zoom=2
    )
    
    fig.update_layout(
        mapbox_style="carto-darkmatter",
        width=1000,
        height=800,
        margin={"r": 0, "t": 0, "l": 0, "b": 0}
    )

    title = f" {metrics[metric]} v {continent}"
    return fig, title


# -----–-----–-----–-----– LAYOUT -----–-----–-----–-----–
app.layout = html.Div(
    children=[
        html.Div(       # Logo + název
            children=[
                # html.Img(src='', width="250px", height="250px"),
                html.H1("Dashboard analýzy COVIDU 19")
            ],
            style={"display": "flex", "flex-direction": "row", "gap": "20px", "flex-wrap": "wrap", "justify-content": "center"}
        ),
        # html.Hr(),      # Oddělovač názvu od těla dashboardu
        html.Div(style={"border-bottom": "2px black solid"}),    # Oddělovač vyrobený z DIVu
        html.Div(       # Kontejner grafů
            style={"display": "flex", "flex-direction": "row", "gap": "20px", "flex-wrap": "wrap", "justify-content": "space-around", "align-items": "start"},
            children=[
                # graf č. 1
                html.Div(           
                    children=[
                        html.H3("Top 10 zemí s nejvyšším/nejnižším počtem obyvatel"),
                        dcc.Dropdown(id='dropdown-1', 
                                    options=[
                                         {'label': 'Země s nejvyšším počtem obyvatel', 'value': 'top10_high'},
                                         {'label': 'Země s nejmenším počtem obyvatel', 'value': 'top10_low'}
                                         ]
                                     ),
                        dcc.Graph(id='graph-1')
                    ],
                    style={"width": "40%"}
                ),
                # graf č. 2
                html.Div(           
                    children=[
                        html.H3("Naděje dožití při narození dle velikosti populace"),
                        dcc.Dropdown(id='dropdown-2',
                                     options=[{'label': c, 'value': c} for c in sorted(df['continent'].dropna().unique())] + [{'label':'All','value':'All'}],
                                     value='All',  
                                     clearable=False
                                     ),
                        dcc.Graph(id='graph-2')
                    ],
                    style={"width": "40%"}
                ),
                # graf č. 3
                html.Div(           
                    children=[
                        html.H3("Nové případy covidu v průběhu času"),
                        html.Div([
                            dcc.Dropdown(
                                id='dropdown-3-country1',
                                options=[{'label': c, 'value': c} for c in sorted(df['location'].unique())],
                                value='Czechia',
                                clearable=False,
                                style={'width': '300px'}
                            ),
                            dcc.Dropdown(
                                id='dropdown-3-country2',
                                options=[{'label': c, 'value': c} for c in sorted(df['location'].unique())],
                                value='Slovakia',
                                clearable=False,
                                style={'width': '300px'}
                            ),
                        ], 
                        style={'display': 'flex', 'gap': '20px'}),
                        dcc.Graph(id='graph-3')
                    ],
                    style={"width": "40%"}
                ),
                # graf č. 4
                html.Div(           
                    children=[
                        html.H3("Počet hlášených případů Covid 19 ve světě během pandemie"),
                        dcc.Dropdown(
                            id='dropdown-4',
                            options=[{'label': c, 'value': c} for c in sorted(df['continent'].dropna().unique())] + [{'label': 'All', 'value': 'All'}],
                            value='All',  # defaultně na celý svět
                            clearable=False,
                            style={'width': '300px'}
                        ),
                        dcc.Graph(id='graph-4')
                    ],
                    style={"width": "40%"}
                ),
                # graf č. 5
                html.Div(           
                    children=[
                        html.H3("Kumulativní počty vývoje počtu případů a počtu úmrtí onemocnění Covid 19"),
                        dcc.Dropdown(
                            id='dropdown-5',
                            options=[{'label': c, 'value': c} for c in sorted(df['location'].unique())],
                            value='Czechia',
                            clearable=False,
                            style={'width': '300px'}
                        ),
                        dcc.Graph(id='graph-5')
                    ],
                    style={"width": "40%"}
                ),
                # graf č. 6
                html.Div(
                    children=[
                        html.H3(id="map-title", children="Počet případů vybraných ukazatelů dle kontinentu"),
                            html.Div(
                                children=[
                                    html.Div([
                                        html.Label("Vyberte ukazatel:", style={"width": "250px","margin-bottom": "15px"}),
                                        dcc.Dropdown(
                                            id="metric-dropdown",
                                            options=[{"label": v, "value": k} for k, v in metrics.items()],
                                            value="total_cases",
                                            clearable=False,
                                            style={"width": "250px"}
                                        )
                                    ]),
                                    html.Div([
                                        html.Label("Vyberte kontinent:", style={"width": "250px","margin-bottom": "15px"}),
                                        dcc.Dropdown(
                                            id="continent-dropdown",
                                            options=[{"label": c, "value": c} for c in continents],
                                            value="Europe",
                                            style={"width": "250px"}
                                        )
                                    ]),
                                ],
                                style={"display": "flex", "gap": "20px", "margin-bottom": "15px"}  # mezera mezi dropdowny
                            ),
                            dcc.Graph(id="map-graph")
                        ],
                    style={"width": "40%"}
                )
            ]
        )
    ]
)

# -----–-----–-----–-----– CALLBACK -----–-----–-----–-----–

# Callback pro graf č. 1 
# 1. graf - 
@callback(
    Output('graph-1', 'figure'),
    Input('dropdown-1', 'value')
)
def update_graph_1(selection):
    return create_population_chart(df, selection)

# Callback pro graf č. 2 
# 2. graf - 

@callback(
    Output('graph-2', 'figure'),
    Input('dropdown-2', 'value')
)
def update_graph_2(selected_continent):
    return create_population_life_chart(df, selected_continent)

# Callback pro graf č. 3 
# 3. graf - 

@callback(
    Output('graph-3', 'figure'),
    Input('dropdown-3-country1', 'value'),
    Input('dropdown-3-country2', 'value')
)
def update_graph_3(country1, country2):
    return create_new_cases_chart(df, country1, country2)

# Callback pro graf č. 4 
# 4. graf - 

@callback(
    Output('graph-4', 'figure'),
    Input('dropdown-4', 'value')
)
def update_graph_4(selected_continent):
    df_plot = df.copy()
    
    if selected_continent != 'All':
        df_plot = df_plot[df_plot['continent'] == selected_continent]

    fig = create_world_cases_map(df_plot)

   # střed mapy a pak přiblížení podle kontinentu
    center = continent_map.get(selected_continent, continent_map["All"])
    fig.update_layout(
        mapbox_center={"lat": center["lat"], "lon": center["lon"]},
        mapbox_zoom=center["zoom"]
    )

    return fig


# Callback pro graf č. 5
# 5. graf - 

@callback(
    Output('graph-5', 'figure'),
    Input('dropdown-5', 'value')
)
def update_graph_5(selected_country):
    return create_country_cases_chart(df, selected_country)

# Callback pro graf č. 6
# 6. graf - 

@callback(
    Output("map-graph", "figure"),
    Output("map-title", "children"),
    Input("continent-dropdown", "value"),
    Input("metric-dropdown", "value")
)
def update_map(continent, metric):
    return create_covid_map(df_last, continent, metric)

#závěr

if __name__ == '__main__':
    app.run(debug=True)

