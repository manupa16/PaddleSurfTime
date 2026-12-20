# Elección de las bibliotecas de logs y de configuración

## Logs

### Criterios de búsqueda

Se han buscado en la sección Logging de [awesome-python](https://github.com/vinta/awesome-python#logging) y en [PyPI](https://pypi.org/). Solo se consideran las que:

- Se instalan en las versiones de Python en las que se prueba el proyecto, que están en [`ci.md`](ci.md).
- Permiten crear varios logs independientes. El log se inyecta en la costa, así que cada test tiene que poder darle el suyo sin que se mezcle con el de los demás.

### Criterios de aceptación

1. Mantenimiento según [Snyk](https://security.snyk.io/), que lo calcula con las versiones publicadas y la actividad del repositorio. Se descartan las que marca como Inactive. Para lo que viene con Python se mira el soporte de Python en [endoflife.date](https://endoflife.date/python).
2. Lo que se tarda en contestar a Pedro dejando un mensaje por consulta, cuanto menos mejor, porque ese tiempo se suma a todas las consultas.
3. Lo que se tarda en lo mismo cuando el nivel configurado descarta el mensaje, cuanto menos mejor. Solo se usa para desempatar.

Las comparativas que se han encontrado no sirven para decidir: en [una](https://dev.to/tildalice/logging-vs-loguru-vs-structlog-speed-api-benchmarks-44ah) la más rápida es `logging`, y en [otra](https://indosaram.github.io/logxide/benchmarks/), hecha por los autores de LogXide, la más rápida es LogXide. Por eso se mide con el código de este proyecto.

La prueba crea la costa con los datos de `tests/datos` y hace 100.000 consultas, para que lo que tarda Python en arrancar cuente poco. Los mensajes se escriben en la salida estándar, que es donde tienen que ir según [12 factores](https://12factor.net/es/logs). También se mide sin ningún log, para saber cuánto añade cada biblioteca.

## Configuración

### Criterios de búsqueda

Se han buscado en la sección Configuration Files de [awesome-python](https://github.com/vinta/awesome-python#configuration-files), en la [comparativa de BatConf](https://batconf.readthedocs.io/en/latest/comparison.html) y en [PyPI](https://pypi.org/). Solo se consideran las que:

- Se instalan en las versiones de Python en las que se prueba el proyecto.
- Leen las variables de entorno y un fichero `.env`, y si un valor está en los dos sitios usan el del entorno, que es donde tiene que estar la configuración según [12 factores](https://12factor.net/es/config).

### Criterios de aceptación

1. Mantenimiento según Snyk, igual que en los logs.
2. Lo que tarda un programa en arrancar y leer el nivel de los logs, cuanto menos mejor, porque la configuración se lee cada vez que se arranca la aplicación y hasta entonces no puede contestar.

## Cómo se mide

Los tiempos se miden con [hyperfine](https://github.com/sharkdp/hyperfine), que ejecuta cada programa muchas veces y da la media y la desviación. Si la diferencia entre dos medias es menor que la mayor de sus desviaciones, se considera empate. En los logs se desempata con el tercer criterio, y si vuelve a haber empate, o si lo hay en la configuración, se elige la de menor media.
