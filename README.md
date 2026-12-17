# PaddleSurfTime

## Descripción del Problema

Soy un apasionado del deporte y este verano he empezado a practicar paddle surf. Durante estos meses me he ido moviendo por diversas playas de Málaga, Murcia y Granada, y mi problema es que en varias de ellas, pese a que hubiera bandera verde y el baño estuviera permitido, no podía practicarlo, ya que el mar no estaba en condiciones para hacerlo de forma óptima.

Esto se debía a que hacía viento, que daba lugar a pequeñas corrientes o incluso, muchas veces, a olas que, por muy pequeñas que fueran, imposibilitaban la práctica. Y todo esto no era previsible, ya que, pese a que podía consultar las banderas o el viento, eso no me confirmaba si era posible practicar paddle surf. Por eso, unas 10-15 veces no pude sacar la tabla y tuve que coger el coche hacia otro lugar a ver si encontraba una playa donde sí se pudiera, lo que me supuso una gran pérdida de tiempo y gasolina, además de un hartazgo increíble.

## Planificación

- [Historias de usuario](https://github.com/manupa16/PaddleSurfTime/issues?q=label%3Auser-stories)
- [Milestones](https://github.com/manupa16/PaddleSurfTime/milestones)

## Comprobación del código

Es necesario [uv](https://docs.astral.sh/uv/getting-started/installation/), que descarga Python 3.14 si no está en el sistema e instala taskipy, el gestor de tareas. Se instala así:

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Para comprobar que el código es sintácticamente correcto, desde la raíz del repositorio se ejecuta:

```
uv run task check
```

Si el código es correcto, se termina sin mostrar ningún error, en caso contrario, se indica el fichero y la línea donde está el error de sintaxis.

Para ejecutar los tests, desde la raíz del repositorio se ejecuta:

```
uv run task test
```

Si todos los tests pasan al final aparece `OK` y en caso contrario se indica qué test ha fallado y por qué.
Los tests también se pueden ejecutar sin instalar nada, con el contenedor del proyecto. Desde la raíz del repositorio:

```
docker run -t -v `pwd`:/app/test manupa16/paddlesurftime
```

Los tests se ejecutan también con cada push. La configuración está en [`.circleci/config.yml`](.circleci/config.yml), que usa el contenedor del proyecto, y en [`.github/workflows/tests.yml`](.github/workflows/tests.yml), que prueba otras versiones de Python.
