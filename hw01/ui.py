"""Оформление приложения, отдельно от обработки данных и прогноза."""

from html import escape
from pathlib import Path

from matplotlib.ticker import FuncFormatter
import streamlit as st


CATEGORY_LABELS = {
    'Diesel': 'Дизель', 'Petrol': 'Бензин', 'CNG': 'Метан', 'LPG': 'Пропан-бутан',
    'Individual': 'Частный продавец', 'Dealer': 'Дилер', 'Trustmark Dealer': 'Сертифицированный дилер',
    'Manual': 'Механическая', 'Automatic': 'Автоматическая',
    'First Owner': 'Первый', 'Second Owner': 'Второй', 'Third Owner': 'Третий',
    'Fourth & Above Owner': 'Четвёртый и далее', 'Test Drive Car': 'Тестовый автомобиль',
}


def category_label(value):
    return CATEGORY_LABELS.get(value, value)


def feature_label(value):
    """Подпись для отображения без изменения имён признаков модели."""
    numeric = {
        'year': 'Год выпуска', 'km_driven': 'Пробег', 'mileage': 'Экономичность',
        'engine': 'Объём двигателя', 'max_power': 'Мощность', 'torque': 'Крутящий момент',
        'seats': 'Число мест', 'max_torque_rpm': 'Обороты максимального момента',
        'year_squared': '(Год выпуска − 2000)²', 'power_per_litre': 'Мощность на литр',
        'log_km_driven': 'log(1 + пробег)',
    }
    if value.startswith('numeric__'):
        name = value.removeprefix('numeric__')
        return numeric.get(name, name)
    name = value.removeprefix('categorical__')
    for prefix, label in [('model_name_', 'Модель'), ('name_', 'Марка'),
                          ('seller_type_', 'Продавец'), ('transmission_', 'Коробка'),
                          ('owner_', 'Владелец'), ('fuel_', 'Топливо'), ('seats_', 'Число мест')]:
        if name.startswith(prefix):
            return f'{label}: {category_label(name.removeprefix(prefix))}'
    return value


def apply_styles():
    st.html(Path(__file__).with_name('ui.css'))


def header():
    st.html('''
        <div class="app-brand">
            <span class="brand-mark" aria-hidden="true">↗</span>
            <span>auto<span class="brand-light"> / price</span></span>
        </div>
    ''')
    st.title('Оценка стоимости автомобиля')


def section_header(number, title, description):
    st.html(f'''
        <div class="form-section">
            <h3>{escape(title)}</h3>
        </div>
    ''')


def style_figure(fig, horizontal=False):
    """Меняет только внешний вид уже построенного графика."""
    foreground = '#4f535d'
    border = '#e3e1dc'
    fig.set_facecolor('#ffffff')
    for ax in fig.axes:
        ax.set_facecolor('#ffffff')
        ax.title.set_color('#252831')
        ax.title.set_fontsize(12)
        ax.title.set_fontweight('medium')
        ax.title.set_position((0.5, 1.04))
        ax.tick_params(colors=foreground, labelsize=10, length=0, pad=7)
        ax.xaxis.label.set_color(foreground)
        ax.yaxis.label.set_color(foreground)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.spines['bottom'].set_color(border)
        ax.spines['left'].set_color(border)
        ax.set_axisbelow(True)
        ax.grid(False)
        ax.grid(axis='x' if horizontal else 'y', color=border, linewidth=0.7)
        if horizontal:
            ax.axvline(0, color='#b6b5b1', linewidth=0.8)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:g}'.replace('.', ',')))
        else:
            def tick_label(value, _):
                if abs(value) >= 1_000_000:
                    return f'{value / 1_000_000:g} млн'.replace('.', ',')
                return f'{value:,.0f}'.replace(',', ' ')
            ax.xaxis.set_major_formatter(FuncFormatter(tick_label))
            ax.yaxis.set_major_formatter(FuncFormatter(tick_label))
    fig.tight_layout(pad=1.2)


def prediction_details(name, year, km_driven, fuel, transmission, engine, power, owner):
    distance = f'{km_driven:,}'.replace(',', ' ')
    volume = f'{engine:,}'.replace(',', ' ')
    st.html(f'''
        <div class="prediction-details">
            <h3>{escape(name)}</h3>
            <p>{year} год · {distance} км</p>
            <p>{escape(category_label(fuel))} · {escape(category_label(transmission))}</p>
            <dl>
                <div><dt>Объём двигателя</dt><dd>{volume} см³</dd></div>
                <div><dt>Мощность</dt><dd>{power:g} bhp</dd></div>
                <div><dt>Владелец</dt><dd>{escape(category_label(owner))}</dd></div>
            </dl>
        </div>
    ''')
