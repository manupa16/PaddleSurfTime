# Elección de las bibliotecas de logs y de configuración

Se siguen dos de los [12 factores](https://12factor.net/es/), que los que cita el guion, la [configuración](https://12factor.net/es/config) se guarda en el entorno y los [logs](https://12factor.net/es/logs) se escriben en la salida estándar.

## Logs

### Criterios de búsqueda

Se han buscado en la sección Logging de [awesome-python](https://github.com/vinta/awesome-python#logging) y en [PyPI](https://pypi.org/). Solo se consideran las que:

- Se instalan en las versiones de Python en las que se prueba el proyecto, que están en [`ci.md`](ci.md).
- Permiten crear varios logs independientes. El log se inyecta en la costa, así que cada test tiene que poder darle el suyo sin que se mezcle con el de los demás.

### Criterios de aceptación

1. Mantenimiento según [Snyk](https://security.snyk.io/), que lo calcula con las versiones publicadas y la actividad del repositorio. Se descartan las que marca como Inactive. Para los que vienen con Python se mira el soporte de Python en [endoflife.date](https://endoflife.date/python).
2. Lo que se tarda en contestar a Pedro dejando un mensaje por consulta, cuanto menos mejor, porque ese tiempo se suma a todas las consultas.
3. En caso de empate, se mide lo que se tarda en lo mismo cuando el nivel configurado descarta el mensaje, cuanto menos mejor. 

Las comparativas que se han encontrado no sirven para decidir, ya que en [una](https://dev.to/tildalice/logging-vs-loguru-vs-structlog-speed-api-benchmarks-44ah) la más rápida es `logging`, y en [otra](https://indosaram.github.io/logxide/benchmarks/), hecha por los autores de LogXide, la más rápida es LogXide. Por eso se mide con el código de este proyecto.

La prueba crea la costa con los datos de `tests/datos` y hace 100.000 consultas, para que lo que tarda Python en arrancar cuente poco. Los mensajes se escriben en la salida estándar, que es donde tienen que ir según 12 factores. También se mide sin ningún log, para saber cuánto añade cada biblioteca.

## Configuración

### Criterios de búsqueda

Se han buscado en la sección Configuration Files de [awesome-python](https://github.com/vinta/awesome-python#configuration-files), en la [comparativa de BatConf](https://batconf.readthedocs.io/en/latest/comparison.html) y en [PyPI](https://pypi.org/). Solo se consideran las que:

- Se instalan en las versiones de Python en las que se prueba el proyecto.
- Leen las variables de entorno y un fichero `.env`, y si un valor está en los dos sitios usan el del entorno, que es donde tiene que estar la configuración según 12 factores.

### Criterios de aceptación

1. Mantenimiento según Snyk, igual que en los logs.
2. Lo que tarda un programa en arrancar y leer el nivel de los logs, cuanto menos mejor, porque la configuración se lee cada vez que se arranca la aplicación y hasta entonces no puede contestar.

## Servidor de configuración

El entorno y el `.env` están en la máquina en la que se arranca la aplicación. Para cambiar el nivel de los logs de todas las copias que estén funcionando sin entrar en cada máquina, hace falta un servidor de configuración al que se pregunte por red. Su dirección se lee del entorno, y si no contesta o no tiene el valor, se usa lo que lea python-decouple.

### Criterios de búsqueda

 Se parte de los servidores  que nombra el [tema de microservicios](https://github.com/JJ/IV/blob/master/documentos/temas/Microservicios.md) de la asignatura, etcd, ZooKeeper y Consul. Solo se consideran los que tienen una licencia aprobada por la [OSI](https://opensource.org/licenses), porque el servidor lo monta quien despliega el proyecto y con otra licencia puede que no se le permita.

- [etcd](https://github.com/etcd-io/etcd): Apache 2.0.
- [ZooKeeper](https://github.com/apache/zookeeper): Apache 2.0.
- [Consul](https://github.com/hashicorp/consul) se descarta: desde la versión 1.17 su [licencia](https://github.com/hashicorp/consul/blob/main/LICENSE) es la Business Source License, que no está aprobada por la OSI.

Por otro lado, los clientes se han buscado en [PyPI](https://pypi.org/) los de etcd y ZooKeeper. Solo se consideran los que se instalan en las versiones de Python en las que se prueba el proyecto.

### Criterios de aceptación

1. Mantenimiento del cliente según Snyk, igual que en los logs.
2. Lo que tarda un programa en arrancar y leer el nivel de los logs del servidor, cuanto menos mejor, por lo mismo que en la configuración: hasta que no lo lee, la aplicación no puede contestar.

Destacar que se elige el servidor del cliente que gane.

## Cómo se mide

Los tiempos se miden con [hyperfine](https://github.com/sharkdp/hyperfine), que ejecuta cada programa muchas veces y da la media y la desviación. Si la diferencia entre dos medias es menor que la mayor de sus desviaciones, se considera empate. En los logs se desempata con el tercer criterio, y si vuelve a haber empate, o si lo hay en la configuración o en el servidor, se elige la de menor media.

Antes de medir se comprobó que todas se instalan en la imagen del proyecto, que se escriben los mensajes con el nivel `INFO` y no con `ERROR`, y que la configuración da el valor del entorno cuando también está en el `.env`. Se midió en Linux con Python 3.15.0, cada grupo de bibliotecas en un entorno aparte creado con uv, con las bibliotecas ya compiladas y con los programas que están fuera del repositorio.

Por un lado, los clientes de los servidores se instalaron con uv en Python 3.14, 3.15 y 3.16, y antes de medir se comprobó que los tres leen el nivel guardado en su servidor. Mientras que los servidores, etcd 3.7.5 y ZooKeeper 3.9.7, se arrancaron con Podman en la misma máquina, con sus imágenes oficiales.

## Logs: mediciones

Cumplen los criterios de búsqueda:

- [`logging`](https://docs.python.org/3/library/logging.html): viene con Python, y Python 3.15 tiene soporte hasta octubre de 2028.
- [structlog](https://pypi.org/project/structlog/) 26.1.0: [Healthy](https://security.snyk.io/package/pip/structlog) en Snyk.
- [logfire](https://pypi.org/project/logfire/) 6.3.0: [Healthy](https://security.snyk.io/package/pip/logfire) en Snyk. Se configura para que no envíe nada a su servicio y escriba solo en la salida estándar.
- [LogXide](https://pypi.org/project/logxide/) 0.4.0: [Sustainable](https://security.snyk.io/package/pip/logxide) en Snyk.
- [Logly](https://pypi.org/project/logly/) 0.2.6: [Sustainable](https://security.snyk.io/package/pip/logly) en Snyk.

Se descartan [loguru](https://loguru.readthedocs.io/en/stable/overview.html) y [Eliot](https://eliot.readthedocs.io/en/stable/outputting/output.html), porque sus mensajes van a un único sitio común a todo el programa, y Logbook, que no se instala en la 3.16.Además se han investigado algunas más como: picologging, tinystructlog y rapidlog, pero están Inactive en Snyk.

Cada una se ejecutó 10 veces, y antes una sin contar:

![Tiempo de cada biblioteca de logs](mediciones_logs.png)

- Sin log: 548,8 ms de media y 12,9 ms de desviación.
- structlog: 1725,2 ms y 14,9 ms.
- `logging`: 2020,2 ms y 48,7 ms.
- LogXide: 2045,2 ms y 33,6 ms.
- Logly: 2102,3 ms y 20,7 ms.
- logfire: 30462,8 ms y 369,9 ms.

Según los criterios se elige **structlog**. La diferencia con `logging`, la siguiente más baja, es de 295 ms, y la mayor de sus desviaciones es de 48,7 ms, así que no hay empate y no hace falta el tercer criterio.

## Configuración: mediciones

Cumplen los criterios de búsqueda:

- [python-dotenv](https://pypi.org/project/python-dotenv/) 1.2.4: [Sustainable](https://security.snyk.io/package/pip/python-dotenv) en Snyk.
- [environs](https://pypi.org/project/environs/) 15.3.0: [Healthy](https://security.snyk.io/package/pip/environs) en Snyk.
- [python-decouple](https://pypi.org/project/python-decouple/) 3.8: [Sustainable](https://security.snyk.io/package/pip/python-decouple) en Snyk.
- [prettyconf](https://pypi.org/project/prettyconf/) 4.2.0: [Healthy](https://security.snyk.io/package/pip/prettyconf) en Snyk.
- [django-environ](https://pypi.org/project/django-environ/) 0.14.0: [Sustainable](https://security.snyk.io/package/pip/django-environ) en Snyk.
- [Dynaconf](https://pypi.org/project/dynaconf/) 3.3.5: [Healthy](https://security.snyk.io/package/pip/dynaconf) en Snyk.
- [pydantic-settings](https://pypi.org/project/pydantic-settings/) 2.16.4: [Sustainable](https://security.snyk.io/package/pip/pydantic-settings) en Snyk.
- [goodconf](https://pypi.org/project/goodconf/) 8.1.1: [Healthy](https://security.snyk.io/package/pip/goodconf) en Snyk.

Se han investigado también Everett, ConfZ, envparse, python-configuration, stela, sane-settings y toml-decouple, pero están Inactive en Snyk.

Cada una se ejecutó 100 veces, y antes 10 sin contar:

![Tiempo de cada biblioteca de configuración](medidas_configuracion.png)

- python-decouple: 37,2 ms de media y 2,4 ms de desviación.
- django-environ: 69,1 ms y 2,9 ms.
- python-dotenv: 69,3 ms y 2,3 ms.
- prettyconf: 69,8 ms y 2,8 ms.
- environs: 135,8 ms y 3,2 ms.
- Dynaconf: 163,0 ms y 5,9 ms.
- pydantic-settings: 278,1 ms y 3,3 ms.
- goodconf: 280,8 ms y 6,2 ms.

Luego se elige **python-decouple**. La diferencia con django-environ, la siguiente, es de 31,9 ms, y la mayor de sus desviaciones es de 2,9 ms, así que no hay empate.

## Servidor de configuración: mediciones

Cumplen los criterios de búsqueda:

- [etcd3gw](https://pypi.org/project/etcd3gw/) 2.8.0, para etcd: [Sustainable](https://security.snyk.io/package/pip/etcd3gw) en Snyk.
- [aetcd](https://pypi.org/project/aetcd/) 1.0.0, para etcd: [Sustainable](https://security.snyk.io/package/pip/aetcd) en Snyk.
- [kazoo](https://pypi.org/project/kazoo/) 2.11.0, para ZooKeeper: [Sustainable](https://security.snyk.io/package/pip/kazoo) en Snyk.

Se tienen en cuenta etcd3, python-etcd, etcd3-py, pyetcd3 y aetcd3, pero están Inactive en Snyk, luego se descartan.

Cada uno se ejecutó 100 veces, y antes 10 sin contar:

![Tiempo de cada cliente del servidor de configuración](mediciones_servidor.png)

- kazoo: 121,9 ms de media y 11,3 ms de desviación.
- aetcd: 144,9 ms y 21,8 ms.
- etcd3gw: 176,5 ms y 22,8 ms.

Finalmente se elige **ZooKeeper** con **kazoo**. La diferencia con aetcd,es de 23,0 ms, y la mayor de sus desviaciones es de 21,8 ms, así que no hay empate.
