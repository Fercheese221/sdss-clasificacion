"""Métricas, intervalos de confianza y gráficas para la evaluación final."""

import unicodedata
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_recall_fscore_support,
)

from sdss.data import SEMILLA
from sdss.models import CLASES, MODELOS


def nombre_archivo(texto: str) -> str:
    """Convierte un nombre de modelo en un nombre de archivo sin acentos ni espacios."""
    sin_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_acentos.lower().replace(" ", "_")


def cargar_modelos(directorio: Path | str, conjuntos) -> dict:
    """Carga los pipelines entrenados en 03_modelado.ipynb.

    Devuelve un diccionario con llaves (conjunto, nombre del modelo).
    """
    directorio = Path(directorio)
    modelos = {}
    for conjunto in conjuntos:
        for nombre in MODELOS:
            ruta = directorio / f"{conjunto}__{nombre_archivo(nombre)}.joblib"
            modelos[(conjunto, nombre)] = joblib.load(ruta)
    return modelos


def metricas_globales(y, prediccion) -> dict:
    """F1 macro, exactitud y exactitud balanceada."""
    return {
        "f1_macro": f1_score(y, prediccion, average="macro"),
        "exactitud": accuracy_score(y, prediccion),
        "exactitud_balanceada": balanced_accuracy_score(y, prediccion),
    }


def metricas_por_clase(y, prediccion) -> pd.DataFrame:
    """Precisión, recall, F1 y soporte de cada clase."""
    precision, recall, f1, soporte = precision_recall_fscore_support(
        y, prediccion, labels=range(len(CLASES)), average=None, zero_division=0
    )
    return pd.DataFrame(
        {"precision": precision, "recall": recall, "f1": f1, "soporte": soporte},
        index=pd.Index(CLASES, name="clase"),
    )


def _f1_macro_desde_matriz(matriz: np.ndarray) -> float:
    """F1 macro a partir de una matriz de confusión (filas = clase real)."""
    aciertos = np.diag(matriz).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.nan_to_num(aciertos / matriz.sum(axis=0))
        recall = np.nan_to_num(aciertos / matriz.sum(axis=1))
        f1 = np.nan_to_num(2 * precision * recall / (precision + recall))
    return f1.mean()


def _f1_bootstrap(y, predicciones: list, n_remuestras: int, semilla: int) -> np.ndarray:
    """F1 macro de cada predicción en las mismas remuestras bootstrap.

    Devuelve un arreglo de forma (n_remuestras, número de predicciones). Usar
    las mismas remuestras para todas las predicciones permite comparar modelos
    de forma pareada.
    """
    y = np.asarray(y)
    predicciones = [np.asarray(p) for p in predicciones]
    k = len(CLASES)
    rng = np.random.default_rng(semilla)
    resultados = np.empty((n_remuestras, len(predicciones)))
    for b in range(n_remuestras):
        indices = rng.integers(0, len(y), len(y))
        for j, prediccion in enumerate(predicciones):
            celdas = y[indices] * k + prediccion[indices]
            matriz = np.bincount(celdas, minlength=k * k).reshape(k, k)
            resultados[b, j] = _f1_macro_desde_matriz(matriz)
    return resultados


def intervalo_f1(y, prediccion, n_remuestras: int = 1000, nivel: float = 0.95,
                 semilla: int = SEMILLA) -> tuple[float, float]:
    """Intervalo de confianza bootstrap (percentil) del F1 macro."""
    valores = _f1_bootstrap(y, [prediccion], n_remuestras, semilla)[:, 0]
    alfa = (1 - nivel) / 2
    return tuple(np.quantile(valores, [alfa, 1 - alfa]))


def diferencia_f1(y, prediccion_a, prediccion_b, n_remuestras: int = 1000,
                  nivel: float = 0.95, semilla: int = SEMILLA) -> dict:
    """Diferencia de F1 macro (A − B) con intervalo de confianza bootstrap pareado."""
    valores = _f1_bootstrap(y, [prediccion_a, prediccion_b], n_remuestras, semilla)
    diferencias = valores[:, 0] - valores[:, 1]
    alfa = (1 - nivel) / 2
    inferior, superior = np.quantile(diferencias, [alfa, 1 - alfa])
    return {
        "diferencia": f1_score(y, prediccion_a, average="macro")
                      - f1_score(y, prediccion_b, average="macro"),
        "ic_inferior": inferior,
        "ic_superior": superior,
        "proporcion_a_mejor": (diferencias > 0).mean(),
    }


def graficar_matriz_confusion(y, prediccion, ax, titulo: str = "") -> None:
    """Matriz de confusión normalizada por clase real, con porcentajes y conteos."""
    k = len(CLASES)
    y = np.asarray(y)
    prediccion = np.asarray(prediccion)
    conteos = np.bincount(y * k + prediccion, minlength=k * k).reshape(k, k)
    proporciones = conteos / conteos.sum(axis=1, keepdims=True)

    ax.imshow(proporciones, cmap="Blues", vmin=0, vmax=1)
    for i in range(k):
        for j in range(k):
            color = "white" if proporciones[i, j] > 0.5 else "black"
            ax.text(j, i, f"{proporciones[i, j]:.1%}\n({conteos[i, j]:,})",
                    ha="center", va="center", color=color, fontsize=9)
    ax.set_xticks(range(k), CLASES)
    ax.set_yticks(range(k), CLASES)
    ax.set(xlabel="Predicción", ylabel="Clase real", title=titulo)
    ax.grid(False)