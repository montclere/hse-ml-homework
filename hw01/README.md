<a id="top"></a>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://capsule-render.vercel.app/api?type=venom&color=0:FFFFFF,50:E0F2FE,100:7DD3FC&height=220&section=header&text=Car%20Price%20Regression&fontSize=48&fontColor=0284C7&fontAlignY=51&animation=fadeIn&strokeWidth=0" />
    <img width="100%" alt="Car Price Regression" src="https://capsule-render.vercel.app/api?type=venom&color=0:FFFFFF,50:E0F2FE,100:7DD3FC&height=220&section=header&text=Car%20Price%20Regression&fontSize=48&fontColor=075985&fontAlignY=51&animation=fadeIn&strokeWidth=0" />
  </picture>
  <p>
    <a href="#overview">Overview</a>   
    <a href="#data">Dataset</a>   
    <a href="#results">Model Evaluation</a>   
    <a href="#quick-start">Quick Start</a>   
    <a href="#app">Streamlit App</a>
  </p>
  <p>
    <a href="../README.md#домашние-задания">All Homework</a>   
    <a href="AI_HW1_Regression_with_inference_pro.ipynb">Notebook</a>
  </p>
</div>

---

<a id="overview"></a>

## 01 / Overview

Оценка стоимости автомобиля по характеристикам объявления с помощью линейных моделей. Эксперименты представлены в [ноутбуке](AI_HW1_Regression_with_inference_pro.ipynb), итоговая модель используется в Streamlit-приложении.

<a id="data"></a>

## 02 / Dataset

[Обучающая выборка](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_train.csv) содержит 6 999 наблюдений, [тестовая](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_test.csv) — 1 000. После удаления дубликатов в train осталось 5 840 наблюдений.

Проведён анализ пропусков, распределений и корреляций. Технические характеристики приведены к числовому формату, `torque` разделён на момент и обороты. Пропуски заполнены медианами train, числовые признаки стандартизованы, категориальные закодированы методом OHE.

Дополнительные признаки — модель автомобиля, квадрат отклонения года выпуска от 2000, мощность на литр объёма двигателя и логарифм пробега. Проверено обучение на логарифме цены. Подозрительные исходные значения сохранены из-за отсутствия надёжного источника для их проверки.

<a id="results"></a>

## 03 / Model Evaluation

| Модель | R² test | MSE test |
| :--- | ---: | ---: |
| Линейная регрессия | 0,600 | 2,30·10¹¹ |
| Ridge с категориями | 0,783 | 1,25·10¹¹ |
| Ridge с новыми признаками | 0,913 | 5,01·10¹⁰ |
| Ridge с признаками и логарифмом цены | **0,937** | **3,64·10¹⁰** |

- Итоговая модель — Ridge с дополнительными признаками и логарифмом цены, `alpha=1`. Модель выбрана по 10-фолдовой кросс-валидации, R² CV — 0,903.
- Наибольший прирост дал переход к Ridge с категориями. В допуск ±10% попали **45,6%** прогнозов. Квадратичная относительная ошибка с двойным штрафом за недопрогноз — **0,0632**.
- Стандартизация, Lasso и ElasticNet не улучшили базовую модель. L0 сократила число признаков с 8 до 1, но снизила R² test до 0,513.

Все метрики рассчитаны в исходном масштабе цены. Полное сравнение моделей — в [metrics.csv](metrics.csv).

<a id="files"></a>

## 04 / Project Files

- [Ноутбук](AI_HW1_Regression_with_inference_pro.ipynb) — эксперименты, визуализации и выводы.
- [preprocessing.py](preprocessing.py), [model.pickle](model.pickle) — обработка признаков и обученный пайплайн.
- [app.py](app.py), [ui.py](ui.py), [ui.css](ui.css), [config.toml](.streamlit/config.toml) — приложение, интерфейс и настройки темы.
- [requirements.txt](requirements.txt), [data/](data/) — зависимости и данные.

<a id="quick-start"></a>

## 05 / Quick Start

Требуется Python 3.12. Настройка окружения из корня репозитория на macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hw01/requirements.txt
```

Запуск приложения из корня репозитория:

```bash
python -m streamlit run hw01/app.py
```

<a id="app"></a>

## 06 / Streamlit App

[Приложение в Streamlit Community Cloud](https://hse-ml-homework-bzytfanfquywcjbwivhbpt.streamlit.app/).

Приложение рассчитывает стоимость автомобиля по введённым характеристикам или загруженному CSV. На отдельных вкладках доступны графики исходных данных и коэффициенты обученной модели.

---

<div align="center">
  <img width="100%" alt="" src="https://capsule-render.vercel.app/api?type=waving&color=0:FFFFFF,50:E0F2FE,100:7DD3FC&height=90&section=footer" />
</div>
