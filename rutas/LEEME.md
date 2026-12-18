# Recorridos de las excursiones

## Qué hay aquí
- `rutas/<id>.geojson`: el recorrido de cada excursión. Es una FeatureCollection con:
  - un `LineString` con coordenadas `[lon, lat, altitud]` (`properties.tipo = "recorrido"`);
  - varios `Point` para los hitos, con `properties {nombre, tipo, ele}`. `tipo` vale `inicio`, `cima`, `refugio`, `collado` o `paso`;
  - en `properties` de la colección: `distanciaKm`, `desnivelCalculado`, `desnivelPDF`, `altMin`, `altMax`, `confianza`, `motivosConfianza`, `idaYVuelta`, `kmSinSenda`, `nota` y `perfil {km[], ele[]}`, con unos 300 puntos ya listos para dibujar el perfil.
  - Si `idaYVuelta` es `true`, la línea es solo la ida, porque la vuelta es por el mismo camino. Los km y el desnivel ya cuentan la ida y la vuelta.
- `rutas/<id>-relieve.geojson`: las curvas de nivel de la zona, en `MultiLineString` con `properties {ele, maestra}`. Una de cada cinco curvas es maestra. La equidistancia y el `bbox` están en `properties` de la colección.
- `rutas/<id>.gpx`: el mismo recorrido, completo con la vuelta, para cargarlo en un Garmin o en Wikiloc.
- `data/excursiones.json`: la lista de excursiones. Las 45 rutas del PDF tienen `fuente: "pdf"` y su `rutaRef {pico, indice}` apunta a `picos.json`.

## Cómo se han hecho los recorridos del PDF (no son tracks GPS)
El PDF no trae los tracks, así que cada recorrido está **reconstruido**:
1. Con el texto de cada ruta se sacan los puntos de paso: inicio, refugios, collados, lagos y cima. Se sitúan con Nominatim (OpenStreetMap) y, si no se encuentran, a mano.
2. Los puntos se unen por la red de sendas y pistas de OpenStreetMap (descargada de Overture Maps), dando preferencia a los senderos GR, PR y SL. En las circulares, la vuelta evita el camino de la ida.
3. La altitud sale del modelo de relieve AWS Terrain Tiles (unos 20 m por píxel).

**Confianza** (`confianza`):
- `alta`: la descripción es detallada, el recorrido va por sendas conocidas y el desnivel coincide con el del PDF.
- `media`: lo mismo, pero con algún punto de paso aproximado.
- `baja`: hay puntos dudosos, el desnivel se aparta más de un 30 % del PDF o hay tramos sin senda en los mapas.
- `esquematica`: el PDF no dice por dónde se subió, así que el inicio es supuesto (Cuchillejo, Gorbea, Cabezas de Hierro y Valdemartín).

`trackCalidad` vale `aproximado` (confianza alta o media), `esquematico` (baja o esquemática) o `gps` (track real del Garmin).

Cuando Agustín suba el track real de una de estas rutas, basta con convertirlo con el mismo `--id` (por ejemplo `penalara-1`): el track GPS sustituye al reconstruido.

## Añadir una excursión desde el Garmin
1. Exporta la actividad desde Garmin Connect. Ábrela, pulsa el engranaje y elige «Exportar a GPX» o «Exportar original», que da un .fit dentro de un .zip.
2. Ejecuta:
   ```
   python3 /mnt/project-files/datos-techos/scripts/rutas/garmin_a_excursion.py actividad.gpx \
       --titulo "Peñalara por la Cuerda Larga" --picos penalara --tipo cumbre \
       --dificultad "Fácil +" --exigencia Media --descripcion "Texto de la excursión" --companeros "Ana, Luis"
   ```
   - `--picos` es opcional. Usa los `id` de `data/picos.json` y sepáralos con comas. Para una excursión sin cumbre, déjalo vacío y pon `--tipo senderismo`, `travesia`, `esqui` u `otra`.
   - `--id` es opcional: por defecto se forma con el título y la fecha.
   - Para leer `.fit` hace falta antes `pip install fitparse`. La primera vez también hace falta `pip install numpy pillow scipy scikit-image shapely`.
3. El script calcula la distancia, el desnivel, el tiempo y la fecha, escribe `rutas/<id>.geojson`, `rutas/<id>-relieve.geojson` y una copia del original, y añade la entrada a `data/excursiones.json`.
4. Republica la web.

Con Claude basta con subirle el fichero del Garmin y decirle «añade esta excursión a la web de los techos».

## Regenerar los recorridos del PDF
Los scripts están en `datos-techos/scripts/rutas/`. `spec.py` tiene los puntos de paso de cada ruta, `build.py` genera los recorridos y `excursiones.py` construye `excursiones.json`. Para corregir un recorrido, edita sus puntos de paso en `spec.py` (o en `OVR`, dentro de `build.py`) y ejecuta `python3 build.py <clave>`, por ejemplo `python3 build.py mulhacen-0`.

Datos © colaboradores de OpenStreetMap (ODbL), vía Overture Maps. Relieve: AWS Terrain Tiles (SRTM, IGN y otras fuentes).
