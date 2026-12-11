# Elección de la imagen base

## Criterios de búsqueda

Las imágenes se han buscado en Docker Hub, GitHub Container Registry y Quay. Se han buscado de tres tipos: la oficial de Python, sistemas operativos a los que se les instala Python y las que mantienen otros (buscando "python" y "uv").
Solo se consideran las que permiten usar la última versión de Python, y se prueban con la etiqueta sin número de versión, porque los tests se pasan siempre con la última y no con una fija.

## Criterios de aceptación

Los criterios se han sacado de lo que pide el guion y de lo que se ha investigado en internet, la [documentación de Docker](https://docs.docker.com/build/building/best-practices/), que pide que la imagen venga de una fuente de confianza y sea pequeña, y el artículo [The best Docker base image for your Python application](https://pythonspeed.com/articles/base-image-python-docker-images/), que compara las imágenes que hay para Python.

- Viene de una fuente fiable (imagen oficial o de editor verificado) y se ha actualizado en los últimos dos meses, que es cada cuánto sale una versión de corrección de Python ([PEP 602](https://peps.python.org/pep-0602/)).
- Lo que hay que añadirle a la imagen base para que pasen los tests (uv, Python si no lo trae, y taskipy con sus dependencias), medido como lo que ocupa la imagen final menos lo que ocupa la base.
- Lo que ocupa la imagen final, con todo lo necesario ya instalado.
- Lo que tarda en descargarse la imagen final, porque se construye una vez y se descarga cada vez que se pasan los tests.

El primero descarta a las que no lo cumplen, y los otros tres ordenan a las que quedan.

## Candidatas

- `python:slim`: la oficial de Python sobre Debian, variante reducida.
- `python:alpine`: la oficial de Python sobre Alpine.
- `debian:stable-slim`: Debian sin Python, que se instala con uv.
- `alpine:latest`: Alpine sin Python, que se instala con uv.
- `astral/uv:debian-slim`: la de los autores de uv sobre Debian, que trae uv pero no Python, que se instala con uv.
- `astral/uv:alpine`: la de los autores de uv sobre Alpine, que trae uv pero no Python, que se instala con uv.

## Mediciones

Cada candidata se ha probado con un `Dockerfile` que instala uv, si la imagen no lo trae, y taskipy, y lanza los tests, y en las seis pasan los 14 tests.

Los tres últimos criterios se han medido en GitHub Actions y no en local, porque cada ejecución empieza en una máquina nueva sin nada descargado, mientras que en local se reutilizan las capas que ya se habían descargado antes, y la descarga sale más rápida de lo que es. El [workflow](https://github.com/manupa16/PaddleSurfTime/blob/medir-imagenes/.github/workflows/medir.yml) construye cada candidata desde su commit, mira con `docker image inspect` lo que ocupan la base y la imagen final, comprueba la versión de Python y sube la imagen a Docker Hub. Después, en otra máquina, la descarga tres veces con `docker pull`, borrando todo entre una descarga y otra. Se descarga tres veces porque una sola descarga cambia según la red y lo que tarde Docker Hub en responder, y con tres se ve cuánto varía de una a otra. En la máquina de GitHub, `docker image inspect` da el tamaño comprimido, que es lo que se descarga: la imagen que hay ahora en Docker Hub sale con 42 MB, lo mismo que dice Docker Hub. Los resultados están en [esta ejecución](https://github.com/manupa16/PaddleSurfTime/actions/runs/47197458306) y en las capturas. Las fechas de actualización son del 29 de noviembre de 2026 y el resto de medidas del 3 de diciembre de 2026.

- `python:slim` ([1096798](https://github.com/manupa16/PaddleSurfTime/commit/1096798)): trae Python 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 27 de noviembre de 2026. La base ocupa 44,3 MB y la imagen final 64,0 MB, así que hay que añadirle 19,7 MB, la que menos. Tarda en descargarse 2,02 s, 1,90 s y 1,91 s.
- `python:alpine` ([a253724](https://github.com/manupa16/PaddleSurfTime/commit/a253724)): trae Python 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 12 de noviembre de 2026. La base ocupa 19,7 MB y la imagen final 42,5 MB, la que menos de las seis, así que hay que añadirle 22,8 MB. Tarda en descargarse 2,24 s, 1,90 s y 2,72 s.
- `debian:stable-slim` ([b4f5dd1](https://github.com/manupa16/PaddleSurfTime/commit/b4f5dd1)): no trae Python, así que lo descarga uv, y queda con la 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 24 de noviembre de 2026. La base ocupa 29,9 MB y la imagen final 87,9 MB, así que hay que añadirle 58,0 MB, la que más. Tarda en descargarse 2,92 s, 3,00 s y 2,84 s.
- `alpine:latest` ([3d38399](https://github.com/manupa16/PaddleSurfTime/commit/3d38399)): tampoco trae Python y lo descarga uv, con lo que queda con la 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 8 de noviembre de 2026. La base ocupa 3,9 MB y la imagen final 58,3 MB, así que hay que añadirle 54,5 MB. Tarda en descargarse 2,68 s, 2,71 s y 2,61 s.
- `astral/uv:debian-slim` ([41ce179](https://github.com/manupa16/PaddleSurfTime/commit/41ce179)): no trae Python y lo descarga uv, que queda con la 3.15.2. La publican los autores de uv, pero no es una imagen oficial ni de editor verificado. Se actualizó por última vez el 24 de noviembre de 2026. La base ocupa 49,8 MB y la imagen final 88,7 MB, la que más de las seis, así que hay que añadirle 38,9 MB. Tarda en descargarse 3,12 s, 2,84 s y 3,17 s.
- `astral/uv:alpine` ([8ef4d89](https://github.com/manupa16/PaddleSurfTime/commit/8ef4d89)): no trae Python y lo descarga uv, que queda con la 3.15.2. La publican los autores de uv, pero no es una imagen oficial ni de editor verificado. Se actualizó por última vez el 24 de noviembre de 2026, pero va sobre Alpine 3.23 y no sobre la última, la 3.24 ([documentación de uv](https://docs.astral.sh/uv/guides/integration/docker/#available-images)). La base ocupa 23,8 MB y la imagen final 59,0 MB, así que hay que añadirle 35,2 MB. Tarda en descargarse 2,45 s, 2,07 s y 2,15 s.

En las tres de Alpine hay que instalar un compilador mientras se construye la imagen, porque `psutil`, que lo necesita taskipy, no viene compilado para Alpine. Cuando termina de instalarse, el compilador se borra.

En las capturas las imágenes aparecen como `candidata1` a `candidata6`, en el mismo orden que en la lista.

![Tamaños y versión de Python de las candidatas 1 y 2](mediciones1.png)
![Tamaños y versión de Python de las candidatas 3 a 5](mediciones2.png)
![Tamaños de la candidata 6 y descargas de las candidatas 1 y 2](mediciones3.png)
![Descargas de las candidatas 3 a 6](mediciones4.png)

## Elección

Se elige `python:alpine`. La etiqueta no lleva número de versión, así que cuando salga una Python nueva la imagen pasa a ella sin tener que cambiar el `Dockerfile`.

Las seis traen Python 3.15.2, la última, como se pidió al buscarlas. Las dos de `astral/uv` quedan fuera porque no son imágenes oficiales ni de editor verificado. De las cuatro que quedan, `python:alpine` es la que menos ocupa con todo instalado: 42,5 MB, frente a los 58,3 MB de `alpine:latest`, los 64,0 MB de `python:slim` y los 87,9 MB de `debian:stable-slim`. Las dos que no traen Python son las que más hay que añadirles, 54,5 MB y 58,0 MB, porque uv tiene que descargar Python entero. A `python:slim` hay que añadirle algo menos que a `python:alpine`, 19,7 MB frente a 22,8 MB, y de media se descarga algo antes, 1,94 s frente a 2,29 s. Pero esa diferencia es más pequeña que lo que cambia `python:alpine` de una descarga a otra, de 1,90 s a 2,72 s, y en su descarga más rápida tardan lo mismo, 1,90 s. Por eso decide lo que ocupa la imagen final.
