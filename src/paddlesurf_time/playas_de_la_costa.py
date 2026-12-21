from datetime import datetime

from structlog.typing import FilteringBoundLogger

from paddlesurf_time.aptitud import Aptitud
from paddlesurf_time.condiciones_mar import CondicionesMar
from paddlesurf_time.umbrales import Umbrales
from paddlesurf_time.bandera import Bandera
from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.dato_que_falta import DatoQueFalta
from paddlesurf_time.playa import Playa
from paddlesurf_time.paginas import celdas_de_banderas, prevision_por_hora, horas_de_prevision, fecha_de_actualizacion
from paddlesurf_time.viento import Viento


class PlayasDeLaCosta:
    umbrales = Umbrales(fuerza_viento_kmh=18, altura_olas_metros=0.6, margen_viento_peligroso_grados=112.5)

    def __init__(self, playas: dict[tuple[str, str], tuple[int, str, str]], estado_playas: str, registro: FilteringBoundLogger):
        self.registro = registro
        try:
            publicadas = self._banderas_publicadas(estado_playas)
            sin_bandera = playas.keys() - publicadas.keys()
            if sin_bandera:
                raise DatoQueFalta(f"bandera de {sin_bandera}")
            self.playas = {playa: Playa(orientacion_grados=orientacion_grados, condiciones=self._juntar_condiciones(viento, olas), bandera=publicadas[playa]) for playa, (orientacion_grados, viento, olas) in playas.items()}
        except DatoQueFalta as falta:
            self.registro.error("falta un dato", dato=str(falta))
            raise
        self.registro.info("costa creada", playas=len(self.playas))

    def bandera_impide_salir(self, playa: tuple[str, str], llegada: datetime) -> bool:
        return self.playas[playa].bandera.bandera_a_la_llegada(llegada) in (Bandera.AMARILLA, Bandera.ROJA)

    def viento_peligroso(self, playa: tuple[str, str], llegada: datetime) -> bool:
        return self.playas[playa].grados_entre_viento_y_orientacion(llegada) >= self.umbrales.margen_viento_peligroso_grados

    def viento_demasiado_fuerte(self, playa: tuple[str, str], llegada: datetime) -> bool:
        return self.playas[playa].condiciones_a_la_llegada(llegada).viento.fuerza_kmh >= self.umbrales.fuerza_viento_kmh

    def olas_demasiado_altas(self, playa: tuple[str, str], llegada: datetime) -> bool:
        return self.playas[playa].condiciones_a_la_llegada(llegada).altura_olas_metros >= self.umbrales.altura_olas_metros

    def aptitud_a_la_llegada(self, nombre: str, municipio: str, llegada: datetime) -> Aptitud:
        playa = (nombre, municipio)
        try:
            motivos = {
                "bandera": self.bandera_impide_salir(playa, llegada),
                "viento de tierra": self.viento_peligroso(playa, llegada),
                "viento fuerte": self.viento_demasiado_fuerte(playa, llegada),
                "olas": self.olas_demasiado_altas(playa, llegada),
            }
        except KeyError:
            self.registro.error("consulta sin datos", playa=nombre, municipio=municipio, llegada=llegada.isoformat())
            raise
        aptitud = Aptitud(apta=not any(motivos.values()), motivos=motivos)
        self.registro.info("aptitud a la llegada", playa=nombre, municipio=municipio, llegada=llegada.isoformat(), apta=aptitud.apta, motivos=motivos)
        return aptitud

    def _banderas_publicadas(self, estado_playas: str) -> dict[tuple[str, str], BanderaPublicada]:
        return {
            (playa, municipio): BanderaPublicada(
                bandera=None if bandera in ("NO DISPONIBLE", "SIN BANDERA") else Bandera[bandera],
                actualizada=fecha_de_actualizacion(actualizada),
            )
            for playa, municipio, bandera, _, actualizada in celdas_de_banderas(estado_playas)
        }

    def _juntar_condiciones(self, prevision_viento: str, prevision_olas: str) -> dict[datetime, CondicionesMar]:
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

