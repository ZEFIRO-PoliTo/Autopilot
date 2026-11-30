import math
from typing import Iterable, Optional, Tuple


def vote_clearance(
    readings: Iterable[Optional[float]],
    tolerance_m: float = 0.15,
) -> Tuple[float, int, int, str]:

    readings_list = list(readings)
    total = len(readings_list)

    valid = [
        float(v) for v in readings_list
        if v is not None and math.isfinite(v) and v >= 0.0
    ]

    if not valid:
        return -1.0, 0, total, 'nessun_sensore_valido'

    best_group = max(
        ([v for v in valid if abs(v - ref) <= tolerance_m] for ref in valid),
        key=len,
    )

    if len(best_group) >= 2:
        avg = sum(best_group) / len(best_group)
        return round(avg, 2), len(best_group), total, 'consenso'

    return round(min(valid), 2), 1, total, 'nessun_consenso'