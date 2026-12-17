# Elección de los sistemas de integración continua

## Qué hay que ejecutar

Los tests se lanzan siempre con `uv run task test`, en dos trabajos:

- **Con la imagen del proyecto**: dentro de `manupa16/paddlesurftime`, que lleva la última versión estable de Python.
- **Con otras versiones de Python**: la mínima que pide `pyproject.toml` y la de desarrollo.

Cada trabajo va en un sistema distinto.

## Criterios de búsqueda

Se han investigado y buscado en la categoría [Continuous integration](https://github.com/marketplace?type=apps&category=continuous-integration) de GitHub Marketplace y en la lista [awesome-ci](https://github.com/ligurio/awesome-ci). Solo se consideran los que:

- Ejecutan los tests en sus propias máquinas, sin tener que instalar nada.
- Publican el resultado con la [Checks API](https://docs.github.com/en/rest/checks/runs) de GitHub, que es lo que pide el guion.
- Tienen un plan gratuito para repositorios públicos y no piden una tarjeta para usarlo.
- Pueden hacer al menos uno de los dos trabajos: usar la imagen del proyecto como entorno, o probar varias versiones de Python sin repetir la configuración.

## Criterios de aceptación

1. Lo que se tarda desde que se hace push hasta que el resultado aparece en GitHub, cuanto menos mejor, porque hasta entonces no se sabe si el cambio ha roto algo. Las comparativas que se han encontrado las hacen las propias empresas y cada una sale bien en la suya ([Semaphore](https://semaphore.io/blog/best-ci-cd-tools), [CircleCI](https://circleci.com/blog/ci-cd-at-scale-circleci-vs-github-actions/)), así que se mide con los tests de este proyecto.
2. El porcentaje de los últimos 90 días que ha estado disponible el servicio que ejecuta los tests, según la página de estado de cada sistema. Como lo publica la propia empresa, solo se usa para desempatar.

Cada trabajo se ejecuta 10 veces en cada sistema y se calculan la media y la desviación típica. La media sola no basta, porque un sistema no tarda siempre lo mismo. La desviación dice, en segundos, cuánto se suelen alejar las mediciones de la media, si es pequeña, el sistema tarda casi siempre lo mismo, y si es grande, cambia mucho de una vez a otra.

Primero se elige el sistema para la imagen del proyecto, porque la versión estable es la que hay que probar siempre, y después, entre los demás, el de las otras versiones. En los dos casos se elige el que menos tarda. Si la diferencia entre dos medias es menor que la mayor de sus desviaciones, puede deberse a esos cambios y no a que un sistema sea más rápido, así que se considera empate y se elige el que más tiempo ha estado disponible.

## Sistemas descartados

- [Semaphore](https://semaphore.io/) y [AppVeyor](https://www.appveyor.com/): publican un *commit status* y no usan la Checks API, como se ve en [este commit](https://github.com/checkstyle/checkstyle/commit/69d1b09f) de un proyecto que tiene los dos.
- [AWS CodeBuild](https://docs.aws.amazon.com/codebuild/latest/APIReference/API_BuildStatusConfig.html): también publica un *commit status*.
- [PandaCI](https://pandaci.com/): se probó en [este commit](https://github.com/manupa16/PaddleSurfTime/commit/8e2dc77) y publicó otro *commit status*.
- [Travis CI](https://docs.travis-ci.com/user/billing-faq/), [Buddy](https://buddy.works/pricing) y [Bitrise](https://bitrise.io/hobby-plan): piden una tarjeta para empezar, aunque sea en el plan gratuito o en el de prueba.
- [Google Cloud Build](https://docs.cloud.google.com/free/docs/free-cloud-features): pide una tarjeta u otro medio de pago para crear la cuenta.
- [Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs): ha retirado los proyectos públicos, y para usar sus máquinas gratis hay que vincular una suscripción de Azure.
- [GitLab CI/CD](https://docs.gitlab.com/ci/ci_cd_for_external_repos/github_integration/): para usarlo con un repositorio de GitHub hace falta un plan de pago.

## Mediciones

Por tanto, quedan [GitHub Actions](https://docs.github.com/en/actions), [CircleCI](https://circleci.com/docs/) y [Buildkite](https://buildkite.com/docs/pipelines). Se midieron el 17 de diciembre de 2026 con los ficheros de la rama [`medir-ci`](https://github.com/manupa16/PaddleSurfTime/tree/medir-ci), donde cada push lanzaba los tres a la vez. El tiempo va desde justo antes del push hasta la hora de fin que da la Checks API. En las otras versiones cuenta la que termina más tarde. La desviación se ha calculado como la de una muestra, que divide entre 9 y no entre 10, porque 10 mediciones son solo una parte de todas las que se podrían hacer.

Con la imagen del proyecto:

- CircleCI: 15,9 s de media y 2,3 s de desviación.
- GitHub Actions: 19,2 s de media y 3,9 s de desviación.

Buildkite no se ha medido con la imagen porque [sus máquinas no arrancan](https://buildkite.com/docs/agent/buildkite-hosted/linux#running-commands-as-a-non-root-user) si el `Dockerfile` pone un usuario que no es root, y el del proyecto lo pone.

Con otras versiones de Python:

- CircleCI: 16,2 s de media y 3,5 s de desviación.
- GitHub Actions: 16,8 s de media y 5,7 s de desviación. Es la más alta porque una de las mediciones tardó 32 s y las demás, entre 13 y 19 s.
- Buildkite: 22,4 s de media y 3,8 s de desviación.

Las páginas de estado dan la disponibilidad por meses, así que la de los últimos 90 días se ha calculado con los datos de cada día:

- [Buildkite](https://www.buildkitestatus.com/uptime/9pwnnl0dp0j5) (Hosted Agents): 100 %.
- [CircleCI](https://status.circleci.com/uptime/x1v3t5qrnlhk) (Docker Jobs): 99,99 %.
- [GitHub Actions](https://www.githubstatus.com/uptime/br0l2tvcx85d) (Actions): 99,68 %.

## Elección

- **CircleCI para la imagen del proyecto**. La diferencia con GitHub Actions es de 3,3 s y la mayor desviación es de 3,9 s, así que hay empate y se elige por disponibilidad.
- **Buildkite para las otras versiones**. CircleCI ya está elegido para la imagen. La diferencia entre GitHub Actions y Buildkite es de 5,60 s y la mayor desviación es de 5,67 s, así que también hay empate, aunque por muy poco, y Buildkite ha estado más disponible.

## Versiones de Python

Según el [estado de las versiones de Python](https://devguide.python.org/versions/):

- **La estable**, que ahora es la 3.15, se prueba en CircleCI con la imagen del proyecto, que parte de `python:alpine`.
- **La 3.14** se prueba en Buildkite. Es la mínima que pide `pyproject.toml` y todavía recibe correcciones de errores. Python no tiene versiones LTS.
- **La 3.16**, que es la de desarrollo, también se prueba en Buildkite, para saber con tiempo si cambia algo que use el proyecto.

La estable no se repite en Buildkite porque ya la prueba la imagen.
