"""Creación de colores, conjuntos de variables y recorte de valores extremos."""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted

from sdss.data import OBJETIVO

COLORES = ["u_g", "g_r", "r_i", "i_z"]

# Los cuatro colores más una magnitud de referencia (r) contienen la misma
# información que las cinco magnitudes, pero sin redundancia: incluir las
# cinco magnitudes y los cuatro colores haría la matriz de variables
# linealmente dependiente.
FOTOMETRIA = COLORES + ["r"]

CONJUNTOS = {
    "sin_redshift": FOTOMETRIA,
    "con_redshift": FOTOMETRIA + ["redshift"],
}


def agregar_colores(df: pd.DataFrame) -> pd.DataFrame:
    """Añade los colores entre filtros contiguos (diferencias de magnitudes)."""
    return df.assign(
        u_g=df["u"] - df["g"],
        g_r=df["g"] - df["r"],
        r_i=df["r"] - df["i"],
        i_z=df["i"] - df["z"],
    )


def separar_xy(df: pd.DataFrame, conjunto: str) -> tuple[pd.DataFrame, pd.Series]:
    """Devuelve las variables del conjunto indicado y la variable objetivo."""
    if conjunto not in CONJUNTOS:
        raise ValueError(f"Conjunto desconocido: {conjunto}. Opciones: {list(CONJUNTOS)}")
    return df[CONJUNTOS[conjunto]], df[OBJETIVO]


class Recortador(TransformerMixin, BaseEstimator):
    """Recorta cada variable a los cuantiles aprendidos en el ajuste (winsorización).

    Los límites se calculan solo con los datos que recibe ``fit``. Dentro de un
    pipeline, eso significa que se aprenden únicamente con el entrenamiento de
    cada pliegue de la validación cruzada.
    """

    def __init__(self, inferior: float = 0.001, superior: float = 0.999):
        self.inferior = inferior
        self.superior = superior

    def fit(self, X, y=None):
        if hasattr(X, "columns"):
            self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        valores = np.asarray(X, dtype=float)
        self.n_features_in_ = valores.shape[1]
        self.limite_inferior_ = np.quantile(valores, self.inferior, axis=0)
        self.limite_superior_ = np.quantile(valores, self.superior, axis=0)
        return self

    def transform(self, X):
        check_is_fitted(self, ["limite_inferior_", "limite_superior_"])
        valores = np.asarray(X, dtype=float)
        return np.clip(valores, self.limite_inferior_, self.limite_superior_)

    def get_feature_names_out(self, input_features=None):
        if input_features is not None:
            return np.asarray(input_features, dtype=object)
        if hasattr(self, "feature_names_in_"):
            return self.feature_names_in_
        return np.asarray([f"x{i}" for i in range(self.n_features_in_)], dtype=object)
