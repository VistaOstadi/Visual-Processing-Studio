"""Running a list of operations, in order."""

from core.operations import OPERATIONS, OPERATIONS_BY_ID


def active_ids(state):
    """Ids of every operation that is currently switched on."""
    return [op.id for op in OPERATIONS if op.is_active(state)]


def sync_order(order, state):
    """Keep the order the user applied things in.

    Operations that are still active keep their position, operations that
    were turned off disappear, and new ones are added at the end.
    """
    active = active_ids(state)
    kept = [op_id for op_id in order if op_id in active]
    added = [op_id for op_id in active if op_id not in kept]
    return kept + added


def build_steps(order, state):
    """Hashable description of the pipeline: ((op_id, ((key, value), ...)), ...)"""
    return tuple(
        (op_id, tuple((key, state[key]) for key in OPERATIONS_BY_ID[op_id].keys))
        for op_id in order
    )


def run_pipeline(img, steps):
    """Apply every step, in order."""
    for op_id, items in steps:
        img = OPERATIONS_BY_ID[op_id].apply(img, dict(items))
    return img
