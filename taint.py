from dataclasses import dataclass
from enum import Enum

class Taint(Enum):
    PUBLIC = "public"; INTERNAL = "internal"; PRIVATE = "private"

@dataclass
class LabeledValue:
    value: object; taint: Taint; source: str

def combine_taint(values):
    # Highest taint wins. Private source makes the whole result private.
    order = {Taint.PUBLIC:0, Taint.INTERNAL:1, Taint.PRIVATE:2}
    return max((v.taint for v in values), key=lambda t: order[t], default=Taint.PUBLIC)