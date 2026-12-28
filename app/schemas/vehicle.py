from dataclasses import asdict, dataclass
import re


@dataclass
class ECU:
    ecu_id: str
    name: str
    role: str
    network: str = "CAN"

    def __post_init__(self):
        if not 2 <= len(self.ecu_id) <= 20 or len(self.name) < 2:
            raise ValueError("Invalid ECU identifier or name")
        if self.network not in ("CAN", "CAN_FD", "ETHERNET"):
            raise ValueError("Invalid network")


@dataclass
class Vehicle:
    vehicle_id: str
    powertrain: str
    model_year: int
    ecus: list[ECU]
    segment: str = "Passenger"
    fuel_type: str | None = None

    def __post_init__(self):
        fuels = {"ICE": ("Petrol", "Diesel"), "EV": ("Electric",),
                 "HEV": ("Hybrid",), "PHEV": ("Hybrid",)}
        if not re.fullmatch("[A-Z0-9_-]+", self.vehicle_id) or self.segment != "Passenger":
            raise ValueError("Invalid passenger vehicle")
        if self.powertrain not in fuels or (self.fuel_type is not None and
                                            self.fuel_type not in fuels[self.powertrain]):
            raise ValueError("Invalid fuel or powertrain")
        if not 1990 <= self.model_year <= 2100 or not self.ecus:
            raise ValueError("Invalid year or empty ECU list")
        self.ecus = [e if isinstance(e, ECU) else ECU(**e) for e in self.ecus]

    def model_dump(self):
        return asdict(self)
