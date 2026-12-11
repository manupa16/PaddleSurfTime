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

Después se midió con [hyperfine](https://github.com/sharkdp/hyperfine). Cada ejecución dura alrededor de una décima de segundo y cambia de una vez a otra según lo que esté haciendo el ordenador, así que con una sola no se puede comparar. hyperfine ejecuta cada orden muchas veces  y da la media, la desviación, el mínimo y el máximo. Si la diferencia entre dos medias es menor que la desviación, no se puede decir que una sea más rápida que la otra. Cabe destacar que para hacer la medición más correcta pytest se ejecutó con `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, para que no cargara los plugins de las otras herramientas instaladas.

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
2. Lo que tarda en pasar los 6 tests del proyecto, cuanto menos mejor.

Se instalaron en el mismo entorno aparte y se probaron con una copia del proyecto fuera del repositorio. tryke no entra aquí porque solo ejecuta los tests escritos con su propio marco: con los de `unittest` no encuentra ninguno. Tampoco entra maelstrom, que no se instala desde PyPI y solo ejecuta tests de pytest. Primero se comprobó qué runners pasan los tests:

![Los runners que pasan los tests](cli_pasa_tests.png)

[zope.testrunner](https://pypi.org/project/zope.testrunner/) 8.4 y `trial`, de [Twisted](https://pypi.org/project/Twisted/) 26.10.0, no los pasan: no llaman a `setUpClass`, que es donde se cargan los datos de los tests, y los 6 dan error. [karva](https://pypi.org/project/karva/) 0.0.1a14 y [slash](https://pypi.org/project/slash/) 1.16.0 no encuentran ningún test, porque no reconocen los de `unittest`:

![Los runners que no pasan los tests](cli_no_pasa_tests.png)

Después se midieron con hyperfine los que pasan, 100 veces cada uno y antes 10 sin contar. Son más veces que en la biblioteca y el marco porque las medias de los más rápidos salen muy juntas. pytest se ejecutó con `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, igual que en la biblioteca de aserciones:

![Tiempo de cada runner](cli_velocidad.png)

- [`python -m unittest`](https://docs.python.org/3/library/unittest.html#command-line-interface): viene con Python. Tarda 106,6 ms de media.
- [unittest-xml-reporting](https://pypi.org/project/unittest-xml-reporting/) 4.0.0 (`python -m xmlrunner`): [Sustainable](https://security.snyk.io/package/pip/unittest-xml-reporting) en Snyk. Tarda 89,6 ms.
- [nose2](https://pypi.org/project/nose2/) 0.16.0: [Sustainable](https://security.snyk.io/package/pip/nose2) en Snyk. Tarda 131,6 ms.
- [testtools](https://pypi.org/project/testtools/) 2.9.2 (`python -m testtools.run`): [Healthy](https://security.snyk.io/package/pip/testtools) en Snyk. Tarda 147,7 ms.
- [rut](https://pypi.org/project/rut/) 0.4.0: [Sustainable](https://security.snyk.io/package/pip/rut) en Snyk. Tarda 212,1 ms.
- [pytest](https://pypi.org/project/pytest/) 9.2.0: [Sustainable](https://security.snyk.io/package/pip/pytest) en Snyk. Tarda 265,3 ms.
- [unittest-parallel](https://pypi.org/project/unittest-parallel/) 1.8.6: [Sustainable](https://security.snyk.io/package/pip/unittest-parallel) en Snyk. Tarda 300,0 ms.

De manera análoga, se descartan por estar Inactive en Snyk: [green](https://security.snyk.io/package/pip/green), [hammett](https://security.snyk.io/package/pip/hammett), [stestr](https://security.snyk.io/package/pip/stestr), [python-subunit](https://security.snyk.io/package/pip/python-subunit), [testrepository](https://security.snyk.io/package/pip/testrepository), [testslide](https://security.snyk.io/package/pip/testslide) y [nose](https://security.snyk.io/package/pip/nose).

Finalmente se elige `python -m unittest`. Queda prácticamente igual que xmlrunner, la diferencia entre sus medias, 17 ms, es menor que la desviación de cada una (24,9 y 26,0 ms), y el mínimo es menor en `python -m unittest` (64,0 ms frente a 69,9 ms). Tiene sentido, porque xmlrunner usa el runner de `unittest` y además escribe un XML con los resultados.
