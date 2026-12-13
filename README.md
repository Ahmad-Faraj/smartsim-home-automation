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
\`\`\`bash
git clone https://github.com/<your-username>/smartsim-home-automation.git
cd smartsim-home-automation
pip install -r requirements.txt
\`\`\`

### Run the app
\`\`\`bash
python app.py
\`\`\`

Then open your browser at `http://localhost:5000`

## 📖 Example Rules

\`\`\`
IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)
IF motion_detected AND door_open THEN turn_on(hallway_light)
IF time == 22:00 THEN turn_off(all_lights)
\`\`\`

## 🧠 Concepts Demonstrated

| Concept | Where |
|---|---|
| Memory management (references, mutability, copy strategies) | `core/memory_demo.py` |
| First-class functions, closures, decorators | `core/registry.py`, `core/scheduler.py` |
| Object models, polymorphism, dynamic dispatch, MRO | `core/devices/` |
| Metaprogramming (`type()`, dynamic class creation) | `core/dynamic_factory.py` |
| Interpreter design (lexer, parser, recursive descent) | `core/language/` |
| Visitor pattern & runtime evaluation | `core/language/interpreter.py` |

## 📸 Screenshots

_(ضيف سكرين شوت من الواجهة هنا بعد ما تخلص)_

## 📄 License

MIT License — feel free to use this for learning purposes.

## 👤 Author

<Your Name> — built as a practical exam project for Dynamic Programming
Languages course.