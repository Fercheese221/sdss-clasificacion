"""Creación de colores y definición de los conjuntos de variables."""

import pandas as pd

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
