<a id="top"></a>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://capsule-render.vercel.app/api?type=venom&amp;color=0:FFFFFF,50:E0F2FE,100:7DD3FC&amp;height=220&amp;section=header&amp;text=Car%20Price%20Regression&amp;fontSize=48&amp;fontColor=0284C7&amp;fontAlignY=51&amp;animation=fadeIn&amp;strokeWidth=0" />
    <img width="100%" alt="Car Price Regression" src="https://capsule-render.vercel.app/api?type=venom&amp;color=0:FFFFFF,50:E0F2FE,100:7DD3FC&amp;height=220&amp;section=header&amp;text=Car%20Price%20Regression&amp;fontSize=48&amp;fontColor=075985&amp;fontAlignY=51&amp;animation=fadeIn&amp;strokeWidth=0" />
  </picture>
  <p>
    <a href="#overview">Overview</a> &nbsp;&nbsp;
    <a href="#data">Dataset</a> &nbsp;&nbsp;
    <a href="#results">Model Evaluation</a> &nbsp;&nbsp;
    <a href="#quick-start">Quick Start</a> &nbsp;&nbsp;
    <a href="#app">Streamlit App</a>
  </p>
  <p>
    <a href="../README.md#домашние-задания">All Homework</a> &nbsp;&nbsp;
    <a href="AI_HW1_Regression_with_inference_pro.ipynb">Notebook</a>
  </p>
</div>

---

<a id="overview"></a>

## 01 / Overview

Домашнее задание по регрессии: оценка цены автомобиля. Эксперименты — в [ноутбуке](AI_HW1_Regression_with_inference_pro.ipynb), прогноз — в Streamlit-приложении.

<a id="data"></a>

## 02 / Dataset

[Train](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_train.csv) — 6 999 строк, [test](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_test.csv) — 1 000. После удаления дублей в train осталось 5 840 строк.

Проверены пропуски, распределения и корреляции. Технические строки переведены в числа, `torque` разделён на момент и обороты. Пропуски заполнены медианами train. Числовые признаки стандартизованы, категории закодированы через OHE.

Добавлены модель автомобиля из названия, квадрат года относительно 2000, мощность на литр и логарифм пробега. Отдельно проверено логарифмирование цены.

<a id="results"></a>

## 03 / Model Evaluation

| Модель | R² test | MSE test |
| :--- | ---: | ---: |
| Линейная регрессия | 0,600 | 2,30·10¹¹ |
| Lasso, CV | 0,599 | 2,31·10¹¹ |
| ElasticNet, CV | 0,598 | 2,31·10¹¹ |
| Ridge с категориями | 0,783 | 1,25·10¹¹ |
| Ridge с новыми признаками | 0,913 | 5,01·10¹⁰ |
| Ridge с новыми признаками и log-ценой | 0,937 | 3,64·10¹⁰ |

Для приложения выбрана последняя модель: `alpha=1`, R² на 10-фолдовой CV ≈ 0,903. Обработка обучалась внутри фолдов, test использовался только для оценки. Все метрики рассчитаны в исходном масштабе цены.

Наибольший прирост среди этапов дал переход к Ridge с категориями: R² test вырос с 0,600 до 0,783. В допуск ±10% попали 45,6% прогнозов против 24,5% у базовой модели. Взвешенная квадратичная относительная ошибка с двойным штрафом за недопрогноз снизилась с 3,7391 до 0,0632. Полные результаты — в [metrics.csv](metrics.csv).

Что не улучшилось и какие есть ограничения:

- Стандартизация не изменила качество обычной регрессии. Lasso и ElasticNet не дали прироста, Lasso не занулила веса.
- L0 сократила число признаков с 8 до 1, но R² test снизился до 0,513.
- Подозрительные характеристики не исправлялись без надёжного источника. Состояние машины и история ДТП в данных отсутствуют.

<a id="files"></a>

## 04 / Project Files

- [Ноутбук](AI_HW1_Regression_with_inference_pro.ipynb) — решения, графики и выводы.
- [preprocessing.py](preprocessing.py), [model.pickle](model.pickle) — обработка признаков и обученный пайплайн.
- [app.py](app.py), [ui.py](ui.py), [ui.css](ui.css), [config.toml](.streamlit/config.toml) — приложение и оформление.
- [requirements.txt](requirements.txt), [data/](data/) — зависимости и данные.

<a id="quick-start"></a>

## 05 / Quick Start

Python 3.12. Из корня репозитория, macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hw01/requirements.txt
```

На Windows окружение создаётся командой `py -3.12 -m venv .venv` и активируется через `.venv\Scripts\Activate.ps1`. Затем выполняется та же команда установки зависимостей.

Для ноутбука выбери ядро `.venv`. Рабочая папка ядра — `hw01`, для загрузки CSV нужен интернет. Выполни ячейки сверху вниз.

Запуск приложения из корня:

```bash
python -m streamlit run hw01/app.py
```

<a id="app"></a>

## 06 / Streamlit App

Форма подходит для одной машины, CSV — для нескольких. Есть графики EDA, прогноз из сохранённой модели и коэффициенты. Отдельные карточки делают графики читаемее, но детали редких дорогих машин видны хуже.

Ограничения: неизвестные категории кодируются нулями, непонятные технические значения могут заменяться медианой. Следующие улучшения — проверка таких полей и логарифмический масштаб цены.

**Приложение пока не опубликовано. После публикации сюда нужно добавить фактическую ссылку.**

Параметры [Streamlit Community Cloud](https://share.streamlit.io/): репозиторий `montclere/hse-ml-homework`, ветка `main`, файл `hw01/app.py`, Python `3.12` в Advanced settings. [Инструкция публикации](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

---

<div align="center">
  <img width="100%" alt="" src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:FFFFFF,50:E0F2FE,100:7DD3FC&amp;height=90&amp;section=footer" />
</div>
