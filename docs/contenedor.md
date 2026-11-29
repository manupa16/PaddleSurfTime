# Elección de la imagen base

## Criterios de búsqueda

Las imágenes se han buscado en Docker Hub, GitHub Container Registry y Quay. Se han buscado de tres tipos: la oficial de Python, sistemas operativos a los que se les instala Python y las que mantienen otros (buscando "python" y "uv").
Solo se consideran las que permiten usar la última versión de Python, y se prueban con la etiqueta sin número de versión, porque los tests se pasan siempre con la última y no con una fija.

## Criterios de aceptación

Los criterios se han sacado de lo que pide el guion y de lo que se ha investigado en internet, la [documentación de Docker](https://docs.docker.com/build/building/best-practices/), que pide que la imagen venga de una fuente de confianza y sea pequeña, y el artículo [The best Docker base image for your Python application](https://pythonspeed.com/articles/base-image-python-docker-images/), que compara las imágenes que hay para Python.

- Trae la última versión de Python, porque la imagen es para probar el proyecto con ella.
- Viene de una fuente fiable (imagen oficial o de editor verificado) y se ha actualizado en los últimos dos meses, que es cada cuánto sale una versión de corrección de Python ([PEP 602](https://peps.python.org/pep-0602/)).
- Tamaño de la imagen, porque se descarga cada vez que se pasan los tests.
- Número de paquetes del sistema que lleva la imagen: cuantos menos, mejor, porque para pasar los tests solo hacen falta Python y uv.

## Candidatas

- `python:slim`: la oficial de Python sobre Debian, variante reducida.
- `python:alpine`: la oficial de Python sobre Alpine.
- `debian:stable-slim`: Debian sin Python, que se instala con uv.
- `alpine:latest`: Alpine sin Python, que se instala con uv.
- `astral/uv:debian-slim`: la de los autores de uv sobre Debian, que trae uv pero no Python, que se instala con uv.
- `astral/uv:alpine`: la de los autores de uv sobre Alpine, que trae uv pero no Python, que se instala con uv.

## Mediciones

Cada candidata se ha probado con un `Dockerfile` que instala uv, si la imagen no lo trae, y taskipy, y lanza los tests, y en las seis pasan los 14 tests. De cada una se cuenta, en el orden de los criterios, qué versión de Python trae, de dónde viene, cuánto ocupa la imagen ya construida y cuántos paquetes del sistema lleva. Destacar que las medidas son del 29 de noviembre de 2026, y entre paréntesis está el commit donde se probó.

- `python:slim` ([1096798](https://github.com/manupa16/PaddleSurfTime/commit/1096798)): trae Python 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 27 de noviembre de 2026. La imagen construida ocupa 172 MB y lleva 88 paquetes.
- `python:alpine` ([a253724](https://github.com/manupa16/PaddleSurfTime/commit/a253724)): trae Python 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 12 de noviembre de 2026. La imagen construida ocupa 105 MB y lleva 33 paquetes.
- `debian:stable-slim` ([b4f5dd1](https://github.com/manupa16/PaddleSurfTime/commit/b4f5dd1)): no trae Python, así que lo descarga uv, y queda con la 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 24 de noviembre de 2026. La imagen construida ocupa 238 MB y lleva 78 paquetes.
- `alpine:latest` ([3d38399](https://github.com/manupa16/PaddleSurfTime/commit/3d38399)): tampoco trae Python y lo descarga uv, con lo que queda con la 3.15.2. Es una imagen oficial de Docker y se actualizó por última vez el 8 de noviembre de 2026. La imagen construida ocupa 148 MB y lleva 16 paquetes, la que menos junto con la sexta.
- `astral/uv:debian-slim` ([41ce179](https://github.com/manupa16/PaddleSurfTime/commit/41ce179)): no trae Python y lo descarga uv, que queda con la 3.15.2. La publican los autores de uv, pero no es una imagen oficial ni de editor verificado. Se actualizó por última vez el 24 de noviembre de 2026. La imagen construida ocupa 239 MB, la que más de las seis, y lleva 78 paquetes.
- `astral/uv:alpine` ([8ef4d89](https://github.com/manupa16/PaddleSurfTime/commit/8ef4d89)): no trae Python y lo descarga uv, que queda con la 3.15.2. La publican los autores de uv, pero no es una imagen oficial ni de editor verificado. Se actualizó por última vez el 24 de noviembre de 2026, pero va sobre Alpine 3.23 y no sobre la última, la 3.24 ([documentación de uv](https://docs.astral.sh/uv/guides/integration/docker/#available-images)). La imagen construida ocupa 148 MB y lleva 16 paquetes.

En las tres de Alpine hay que instalar un compilador mientras se construye la imagen, porque `psutil`, que lo necesita taskipy, no viene compilado para Alpine. Cuando termina de instalarse, el compilador se borra.

En las capturas las imágenes aparecen como `candidata1` a `candidata6`, en el mismo orden que en la lista.

![Tamaño de las imágenes](imagenes_tamano.png)
![Versión de Python de cada imagen](imagenes_python.png)
![Paquetes instalados en cada imagen](imagenes_paquetes.png)

## Elección

Se elige `python:alpine`. La etiqueta no lleva número de versión, así que cuando salga una Python nueva la imagen pasa a ella sin tener que cambiar el `Dockerfile`.

Las seis traen la última versión de Python, así que ese criterio no descarta a ninguna. Las dos de `astral/uv` quedan fuera porque no son imágenes oficiales ni de editor verificado. De las cuatro que quedan, `python:alpine` es la que menos ocupa, 105 MB. `alpine:latest` lleva menos paquetes, 16 frente a 33, pero ocupa 43 MB más, que hay que descargar cada vez que se pasan los tests.
