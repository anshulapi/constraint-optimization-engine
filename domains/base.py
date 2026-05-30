# domains/base.py
# Shared interface that every domain must follow.
# Each domain translates its real world problem
# into the same tuple-of-tuples format the solver uses.

class BaseDomain:
    """
    Every domain inherits from this.
    Defines the contract between domains and the solver.
    """

    # Display name shown on screen
    name        = "Base Domain"
    description = "Base domain — override this"

    # Labels for containers and items in this domain
    container_label = "Container"   # e.g. "Machine", "Ward", "Belt"
    item_label      = "Item"        # e.g. "Job", "Patient", "Product"

    # Color mapping — each item type gets a display color
    # Override in subclass with domain-specific colors
    ITEM_COLORS = {}

    # Human readable names for each item type ID
    ITEM_NAMES  = {}

    @classmethod
    def get_scenarios(cls):
        """
        Return a list of preset scenarios for this domain.
        Each scenario is a dict with keys:
            name        : display name
            description : what this scenario represents
            tubes       : list of lists (the puzzle state)
        """
        raise NotImplementedError

    @classmethod
    def describe_container(cls, index, tube):
        """
        Return a human readable description of one container.
        e.g. "Machine 2: running Job A, Job B"
        """
        if not tube:
            return cls.container_label + " " + str(index) + ": empty"
        items = ", ".join(cls.ITEM_NAMES.get(i, str(i)) for i in tube)
        return cls.container_label + " " + str(index) + ": " + items

    @classmethod
    def describe_move(cls, move, state):
        """
        Return a human readable description of a move.
        e.g. "Transfer Job A from Machine 2 to Machine 4"
        """
        from_idx, to_idx = move
        from_tube = state[from_idx]
        if not from_tube:
            return "Invalid move"
        item = cls.ITEM_NAMES.get(from_tube[-1], str(from_tube[-1]))
        return (
            "Move " + item +
            " from " + cls.container_label + " " + str(from_idx) +
            " to "   + cls.container_label + " " + str(to_idx)
        )