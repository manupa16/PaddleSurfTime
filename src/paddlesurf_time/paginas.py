import json
import re
from datetime import datetime, date
from itertools import batched

from paddlesurf_time.dato_que_falta import DatoQueFalta


def horas_de_prevision(prevision: str) -> dict[str, list]:
    return json.loads(prevision)["hourly"]


def prevision_por_hora(horas: dict[str, list], dato: str) -> dict[datetime, float]:
    if dato not in horas:
        raise DatoQueFalta(dato)
    return dict(zip(map(datetime.fromisoformat, horas["time"]), horas[dato]))


def celdas_de_banderas(estado_playas: str) -> list[tuple[str, ...]]:
    return list(batched(re.findall(r"<span style='font-size: 8pt;'>([^<]*)</span>", estado_playas), 5))


def fecha_de_actualizacion(actualizada: str) -> date | None:
    return None if actualizada == "NO DISPONIBLE" else datetime.strptime(actualizada, "%d/%m/%Y %H:%M").date()