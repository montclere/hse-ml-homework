"""Streamlit-приложение для модели из домашнего задания № 1."""

from pathlib import Path
import pickle
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from preprocessing import clean_data
from ui import (apply_styles, category_label, feature_label, header,
                prediction_details, section_header, style_figure)


@st.cache_resource
def load_model():
    with (HERE / 'model.pickle').open('rb') as file:
        return pickle.load(file)


@st.cache_data
def load_data():
    data = pd.read_csv(HERE / 'data/cars_train.csv')
    data = data.drop_duplicates(subset=data.columns.drop('selling_price'))
    return clean_data(data)


def predict_csv(uploaded, artifact):
    try:
        data = pd.read_csv(uploaded)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError):
        st.error('Не удалось прочитать CSV. Используйте UTF-8 и запятые как разделители.')
        return
    missing = sorted(set(artifact['features']) - set(data.columns))
    if missing:
        st.error('Не хватает столбцов: ' + ', '.join(missing))
        return
    if data.empty:
        st.error('В файле нет автомобилей.')
        return
    try:
        data['predicted_price'] = artifact['pipeline'].predict(data)
    except (ValueError, TypeError):
        st.error('Проверьте типы данных: год, пробег и число мест должны быть числами.')
        return
    st.dataframe(data, hide_index=True)
    st.download_button('Скачать прогнозы', data.to_csv(index=False).encode('utf-8'),
                       file_name='predictions.csv', mime='text/csv')


st.set_page_config(page_title='Стоимость автомобиля', page_icon='↗', layout='wide')
apply_styles()
header()

artifact = load_model()
data = load_data()
prediction_tab, eda_tab, coefficients_tab = st.tabs(['Прогноз', 'Данные', 'Коэффициенты'])

with prediction_tab:
    inputs, result = st.columns([1.75, 1], gap='large')
    with inputs, st.container(border=True, key='prediction-input'):
        st.subheader('Характеристики автомобиля')
        mode = st.radio('Способ ввода', ['Один автомобиль', 'CSV-файл'], horizontal=True,
                        label_visibility='collapsed')
        if mode == 'Один автомобиль':
            with st.form('car', border=False):
                section_header('01', 'Автомобиль', 'Модель, возраст и пробег')
                name = st.text_input('Марка и модель', 'Maruti Swift Dzire VDI')
                left, right = st.columns(2)
                with left:
                    year = st.number_input('Год выпуска', min_value=1980, max_value=2030, value=2014)
                with right:
                    km_driven = st.number_input('Пробег, км', min_value=0, value=145500, step=1000)
                left, right = st.columns(2)
                with left:
                    fuel = st.selectbox('Топливо', ['Diesel', 'Petrol', 'CNG', 'LPG'],
                                        format_func=category_label)
                with right:
                    transmission = st.selectbox('Коробка передач', ['Manual', 'Automatic'],
                                                format_func=category_label)

                section_header('02', 'История', 'Владение и основные параметры')
                left, right = st.columns(2)
                with left:
                    seller = st.selectbox('Продавец', ['Individual', 'Dealer', 'Trustmark Dealer'],
                                          format_func=category_label)
                with right:
                    owner = st.selectbox('Владелец', ['First Owner', 'Second Owner', 'Third Owner',
                                                     'Fourth & Above Owner', 'Test Drive Car'],
                                         format_func=category_label)
                left, right = st.columns(2)
                with left:
                    seats = st.number_input('Число мест', min_value=2, max_value=14, value=5)

                section_header('03', 'Двигатель', 'Технические характеристики')
                left, right = st.columns(2)
                with left:
                    engine = st.number_input('Объём двигателя, см³', min_value=1, value=1248)
                with right:
                    power = st.number_input('Мощность, bhp', min_value=0.0, value=74.0)
                left, right = st.columns(2)
                with left:
                    mileage = st.number_input('Пробег на единицу топлива', min_value=0.0, value=23.4,
                                              help='Км/л или км/кг — как в исходном датасете.')
                with right:
                    torque = st.text_input('Крутящий момент и обороты', '190Nm@ 2000rpm',
                                           help='Например: 190Nm@ 2000rpm или 22.4 kgm at 1750-2750rpm.')
                submitted = st.form_submit_button('Рассчитать цену', type='primary', width='stretch')
            if submitted:
                car = pd.DataFrame([{
                    'name': name, 'year': year, 'km_driven': km_driven, 'fuel': fuel,
                    'seller_type': seller, 'transmission': transmission, 'owner': owner,
                    'mileage': mileage, 'engine': engine, 'max_power': power,
                    'torque': torque, 'seats': seats,
                }])
                price = artifact['pipeline'].predict(car)[0]
        else:
            st.subheader('Прогноз для нескольких автомобилей')
            st.caption('Одна строка — один автомобиль. Скачайте пример, чтобы проверить формат столбцов.')
            with st.expander('Какие столбцы нужны в CSV'):
                st.write('Нужны исходные признаки: ' + ', '.join(artifact['features']) + '.')
            sample = pd.read_csv(HERE / 'data/cars_test.csv').drop(columns='selling_price').head(3)
            st.download_button('Скачать пример CSV', sample.to_csv(index=False).encode('utf-8'),
                               file_name='cars_example.csv', mime='text/csv')
            uploaded = st.file_uploader('CSV с автомобилями', type='csv')
            if uploaded is not None:
                predict_csv(uploaded, artifact)

    with result, st.container(border=True, key='prediction-result'):
        if mode == 'Один автомобиль':
            st.metric('Ориентировочная цена', f'{price:,.0f}'.replace(',', ' ') if submitted else '—')
            st.caption('В единицах исходного датасета')
            prediction_details(name, year, km_driven, fuel, transmission, engine, power, owner)
        else:
            st.subheader('Пакетный прогноз')
            st.caption('После загрузки CSV таблицу с рассчитанными ценами можно скачать.')

with eda_tab:
    st.subheader('Обучающая выборка')
    st.caption(f'{len(data):,} автомобилей · после удаления дублей'.replace(',', ' '))
    left, right = st.columns(2, gap='medium')
    with left, st.container(border=True, key='chart-price'):
        st.subheader('Распределение цен')
        fig, ax = plt.subplots(figsize=(6, 3))
        sns.histplot(data=data, x='selling_price', bins=40, color='#414fc5',
                     alpha=0.95, edgecolor='#ffffff', linewidth=0.5, ax=ax)
        ax.set(xlabel='Цена, единицы датасета', ylabel='Автомобили')
        style_figure(fig)
        st.pyplot(fig, dpi=180)
        plt.close(fig)
        st.caption('Большинство цен сосредоточено в начале диапазона.')
    with right, st.container(border=True, key='chart-year'):
        st.subheader('Год выпуска')
        fig, ax = plt.subplots(figsize=(6, 3))
        sns.histplot(data=data, x='year', discrete=True, color='#414fc5',
                     alpha=0.95, edgecolor='#ffffff', linewidth=0.5, ax=ax)
        ax.set(xlabel='Год', ylabel='Автомобили')
        style_figure(fig)
        st.pyplot(fig, dpi=180)
        plt.close(fig)
        st.caption('Основная часть автомобилей — после 2010 года.')
    with st.container(border=True, key='chart-power'):
        st.subheader('Мощность и цена')
        fig, ax = plt.subplots(figsize=(12, 3.6))
        sns.scatterplot(data=data, x='max_power', y='selling_price', alpha=0.25, s=15,
                        color='#414fc5', ax=ax)
        ax.set(xlabel='Мощность, bhp', ylabel='Цена, единицы датасета')
        style_figure(fig)
        st.pyplot(fig, dpi=180)
        plt.close(fig)
        st.caption('С ростом мощности цена обычно выше, но разброс остаётся большим.')

with coefficients_tab:
    st.subheader('Коэффициенты модели')
    pipeline = artifact['pipeline']
    model = pipeline['model']
    log_target = hasattr(model, 'regressor_')
    regressor = model.regressor_ if log_target else model
    coefficients = pd.Series(regressor.coef_,
                              index=pipeline['preprocessor'].get_feature_names_out(), name='coefficient')
    largest = coefficients.loc[coefficients.abs().nlargest(20).index].sort_values()
    with st.container(border=True, key='coefficients-chart'):
        st.html('''
            <div class="chart-heading">
                <h3>20 наибольших по модулю</h3>
                <div class="coefficient-legend">
                    <span><i></i>Положительные</span>
                    <span><i class="negative"></i>Отрицательные</span>
                </div>
            </div>
        ''')
        fig, ax = plt.subplots(figsize=(12, 7))
        largest.plot.barh(ax=ax, color=np.where(largest >= 0, '#414fc5', '#c47e63'))
        ax.set_yticklabels([feature_label(name) for name in largest.index])
        ax.set_xlabel('Коэффициент для log(1 + price)' if log_target else 'Коэффициент для цены')
        ax.set_ylabel('')
        style_figure(fig, horizontal=True)
        st.pyplot(fig, dpi=180)
        plt.close(fig)
    with st.container(border=True, key='coefficients-table'):
        st.subheader('Все коэффициенты')
        table = coefficients.to_frame().rename(index=feature_label,
                                               columns={'coefficient': 'Коэффициент'}).rename_axis('Признак')
        styled_table = table.style.format(lambda value: f'{value:.6g}'.replace('.', ','))
        styled_table = styled_table.map(lambda value: 'color: #414fc5' if value >= 0 else 'color: #c47e63')
        st.dataframe(styled_table, width='stretch', height=390)
    with st.expander('Как читать коэффициенты'):
        st.write('Показаны 20 наибольших коэффициентов по модулю. Числовые признаки стандартизованы. '
                 'Категориальные коэффициенты показывают отличие от базовой категории. Это не причинные эффекты.')
        if log_target:
            st.write('В этой модели коэффициенты относятся к log(1 + price), а прогноз цены возвращается '
                     'в исходный масштаб. Полная таблица сохраняет все признаки и фактические знаки весов.')
