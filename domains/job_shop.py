# domains/job_shop.py
# Job Shop Scheduling domain.
#
# REAL WORLD CONTEXT:
#   A factory has N machines. Each machine can run one job type
#   efficiently. Mixed job types on the same machine cause
#   expensive setup/changeover time. Goal: group same job types
#   on the same machine — minimizing total changeover cost.
#
#   This is IDENTICAL to Water Sort:
#   Machine = tube, Job type = color, Reassign = pour
#
# COMPANIES THAT USE THIS:
#   - Intel / TSMC (semiconductor wafer scheduling)
#   - Amazon (fulfillment center task routing)
#   - Boeing (assembly line job batching)

from domains.base import BaseDomain

class JobShopDomain(BaseDomain):

    name            = "Job Shop Scheduling"
    description     = "Assign tasks to machines minimizing changeover"
    container_label = "Machine"
    item_label      = "Job"

    # Job type colors — mapped to same RGB as puzzle colors
    ITEM_COLORS = {
        1: (220, 80,  80),   # Job A - red
        2: (80,  120, 220),  # Job B - blue
        3: (80,  200, 120),  # Job C - green
        4: (240, 190, 60),   # Job D - yellow
        5: (200, 100, 200),  # Job E - purple
        6: (240, 140, 60),   # Job F - orange
        7: (100, 210, 210),  # Job G - cyan
        8: (210, 150, 100),  # Job H - brown
    }

    ITEM_NAMES = {
        1: "Job A", 2: "Job B", 3: "Job C", 4: "Job D",
        5: "Job E", 6: "Job F", 7: "Job G", 8: "Job H",
    }

    @classmethod
    def get_scenarios(cls):
        return [
            {
                "name": "Simple Factory",
                "description": (
                    "4 machines, 2 job types mixed up.\n"
                    "Goal: group Job A and Job B separately.\n"
                    "Real world: 2-product assembly line."
                ),
                "tubes": [
                    [1, 2, 1, 2],
                    [2, 1, 2, 1],
                    [],
                ],
            },
            {
                "name": "Medium Factory",
                "description": (
                    "6 machines, 4 job types mixed.\n"
                    "Goal: group Jobs A B C D separately.\n"
                    "Real world: semiconductor fab with 4 wafer types."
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
                "name": "Complex Factory",
                "description": (
                    "8 machines, 6 job types mixed.\n"
                    "Goal: minimize total changeover cost.\n"
                    "Real world: Boeing assembly line scheduling."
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