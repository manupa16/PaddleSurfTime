import os
import unittest
from unittest.mock import patch

from paddlesurf_time.configuracion import NIVEL_REGISTRO, nivel_registro

class TestNivelRegistro(unittest.TestCase):
    @patch.dict(os.environ, {"PADDLESURFTIME_ZOOKEEPER": "localhost:1", NIVEL_REGISTRO: "DEBUG"})
    def test_si_zookeeper_no_contesta_da_el_del_entorno(self):
        self.assertEqual(nivel_registro(), "DEBUG")

    @patch.dict(os.environ, clear=True)
    def test_sin_configurar_da_info(self):
        self.assertEqual(nivel_registro(), "INFO")
