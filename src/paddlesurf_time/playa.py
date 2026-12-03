from dataclasses import dataclass
from datetime import datetime, timedelta

from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.condiciones_mar import CondicionesMar


@dataclass(frozen=True, kw_only=True)
class Playa:
    orientacion_grados: int
    condiciones: dict[datetime, CondicionesMar]
    bandera: BanderaPublicada

    def condiciones_a_la_llegada(self, llegada: datetime) -> CondicionesMar:
        return self.condiciones[(llegada + timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)]

    def grados_entre_viento_y_orientacion(self, llegada: datetime) -> int:
        diferencia = abs(self.condiciones_a_la_llegada(llegada).viento.direccion_grados - self.orientacion_grados)
        return min(diferencia, 360 - diferencia)
