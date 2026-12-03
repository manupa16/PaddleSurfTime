from dataclasses import dataclass
from datetime import date, datetime

from paddlesurf_time.bandera import Bandera


@dataclass(frozen=True, kw_only=True)
class BanderaPublicada:
    bandera: Bandera | None
    actualizada: date | None

    def bandera_a_la_llegada(self, llegada: datetime) -> Bandera | None:
        return self.bandera if self.actualizada == llegada.date() else None
