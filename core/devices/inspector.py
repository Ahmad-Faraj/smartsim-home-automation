"""
Runtime introspection utility — Lab 6 concept: type(), dir(), hasattr(),
and __mro__, used instead of per-type if/elif checks.
"""


def inspect_device(device) -> dict:
    """
    Return a dict of runtime information about any Device instance,
    using Python's introspection tools.
    """
    public_attrs = [a for a in dir(device) if not a.startswith("_")]
    return {
        "type": type(device).__name__,
        "id": id(device),
        "is_device": hasattr(device, "get_state"),
        "mro": [cls.__name__ for cls in type(device).__mro__],
        "public_attributes": public_attrs,
        "state": device.get_state(),
    }
