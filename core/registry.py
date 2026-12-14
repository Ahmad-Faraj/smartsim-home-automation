"""
Plugin-style registries — Lab 5 concepts: first-class functions, closures
and decorators.

Devices and actions register THEMSELVES with a decorator, which builds a
dispatch table at import time instead of a long if/elif chain:

    @register_device("light")
    class Light(Device): ...

    @register_action("turn_on")
    def turn_on(devices): ...

Each decorator is a *decorator factory*: register_device("light") returns a
closure that remembers the name "light" and registers whatever class it is
applied to.

Actions are a WHITELIST. A rule can only call what is registered here, so
it can never reach trigger_motion(), __init__() or any other method by name.
"""

from core.errors import ActionError, UnknownActionError

_device_types: dict = {}
_actions: dict = {}


# ---------- decorators ----------

def register_device(kind: str):
    """Decorator factory: register a Device subclass under `kind`."""

    def decorator(cls):
        if kind in _device_types:
            raise ValueError(f"Device kind {kind!r} is already registered")
        _device_types[kind] = cls
        return cls

    return decorator


def register_action(name: str, requires: str = None):
    """Decorator factory: register a function as the rule action `name`.

    Action signature: action(devices, *values)
      devices - list of target devices (already resolved by the House)
      values  - the remaining arguments of the call, already evaluated

    `requires` names the method every target device must have. The Validator
    checks it when a rule is added.
    """

    def decorator(func):
        if name in _actions:
            raise ValueError(f"Action {name!r} is already registered")
        func.requires = requires
        _actions[name] = func
        return func

    return decorator


# ---------- lookups ----------

def get_device_class(kind: str):
    try:
        return _device_types[kind]
    except KeyError:
        raise ValueError(f"Unknown device kind {kind!r}") from None


def get_device_kind(cls):
    """Reverse lookup: the kind a class was registered under, or None."""
    for kind, registered in _device_types.items():
        if registered is cls:
            return kind
    return None


def get_action(name: str):
    try:
        return _actions[name]
    except KeyError:
        raise UnknownActionError(f"Unknown action {name!r}") from None


def registered_devices() -> dict:
    """A copy of the {kind: class} table."""
    return dict(_device_types)


def registered_actions() -> dict:
    """A copy of the {name: function} table."""
    return dict(_actions)


def unregister_device(kind: str) -> None:
    del _device_types[kind]


def unregister_action(name: str) -> None:
    del _actions[name]


# ---------- built-in actions ----------

def _call_on_each(devices, method_name: str, *args) -> None:
    """Call `method_name(*args)` on every device (duck typing, no isinstance)."""
    for device in devices:
        method = getattr(device, method_name, None)
        if method is None:
            name = getattr(device, "device_id", device)
            raise ActionError(f"Device {name!r} does not support {method_name!r}")
        try:
            method(*args)
        except ValueError as exc:
            name = getattr(device, "device_id", device)
            raise ActionError(f"{name}: {exc}") from exc


@register_action("turn_on", requires="turn_on")
def turn_on(devices):
    _call_on_each(devices, "turn_on")


@register_action("turn_off", requires="turn_off")
def turn_off(devices):
    _call_on_each(devices, "turn_off")


@register_action("set_brightness", requires="set_brightness")
def set_brightness(devices, value):
    _call_on_each(devices, "set_brightness", int(value))


@register_action("set_target_temp", requires="set_target_temp")
def set_target_temp(devices, value):
    _call_on_each(devices, "set_target_temp", float(value))
