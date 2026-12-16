"""Modelos de clasificación, espacios de búsqueda y ajuste con validación cruzada."""

import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import (
    LinearDiscriminantAnalysis,
    QuadraticDiscriminantAnalysis,
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from sdss.data import SEMILLA
from sdss.features import Recortador

CLASES = ["GALAXY", "STAR", "QSO"]
CODIGOS = {clase: i for i, clase in enumerate(CLASES)}

METRICAS = {
    "f1_macro": "f1_macro",
    "exactitud": "accuracy",
    "exactitud_balanceada": "balanced_accuracy",
}
METRICA_PRINCIPAL = "f1_macro"

# Para cada modelo: estimador, espacio de búsqueda y número de combinaciones a
# probar (None = búsqueda exhaustiva en la rejilla). Los nombres de los
# hiperparámetros llevan el prefijo "modelo__" porque el estimador es el
# último paso del pipeline.
MODELOS = {
    "LDA": {
        "estimador": LinearDiscriminantAnalysis(),
        "espacio": {},
        "n_iter": None,
    },
    "QDA": {
        "estimador": QuadraticDiscriminantAnalysis(),
        "espacio": {"modelo__reg_param": [1e-4, 1e-3, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9]},
        "n_iter": None,
    },
    "Regresión logística": {
        "estimador": LogisticRegression(max_iter=5000),
        "espacio": {"modelo__alpha": [1000, 100, 10, 1, 0.1, 0.01, 0.001, 0.0001]},
        "n_iter": None,
    },
    "kNN": {
        "estimador": KNeighborsClassifier(),
        "espacio": {
            "modelo__n_neighbors": [1, 3, 5, 9, 15, 31, 51, 75],
            "modelo__weights": ["uniform", "distance"],
        },
        "n_iter": None,
    },
    "Random Forest": {
        "estimador": RandomForestClassifier(random_state=SEMILLA, n_jobs=1),
        "espacio": {
            "modelo__n_estimators": [200, 400],
            "modelo__max_depth": [None, 10, 20],
            "modelo__min_samples_leaf": [1, 2, 5],
            "modelo__max_features": ["sqrt", 0.5, None],
        },
        "n_iter": 10,
    },
    "XGBoost": {
        "estimador": XGBClassifier(
            objective="multi:softprob",
            tree_method="hist",
            random_state=SEMILLA,
            n_jobs=1,
        ),
        "espacio": {
            "modelo__n_estimators": [200, 400, 800],
            "modelo__learning_rate": [0.03, 0.1, 0.3],
            "modelo__max_depth": [3, 5, 7, 9],
            "modelo__subsample": [0.8, 1.0],
            "modelo__colsample_bytree": [0.8, 1.0],
        },
        "n_iter": 25,
    },
}


def codificar_clases(y: pd.Series) -> pd.Series:
    """Convierte las clases a enteros (GALAXY=0, STAR=1, QSO=2), como requiere XGBoost."""
    return y.map(CODIGOS)


def crear_pipeline(estimador) -> Pipeline:
    """Recorte de extremos, escalamiento y modelo, en ese orden.

    Todos los modelos usan los mismos pasos para que la comparación sea
    uniforme. Para los modelos de árboles el recorte y el escalamiento no
    cambian nada, pero tampoco estorban.
    """
    return Pipeline([
        ("recorte", Recortador()),
        ("escala", StandardScaler()),
        ("modelo", estimador),
    ])


def ajustar_modelo(nombre: str, X, y, n_pliegues: int = 5, semilla: int = SEMILLA,
                   n_jobs: int = -1, espacio: dict | None = None):
    """Busca los mejores hiperparámetros con validación cruzada estratificada.

    ``espacio`` permite reemplazar el espacio de búsqueda definido en MODELOS
    (con la misma forma, por ejemplo {"modelo__n_neighbors": [5, 15]}).

    Devuelve el objeto de búsqueda ya ajustado; ``best_estimator_`` es el
    pipeline reentrenado con todos los datos recibidos.
    """
    config = dict(MODELOS[nombre])
    if espacio is not None:
        config["espacio"] = espacio
    pipeline = crear_pipeline(config["estimador"])
    cv = StratifiedKFold(n_splits=n_pliegues, shuffle=True, random_state=semilla)
    comunes = dict(
        scoring=METRICAS,
        refit=METRICA_PRINCIPAL,
        cv=cv,
        n_jobs=n_jobs,
        return_train_score=True,
    )
    if config["n_iter"] is None:
        busqueda = GridSearchCV(pipeline, config["espacio"], **comunes)
    else:
        busqueda = RandomizedSearchCV(
            pipeline, config["espacio"], n_iter=config["n_iter"],
            random_state=semilla, **comunes,
        )
    return busqueda.fit(X, y)


def resumir_busqueda(busqueda) -> dict:
    """Métricas de validación cruzada de la mejor combinación de hiperparámetros."""
    res = busqueda.cv_results_
    i = busqueda.best_index_
    resumen = {}
    for metrica in METRICAS:
        resumen[f"{metrica}_media"] = res[f"mean_test_{metrica}"][i]
        resumen[f"{metrica}_desv"] = res[f"std_test_{metrica}"][i]
    resumen["f1_macro_entrenamiento"] = res["mean_train_f1_macro"][i]
    resumen["segundos_ajuste"] = res["mean_fit_time"][i]
    resumen["combinaciones_probadas"] = len(res["params"])
    resumen["mejores_hiperparametros"] = {
        k.removeprefix("modelo__"): (v.item() if isinstance(v, np.generic) else v)
        for k, v in busqueda.best_params_.items()
    }
    return resumen