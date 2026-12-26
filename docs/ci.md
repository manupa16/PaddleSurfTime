# Elección de los sistemas de integración continua

Los tests se lanzan siempre con `uv run task test`, en dos trabajos, y cada trabajo va en un sistema distinto:

- **Con la imagen del proyecto**: dentro de `manupa16/paddlesurftime`, que lleva la última versión estable de Python.
- **Con otras versiones de Python**: la mínima que pide `pyproject.toml` y la de desarrollo.


## Versiones de Python

Según el [estado de las versiones de Python](https://devguide.python.org/versions/), se prueban tres:

- **La estable**, que ahora es la 3.15, con la imagen del proyecto. La imagen parte de `python:alpine`, sin fijar la versión, así que cada vez que se construye lleva la última estable. Cuando la 3.16 sea la estable, GitHub Actions ya la estará probando. Al cambiarla en `tests.yml` por la siguiente de desarrollo, se vuelve a publicar la imagen, que pasa a llevar la 3.16.
- **La 3.14**. Python no tiene versiones LTS, así que se prueba la mínima que pide `pyproject.toml`, que todavía recibe correcciones de errores.
- **La 3.16**, que es la de desarrollo, para saber con tiempo si cambia algo que use el proyecto.

## Criterios de búsqueda

Se han investigado y buscado en la categoría [Continuous integration](https://github.com/marketplace?type=apps&category=continuous-integration) de GitHub Marketplace y en la lista [awesome-ci](https://github.com/ligurio/awesome-ci). Solo se consideran los que:

- Ejecutan los tests en sus propias máquinas, sin tener que instalar nada.
- Publican el resultado con la [Checks API](https://docs.github.com/en/rest/checks/runs) de GitHub, que es lo que pide el guion.
- Tienen un plan gratuito para repositorios públicos y no piden una tarjeta para usarlo.
- Pueden hacer al menos uno de los dos trabajos, es decir, usar la imagen del proyecto como entorno, o probar varias versiones de Python sin repetir la configuración.

## Criterios de aceptación

1. Lo que se tarda desde que se hace push hasta que el resultado aparece en GitHub, cuanto menos mejor, porque hasta entonces no se sabe si el cambio ha roto algo. Las comparativas que se han encontrado las hacen las propias empresas y cada una sale bien en la suya ([Semaphore](https://semaphore.io/blog/best-ci-cd-tools), [CircleCI](https://circleci.com/blog/ci-cd-at-scale-circleci-vs-github-actions/)), así que se mide con los tests de este proyecto.
2. El porcentaje de los últimos 90 días que ha estado disponible el servicio que ejecuta los tests, según la página de estado de cada sistema. Como lo publica la propia empresa, solo se usa para desempatar.

Cada trabajo se ejecuta 10 veces en cada sistema y se calculan la media y la desviación típica. La media sola no basta, porque un sistema no tarda siempre lo mismo. Por eso se tiene en cuenta la desviación, esta indica , en segundos, cuánto se suelen alejar las mediciones de la media, si es pequeña, el sistema tarda casi siempre lo mismo, y si es grande, cambia mucho de una vez a otra.

Primero se elige el sistema para la imagen del proyecto, porque la versión estable es la que hay que probar siempre, y después, entre los demás, el de las otras versiones. En los dos casos se elige el que menos tarda. Si la diferencia entre dos medias es menor que la mayor de sus desviaciones, puede deberse a esos cambios y no a que un sistema sea más rápido, así que se considera empate y se elige el que más tiempo ha estado disponible. Si la disponibilidad se diferencia en menos de un punto, que en 90 días es menos de un día, tampoco sirve para decidir y se elige el de menor media.

## Sistemas descartados

Los siguientes sistemas se han descartado, con los motivos correspondientes que se indican:

- [Semaphore](https://semaphore.io/) y [AppVeyor](https://www.appveyor.com/): publican un *commit status* y no usan la Checks API, como se ve en [este commit](https://github.com/checkstyle/checkstyle/commit/69d1b09f) de un proyecto que tiene los dos.
- [PandaCI](https://pandaci.com/): se probó en [este commit](https://github.com/manupa16/PaddleSurfTime/commit/8e2dc77) y publicó otro *commit status*.
- [Travis CI](https://docs.travis-ci.com/user/billing-faq/), [Buddy](https://buddy.works/pricing) y [Bitrise](https://bitrise.io/hobby-plan): piden una tarjeta de crédito para empezar, aunque sea en el plan gratuito o en el de prueba.
- [Google Cloud Build](https://docs.cloud.google.com/free/docs/free-cloud-features): pide una tarjeta crédito u otro medio de pago para crear la cuenta.
- [Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs): ha retirado los proyectos públicos, y para usar sus máquinas gratis hay que vincular una suscripción de Azure.
- [GitLab CI/CD](https://docs.gitlab.com/ci/ci_cd_for_external_repos/github_integration/): para usarlo con un repositorio de GitHub hace falta un plan de pago.

## Mediciones

Por tanto, quedan [GitHub Actions](https://docs.github.com/en/actions), [CircleCI](https://circleci.com/docs/) y [Buildkite](https://buildkite.com/docs/pipelines). Se midieron con los ficheros de la rama [`medir-ci`](https://github.com/manupa16/PaddleSurfTime/tree/medir-ci), donde cada push lanzaba los tres a la vez. El tiempo va desde justo antes del push hasta la hora de fin que da la Checks API. En las otras versiones cuenta la que termina más tarde. La desviación se ha calculado como la de una muestra, que divide entre 9 y no entre 10, porque 10 mediciones son solo una parte de todas las que se podrían hacer.

Estas son las 10 mediciones, cada una con su commit:

![Segundos que tarda cada sistema en las 10 mediciones](medidas_ci.png)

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

- **CircleCI para la imagen del proyecto**. La diferencia con GitHub Actions es de 3,3 s y la mayor desviación es de 3,9 s, así que hay empate. La disponibilidad solo se diferencia en 0,31 puntos, así que se elige CircleCI, que tiene menor media.
- **GitHub Actions para las otras versiones**, la 3.14 y la 3.16. CircleCI ya se usa para la imagen. La diferencia con Buildkite es de 5,60 s y la mayor desviación es de 5,67 s, así que hay empate por muy poco. La disponibilidad solo se diferencia en 0,32 puntos, así que se elige GitHub Actions, que tiene menor media.
