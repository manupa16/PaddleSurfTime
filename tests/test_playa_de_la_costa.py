import unittest
from datetime import date, datetime
from pathlib import Path

import structlog
from structlog.testing import LogCapture

from paddlesurf_time.aptitud import Aptitud
from paddlesurf_time.bandera import Bandera
from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.condiciones_mar import CondicionesMar
from paddlesurf_time.dato_que_falta import DatoQueFalta
from paddlesurf_time.playas_de_la_costa import PlayasDeLaCosta
from paddlesurf_time.viento import Viento

class ConLosDatosDeLaHU001(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        datos = Path(__file__).parent / "datos"
        cls.viento = (datos / "viento_bolnuevo.json").read_text()
        cls.olas = (datos / "olas_bolnuevo.json").read_text()
        cls.banderas = (datos / "banderas_murcia.html").read_text()
        cls.viento_entremares = (datos / "viento_entremares.json").read_text()
        cls.olas_entremares = (datos / "olas_entremares.json").read_text()
        cls.bolnuevo_oasis = ("BOLNUEVO (OASIS)", "MAZARRON")
        cls.entremares = ("ENTREMARES", "CARTAGENA")
        cls.nueve = datetime(2024, 9, 11, 9)

    def setUp(self):
        self.captura = LogCapture()
        self.registro = structlog.wrap_logger(None, wrapper_class=structlog.make_filtering_bound_logger("DEBUG"), processors=[self.captura])


class ConLaCostaDeLaHU001(ConLosDatosDeLaHU001):
    def setUp(self):
        super().setUp()
        self.playas = PlayasDeLaCosta(
            playas={
                self.bolnuevo_oasis: (165, self.viento, self.olas),
                self.entremares: (110, self.viento_entremares, self.olas_entremares),
            },
            estado_playas=self.banderas,
            registro=self.registro,
        )


class TestCrearLaCosta(ConLosDatosDeLaHU001):
    def test_sin_algun_dato_de_una_playa_da_error(self):
        casos = {
            "playa sin bandera en la página": ({("LA MALAGUETA", "MALAGA"): (135, self.viento, self.olas)}, "bandera"),
            "previsión sin el viento": ({self.bolnuevo_oasis: (165, self.olas, self.olas)}, "wind_speed_10m"),
        }
        for caso, (playas, dato) in casos.items():
            with self.subTest(caso):
                with self.assertRaisesRegex(DatoQueFalta, dato):
                    PlayasDeLaCosta(playas, self.banderas, self.registro)

    def test_sin_algun_dato_registra_cual_falta(self):
        with self.assertRaises(DatoQueFalta):
            PlayasDeLaCosta({self.bolnuevo_oasis: (165, self.olas, self.olas)}, self.banderas, self.registro)
        self.assertEqual(self.captura.entries, [{"event": "falta un dato", "dato": "wind_speed_10m", "log_level": "error"}])


class TestCostaCreada(ConLaCostaDeLaHU001):
    def test_registra_cuantas_playas_tiene(self):
        self.assertEqual(self.captura.entries, [{"event": "costa creada", "playas": 2, "log_level": "info"}])


class TestCondicionesALaLlegada(ConLaCostaDeLaHU001):
    def test_da_las_condiciones_de_la_hora_en_punto_mas_cercana(self):
        a_las_nueve = CondicionesMar(viento=Viento(fuerza_kmh=6.7, direccion_grados=344), altura_olas_metros=0.4)
        a_las_diez = CondicionesMar(viento=Viento(fuerza_kmh=5.8, direccion_grados=360), altura_olas_metros=0.4)
        casos = {
            self.nueve: a_las_nueve,
            datetime(2024, 9, 11, 9, 29): a_las_nueve,
            datetime(2024, 9, 11, 9, 30): a_las_diez,
        }
        for llegada, condiciones in casos.items():
            with self.subTest(llegada=llegada):
                self.assertEqual(self.playas.playas[self.bolnuevo_oasis].condiciones_a_la_llegada(llegada), condiciones)


class TestBanderaALaLlegada(ConLaCostaDeLaHU001):
    def test_solo_cuenta_la_bandera_del_dia_de_llegada(self):
        casos = {
            "del día de llegada": (self.nueve, Bandera.VERDE),
            "del día anterior": (datetime(2024, 9, 12, 9), None),
        }
        for caso, (llegada, bandera) in casos.items():
            with self.subTest(caso):
                self.assertEqual(self.playas.playas[self.bolnuevo_oasis].bandera.bandera_a_la_llegada(llegada), bandera)

class TestVientoPeligroso(ConLaCostaDeLaHU001):
    def test_grados_entre_viento_y_orientacion(self):
        casos = {
            datetime(2024, 9, 11, 12): 47,
            datetime(2024, 9, 11, 10): 165,
        }
        for llegada, grados in casos.items():
            with self.subTest(llegada=llegada):
                self.assertEqual(self.playas.playas[self.bolnuevo_oasis].grados_entre_viento_y_orientacion(llegada), grados)

class TestBanderasPublicadas(ConLaCostaDeLaHU001):
    def test_da_la_bandera_de_cada_playa(self):
        casos = {
            ("BOLNUEVO (OASIS)", "MAZARRON"): BanderaPublicada(bandera=Bandera.VERDE, actualizada=date(2024, 9, 11)),
            ("ENTREMARES", "CARTAGENA"): BanderaPublicada(bandera=Bandera.AMARILLA, actualizada=date(2024, 9, 11)),
        }
        for playa, bandera in casos.items():
            with self.subTest(playa=playa):
                self.assertEqual(self.playas.playas[playa].bandera, bandera)

class TestHU001(ConLaCostaDeLaHU001):
    def test_hu001_saber_si_la_playa_esta_apta_a_la_llegada(self):
        casos = {
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 9)): Aptitud(apta=False, motivos={"bandera": False, "viento de tierra": True, "viento fuerte": False, "olas": False}),
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 12)): Aptitud(apta=True, motivos={"bandera": False, "viento de tierra": False, "viento fuerte": False, "olas": False}),
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 22)): Aptitud(apta=False, motivos={"bandera": False, "viento de tierra": False, "viento fuerte": False, "olas": True}),
            (self.entremares, datetime(2024, 9, 11, 9)): Aptitud(apta=False, motivos={"bandera": True, "viento de tierra": False, "viento fuerte": False, "olas": False}),
            (self.entremares, datetime(2024, 9, 11, 19)): Aptitud(apta=False, motivos={"bandera": True, "viento de tierra": False, "viento fuerte": True, "olas": False}),
        }
        for ((nombre, municipio), llegada), aptitud in casos.items():
            with self.subTest(nombre=nombre, llegada=llegada):
                self.assertEqual(self.playas.aptitud_a_la_llegada(nombre, municipio, llegada), aptitud)

    def test_registra_la_consulta_y_lo_que_ha_salido(self):
        self.playas.aptitud_a_la_llegada(*self.bolnuevo_oasis, self.nueve)
        self.assertEqual(self.captura.entries[-1], {
            "event": "aptitud a la llegada",
            "playa": "BOLNUEVO (OASIS)",
            "municipio": "MAZARRON",
            "llegada": "2024-09-11T09:00:00",
            "apta": False,
            "motivos": {"bandera": False, "viento de tierra": True, "viento fuerte": False, "olas": False},
            "log_level": "info",
        })

    def test_registra_la_consulta_que_no_se_puede_contestar(self):
        casos = {
            "playa que no está en la costa": (("LA MALAGUETA", "MALAGA"), self.nueve, "2024-09-11T09:00:00"),
            "hora sin previsión": (self.bolnuevo_oasis, datetime(2024, 12, 25, 9), "2024-12-25T09:00:00"),
        }
        for caso, ((nombre, municipio), llegada, hora) in casos.items():
            with self.subTest(caso):
                with self.assertRaises(KeyError):
                    self.playas.aptitud_a_la_llegada(nombre, municipio, llegada)
                self.assertEqual(self.captura.entries[-1], {
                    "event": "consulta sin datos",
                    "playa": nombre,
                    "municipio": municipio,
                    "llegada": hora,
                    "log_level": "error",
                })
