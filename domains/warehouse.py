# domains/warehouse.py
# Warehouse Order Batching domain.
#
# REAL WORLD CONTEXT:
#   A warehouse has N conveyor belts. Each belt routes to
#   one dispatch zone (electronics, clothing, food etc).
#   Mixed product categories on one belt cause mis-routing
#   and delays. Goal: sort products so each belt carries
#   one category — maximising throughput.
#
#   Belt = tube, Product category = color, Reroute = pour
#
# COMPANIES THAT USE THIS:
#   - Amazon Fulfilment Centres
#   - Ocado (grocery automation)
#   - Flexport (freight logistics)

from domains.base import BaseDomain

class WarehouseDomain(BaseDomain):

    name            = "Warehouse Batching"
    description     = "Sort products onto correct conveyor belts"
    container_label = "Belt"
    item_label      = "Product"

    ITEM_COLORS = {
        1: (220, 80,  80),   # Electronics
        2: (80,  120, 220),  # Clothing
        3: (80,  200, 120),  # Groceries
        4: (240, 190, 60),   # Books
        5: (200, 100, 200),  # Toys
        6: (240, 140, 60),   # Furniture
        7: (100, 210, 210),  # Pharma
        8: (210, 150, 100),  # Sports
    }

    ITEM_NAMES = {
        1: "Electronics",
        2: "Clothing",
        3: "Groceries",
        4: "Books",
        5: "Toys",
        6: "Furniture",
        7: "Pharma",
        8: "Sports",
    }

    @classmethod
    def get_scenarios(cls):
        return [
            {
                "name": "Small Warehouse",
                "description": (
                    "3 belts, 2 product types mixed.\n"
                    "Goal: separate Electronics and Clothing.\n"
                    "Real world: small fulfilment centre."
                ),
                "tubes": [
                    [1, 2, 1, 2],
                    [2, 1, 2, 1],
                    [],
                ],
            },
            {
                "name": "Medium Warehouse",
                "description": (
                    "6 belts, 4 product categories mixed.\n"
                    "Goal: route each category to own belt.\n"
                    "Real world: Amazon fulfilment centre."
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
                "name": "Large Warehouse",
                "description": (
                    "8 belts, 6 product categories mixed.\n"
                    "Goal: fully optimise routing.\n"
                    "Real world: Ocado automated grocery hub."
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