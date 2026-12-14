# Architecture & Concept Mapping

This document explains how SmartSim's internal design maps to core
concepts from Dynamic Programming Languages.

## 1. High-Level Flow

```
Browser (UI)
   │  POST /add_rule  { "rule": "IF temp > 28 THEN turn_on(AC)" }
   ▼
Flask app.py
   │
   ▼
core/language/lexer.py      → tokenizes the rule string
   │
   ▼
core/language/parser.py     → builds an AST (Condition + Action nodes)
   │
   ▼
core/language/interpreter.py → walks the AST (Visitor Pattern) and
                                 executes the matched action on a Device
   │
   ▼
core/devices/*.py            → device state changes (e.g. Light turns on)
   │
   ▼
GET /state → returns JSON → JavaScript updates the DOM colors
```

## 2. Module Breakdown

### `core/devices/` — Object Models & Polymorphism (Lab 6)

- `base_device.py` defines an abstract `Device` class with `turn_on()`,
  `turn_off()`, `get_state()`.
- Subclasses (`Light`, `Thermostat`, `Lock`, `MotionSensor`) override these
  methods — classic polymorphism / dynamic dispatch.
- The interpreter never checks `isinstance()` — it just calls
  `device.turn_on()` and lets Python resolve the right method (duck typing).

### `core/language/` — Interpreter Design (Lab 8 & 9)

- `lexer.py`: converts a raw rule string into tokens (keywords,
  identifiers, numbers, operators).
- `ast_nodes.py`: defines node types — `Condition`, `BinOp`, `Action`,
  `FunctionCall`.
- `parser.py`: recursive descent parser building the AST from tokens.
- `interpreter.py`: a `NodeVisitor` that walks the AST using
  `getattr(self, f'visit_{type(node).__name__}')` — runtime
  introspection in action (Lab 6 concept reused here).

### `core/registry.py` — First-Class Functions & Decorators (Lab 5)

- Devices and actions register themselves via decorators:
  `@register_device("light")`, `@register_action("turn_on")`.
- This builds a dispatch table at import time instead of long
  `if/elif` chains.

### `core/scheduler.py` — Closures (Lab 5)

- Implements time-based rules (e.g. "every evening at sunset") using
  closures that remember the last-triggered time without global state.

### `core/memory_demo.py` — Memory Management (Lab 4)

- Demonstrates `id()`, shallow vs deep copy when duplicating a room's
  device configuration — showing how aliasing can cause unintended
  shared state.

### `core/dynamic_factory.py` — Metaprogramming (Lab 7)

- Uses `type(name, bases, dict)` to create new device types at runtime
  from a JSON config file, without modifying existing source code.

## 3. Why No External Parsing Library?

The rule parser is built entirely from scratch (lexer + recursive
descent parser) to demonstrate understanding of interpreter design,
rather than relying on `eval()` or third-party libraries like `lark`
or `ply`.

## 4. Design Decisions

- **Flask over Tkinter**: chosen for simpler, more visual UI using
  HTML/CSS instead of a desktop canvas API.
- **Polling over WebSockets**: the frontend polls `/state` every
  second for simplicity; a production version would use WebSockets
  for real-time push updates.
