import pandas as pd
from flask import Flask, render_template, request
import plotly.express as px
import plotly.io as pio
import json

app = Flask(__name__)


def get_data(path='input_data.csv'):
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        return FileNotFoundError(f"Помилка: Файл '{path}' не знайдено.")

@app.route('/')
def bar_chart():
    df = get_data()
    if isinstance(df, FileNotFoundError):
        return render_template('error.html', message=str(df)), 404

    category_param = request.args.get('category', 'district')

    if category_param == 'region':
        data_column = 'Область'
        category_label = 'Область'
        df_chart = df.groupby(data_column)['Значення'].sum().reset_index()
        title_text = "Сумарні дані по Області"
    else:
        data_column = 'Місто/Район'
        category_label = 'Місто/Район'
        df_chart = df
        title_text = "Дані по Району/Місту"

    fig = px.bar(
        df_chart,
        x=data_column,
        y='Значення',
        title=title_text,
        custom_data=[df_chart[data_column], df_chart['Значення']],
        color_discrete_sequence=['#4682B4']
    )

    fig.update_traces(
        hovertemplate="<b>%{customdata[0]}</b><br>Значення: %{customdata[1]}<extra></extra>"
    )

    fig.update_xaxes(title_text=category_label, tickangle=45)
    fig.update_yaxes(title_text='Значення')

    graph_json = pio.to_json(fig)

    return render_template('chart_plotly.html',
                           graph_json=graph_json,
                           current_category=category_param)