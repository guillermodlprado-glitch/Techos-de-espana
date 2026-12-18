# Datos de los Techos de España (extraídos del PDF de Agustín del Prado, edición 2026)

Fuente: `Presentación Techos version 2026.pdf` (106 páginas). Textos copiados tal cual del autor, sin resumir; solo se han unido las líneas en párrafos.

## Archivos
- `picos.json`: el dataset completo, con un objeto por cumbre (56). Es el mismo archivo que `web/data/picos.json`.
- `reto.json`: los textos generales (antecedentes, sinopsis, sistemas montañosos, cifras, cierre y la lista de compañeros).
- `cumbres.csv` y `ascensiones.csv`: lo mismo en tabla, para abrirlo en Excel (UTF-8).

## Contenido
- 16 techos autonómicos con capítulo propio (17 comunidades: Torrecerredo es el techo de Asturias y de Castilla y León). Incluyen el entorno (emplazamiento, geología, vegetación, poblaciones, cultura y gastronomía) y la ruta completa.
- 16 techos provinciales hechos, con ficha breve.
- 13 techos provinciales pendientes, que solo aparecen en el listado.
- 11 cumbres emblemáticas hechas.
- 45 rutas: las 44 fichas del PDF más la ruta clásica del Aneto, que no tiene ficha propia.

Los picos que son techo de varias provincias (Peñalara, Torrecerredo, Peña Trevinca, Moncayo y Gorbea) tienen **una sola entrada** con `techoDe`, `comunidades` y `provincias` en lista, para que no salgan duplicados en el mapa.

## Coordenadas
Son de la cima en WGS84. Cada pico lleva en `coordenadas.fuente` el nodo de OpenStreetMap y, cuando existe, el elemento de Wikidata (muchos son vértices geodésicos del IGN). `coordenadas.estado` vale "verificada" cuando las dos fuentes coinciden a menos de 500 m. Los casos restantes se explican en `coordenadas.comentario`.

## Campos que son estimaciones mías (no vienen del PDF)
- El **nombre de cada ruta** principal (por ejemplo "Desde la Hoya del Portillo…") lo he escrito yo a partir del texto y del croquis.
- El **perfil** (km y cota) sale de los croquis "Ruta Realizada". Cuando el croquis no da el PK, el km es `null`.
- `fechaISO` y `tiempoHoras` se calculan a partir de la fecha y el tiempo originales, que también se conservan.

## Para preguntar al autor
- **Teruel**: el listado pone "Peñarroya/Javalambre, Sierra de Javalambre, 2.028 m", pero Peñarroya (2.028 m) está en la Sierra de Gúdar y Javalambre (2.019 m) es otra cumbre. ¿Cuál es?
- **A Coruña, "Pilar" 803 m**: en OpenStreetMap figura como O Coto da Andoriña (802 m, Montes do Bocelo).
- **Las Palmas**: el listado pone Morrón de la Agujereada (1.960 m) y la ficha, Pico de las Nieves (1.949 m).
- **Compañeros**: el PDF solo trae una lista general y no dice quién fue a cada ascensión.
- Erratas de altitud (Pica d'Estats 3.152/3.143, Moncayo 2.164 en la fila de Soria, Tentudía 1.181/1.112…): están en `notasRevision` de cada pico.
