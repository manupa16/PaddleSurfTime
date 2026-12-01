from dataclasses import dataclass
from datetime import datetime

from paddlesurf_time.bandera_publicada import BanderaPublicada
from paddlesurf_time.condiciones_mar import CondicionesMar


@dataclass(frozen=True, kw_only=True)
class Playa:
    orientacion_grados: int
    condiciones: dict[datetime, CondicionesMar]
    bandera: BanderaPublicada
