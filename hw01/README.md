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
    <a href="AI_HW1_Regression_with_inference_pro.ipynb">Notebook</a> &nbsp;&nbsp;
    <a href="AI_HW1_Regression_with_inference_pro_original.ipynb">Assignment</a>
  </p>
</div>

---

<a id="overview"></a>

## 01 / Overview

Предсказание цены автомобиля по характеристикам объявления. В ноутбуке сравниваются линейные модели, а сохранённая модель используется в Streamlit-приложении.

<a id="data"></a>

## 02 / Dataset

Данные из условия: [train](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_train.csv) — 6 999 объявлений, [test](https://raw.githubusercontent.com/Murcha1990/MLDS_ML_2022/main/Hometasks/HT1/cars_test.csv) — 1 000. Локальные копии находятся в [data/](data/).

После удаления повторов в train осталось 5 840 автомобилей. Анализ данных и шаги подготовки разобраны в [ноутбуке](AI_HW1_Regression_with_inference_pro.ipynb).

<a id="results"></a>

## 03 / Model Evaluation

<table>
  <tr>
    <td align="center" width="33%"><sub>R² TEST</sub><h2>0,937</h2>Ridge + features + log target</td>
    <td align="center" width="33%"><sub>WITHIN ±10% TEST</sub><h2>45,6%</h2>456 автомобилей из 1 000</td>
    <td align="center" width="33%"><sub>R² CROSS-VALIDATION</sub><h2>≈ 0,903</h2>Критерий выбора модели приложения</td>
  </tr>
</table>

Параметры подбирались на 10 фолдах с фиксированным разбиением. Заполнение пропусков, стандартизация и OHE обучались внутри фолдов. Готовый test не использовался для подбора параметров и выбора модели приложения.

| Модель | R² train | R² test | MSE train | MSE test | В допуске ±10%, test |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Линейная регрессия | 0,601 | 0,600 | 1,14·10¹¹ | 2,30·10¹¹ | 24,5% |
| Lasso, CV | 0,601 | 0,599 | 1,14·10¹¹ | 2,31·10¹¹ | 23,9% |
| ElasticNet, CV | 0,601 | 0,598 | 1,14·10¹¹ | 2,31·10¹¹ | 24,4% |
| Ridge с категориями | 0,772 | 0,783 | 6,53·10¹⁰ | 1,25·10¹¹ | 30,5% |
| Ridge с новыми признаками | 0,895 | 0,913 | 3,00·10¹⁰ | 5,01·10¹⁰ | 32,1% |
| Ridge с новыми признаками и log-ценой | 0,943 | 0,937 | 1,64·10¹⁰ | 3,64·10¹⁰ | 45,6% |

Полная таблица, включая стандартизованную регрессию, Lasso по умолчанию и все варианты L0, — в [metrics.csv](metrics.csv).

Добавление категорий повысило R² test примерно на 0,183, группа новых признаков — ещё на 0,130, логарифмирование таргета — на 0,024. Наибольший отдельный прирост среди этих этапов дало добавление категорий. Новые признаки — модель из названия, квадрат года, мощность на литр и логарифм пробега; их индивидуальный вклад отдельно не измерялся.

Для приложения сохранён вариант с дополнительными признаками и логарифмом цены: Ridge, alpha=1. Он выбран по R² CV ≈ 0,903. Прогноз возвращается в исходный масштаб цены до расчёта всех метрик.

По первой бизнес-метрике это 456 точных в пределах ±10% прогнозов из 1 000. Для второй метрики считается квадрат относительной ошибки, причём недопрогноз штрафуется вдвое сильнее. Чем она меньше, тем лучше: результат лучшей модели — 0,0632 против 3,7391 у обычной регрессии. Оба критерия выделили тот же вариант, что и R² CV.

<details>
<summary><b>Limitations &amp; Negative Results</b></summary>

- Стандартизация не изменила прогноз обычной регрессии: сдвиг и масштаб признаков компенсируются коэффициентами.
- Lasso и ElasticNet почти не помогли. Лучшие варианты на выбранных сетках не улучшили R² test; Lasso не занулила веса. Основной выигрыш получен от новых признаков и преобразования таргета.
- L0 уменьшила число признаков с 8 до 1 при росте штрафа, но R² test снизился с 0,600 до 0,513. Отбор упростил модель ценой качества.
- Высокий R² не означает точный прогноз для любой машины: 54,4% прогнозов лучшей модели выходят за допуск ±10%.
- В технических характеристиках встречаются подозрительные значения. Без надёжного источника они не исправлялись вручную. Состояние машины, история ДТП и регион в данных отсутствуют.

</details>

<a id="files"></a>

## 04 / Project Files

| File | Description |
| :--- | :--- |
| [AI_HW1_Regression_with_inference_pro.ipynb](AI_HW1_Regression_with_inference_pro.ipynb) | Решение с кодом, графиками, ответами и сохранёнными результатами выполнения |
| [AI_HW1_Regression_with_inference_pro_original.ipynb](AI_HW1_Regression_with_inference_pro_original.ipynb) | Неизменённое условие |
| [preprocessing.py](preprocessing.py) | Общая обработка признаков для ноутбука и приложения |
| [model.pickle](model.pickle) | Обученный пайплайн, включая imputer, scaler и OHE |
| [metrics.csv](metrics.csv) | Метрики всех сравниваемых моделей на train и test |
| [profile.html](profile.html) | Отчёт ydata-profiling; для просмотра скачай и открой в браузере |
| [app.py](app.py) | Streamlit-приложение |
| [ui.py](ui.py) [ui.css](ui.css) | Оформление интерфейса и графиков |
| [.streamlit/config.toml](.streamlit/config.toml) | Тема Streamlit при запуске из `hw01/` |
| [requirements.txt](requirements.txt) | Зависимости |

<a id="quick-start"></a>

## 05 / Quick Start

Python 3.12. Команды выполняются из корня репозитория:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r hw01/requirements.txt
```

**Notebook**

```bash
python -m jupyterlab hw01/AI_HW1_Regression_with_inference_pro.ipynb
```

Выбери ядро установленного окружения и выполни ячейки сверху вниз. Ноутбук заново создаст отчёт, таблицу метрик и файл модели.

**Streamlit App**

```bash
streamlit run hw01/app.py
```

При запуске из `hw01/` команда приложения — `streamlit run app.py`.

<a id="app"></a>

## 06 / Streamlit App

На вкладке «Прогноз» можно заполнить форму одного автомобиля или загрузить CSV с исходными признаками. Пример CSV доступен для скачивания в приложении; результат пакетного прогноза тоже можно скачать. Файл `model.pickle` загружается без переобучения.

Вкладка «Данные» показывает распределения цены и года, а также связь мощности с ценой. Вкладка «Коэффициенты» показывает 20 крупнейших весов по модулю и полную таблицу. Числовые признаки стандартизованы; веса категорий измеряют отличие от базовой категории. Для выбранной модели веса относятся к логарифму цены.

<details>
<summary><b>Interface Evaluation</b></summary>

Форма подходит для одной машины, CSV — для нескольких. Не нужно самостоятельно приводить момент и другие технические поля к числам: используется обработка из ноутбука. В графиках хорошо видны длинный хвост цены и связь мощности с ценой. Мелкие детали редких дорогих машин на общем масштабе видны хуже. Ограничение в 20 весов делает график читаемым, но скрывает остальные категории; они доступны в таблице.

Ограничения: неизвестные категории обрабатываются как базовые; модель не учитывает состояние автомобиля и не выдаёт интервал неопределённости. Синтаксически непонятные технические значения превращаются в пропуски и заполняются, поэтому ошибку ввода можно не заметить. В следующей итерации стоит добавить подсветку таких полей и график цены в логарифмическом масштабе. Оценка удобства основана на устройстве интерфейса; пользовательское исследование не проводилось.

</details>

<details>
<summary><b>Deployment</b></summary>

**Приложение пока не опубликовано в Streamlit Community Cloud. Публичной ссылки нет.**

После загрузки файлов в GitHub создай приложение в [Streamlit Community Cloud](https://share.streamlit.io/) с параметрами:

- Repository: `montclere/hse-ml-homework`.
- Branch: `main`.
- Main file path: `hw01/app.py`.
- Python: `3.12`.

Файл зависимостей лежит рядом с `app.py`, как допускает [документация Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization). После [публикации](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) добавь сюда фактическую ссылку на приложение.

</details>

---

<div align="center">
  <img width="100%" alt="" src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:FFFFFF,50:E0F2FE,100:7DD3FC&amp;height=90&amp;section=footer" />
</div>
