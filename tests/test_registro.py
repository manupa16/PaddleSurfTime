import logging
import unittest

from paddlesurf_time.registro import registro

class TestRegistro(unittest.TestCase):
    def test_solo_escribe_desde_el_nivel_configurado(self):
        self.assertEqual(registro("INFO").get_effective_level(), logging.INFO)
