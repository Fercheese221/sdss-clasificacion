# Clasificación de objetos astronómicos con datos del SDSS

Clasificación de objetos del Sloan Digital Sky Survey (Data Release 17) en **galaxias**, **estrellas** y **cuásares**.

El proyecto compara dos versiones del problema:

- **Con redshift:** usa la fotometría y el corrimiento al rojo obtenido del espectro.
- **Solo fotometría:** usa únicamente las magnitudes en los filtros u, g, r, i, z y sus colores. Es el caso realista cuando no se dispone de espectro.

## Resultados

F1 macro en el conjunto de prueba (20,000 objetos no usados en ninguna etapa anterior), con intervalo de confianza bootstrap del 95% para los mejores modelos:

| Modelo | Sin redshift | Con redshift |
|---|---|---|
| Random Forest | **0.855** (0.849–0.860) | **0.977** (0.975–0.980) |
| XGBoost | 0.853 (0.848–0.859) | 0.976 (0.974–0.978) |
| kNN | 0.847 | 0.954 |
| Regresión logística | 0.672 | 0.958 |
| QDA | 0.690 | 0.940 |
| LDA | 0.663 | 0.816 |
| *Línea base (clase más frecuente)* | *0.249* | *0.249* |

Recall por clase de XGBoost en prueba:

| Clase | Sin redshift | Con redshift |
|---|---|---|
| Galaxia | 0.952 | 0.987 |
| Estrella | 0.768 | 0.996 |
| Cuásar | 0.814 | 0.935 |

![Validación cruzada contra prueba](reports/figures/12_validacion_contra_prueba.png)

### Hallazgos principales

- **Fuga de información en los metadatos.** La placa del espectrógrafo predice la clase con 73.7% de exactitud (60.2% con clases permutadas), porque cada placa corresponde a un programa de observación que selecciona ciertos tipos de objeto. Todos los metadatos y la posición en el cielo se descartaron.
- **Colores en lugar de magnitudes.** La fotometría se representa con cuatro colores (u−g, g−r, r−i, i−z) más la magnitud r: conserva toda la información de las cinco magnitudes sin dependencia lineal y separa la forma del espectro del brillo general.
- **Sin redshift, las fronteras no son lineales.** Random Forest, XGBoost y kNN superan en ~18 puntos a los modelos lineales y a QDA, casi todo gracias a clasificar mejor las estrellas, que forman un locus curvo en el espacio de colores.
- **Un límite de información.** Sin redshift, tres modelos muy distintos convergen en un F1 macro de ~0.85: los errores restantes son objetos cuyos colores son compatibles con más de una clase.
- **El redshift aporta ~12 puntos** al mejor modelo, sobre todo a las estrellas (+22 puntos de recall), que quedan identificadas por su redshift prácticamente nulo.
- **Random Forest y XGBoost son equivalentes.** Sin redshift no hay diferencia significativa; con redshift Random Forest es mejor por 0.0015, una diferencia irrelevante en la práctica. XGBoost se ajusta en menos de la mitad del tiempo.
- **Los errores se concentran en objetos débiles.** Los objetos con r > 21 son el 26% de los datos y acumulan cerca de la mitad de los errores sin redshift y el 60% con redshift. Sin redshift, el error principal son estrellas rojas y débiles con colores de galaxia roja; con redshift, cuásares de redshift bajo con colores enrojecidos.
- **Los modelos aprenden física conocida**, como el exceso ultravioleta de los cuásares, y también al menos un efecto de selección del levantamiento (un salto en r ≈ 17.7 para galaxias).

![Diagramas color-color](reports/figures/07_diagramas_color_color.png)

![Matrices de confusión sin redshift](reports/figures/13_matrices_confusion_sin_redshift.png)

![Importancia SHAP por clase](reports/figures/16_shap_importancia_global.png)

![Estrellas clasificadas como galaxias](reports/figures/20_errores_estrellas_galaxias.png)

El análisis completo, con la interpretación de cada resultado, está en los notebooks.

## Extensión: clasificación con morfología

Sin redshift, tres modelos distintos topaban en un F1 macro de ~0.85, lo que sugería un límite de información de los colores. Para comprobarlo se usó un segundo conjunto, *SDSS Photometric Measurements with Labels* (SDSS DR12, ~2.8 millones de objetos, Zenodo), que incluye **información morfológica**: magnitudes PSF (que suponen una fuente puntual) y Petrosian (que capturan la luz extendida) y el radio de Petrosian. Se compararon dos conjuntos de variables sobre los mismos datos:

- **A (solo colores):** 4 colores PSF y la magnitud PSF en r, el equivalente a la versión sin redshift.
- **B (con morfología):** además, la fotometría Petrosian y el radio (11 variables).

F1 macro en el conjunto de prueba (560,192 objetos), con intervalo de confianza bootstrap del 95%:

| Modelo | A (solo colores) | B (con morfología) | Diferencia B − A |
|---|---|---|---|
| XGBoost | 0.899 (0.898–0.900) | **0.932** (0.931–0.933) | +0.034 |
| kNN | 0.890 (0.889–0.891) | 0.913 (0.912–0.914) | +0.023 |
| Regresión logística | 0.753 (0.752–0.755) | 0.853 (0.851–0.854) | +0.099 |

Recall por clase de XGBoost:

| Clase | A (solo colores) | B (con morfología) |
|---|---|---|
| Galaxia | 0.967 | 0.988 |
| Estrella | 0.890 | 0.932 |
| Cuásar | 0.831 | 0.875 |

### Hallazgos de la extensión

- **La morfología supera el límite de los colores** en los tres modelos (todas las diferencias son significativas) y elimina entre 21% y 40% del error. El límite observado en el proyecto principal era de información, no de capacidad de los modelos.
- **Corrige las confusiones con galaxias:** en XGBoost, las estrellas clasificadas como galaxias bajan 74% y los cuásares clasificados como galaxias 54%. Se confirma que las estrellas confundidas con galaxias eran fuentes puntuales con colores de galaxia roja.
- **No corrige la confusión entre estrellas y cuásares**, porque ambos son fuentes puntuales: pasa de ser el 32% de los errores de XGBoost al 59%. Separarlos requiere información espectral, como el redshift.
- **Ayuda mucho en objetos brillantes y poco en los débiles:** el error baja entre 64% y 73% en los deciles más brillantes y solo entre 13% y 21% en los más débiles, donde las galaxias lejanas se ven casi como puntos.
- **La información útil está en la relación entre las magnitudes PSF y Petrosian** y, en menor medida, en el radio; los colores Petrosian casi no aportan.
- **Limitaciones:** las variables vienen estandarizadas con todo el conjunto (sin unidades físicas), y la muestra, las magnitudes y las proporciones de clase difieren de las del SDSS17, por lo que la comparación válida es entre A y B dentro de este conjunto.

![Magnitud PSF contra Petrosian](reports/figures/25_morf_morfologia.png)

![Efecto de la morfología](reports/figures/27_morf_efecto_morfologia.png)

![Matrices de confusión con y sin morfología](reports/figures/28_morf_matrices_confusion.png)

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
pip install -e .
```

**Con pip:**

```bash
python -m venv .venv
source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

`pip install -e .` instala el paquete `sdss` de `src/` para poder importarlo desde los notebooks.

## Datos

Ver [`data/README.md`](data/README.md). El significado de cada variable está en [`docs/diccionario_datos.md`](docs/diccionario_datos.md) y, para la extensión, en [`docs/diccionario_morfologia.md`](docs/diccionario_morfologia.md).

## Reproducir

Ejecutar los notebooks en orden:

1. `01_exploracion.ipynb`: análisis exploratorio.
2. `02_preprocesamiento.ipynb`: limpieza, selección de variables y partición; genera `data/processed/`.
3. `03_modelado.ipynb`: ajuste de hiperparámetros con validación cruzada; genera `models/` y `results/`. Es el más lento (~20 minutos, según el procesador).
4. `04_evaluacion.ipynb`: evaluación en el conjunto de prueba.
5. `05_interpretacion.ipynb`: importancia de variables, SHAP y análisis de errores.
6. `06_morfologia_exploracion.ipynb`: extensión con morfología; exploración y preprocesamiento del conjunto DR12 (requiere `data/raw/sdss.h5`).
7. `07_morfologia_modelado.ipynb`: extensión con morfología; modelado, evaluación e interpretación. Tarda entre 40 y 60 minutos, según el procesador.

Todos los procesos aleatorios usan la semilla 42.

## Plan de trabajo

**Fase 1. Configuración del repositorio.** Estructura de carpetas, `.gitignore` y dependencias con versión fija (`requirements.txt` como lista única, reutilizada por `environment.yml`).

**Fase 2. Obtención de datos.** Descarga del *Stellar Classification Dataset – SDSS17* e instrucciones para obtenerlo en `data/README.md`.

**Fase 3. Diccionario de datos.** Unidad, significado y decisión (usar, transformar o descartar) de cada variable, agrupadas en posición, fotometría, espectroscopía, metadatos de la observación y clase.

**Fase 4. Exploración.** Balance de clases, distribuciones por clase, correlaciones y diagramas color-color, con la explicación física de magnitudes, colores y redshift.

**Fase 5. Preprocesamiento.** Eliminación de valores centinela (−9999) y de identificadores (incluidos `plate`, `MJD` y `spec_obj_ID`, que pueden filtrar información de la clase), creación de colores (u−g, g−r, r−i, i−z), selección de variables (cuatro colores más `r`, con y sin redshift) y partición estratificada con semilla fija.

**Fase 6. Modelado.** Un mismo pipeline sobre dos conjuntos de variables (con y sin redshift): recorte de valores extremos a los cuantiles 0.1% y 99.9%, escalamiento y modelo (LDA, QDA, regresión logística multinomial, kNN, Random Forest y XGBoost). Ajuste de hiperparámetros con validación cruzada estratificada de 5 pliegues sobre el conjunto de entrenamiento; el conjunto de prueba se usa solo en la evaluación final.

**Fase 7. Evaluación.** F1 macro, exactitud y exactitud balanceada en el conjunto de prueba, con intervalos de confianza bootstrap; métricas por clase, matrices de confusión y comparación pareada entre Random Forest y XGBoost.

**Fase 8. Interpretación y comparación.** Importancia por permutación, valores SHAP, análisis de los objetos mal clasificados y efecto del redshift en el desempeño.

**Fase 9. Documentación final.** Resultados principales con gráficas en este README e instrucciones para reproducir el análisis.

**Extensiones opcionales.** ACP, conglomerados no supervisados, predicción del redshift fotométrico, detección de anomalías y clasificación con morfología.

**Extensión: clasificación con morfología.** Con el conjunto *SDSS Photometric Measurements with Labels* (DR12, ~2.8 millones de objetos, Zenodo), se evalúa si la información morfológica (magnitudes PSF contra Petrosian y tamaño aparente) supera el límite observado al clasificar solo con colores. Se comparan dos conjuntos de variables sobre los mismos datos: solo colores PSF más `psfMag_r` (A) y colores más morfología (B), con XGBoost (búsqueda de hiperparámetros en una muestra de 200,000 objetos y entrenamiento con todo el conjunto de entrenamiento) y con regresión logística y kNN (entrenados con la muestra). Notebooks: `06_morfologia_exploracion.ipynb` (fases E1 a E4) y `07_morfologia_modelado.ipynb` (fases E5 a E7).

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
  - [x] `src/sdss/interpretation.py`
  - [x] `notebooks/05_interpretacion.ipynb`
- [x] **Fase 9. Documentación final**
  - [x] Resultados y gráficas en el README
  - [x] Instrucciones de reproducción
- [ ] **Extensiones opcionales**
  - [ ] ACP
  - [ ] Conglomerados no supervisados
  - [ ] Redshift fotométrico
  - [ ] Detección de anomalías
  - [x] Clasificación con morfología (conjunto DR12 de Zenodo)
    - [x] E1. Obtención e inspección de los datos
    - [x] E2. Diccionario de datos
    - [x] E3. Exploración
    - [x] E4. Preprocesamiento
    - [x] E5. Modelado
    - [x] E6. Evaluación
    - [x] E7. Interpretación
    - [x] E8. Documentación

## Referencias

- fedesoriano. *Stellar Classification Dataset – SDSS17*. Kaggle. https://www.kaggle.com/datasets/fedesoriano/stellar-classification-dataset-sdss17
- Abdurro'uf et al. (2022). The Seventeenth Data Release of the Sloan Digital Sky Surveys. *The Astrophysical Journal Supplement Series*, 259, 35. https://doi.org/10.3847/1538-4365/ac4414

- Tran, A. y Ong, C. S. (2016). *SDSS Photometric Measurements with Labels*. Zenodo. https://doi.org/10.5281/zenodo.58500
- Alam, S. et al. (2015). The Eleventh and Twelfth Data Releases of the Sloan Digital Sky Survey: Final Data from SDSS-III. *The Astrophysical Journal Supplement Series*, 219, 12. https://doi.org/10.1088/0067-0049/219/1/12

Las fuentes de las descripciones de cada variable están en [`docs/diccionario_datos.md`](docs/diccionario_datos.md) y [`docs/diccionario_morfologia.md`](docs/diccionario_morfologia.md).

## Licencia

El código, los notebooks y la documentación de este repositorio se distribuyen bajo la licencia MIT (ver [`LICENSE`](LICENSE)).

Los datos no se incluyen en el repositorio y tienen sus propias condiciones de uso: el *Stellar Classification Dataset – SDSS17* (Kaggle) y *SDSS Photometric Measurements with Labels* (Zenodo, CC BY 4.0) provienen del Sloan Digital Sky Survey. Si se usan, deben citarse las fuentes indicadas en la sección de referencias.