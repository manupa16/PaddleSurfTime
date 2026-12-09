# Herramientas para los tests

## Qué hace falta

- **Biblioteca de aserciones**: es lo que comprueba que el resultado de una función es el esperado.

- **Marco de test**: es lo que organiza los tests, esto es,  los agrupa con un nombre, deja repetir un mismo test con varios casos y prepara lo que necesita cada test antes de ejecutarlo.

- **Test runner**: es la herramienta CLI que busca los ficheros de test, los ejecuta y dice cuáles pasan y cuáles fallan.



## Criterios de búsqueda

Se han buscado bibliotecas de aserciones, marcos de test y test runners para Python en la documentación oficial de Python ([unittest](https://docs.python.org/3/library/unittest.html)), en [pydevtools](https://pydevtools.com/handbook/topics/testing/), en [PyPI](https://pypi.org/) y en las secciones Assertions, Test Runners y Testing Frameworks de [awesome-python-testing](https://github.com/cleder/awesome-python-testing).

Solo se tienen en cuenta las que sirven para tests unitarios escritos en ficheros de Python y que vienen con Python o se instalan desde PyPI. Por eso no entran las que prueban documentación, notebooks, webs, rendimiento o prompts, ni tox y Nox, que preparan entornos y llaman a un test runner.

## Biblioteca de aserciones

Criterios de aceptación:
1. Mantenimiento según [Snyk](https://security.snyk.io/), que lo calcula con las versiones publicadas y la actividad del repositorio. Se descartan las que marca como Inactive. `unittest` viene con Python, así que para él se mira el soporte de Python en [endoflife.date](https://endoflife.date/python).
2. Lo que tarda en pasar el test de la HU001 escrito con cada una, cuanto menos mejor.

Para medirlo, se copió `TestHU001` a una carpeta fuera del repositorio y se escribió con cada opción, cambiando solo la línea que comprueba el resultado. Todas crean la misma costa con los datos de `tests/datos`. Por otro lado, las herramientas se instalaron en un entorno aparte con Python 3.14, creado con uv. Primero se comprobó que el test pasa con cada una:

![El test de la HU001 pasa con cada opción](hu01_pasa.png)

Después se midió con [hyperfine](https://github.com/sharkdp/hyperfine), que ejecuta cada orden muchas veces y da la media. Cabe destacar que para hacer la medición más correcta pytest se ejecutó con `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, para que no cargara los plugins de las otras herramientas instaladas.

![Tiempo con cada biblioteca](hu01_bibliotecas.png)

- [`unittest.TestCase`](https://docs.python.org/3/library/unittest.html#unittest.TestCase): viene con Python, y Python 3.14 tiene soporte hasta octubre de 2027 y parches de seguridad hasta octubre de 2030. Tarda 78,0 ms de media.
- [assertpy](https://pypi.org/project/assertpy/) 2.36.1: [Healthy](https://security.snyk.io/package/pip/assertpy) en Snyk. Tarda 113,1 ms.
- [pytest-check](https://pypi.org/project/pytest-check/) 3.2.0: [Healthy](https://security.snyk.io/package/pip/pytest-check) en Snyk. Solo funciona con pytest, así que se ha medido con él. Tarda 215,3 ms.

Además restalar que se ha investigado y a parte hay otras, pero se descartan por estar Inactive en Snyk: [PyHamcrest](https://security.snyk.io/package/pip/pyhamcrest), [expects](https://security.snyk.io/package/pip/expects), [dirty-equals](https://security.snyk.io/package/pip/dirty-equals), [sure](https://security.snyk.io/package/pip/sure), [believe](https://security.snyk.io/package/pip/believe), [easycheck](https://security.snyk.io/package/pip/easycheck), [expycted](https://security.snyk.io/package/pip/expycted), [Precisely](https://security.snyk.io/package/pip/precisely) y [pytest_cache_assert](https://security.snyk.io/package/pip/pytest-cache-assert).

Se elige `unittest.TestCase`, que es la que menos tarda.

## Marco de test

Criterios de aceptación:
1. Mantenimiento según Snyk, igual que en la biblioteca de aserciones.
2. Lo que tarda en pasar el test de la HU001 escrito con cada uno, cuanto menos mejor.

Las aserciones de `unittest.TestCase` son métodos de esa clase, así que se usan dentro de su propio marco, y la biblioteca y el marco de `unittest` se eligen juntos. Lo mismo pasa con tryke, que trae sus propias aserciones (`expect`). El test se midió igual que en la biblioteca de aserciones; con pytest es una función con `assert`.

![Tiempo con cada marco](hu01_marcos.png)

- [`unittest`](https://docs.python.org/3/library/unittest.html): viene con Python. Tarda 92,3 ms de media.
- [nose2](https://pypi.org/project/nose2/) 0.16.0: [Sustainable](https://security.snyk.io/package/pip/nose2) en Snyk. Usa las clases de `unittest`. Tarda 130,0 ms.
- [tryke](https://pypi.org/project/tryke/) 0.0.30: [Sustainable](https://security.snyk.io/package/pip/tryke) en Snyk. Tarda 144,4 ms.
- [pytest](https://pypi.org/project/pytest/) 9.2.0: [Sustainable](https://security.snyk.io/package/pip/pytest) en Snyk. Tarda 238,1 ms.

De igual manera, investigando más a fondo se encuentran más, pero se descartan por estar Inactive en Snyk: [Ward](https://security.snyk.io/package/pip/ward), [sundew](https://security.snyk.io/package/pip/sundew) y [vedro](https://security.snyk.io/package/pip/vedro).

Luego se elige `unittest`, que es el que menos tarda.

## Test runner

Criterios de aceptación:
1. Mantenimiento según Snyk, igual que en los anteriores.
2. Lo que tarda en pasar los 11 tests del proyecto, cuanto menos mejor.

Se instalaron en el mismo entorno aparte. tryke no entra aquí porque solo ejecuta los tests escritos con su propio marco: con los de `unittest` no encuentra ninguno. Primero se comprobó que los otros pasan los tests:

![Los runners pasan los tests](cli_pasa_tests.png)

Después se midió con hyperfine:

![Tiempo de cada runner](cli_velocidad.png)

- [`python -m unittest`](https://docs.python.org/3/library/unittest.html#command-line-interface): viene con Python. Tarda 111,8 ms de media.
- [nose2](https://pypi.org/project/nose2/): Sustainable en Snyk. Tarda 152,5 ms.
- [pytest](https://pypi.org/project/pytest/): Sustainable en Snyk. Tarda 269,9 ms.
- [rut](https://pypi.org/project/rut/) 0.4.0: [Sustainable](https://security.snyk.io/package/pip/rut) en Snyk. Tarda 2776,5 ms, porque sin configurarlo toma como código todo el repositorio (`source_dirs=.` en la captura), también la carpeta `.venv`.

De manera análoga,se descartan por estar Inactive en Snyk: [green](https://security.snyk.io/package/pip/green) y [hammett](https://security.snyk.io/package/pip/hammett).

Finalmente se elige `python -m unittest`, que es el que menos tarda.
