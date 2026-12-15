# Datos procesados
Todos derivan de los registros del Ministerio de Defensa Nacional de Colombia (datos.gov.co, actualización del 17 de
noviembre de 2026) y conservan su licencia, CC BY-SA 4.0. Direcciones y sha256 de los crudos: `data/raw/SOURCES.md`.

| Archivo | Contenido | Lo crea |
|---|---|---|
| `panel_homicidio.csv`, `panel_extorsion.csv` | Víctimas de homicidio y denuncias de extorsión por mes y municipio (código DANE). `BAQ`: área metropolitana de Barranquilla. `ABURRA`: diez municipios del valle de Aburrá | `src/paneles.py` |
| `municipios.csv` | Nombre de cada código | `src/paneles.py` |
| `homicidio_mensual.csv`, `extorsion_mensual.csv` | Series del primer análisis, solo de Barranquilla y su grupo de comparación | `src/analisis.py` |

Septiembre y octubre de 2026 parecen incompletos y el artículo no los interpreta.
