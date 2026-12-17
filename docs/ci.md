# Elección de los sistemas de integración continua

## Qué hay que ejecutar

Los tests se lanzan siempre con `uv run task test`, en dos trabajos:

- **Con la imagen del proyecto**: dentro de `manupa16/paddlesurftime`, que lleva la última versión estable de Python.
- **Con otras versiones de Python**: la mínima que pide `pyproject.toml` y la de desarrollo.

Cada trabajo va en un sistema distinto.

## Criterios de búsqueda

Se han buscado en la categoría [Continuous integration](https://github.com/marketplace?type=apps&category=continuous-integration) de GitHub Marketplace y en la lista [awesome-ci](https://github.com/ligurio/awesome-ci). Solo se consideran los que:

- Ejecutan los tests en sus propias máquinas, sin tener que instalar nada.
- Publican el resultado con la [Checks API](https://docs.github.com/en/rest/checks/runs) de GitHub, que es lo que pide el guion.
- Tienen un plan gratuito para repositorios públicos y no piden una tarjeta para usarlo.
- Pueden hacer al menos uno de los dos trabajos: usar la imagen del proyecto como entorno, o probar varias versiones de Python sin repetir la configuración.

## Criterios de aceptación

1. Lo que se tarda desde que se hace push hasta que el resultado aparece en GitHub, cuanto menos mejor, porque hasta entonces no se sabe si el cambio ha roto algo. Las comparativas que hay publicadas las hacen las propias empresas y cada una sale bien en la suya ([Semaphore](https://semaphore.io/blog/best-ci-cd-tools), [CircleCI](https://circleci.com/blog/ci-cd-at-scale-circleci-vs-github-actions/)), así que se mide con los tests de este proyecto.
2. El porcentaje de los últimos 90 días que ha estado disponible el servicio que ejecuta los tests, según la página de estado de cada sistema. Como lo publica la propia empresa, solo se usa para desempatar.

Cada trabajo se ejecuta 10 veces en cada sistema y se calculan la media y la desviación. Primero se elige el sistema para la imagen del proyecto, porque la versión estable es la que hay que probar siempre, y después, entre los demás, el de las otras versiones. En los dos casos se elige el que menos tarda. Si la diferencia entre dos medias es menor que la mayor de sus desviaciones, hay empate y se elige el que más tiempo ha estado disponible.