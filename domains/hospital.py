# domains/hospital.py
# Hospital Patient Scheduling domain.
#
# REAL WORLD CONTEXT:
#   A hospital has N wards. Each ward specialises in one
#   patient type (cardiac, ortho, neuro etc). Mixed patient
#   types in one ward reduce care quality and increase cost.
#   Goal: move patients so each ward has one patient type.
#
#   Ward = tube, Patient type = color, Transfer = pour
#
# COMPANIES / ORGS THAT USE THIS:
#   - NHS (UK hospital bed management)
#   - Epic Systems (hospital software)
#   - GE Healthcare (OR scheduling)

from domains.base import BaseDomain

class HospitalDomain(BaseDomain):

    name            = "Hospital Scheduling"
    description     = "Group patients by type across wards"
    container_label = "Ward"
    item_label      = "Patient"

    ITEM_COLORS = {
        1: (220, 80,  80),   # Cardiac
        2: (80,  120, 220),  # Orthopaedic
        3: (80,  200, 120),  # Neurology
        4: (240, 190, 60),   # Oncology
        5: (200, 100, 200),  # Paediatric
        6: (240, 140, 60),   # Emergency
        7: (100, 210, 210),  # General
        8: (210, 150, 100),  # Geriatric
    }

    ITEM_NAMES = {
        1: "Cardiac",
        2: "Ortho",
        3: "Neuro",
        4: "Oncology",
        5: "Paediatric",
        6: "Emergency",
        7: "General",
        8: "Geriatric",
    }

    @classmethod
    def get_scenarios(cls):
        return [
            {
                "name": "Small Hospital",
                "description": (
                    "3 wards, 2 patient types mixed.\n"
                    "Goal: separate Cardiac and Ortho patients.\n"
                    "Real world: post-surgery ward reorganisation."
                ),
                "tubes": [
                    [1, 2, 1, 2],
                    [2, 1, 2, 1],
                    [],
                ],
            },
            {
                "name": "Medium Hospital",
                "description": (
                    "6 wards, 4 patient types mixed.\n"
                    "Goal: group Cardiac Ortho Neuro Oncology.\n"
                    "Real world: NHS ward reallocation."
                ),
                "tubes": [
                    [1, 2, 3, 4],
                    [4, 3, 2, 1],
                    [2, 1, 4, 3],
                    [3, 4, 1, 2],
                    [],
                    [],
                ],
            },
            {
                "name": "Large Hospital",
                "description": (
                    "8 wards, 6 specialisations mixed.\n"
                    "Goal: optimally reassign all patients.\n"
                    "Real world: hospital merger bed management."
                ),
                "tubes": [
                    [1, 2, 3, 4],
                    [5, 6, 1, 2],
                    [3, 4, 5, 6],
                    [2, 1, 6, 5],
                    [4, 3, 2, 1],
                    [6, 5, 4, 3],
                    [],
                    [],
                ],
            },
        ]