# 🏠 SmartSim — Smart Home Automation Simulator

A browser-based simulator for smart home automation, featuring a **custom
rule-parsing engine** that interprets human-readable automation rules like:

    IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)
    IF time == 22:00 THEN turn_off(all_lights)

Built from scratch in Python (no external rule-engine libraries), this
project demonstrates core concepts of dynamic programming languages:
memory management, first-class functions, object models, metaprogramming,
and interpreter design.

## ✨ Features

- 🖥️ Interactive browser UI showing a live floor plan with devices
- 📝 Write automation rules in a simple IF/THEN syntax
- ⚙️ Custom Lexer → Parser → AST → Interpreter pipeline (no `eval()`)
- 🧩 Polymorphic device model (Light, Thermostat, Lock, Sensor)
- 🔌 Plugin-style device/action registration via decorators
- 🔍 Device inspector panel (runtime introspection)
- 🧠 Memory model demo (shallow vs deep copy of device states)

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **Frontend:** HTML, CSS, vanilla JavaScript (no frameworks)
- **Core Engine:** Pure Python (custom-built interpreter, no external
  parsing libraries)

## 📂 Project Structure

See [`docs/architecture.md`](docs/architecture.md) for a full breakdown
of how each module maps to interpreter-design and OOP concepts.

## 🚀 Getting Started

### Prerequisites
- Python 3.9+

### Installation
```bash
git clone https://github.com/Basem3sam/smartsim-home-automation.git
cd smartsim-home-automation
pip install -r requirements.txt
```

### Run the app
```bash
python app.py
```

Then open your browser at `http://localhost:5000`

## 📖 Example Rules

```
IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)
IF motion_detected AND door_open THEN turn_on(hallway_light)
IF time == 22:00 THEN turn_off(all_lights)
```

## 🧠 Concepts Demonstrated

Each course section has a file you can open and run on its own
(`python -m <module>`). Tested on Python 3.12: `dis` output differs
between Python versions.

| Section | Concept | Where | Run |
|---|---|---|---|
| 2 | Bytecode, `dis`, `__code__` | `core/bytecode_demo.py` | `python -m core.bytecode_demo` |
| 3 | Abstract class vs Protocol | `core/devices/base_device.py` (ABC), `core/protocols.py` (Protocol) | |
| 4 | References, copies, `gc`, destructor `__del__` | `core/memory_demo.py`, `Device.__del__` | `python -m core.memory_demo` |
| 5 | Dispatch tables, closures, decorators | `core/registry.py`, `core/scheduler.py`, `COMPARISONS` in `interpreter.py` | `python -m core.scheduler` |
| 6 | Inheritance, MRO, polymorphism, introspection | `core/devices/`, `smart_plug.py`, `inspector.py` | `python -m core.devices.smart_plug` |
| 7 | `exec`, `@time_it`, `type()`, monkey-patching | `core/dynamic_factory.py` | `python -m core.dynamic_factory` |
| 8–9 | Lexer, recursive descent parser, AST, visitor | `core/language/` | |

## 📸 Screenshots

_(Placeholder)_

## 📄 License

[`MIT License`](LICENCE) — feel free to use this for learning purposes.

## 👤 Author

Basem Esam — built as a practical exam project for Dynamic Programming
Languages course.
