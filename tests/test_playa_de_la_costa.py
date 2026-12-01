import unittest
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path

from paddlesurf_time.bandera import Bandera
from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.condiciones_mar import CondicionesMar
from paddlesurf_time.playas_de_la_costa import PlayasDeLaCosta
from paddlesurf_time.viento import Viento

CONDICIONES = CondicionesMar(
    viento=Viento(fuerza_kmh=12, direccion_grados=248),
    altura_olas_metros=0.4,
)
NUEVE = datetime(2024, 9, 11, 9)
CALBLANQUE = ("Calblanque", "Cartagena")
DATOS = Path(__file__).parent / "datos"
VIENTO = (DATOS / "viento_bolnuevo.json").read_text()
OLAS = (DATOS / "olas_bolnuevo.json").read_text()
BANDERAS = (DATOS / "banderas_murcia.html").read_text()
BOLNUEVO_OASIS = ("BOLNUEVO (OASIS)", "MAZARRON")
VIENTO_ENTREMARES = (DATOS / "viento_entremares.json").read_text()
OLAS_ENTREMARES = (DATOS / "olas_entremares.json").read_text()
ENTREMARES = ("ENTREMARES", "CARTAGENA")


class ConLaCostaDeLaHU001(unittest.TestCase):
    def setUp(self):
        self.playas = PlayasDeLaCosta(
            playas={
                BOLNUEVO_OASIS: (165, VIENTO, OLAS),
                ENTREMARES: (110, VIENTO_ENTREMARES, OLAS_ENTREMARES),
            },
            estado_playas=BANDERAS,
        )


class TestCrearLaCosta(unittest.TestCase):
    def test_sin_algun_dato_de_una_playa_da_error(self):
        casos = {
            "playa sin bandera en la página": {("LA MALAGUETA", "MALAGA"): (135, VIENTO, OLAS)},
            "previsión sin el viento": {BOLNUEVO_OASIS: (165, OLAS, OLAS)},
        }
        for caso, playas in casos.items():
            with self.subTest(caso):
                with self.assertRaises(KeyError):
                    PlayasDeLaCosta(playas, BANDERAS)


class TestCondicionesALaLlegada(ConLaCostaDeLaHU001):
    def test_da_las_condiciones_de_la_hora_en_punto_mas_cercana(self):
        a_las_nueve = CondicionesMar(viento=Viento(fuerza_kmh=6.7, direccion_grados=344), altura_olas_metros=0.4)
        a_las_diez = CondicionesMar(viento=Viento(fuerza_kmh=5.8, direccion_grados=360), altura_olas_metros=0.4)
        casos = {
            NUEVE: a_las_nueve,
            datetime(2024, 9, 11, 9, 29): a_las_nueve,
            datetime(2024, 9, 11, 9, 30): a_las_diez,
        }
        for llegada, condiciones in casos.items():
            with self.subTest(llegada=llegada):
                self.assertEqual(self.playas.condiciones_a_la_llegada(BOLNUEVO_OASIS, llegada), condiciones)

    def test_sin_datos_da_error(self):
        casos = {
            "playa sin datos": (CALBLANQUE, NUEVE),
            "hora sin datos": (BOLNUEVO_OASIS, datetime(2024, 9, 11, 23, 50)),
        }
        for caso, (playa, llegada) in casos.items():
            with self.subTest(caso):
                with self.assertRaises(KeyError):
                    self.playas.condiciones_a_la_llegada(playa, llegada)


class TestBanderaImpideSalir(ConLaCostaDeLaHU001):
    def test_solo_la_amarilla_y_la_roja_impiden_salir(self):
        casos = {
            "verde": (BOLNUEVO_OASIS, NUEVE, False),
            "amarilla": (ENTREMARES, NUEVE, True),
            "desconocida": (BOLNUEVO_OASIS, datetime(2024, 9, 12, 9), False),
        }
        for caso, (playa, llegada, impide) in casos.items():
            with self.subTest(caso):
                self.assertEqual(self.playas.bandera_impide_salir(playa, llegada), impide)

class TestBanderaALaLlegada(ConLaCostaDeLaHU001):
    def test_solo_cuenta_la_bandera_del_dia_de_llegada(self):
        casos = {
            "del día de llegada": (NUEVE, Bandera.VERDE),
            "del día anterior": (datetime(2024, 9, 12, 9), None),
        }
        for caso, (llegada, bandera) in casos.items():
            with self.subTest(caso):
                self.assertEqual(self.playas.bandera_a_la_llegada(BOLNUEVO_OASIS, llegada), bandera)

class TestVientoPeligroso(ConLaCostaDeLaHU001):
    def test_grados_entre_viento_y_orientacion(self):
        casos = {
            (165, 248): 83,
            (10, 350): 20,
        }
        for (orientacion_grados, direccion_grados), grados in casos.items():
            with self.subTest(orientacion_grados=orientacion_grados, direccion_grados=direccion_grados):
                self.assertEqual(self.playas.grados_entre_viento_y_orientacion(orientacion_grados, direccion_grados), grados)

    def test_es_peligroso_a_partir_del_margen(self):
        casos = {248: False, 277: False, 278: True}
        for direccion, peligroso in casos.items():
            with self.subTest(direccion=direccion):
                condiciones = replace(CONDICIONES, viento=replace(CONDICIONES.viento, direccion_grados=direccion))
                self.assertEqual(self.playas.viento_peligroso(BOLNUEVO_OASIS, condiciones), peligroso)

class TestVientoYOlasPasanDelLimite(ConLaCostaDeLaHU001):
    def test_viento_demasiado_fuerte_a_partir_del_umbral(self):
        casos = {12: False, 18: True}
        for fuerza_kmh, demasiado_fuerte in casos.items():
            with self.subTest(fuerza_kmh=fuerza_kmh):
                condiciones = replace(CONDICIONES, viento=replace(CONDICIONES.viento, fuerza_kmh=fuerza_kmh))
                self.assertEqual(self.playas.viento_demasiado_fuerte(condiciones), demasiado_fuerte)

    def test_olas_demasiado_altas_a_partir_del_umbral(self):
        casos = {0.4: False, 0.6: True}
        for altura_olas_metros, demasiado_altas in casos.items():
            with self.subTest(altura_olas_metros=altura_olas_metros):
                condiciones = replace(CONDICIONES, altura_olas_metros=altura_olas_metros)
                self.assertEqual(self.playas.olas_demasiado_altas(condiciones), demasiado_altas)

class TestBanderasPublicadas(ConLaCostaDeLaHU001):
    def test_da_la_bandera_de_cada_playa(self):
        casos = {
            ("BOLNUEVO (OASIS)", "MAZARRON"): BanderaPublicada(bandera=Bandera.VERDE, actualizada=date(2024, 9, 11)),
            ("ENTREMARES", "CARTAGENA"): BanderaPublicada(bandera=Bandera.AMARILLA, actualizada=date(2024, 9, 11)),
            ("BOLNUEVO (CENTRO)", "MAZARRON"): BanderaPublicada(bandera=None, actualizada=date(2024, 9, 3)),
            ("ESTACIO (NORTE)", "SAN JAVIER"): BanderaPublicada(bandera=None, actualizada=date(2024, 9, 11)),
            ("BARCO PERDIDO III (ZEUS)", "CARTAGENA"): BanderaPublicada(bandera=None, actualizada=None),
        }
        publicadas = self.playas.banderas_publicadas(BANDERAS)
        for playa, bandera in casos.items():
            with self.subTest(playa=playa):
                self.assertEqual(publicadas[playa], bandera)

class TestHU001(ConLaCostaDeLaHU001):
    def test_hu001_saber_si_la_playa_esta_apta_a_la_llegada(self):
        casos = {
            (BOLNUEVO_OASIS, datetime(2024, 9, 11, 9)): ["viento de tierra"],
            (BOLNUEVO_OASIS, datetime(2024, 9, 11, 12)): [],
            (BOLNUEVO_OASIS, datetime(2024, 9, 11, 22)): ["olas"],
            (ENTREMARES, datetime(2024, 9, 11, 9)): ["bandera"],
        }
        for (playa, llegada), motivos in casos.items():
            with self.subTest(playa=playa, llegada=llegada):
                self.assertEqual(self.playas.motivos_no_apta(playa, llegada), motivos)