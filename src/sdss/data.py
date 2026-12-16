"""Carga, limpieza y partición de los datos del SDSS."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

SEMILLA = 42
OBJETIVO = "class"
MAGNITUDES = ["u", "g", "r", "i", "z"]
VALOR_CENTINELA = -9999

# Metadatos de la observación y posición en el cielo: no describen la física
# del objeto y algunos (plate, MJD, spec_obj_ID, alpha, delta) filtran
# información de la clase. Ver docs/diccionario_datos.md.
VARIABLES_DESCARTADAS = [
    "obj_ID", "run_ID", "rerun_ID", "cam_col", "field_ID",
    "spec_obj_ID", "plate", "MJD", "fiber_ID", "alpha", "delta",
]


def cargar_datos(ruta: Path | str) -> pd.DataFrame:
    """Lee el CSV original del SDSS17."""
    return pd.read_csv(ruta)


def quitar_centinelas(df: pd.DataFrame) -> pd.DataFrame:
    """Elimina las filas con el valor centinela en alguna magnitud."""
    con_centinela = (df[MAGNITUDES] == VALOR_CENTINELA).any(axis=1)
    return df.loc[~con_centinela].reset_index(drop=True)


def descartar_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Quita los metadatos y la posición en el cielo."""
    return df.drop(columns=VARIABLES_DESCARTADAS)


def particionar(
    df: pd.DataFrame, proporcion_prueba: float = 0.2, semilla: int = SEMILLA
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide en entrenamiento y prueba, estratificando por clase."""
    entrenamiento, prueba = train_test_split(
        df,
        test_size=proporcion_prueba,
        stratify=df[OBJETIVO],
        random_state=semilla,
    )
    return entrenamiento.reset_index(drop=True), prueba.reset_index(drop=True)
