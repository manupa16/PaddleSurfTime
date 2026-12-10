import unittest
from datetime import date, datetime
from pathlib import Path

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


class ConLaCostaDeLaHU001(ConLosDatosDeLaHU001):
    def setUp(self):
        self.playas = PlayasDeLaCosta(
            playas={
                self.bolnuevo_oasis: (165, self.viento, self.olas),
                self.entremares: (110, self.viento_entremares, self.olas_entremares),
            },
            estado_playas=self.banderas,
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
                    PlayasDeLaCosta(playas, self.banderas)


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

    def test_sin_datos_de_la_hora_da_error(self):
        with self.assertRaises(KeyError):
            self.playas.playas[self.bolnuevo_oasis].condiciones_a_la_llegada(datetime(2024, 9, 11, 23, 50))


class TestBanderaImpideSalir(ConLaCostaDeLaHU001):
    def test_solo_la_amarilla_y_la_roja_impiden_salir(self):
        casos = {
            "verde": (self.bolnuevo_oasis, self.nueve, False),
            "amarilla": (self.entremares, self.nueve, True),
            "desconocida": (self.bolnuevo_oasis, datetime(2024, 9, 12, 9), False),
        }
        for caso, (playa, llegada, impide) in casos.items():
            with self.subTest(caso):
                self.assertEqual(self.playas.bandera_impide_salir(playa, llegada), impide)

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

    def test_es_peligroso_a_partir_del_margen(self):
        casos = {datetime(2024, 9, 11, 12): False, self.nueve: True}
        for llegada, peligroso in casos.items():
            with self.subTest(llegada=llegada):
                self.assertEqual(self.playas.viento_peligroso(self.bolnuevo_oasis, llegada), peligroso)

class TestVientoYOlasPasanDelLimite(ConLaCostaDeLaHU001):
    def test_viento_demasiado_fuerte_a_partir_del_umbral(self):
        casos = {
            (self.bolnuevo_oasis, self.nueve): False,
            (self.entremares, datetime(2024, 9, 11, 19)): True,
        }
        for (playa, llegada), demasiado_fuerte in casos.items():
            with self.subTest(playa=playa, llegada=llegada):
                self.assertEqual(self.playas.viento_demasiado_fuerte(playa, llegada), demasiado_fuerte)

    def test_olas_demasiado_altas_a_partir_del_umbral(self):
        casos = {self.nueve: False, datetime(2024, 9, 11, 22): True}
        for llegada, demasiado_altas in casos.items():
            with self.subTest(llegada=llegada):
                self.assertEqual(self.playas.olas_demasiado_altas(self.bolnuevo_oasis, llegada), demasiado_altas)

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
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 9)): (False, ["viento de tierra"]),
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 12)): (True, []),
            (self.bolnuevo_oasis, datetime(2024, 9, 11, 22)): (False, ["olas"]),
            (self.entremares, datetime(2024, 9, 11, 9)): (False, ["bandera"]),
            (self.entremares, datetime(2024, 9, 11, 19)): (False, ["bandera", "viento fuerte"]),
        }
        for (playa, llegada), respuesta in casos.items():
            with self.subTest(playa=playa, llegada=llegada):
                self.assertEqual(self.playas.apta_a_la_llegada(playa, llegada), respuesta)