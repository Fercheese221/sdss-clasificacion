"""Carga y conjuntos de variables del conjunto con morfología (SDSS DR12, Zenodo)."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from sdss.data import OBJETIVO, SEMILLA

CLAVE_HDF = "/sdss"

# El conjunto usa otros nombres de clase; se traducen a los del proyecto
# para reutilizar CLASES y codificar_clases de sdss.models.
TRADUCCION_CLASES = {"Galaxy": "GALAXY", "Star": "STAR", "Quasar": "QSO"}

POSICION = ["ra", "dec"]
MAG_PSF = "psfMag_r_w14"
COLORES_PSF = ["psf_u_g_w14", "psf_g_r_w14", "psf_r_i_w14", "psf_i_z_w14"]
MAG_PETRO = "petroMag_r_w14"
COLORES_PETRO = ["petro_u_g_w14", "petro_g_r_w14", "petro_r_i_w14", "petro_i_z_w14"]
RADIO = "petroRad_r"
VARIABLES = COLORES_PSF + [MAG_PSF] + COLORES_PETRO + [MAG_PETRO, RADIO]

CONJUNTOS_MORFOLOGIA = {
    # Equivalente a la versión sin redshift del proyecto principal.
    "solo_colores": COLORES_PSF + [MAG_PSF],
    # Las 11 variables: colores y magnitudes PSF y Petrosian, y tamaño.
    "con_morfologia": VARIABLES,
}


def cargar_morfologia(ruta: Path | str) -> pd.DataFrame:
    """Lee sdss.h5 y traduce las clases a GALAXY, STAR y QSO."""
    df = pd.read_hdf(ruta, key=CLAVE_HDF)
    return df.assign(**{OBJETIVO: df[OBJETIVO].map(TRADUCCION_CLASES)})


def muestra_estratificada(df: pd.DataFrame, n: int, semilla: int = SEMILLA) -> pd.DataFrame:
    """Muestra de n filas que conserva las proporciones de clase."""
    if n >= len(df):
        return df.copy()
    muestra, _ = train_test_split(df, train_size=n, stratify=df[OBJETIVO], random_state=semilla)
    return muestra.reset_index(drop=True)


def separar_xy_morfologia(df: pd.DataFrame, conjunto: str) -> tuple[pd.DataFrame, pd.Series]:
    """Devuelve las variables del conjunto indicado y la variable objetivo."""
    if conjunto not in CONJUNTOS_MORFOLOGIA:
        raise ValueError(f"Conjunto desconocido: {conjunto}. Opciones: {list(CONJUNTOS_MORFOLOGIA)}")
    return df[CONJUNTOS_MORFOLOGIA[conjunto]], df[OBJETIVO]
