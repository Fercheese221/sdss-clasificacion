# Clasificación de objetos astronómicos con datos del SDSS

Clasificación de objetos del Sloan Digital Sky Survey (Data Release 17) en **galaxias**, **estrellas** y **cuásares**.

El proyecto compara dos versiones del problema:

- **Con redshift:** usa la fotometría y el corrimiento al rojo obtenido del espectro.
- **Solo fotometría:** usa únicamente las magnitudes en los filtros u, g, r, i, z y sus colores. Es el caso realista cuando no se dispone de espectro.

## Resultados

*Pendiente.*

## Estructura

```
├── data/            # datos crudos y procesados (no se suben; ver data/README.md)
├── docs/            # diccionario de datos
├── notebooks/       # análisis paso a paso
├── src/sdss/        # código reutilizable
├── models/          # modelos entrenados (no se suben; se generan con 03_modelado.ipynb)
├── reports/figures/ # gráficas
└── results/         # métricas guardadas
```

## Instalación

Requiere Python 3.12.

**Con conda:**

```bash
conda env create -f environment.yml
conda activate sdss-clasificacion
```

**Con pip:**

```bash
python -m venv .venv
source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`pip install -e .` instala el paquete `sdss` de `src/` para poder importarlo desde los notebooks.

## Datos

Ver [`data/README.md`](data/README.md).

## Plan de trabajo

**Fase 1. Configuración del repositorio.** Estructura de carpetas, `.gitignore`, dependencias con versión fija (`requirements.txt` como lista única, reutilizada por `environment.yml`).

**Fase 2. Obtención de datos.** Descarga del *Stellar Classification Dataset – SDSS17* e instrucciones para obtenerlo en `data/README.md`.

**Fase 3. Diccionario de datos.** Unidad, significado y decisión (usar, transformar o descartar) de cada variable, agrupadas en posición, fotometría, espectroscopía, metadatos de la observación y clase.

**Fase 4. Exploración.** Balance de clases, distribuciones por clase, correlaciones y diagramas color-color, con la explicación física de magnitudes, colores y redshift.

**Fase 5. Preprocesamiento.** Eliminación de valores centinela (−9999) y de identificadores (incluidos `plate`, `MJD` y `spec_obj_ID`, que pueden filtrar información de la clase), creación de colores (u−g, g−r, r−i, i−z), selección de variables (cuatro colores más `r`, con y sin redshift) y partición estratificada con semilla fija.

**Fase 6. Modelado.** Un mismo pipeline sobre dos conjuntos de variables (con y sin redshift): recorte de valores extremos a los cuantiles 0.1% y 99.9%, escalamiento y modelo (LDA, QDA, regresión logística multinomial, kNN, Random Forest y XGBoost; MLP opcional). Ajuste de hiperparámetros con validación cruzada estratificada de 5 pliegues sobre el conjunto de entrenamiento; el conjunto de prueba se usa solo en la evaluación final.

**Fase 7. Evaluación.** F1 macro, recall por clase, matrices de confusión y validación cruzada estratificada.

**Fase 8. Interpretación y comparación.** Importancia de variables y SHAP, análisis de las clases que se confunden y efecto del redshift en el desempeño.

**Fase 9. Documentación final.** Resultados principales con gráficas en este README e instrucciones para reproducir el análisis.

**Extensiones opcionales.** ACP, conglomerados no supervisados, predicción del redshift fotométrico, detección de anomalías y clasificación solo con fotometría sobre el conjunto *SDSS Photometric Measurements with Labels* (DR12, ~2.8 millones de objetos, con magnitudes PSF y Petrosian y tamaño aparente), para evaluar si la información morfológica supera el límite observado con los colores.

## Ruta de trabajo

- [x] **Fase 1. Configuración del repositorio**
  - [x] Estructura de carpetas
  - [x] `.gitignore`
  - [x] `requirements.txt` y `environment.yml`
- [x] **Fase 2. Obtención de datos**
  - [x] `data/README.md` con instrucciones de descarga
  - [x] Descargar el CSV en `data/raw/`
- [x] **Fase 3. Diccionario de datos**
  - [x] `docs/diccionario_datos.md`
- [x] **Fase 4. Exploración**
  - [x] `notebooks/01_exploracion.ipynb`
- [x] **Fase 5. Preprocesamiento**
  - [x] `src/sdss/data.py` (carga y limpieza)
  - [x] `src/sdss/features.py` (colores y conjuntos de variables)
  - [x] Añadir `pip install -e .` a la sección de instalación
  - [x] `notebooks/02_preprocesamiento.ipynb`
- [x] **Fase 6. Modelado**
  - [x] `Recortador` en `src/sdss/features.py` (recorte de valores extremos)
  - [x] `src/sdss/models.py`
  - [x] `notebooks/03_modelado.ipynb`
- [x] **Fase 7. Evaluación**
  - [x] `src/sdss/evaluation.py`
  - [x] `notebooks/04_evaluacion.ipynb`
  - [x] Métricas guardadas en `results/`
- [x] **Fase 8. Interpretación y comparación**
  - [x] `notebooks/05_interpretacion.ipynb`
- [ ] **Fase 9. Documentación final**
  - [ ] Resultados y gráficas en el README
  - [ ] Instrucciones de reproducción
- [ ] **Extensiones opcionales**
  - [ ] ACP
  - [ ] Conglomerados no supervisados
  - [ ] Redshift fotométrico
  - [ ] Detección de anomalías
  - [ ] Clasificación con morfología (conjunto DR12 de Zenodo)