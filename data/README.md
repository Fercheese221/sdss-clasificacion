# Datos

Los datos no se incluyen en el repositorio.

## Fuente

*Stellar Classification Dataset – SDSS17*, publicado en Kaggle:
https://www.kaggle.com/datasets/fedesoriano/stellar-classification-dataset-sdss17

Contiene 100,000 observaciones del SDSS Data Release 17, con 17 variables y la clase (GALAXY, STAR, QSO).

## Cómo obtenerlos

**Opción 1: descarga manual.** Descargar el archivo desde la página de Kaggle y colocar `star_classification.csv` en `data/raw/`.

**Opción 2: Kaggle CLI.** Con una cuenta de Kaggle y su token de API configurado:

```bash
kaggle datasets download -d fedesoriano/stellar-classification-dataset-sdss17 -p data/raw --unzip
```

## Carpetas

- `raw/`: archivo original, sin modificar.
- `processed/`: datos limpios generados por `02_preprocesamiento.ipynb`.

## Extensión: conjunto con morfología

*SDSS Photometric Measurements with Labels* (Tran y Ong, 2016), Zenodo, DOI [10.5281/zenodo.58500](https://doi.org/10.5281/zenodo.58500). Licencia CC BY 4.0.

Unos 2.8 millones de objetos del SDSS DR12 con magnitudes PSF y Petrosian, colores, tamaño aparente y clase. Las variables vienen corregidas por extinción del polvo y estandarizadas.

Descargar `sdss.h5` (325 MB) y colocarlo en `data/raw/`:

https://zenodo.org/records/58500/files/sdss.h5?download=1
