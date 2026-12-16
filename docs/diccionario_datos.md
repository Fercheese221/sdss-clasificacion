# Diccionario de datos

Variables del *Stellar Classification Dataset – SDSS17* (100,000 observaciones, 18 columnas) [1], tomadas del Data Release 17 del SDSS [2] y agrupadas por lo que describen. La columna **Decisión** indica cómo se usa cada variable en el modelado:

- **Usar:** entra al modelo tal cual.
- **Transformar:** se usa para construir variables derivadas.
- **Solo exploración:** se analiza, pero no entra al modelo.
- **Descartar:** no se usa.

## Posición en el cielo

| Variable | Unidad | Descripción | Decisión |
|---|---|---|---|
| `alpha` | grados | Ascensión recta (época J2000) [1, 3]: coordenada este-oeste en el cielo, equivalente a la longitud. | Solo exploración |
| `delta` | grados | Declinación (época J2000) [1, 3]: coordenada norte-sur en el cielo, equivalente a la latitud. | Solo exploración |

La posición no es una propiedad física del objeto, así que no debería determinar su clase. Se usa en la exploración para ver la cobertura del levantamiento en el cielo.

## Fotometría

| Variable | Unidad | Descripción | Decisión |
|---|---|---|---|
| `u` | magnitud | Brillo en el filtro ultravioleta (≈ 355 nm) [4, 5]. | Usar y transformar |
| `g` | magnitud | Brillo en el filtro verde (≈ 469 nm) [4, 5]. | Usar y transformar |
| `r` | magnitud | Brillo en el filtro rojo (≈ 617 nm) [4, 5]. | Usar y transformar |
| `i` | magnitud | Brillo en el filtro infrarrojo cercano (≈ 748 nm) [4, 5]. | Usar y transformar |
| `z` | magnitud | Brillo en el filtro infrarrojo (≈ 893 nm) [4, 5]. | Usar y transformar |

**Qué es una magnitud.** Es una medida logarítmica e invertida del brillo: un número **menor** indica un objeto **más brillante**, y una diferencia de 5 magnitudes equivale a un factor de 100 en flujo. El SDSS reporta magnitudes *asinh*, que se comportan como las magnitudes clásicas para objetos brillantes y se mantienen estables para objetos muy débiles [3, 6].

**Qué mide.** El brillo aparente en cada filtro depende de dos cosas: cuánta luz emite el objeto y qué tan lejos está. Por eso una magnitud aislada dice poco sobre qué tipo de objeto es.

**Valores centinela.** Algunas mediciones fallidas aparecen como −9999 en el propio conjunto de datos y deben eliminarse en el preprocesamiento.

## Espectroscopía

| Variable | Unidad | Descripción | Decisión |
|---|---|---|---|
| `redshift` | adimensional | Corrimiento al rojo, z = (λ<sub>observada</sub> − λ<sub>emitida</sub>) / λ<sub>emitida</sub>, medido a partir del espectro [1, 11]. | Usar solo en la versión con redshift |

**Qué mide.** Por la expansión del universo, la luz de los objetos lejanos llega estirada hacia longitudes de onda más largas; cuanto mayor es z, más lejos está el objeto. Las estrellas de la Vía Láctea tienen z ≈ 0, las galaxias valores bajos o moderados y los cuásares, que son núcleos de galaxias extremadamente luminosos y muy lejanos, los valores más altos [10, 11].

**Por qué hay dos versiones.** Medir el redshift requiere un espectro, que es caro y lento de obtener. La versión **solo fotometría** simula el caso realista en que solo se tienen imágenes.

## Metadatos de la observación

Describen *cómo* y *cuándo* se observó el objeto, no al objeto en sí. Las descripciones provienen de [1] y de la documentación del SDSS [3, 7, 8, 9].

| Variable | Descripción | Decisión |
|---|---|---|
| `obj_ID` | Identificador del objeto en el catálogo de imágenes. | Descartar |
| `run_ID` | Número de la corrida, es decir, el barrido del telescopio que tomó la imagen. | Descartar |
| `rerun_ID` | Versión del procesamiento aplicado a la imagen. | Descartar |
| `cam_col` | Columna de la cámara (1 a 6) que registró el objeto dentro de la corrida. | Descartar |
| `field_ID` | Número del campo, una sección de la corrida. | Descartar |
| `spec_obj_ID` | Identificador de la observación espectroscópica. Codifica la placa, la fecha y la fibra. | Descartar (posible fuga) |
| `plate` | Placa de aluminio perforada que se coloca en el telescopio para el espectrógrafo; cada perforación sostiene una fibra óptica. | Descartar (posible fuga) |
| `MJD` | Fecha juliana modificada: el día en que se tomó el espectro. | Descartar (posible fuga) |
| `fiber_ID` | Fibra óptica que llevó la luz del objeto al espectrógrafo. | Descartar |

**Posible fuga de información.** Cada placa está asociada a un levantamiento y a un programa de observación específicos [8], y algunos programas seleccionaban sobre todo un tipo de objeto, como la selección de cuásares de eBOSS [10]. Por eso `plate`, `MJD` y `spec_obj_ID` pueden "adivinar" la clase sin decir nada físico del objeto. Se verificará en la exploración.

## Clase

| Variable | Descripción | Decisión |
|---|---|---|
| `class` | Tipo de objeto, determinado a partir del espectro [1]: `GALAXY` (galaxia), `STAR` (estrella) o `QSO` (cuásar). | Variable objetivo |

## Variables derivadas

| Variable | Definición | Descripción |
|---|---|---|
| `u_g` | u − g | Color ultravioleta-verde. |
| `g_r` | g − r | Color verde-rojo. |
| `r_i` | r − i | Color rojo-infrarrojo cercano. |
| `i_z` | i − z | Color infrarrojo cercano-infrarrojo. |

**Por qué usar colores.** Un color es la diferencia entre dos magnitudes, es decir, el cociente de flujos entre dos filtros [6]. Al restar, el efecto de la distancia se cancela y queda la **forma del espectro**: qué tan azul o rojo es el objeto. Eso depende de su naturaleza (temperatura de una estrella, población estelar de una galaxia, emisión de un cuásar), por lo que los colores suelen separar mejor las clases que las magnitudes solas [6, 10].

## Referencias

1. fedesoriano. *Stellar Classification Dataset – SDSS17*. Kaggle. https://www.kaggle.com/datasets/fedesoriano/stellar-classification-dataset-sdss17
2. Abdurro'uf et al. (2022). The Seventeenth Data Release of the Sloan Digital Sky Surveys: Complete Release of MaNGA, MaStar, and APOGEE-2 Data. *The Astrophysical Journal Supplement Series*, 259, 35. https://doi.org/10.3847/1538-4365/ac4414
3. SDSS. *Glossary of SDSS Terminology* (DR7). https://classic.sdss.org/dr7/glossary
4. Fukugita, M. et al. (1996). The Sloan Digital Sky Survey Photometric System. *The Astronomical Journal*, 111, 1748. https://articles.adsabs.harvard.edu/pdf/1996AJ....111.1748F
5. Gunn, J. (2001). Curvas de respuesta de los filtros de la cámara del SDSS, con sus longitudes de onda efectivas. Distribuidas en `desimodel`. https://desi.lbl.gov/svn/code/desimodel/trunk/data/throughput/sdss_jun2001_u_atm.dat
6. Lupton, R., Gunn, J. y Szalay, A. (1999). A Modified Magnitude System that Produces Well-Behaved Magnitudes, Colors, and Errors Even for Low Signal-to-Noise Ratio Measurements. *The Astronomical Journal*, 118, 1406. https://arxiv.org/abs/astro-ph/9903081
7. SDSS. *Data Processing and Products* (DR7). https://classic.sdss.org/dr7/algorithms/dataProcessing.php
8. SDSS. *Getting Started with the Optical Data* (DR17). https://www.sdss4.org/dr17/spectro/spectro_basics
9. SDSS. *Understanding the Optical Data* (DR13). https://www.sdss.org/dr13/spectro/spectro_basics/
10. Myers, A. D. et al. (2015). The SDSS-IV Extended Baryon Oscillation Spectroscopic Survey: Quasar Target Selection. *The Astrophysical Journal Supplement Series*, 221, 27. https://arxiv.org/abs/1508.04472
11. Hogg, D. W. (1999). Distance measures in cosmology. https://arxiv.org/abs/astro-ph/9905116
