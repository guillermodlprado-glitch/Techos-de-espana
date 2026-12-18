# Los techos de España

Web interactiva del cuaderno de montaña de Agustín del Prado: el mapa de España con el techo de cada comunidad autónoma, los techos provinciales y otras cumbres emblemáticas. Al elegir un pico, el mapa vuela hasta él y muestra su ficha completa: ilustración, fotos, ruta, perfil, entorno y gastronomía.

**Web publicada:** https://guillermodlprado-glitch.github.io/techos-de-espana/

## Qué hay en este repositorio

| Carpeta / fichero | Qué es |
|---|---|
| `index.html`, `app.js`, `estilo.css` | La web. No necesita compilarse: son ficheros estáticos. |
| `data/` | Datos que lee la web: `picos.json` (las cumbres), `excursiones.json`, `gastronomia.json`, `reto.json`, `fotos.json` y los contornos de comunidades y provincias (`ccaa.json`, `prov.json`). |
| `ilustraciones/` | Dibujo a línea de cada cumbre (`<id>.svg`) y sus descripciones (`manifest.json`). |
| `img/` | Fotos de las cumbres. |
| `rutas/` | Recorrido de cada excursión en GeoJSON (`<id>.geojson`). |
| `datos-techos/` | Los datos extraídos del PDF original (también en CSV para abrir con Excel) y los scripts en Python que los generan. Ver `datos-techos/LEEME.md`. |

## Cómo verla en tu ordenador

Desde esta carpeta:

```
python3 -m http.server 8000
```

y abre http://localhost:8000 en el navegador.

## Cómo hacer cambios

- **Corregir un dato de una cumbre** (altitud, texto, fecha…): edita `data/picos.json` (y si quieres, también `datos-techos/picos.json`, que es el mismo fichero).
- **Añadir una excursión con un track del Garmin**: exporta la actividad como GPX y usa `datos-techos/scripts/rutas/garmin_a_excursion.py`, ejecutándolo con `--web .` desde la raíz del repositorio. Genera el GeoJSON en `rutas/` y la entrada en `data/excursiones.json`.
- **Añadir fotos**: copia la imagen a `img/` y añádela a `data/fotos.json` bajo el id de la cumbre.

Cada vez que se suben cambios a la rama `main`, GitHub Pages vuelve a publicar la web sola en uno o dos minutos.

## Fuentes

- Textos, rutas y fotos: *Presentación Techos*, edición 2026, de Agustín del Prado.
- Coordenadas: OpenStreetMap y Wikidata.
- Contornos de comunidades y provincias: proyecto click_that_hood (simplificados).
- Mapa: d3 y d3-composite-projections.
