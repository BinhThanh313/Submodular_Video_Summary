"""LÕI: các hàm mục tiêu submodular. Chỉ được phụ thuộc numpy và vidsum.domain."""

from vidsum.objectives.base import SetFunction
from vidsum.objectives.facility_location import FacilityLocation
from vidsum.objectives.mixture import Mixture
from vidsum.objectives.modular import Modular

__all__ = ["FacilityLocation", "Mixture", "Modular", "SetFunction"]
