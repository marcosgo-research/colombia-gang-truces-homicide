# Treguas entre bandas y homicidios en tres ciudades de Colombia: Buenaventura, Quibdó y Barranquilla

**Autor:** Marcos Elías Gómez Osorio (investigador independiente, Barranquilla, Colombia; Ingeniería de Sistemas)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25678368.svg)](https://doi.org/10.5281/zenodo.25678368)

Artículo: [`paper/paper.pdf`](paper/paper.pdf). Plan con enmiendas fechadas: [`docs/plan_investigacion.md`](docs/plan_investigacion.md).

En los primeros cinco meses de tregua, los homicidios quedaron 45 % por debajo de lo esperado frente a 31 municipios de
comparación en el promedio simple de las tres ciudades, y 31 % por debajo si cada una pesa según su tamaño. Buenaventura
sostiene el resultado; la caída de Barranquilla, 18 %, no se distingue de la variación habitual. En los demás municipios del
Atlántico hubo 70 homicidios durante esa tregua, frente a unos 38 esperados; el aumento venía de antes y no se puede establecer si
parte de la violencia se desplazó. Los datos no prueban que cada tregua funcionara.

## Cambios
- **v1.1 (2026-12-27).** Añade la comprobación de los homicidios en el resto del Atlántico durante la tregua de Barranquilla. Estaba en
  el plan y se calculó en el primer análisis, pero la v1.0 no la mencionó. Las demás cifras no cambian.
- **v1.0 (2026-12-15).** Primera versión: [10.5281/zenodo.25248325](https://doi.org/10.5281/zenodo.25248325).

## Reproducción del artículo
Requisitos: [uv](https://docs.astral.sh/uv/) y [tectonic](https://tectonic-typesetting.github.io/). Desde la raíz, sin descargar nada más:

    uv run --locked python src/final.py      # results/tabla_final.csv (unos 3 minutos)
    uv run --locked python src/resto_atlantico.py   # results/resto_atlantico*.csv
    uv run --locked python src/figuras.py    # figuras
    cd paper && tectonic paper.tex

## Desde los datos originales
Con los cuatro archivos de [`data/raw/SOURCES.md`](data/raw/SOURCES.md) en `data/raw/`:

    uv run --locked python src/paneles.py    # reconstruye data/processed/panel_*.csv
    uv run --locked python src/analisis.py   # primer análisis (solo Barranquilla) y revisiones de los datos
    uv run --locked python src/treguas.py    # ampliación a tres ciudades, con sorteos
    uv run --locked python src/treguas_robustez.py

## Contenido
| Ruta | Contenido |
|---|---|
| `data/processed/` | Paneles mensuales por municipio ([`FUENTES.md`](data/processed/FUENTES.md)) |
| `results/tabla_final.csv` | Estimaciones del artículo |
| `results/resto_atlantico*.csv` | Homicidios en los demás municipios del Atlántico y en el resto del Chocó |
| `results/verificacion/`, `results/verificacion_v2/` | Dos verificaciones con código independiente y sus informes |
| `results/revision_final/` | Comprobaciones de la revisión final; el informe no se incluye |
| `figs/` y demás archivos de `results/` | Etapas anteriores del análisis |

Las verificaciones y la revisión las hicieron modelos de lenguaje (Claude, de Anthropic), no personas. Sus scripts necesitan
los datos originales.

## Licencias y cita
Datos y tablas de resultados: CC BY-SA 4.0, derivados de registros del Ministerio de Defensa Nacional de Colombia
([`LICENSE-DATA`](LICENSE-DATA)). Texto y figuras: CC BY 4.0 ([`LICENSE-TEXT`](LICENSE-TEXT)). Código: MIT
([`LICENSE-CODE`](LICENSE-CODE)); `src/orx_figstyle.py` viene de [OpenResearch](https://github.com/alphaXiv/OpenResearch) (MIT, © alphaXiv).
Para citar, use [`CITATION.cff`](CITATION.cff).
