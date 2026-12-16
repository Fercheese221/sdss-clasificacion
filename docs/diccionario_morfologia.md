# Diccionario de datos: extensión con morfología

Variables del conjunto *SDSS Photometric Measurements with Labels* [1]: 2,801,002 objetos del SDSS Data Release 12 [3], almacenados en `sdss.h5` (clave `/sdss`), con 14 columnas y sin valores nulos.

## Preprocesamiento que ya trae el conjunto

- **Corrección por extinción del polvo** con las correcciones de Wolf (2014), según la descripción del conjunto [1]. El sufijo `_w14` de las columnas probablemente se refiere a esta corrección.
- **Estandarización:** las 11 variables de fotometría y tamaño están estandarizadas a media 0 y desviación estándar 1 con todo el conjunto [1]. Esto implica que:
  - los valores no están en unidades físicas (magnitudes o segundos de arco), así que no pueden interpretarse umbrales absolutos como "r > 21";
  - la diferencia entre dos variables estandarizadas por separado (por ejemplo, `psfMag_r_w14 − petroMag_r_w14`) no equivale a la diferencia en magnitudes;
  - la estandarización se calculó con todo el conjunto, incluido el que será de prueba. Con 2.8 millones de objetos el efecto es despreciable, pero no puede deshacerse.

## Posición en el cielo

| Variable | Unidad | Descripción | Decisión |
|---|---|---|---|
| `ra` | grados | Ascensión recta [1]. | Solo exploración |
| `dec` | grados | Declinación [1]. | Solo exploración |

Igual que en el proyecto principal, la posición refleja la huella de observación y no se usa en el modelo.

## Fotometría PSF

| Variable | Descripción | Decisión |
|---|---|---|
| `psfMag_r_w14` | Magnitud PSF en el filtro r. | Usar (conjuntos A y B) |
| `psf_u_g_w14` | Color u − g con magnitudes PSF. | Usar (conjuntos A y B) |
| `psf_g_r_w14` | Color g − r con magnitudes PSF. | Usar (conjuntos A y B) |
| `psf_r_i_w14` | Color r − i con magnitudes PSF. | Usar (conjuntos A y B) |
| `psf_i_z_w14` | Color i − z con magnitudes PSF. | Usar (conjuntos A y B) |

**Qué es una magnitud PSF.** Se obtiene ajustando a la imagen del objeto el modelo de cómo el telescopio y la atmósfera dispersan la luz de una fuente puntual (*point spread function*) [2]. Es la medida óptima del flujo para objetos no resueltos: estrellas y cuásares lejanos [2]. Para una galaxia extendida, el modelo de fuente puntual no captura toda su luz y subestima su brillo.

## Fotometría Petrosian

| Variable | Descripción | Decisión |
|---|---|---|
| `petroMag_r_w14` | Magnitud Petrosian en el filtro r. | Usar (conjunto B) |
| `petro_u_g_w14` | Color u − g con magnitudes Petrosian. | Usar (conjunto B) |
| `petro_g_r_w14` | Color g − r con magnitudes Petrosian. | Usar (conjunto B) |
| `petro_r_i_w14` | Color r − i con magnitudes Petrosian. | Usar (conjunto B) |
| `petro_i_z_w14` | Color i − z con magnitudes Petrosian. | Usar (conjunto B) |

**Qué es una magnitud Petrosian.** Mide el flujo dentro de una apertura circular cuyo radio depende del perfil de luz del propio objeto, sin suponer un modelo de su forma [2]. Captura una fracción grande del flujo total de las galaxias [2].

## Tamaño

| Variable | Unidad original | Descripción | Decisión |
|---|---|---|---|
| `petroRad_r` | segundos de arco (estandarizado) | Radio de Petrosian en el filtro r: el radio donde el brillo superficial local cae a 0.2 veces el brillo medio interior [2]. | Usar (conjunto B) |

## Por qué la morfología puede ayudar

Para una fuente puntual (estrella o cuásar), las magnitudes PSF y Petrosian son casi iguales, y su radio de Petrosian es pequeño y parecido al de cualquier otra fuente puntual. Para una galaxia extendida, la magnitud Petrosian es más brillante que la PSF, porque incluye luz que el modelo de fuente puntual no captura, y su radio es mayor. El propio SDSS separa estrellas de galaxias con la diferencia entre magnitudes de modelo y PSF, con un umbral de 0.145 magnitudes [2].

Esta información no existe en el conjunto del proyecto principal, cuyos errores sin redshift se concentran en estrellas rojas y débiles con colores de galaxia.

## Clase

| Variable | Descripción | Decisión |
|---|---|---|
| `class` | `Galaxy`, `Star` o `Quasar` [1]. Se traducen a `GALAXY`, `STAR` y `QSO` para reutilizar el código del proyecto. | Variable objetivo |

Balance: 61.0% galaxias (1,707,233), 25.5% estrellas (714,313) y 13.5% cuásares (379,456).

## Referencias

1. Tran, A. y Ong, C. S. (2016). *SDSS Photometric Measurements with Labels*. Zenodo. https://doi.org/10.5281/zenodo.58500
2. SDSS. *Measures of Flux and Magnitude* (DR17). https://www.sdss4.org/dr17/algorithms/magnitudes/
3. Alam, S. et al. (2015). The Eleventh and Twelfth Data Releases of the Sloan Digital Sky Survey: Final Data from SDSS-III. *The Astrophysical Journal Supplement Series*, 219, 12. https://doi.org/10.1088/0067-0049/219/1/12