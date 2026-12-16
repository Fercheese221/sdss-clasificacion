"""Importancia de variables, valores SHAP y análisis de errores."""

import numpy as np
import pandas as pd
import shap
from sklearn.inspection import permutation_importance

from sdss.data import SEMILLA
from sdss.models import CLASES, METRICA_PRINCIPAL


def importancia_permutacion(modelo, X, y, n_repeticiones: int = 10,
                            semilla: int = SEMILLA) -> pd.DataFrame:
    """Caída del F1 macro al permutar cada variable (media y desviación estándar)."""
    resultado = permutation_importance(
        modelo, X, y, scoring=METRICA_PRINCIPAL, n_repeats=n_repeticiones,
        random_state=semilla, n_jobs=-1,
    )
    return pd.DataFrame(
        {"importancia": resultado.importances_mean, "desv": resultado.importances_std},
        index=pd.Index(X.columns, name="variable"),
    ).sort_values("importancia", ascending=False)


def valores_shap(pipeline, X: pd.DataFrame) -> shap.Explanation:
    """Valores SHAP del modelo de árboles al final de un pipeline.

    El modelo recibe las variables recortadas y escaladas, pero en la
    explicación se guardan los valores originales de X para que las gráficas
    muestren unidades físicas (magnitudes, colores, redshift). El recorte y el
    escalamiento son monótonos, así que el orden de los valores se conserva.

    Para un clasificador de tres clases, ``values`` tiene forma
    (objetos, variables, clases) y está en unidades de log-odds.
    """
    transformado = pipeline[:-1].transform(X)
    explicador = shap.TreeExplainer(pipeline[-1])
    explicacion = explicador(transformado)
    return shap.Explanation(
        values=explicacion.values,
        base_values=explicacion.base_values,
        data=X.to_numpy(),
        feature_names=list(X.columns),
    )


def importancia_shap_por_clase(explicacion: shap.Explanation) -> pd.DataFrame:
    """Media del valor absoluto de SHAP por variable y clase."""
    return pd.DataFrame(
        np.abs(explicacion.values).mean(axis=0),
        index=pd.Index(explicacion.feature_names, name="variable"),
        columns=CLASES,
    )


def tasa_error_por_intervalo(y, prediccion, valores, bordes) -> pd.DataFrame:
    """Tasa de error y número de objetos en cada intervalo de una variable."""
    datos = pd.DataFrame({
        "intervalo": pd.cut(valores, bordes),
        "error": np.asarray(y) != np.asarray(prediccion),
    })
    return datos.groupby("intervalo", observed=True)["error"].agg(
        tasa_error="mean", n="size"
    )
