from datetime import datetime, timedelta

from paddlesurf_time.condiciones_mar import CondicionesMar
from paddlesurf_time.umbrales import Umbrales
from paddlesurf_time.bandera import Bandera
from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.playa import Playa
from paddlesurf_time.paginas import celdas_de_banderas, prevision_por_hora, horas_de_prevision, fecha_de_actualizacion
from paddlesurf_time.viento import Viento


class PlayasDeLaCosta:
    umbrales = Umbrales(fuerza_viento_kmh=18, altura_olas_metros=0.6, margen_viento_peligroso_grados=112.5)

    def __init__(self, previsiones: dict[tuple[str, str, int], tuple[str, str]], estado_playas: str):
        publicadas = self.banderas_publicadas(estado_playas)
        self.condiciones = {Playa(nombre=nombre, municipio=municipio, orientacion_grados=orientacion_grados): self.juntar_condiciones(viento, olas) for (nombre, municipio, orientacion_grados), (viento, olas) in previsiones.items()}
        self.banderas = {playa: publicadas[(playa.nombre, playa.municipio)] for playa in self.condiciones}

    def condiciones_a_la_llegada(self, playa: Playa, llegada: datetime) -> CondicionesMar:
        return self.condiciones[playa][(llegada + timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)]
    
    def bandera_a_la_llegada(self, publicada: BanderaPublicada, llegada: datetime) -> Bandera | None:
        return publicada.bandera if publicada.actualizada == llegada.date() else None

    def bandera_impide_salir(self, bandera: Bandera | None) -> bool:
        return bandera in (Bandera.AMARILLA, Bandera.ROJA)

    def grados_entre_viento_y_orientacion(self, orientacion_grados: int, direccion_grados: int) -> int:
        diferencia = abs(direccion_grados - orientacion_grados)
        return min(diferencia, 360 - diferencia)

    def viento_peligroso(self, playa: Playa, condiciones: CondicionesMar) -> bool:
        return self.grados_entre_viento_y_orientacion(playa.orientacion_grados, condiciones.viento.direccion_grados) >= self.umbrales.margen_viento_peligroso_grados

    def viento_demasiado_fuerte(self, condiciones: CondicionesMar) -> bool:
        return condiciones.viento.fuerza_kmh >= self.umbrales.fuerza_viento_kmh

    def olas_demasiado_altas(self, condiciones: CondicionesMar) -> bool:
        return condiciones.altura_olas_metros >= self.umbrales.altura_olas_metros

    def motivos_no_apta(self, playa: Playa, llegada: datetime) -> list[str]:
        condiciones = self.condiciones_a_la_llegada(playa, llegada)
        bandera = self.bandera_a_la_llegada(self.banderas[playa], llegada)
        comprobaciones = {
            "bandera": self.bandera_impide_salir(bandera),
            "viento de tierra": self.viento_peligroso(playa, condiciones),
            "viento fuerte": self.viento_demasiado_fuerte(condiciones),
            "olas": self.olas_demasiado_altas(condiciones),
        }
        return [motivo for motivo, se_cumple in comprobaciones.items() if se_cumple]

    def banderas_publicadas(self, estado_playas: str) -> dict[tuple[str, str], BanderaPublicada]:
        return {
            (playa, municipio): BanderaPublicada(
                bandera=Bandera.__members__.get(bandera),
                actualizada=fecha_de_actualizacion(actualizada),
            )
            for playa, municipio, bandera, _, actualizada in celdas_de_banderas(estado_playas)
        }

    def juntar_condiciones(self, prevision_viento: str, prevision_olas: str) -> dict[datetime, CondicionesMar]:
        viento = horas_de_prevision(prevision_viento)
        olas = horas_de_prevision(prevision_olas)
        fuerzas = prevision_por_hora(viento, "wind_speed_10m")
        direcciones = prevision_por_hora(viento, "wind_direction_10m")
        alturas = prevision_por_hora(olas, "wave_height")
        return {
            hora: CondicionesMar(
                viento=Viento(fuerza_kmh=fuerzas[hora], direccion_grados=direcciones[hora]),
                altura_olas_metros=alturas[hora],
            )
            for hora in fuerzas
        }

