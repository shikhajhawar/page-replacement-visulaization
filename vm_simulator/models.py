from dataclasses import dataclass


@dataclass
class SimulationStep:
    step: int
    page: int
    frames: list
    status: str
    victim: str = "-"
    pointer: str = "-"
    queue_state: str = "-"
    ref_bits: str = "-"
    trace_state: str = "-"
    note: str = ""


@dataclass
class SimulationResult:
    algorithm: str
    references: list
    frame_count: int
    steps: list
    faults: int
    hits: int

    @property
    def hit_ratio(self):
        return self.hits / len(self.references) if self.references else 0

    @property
    def fault_ratio(self):
        return self.faults / len(self.references) if self.references else 0
