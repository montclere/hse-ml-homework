"""Обработка исходных признаков для ноутбука и приложения."""

import re

import numpy as np
import pandas as pd


NUMERIC_FEATURES = [
    "year", "km_driven", "mileage", "engine", "max_power", "torque",
    "seats", "max_torque_rpm",
]
CATEGORICAL_FEATURES = ["name", "fuel", "seller_type", "transmission", "owner", "seats"]


def parse_torque(value):
    """Вернуть момент в Н·м и верхнюю границу оборотов его достижения."""
    if pd.isna(value):
        return np.nan, np.nan

    text = str(value).lower().replace(",", "")
    number = re.search(r"\d+(?:\.\d+)?", text)
    if number is None:
        return np.nan, np.nan

    torque = float(number.group())
    # В записи 380Nm(38.7kgm) основная единица — Nm.
    if "kgm" in text and "nm" not in text:
        torque *= 9.80665

    parts = re.split(r"@|\bat\b|/", text, maxsplit=1)
    rpm = np.nan
    if len(parts) == 2:
        rpm_text = parts[1].split("(")[0]
        numbers = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", rpm_text)]
        if numbers:
            rpm = sum(numbers[:2]) if "+/-" in rpm_text else max(numbers)
    return torque, rpm


def clean_data(data):
    """Убрать единицы измерения; пропуски оставить для обучения imputer."""
    result = data.copy()
    for column in ["mileage", "engine", "max_power"]:
        result[column] = pd.to_numeric(
            result[column].astype("string").str.extract(r"(\d+(?:\.\d+)?)", expand=False),
            errors="coerce",
        ).astype(float)

    torque = result["torque"].map(parse_torque)
    result[["torque", "max_torque_rpm"]] = pd.DataFrame(torque.tolist(), index=result.index)
    return result


def prepare_features(data, engineered=False):
    """Преобразовать сырые строки CSV в признаки модели."""
    result = clean_data(data)
    names = result["name"].str.strip().str.replace(r"\s+", " ", regex=True)
    result["name"] = names.str.split().str[0]
    result.loc[names.str.startswith("Land Rover", na=False), "name"] = "Land Rover"

    if engineered:
        result["model_name"] = names.str.split().str[:2].str.join(" ")
        land_rover = names.str.startswith("Land Rover", na=False)
        result.loc[land_rover, "model_name"] = names[land_rover].str.split().str[:3].str.join(" ")
        result["year_squared"] = (result["year"] - 2000) ** 2
        result["power_per_litre"] = result["max_power"] / (result["engine"].where(result["engine"] > 0) / 1000)
        result["log_km_driven"] = np.log1p(result["km_driven"])

    return result.drop(columns="selling_price", errors="ignore")
