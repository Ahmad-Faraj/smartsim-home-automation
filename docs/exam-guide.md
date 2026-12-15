# Exam guide

Everything the team needs in one place: set up, check it works, demo it, study it.
The TA said the exam covers **sections 1 to 7** and focuses on three things:
**reading `dis` output**, **the destructor (`__del__`)**, and
**"how would you change this code to use a dispatch table"**.

## Your part (Group 11)

The TA's exam focus is three topics: **`dis`**, **the destructor (`__del__`)** and **dispatch tables**.
They are split into 8 parts, one per person, in Arabic alphabetical order: three on `dis`, three on the destructor and memory, and two on dispatch tables.
Know your part well enough to explain any line, run its command and answer its question.
Also read sections 4.1–4.3 so you can follow the other parts of your topic.

| Who | Part | Code | Run | Be ready for |
|---|---|---|---|---|
| **Ahmed Faraj** | Dispatch 1: the lexer table | `SYMBOLS`, `HALF_OPERATORS` and `_read_symbol()` in `core/language/lexer.py` | `python -m pytest tests/test_lexer.py -q` | Change this if/elif chain into a dispatch table. Why try 2 characters before 1? |
| **Ahmed Abdallah** | dis 1: reading the output | `dis.dis(Light.turn_on)` in `core/bytecode_demo.py`; `core/devices/light.py` | `python -m core.bytecode_demo` | Explain this dis output line by line: the columns, `LOAD_CONST`/`LOAD_FAST`/`STORE_ATTR`, `COMPARE_OP`, the jump and `>>`. |
| **Ahmed Essam** | dis 2: the code object | `analyze()` in `core/bytecode_demo.py` (`dis.Bytecode`, `__code__`) | `python -m core.bytecode_demo` | What are `co_consts`, `co_varnames`, `co_names`, `co_stacksize`, `co_code`, and how does the arg index use them? |
| **Basem Esam** | Dispatch 2: tables of functions | `COMPARISONS` and `NodeVisitor.visit` in `core/language/interpreter.py`; `_actions` / `register_action` in `core/registry.py`; `SOURCE_WRITERS` in `ast_nodes.py` | `python -m pytest tests/test_interpreter.py -q` | How does `COMPARISONS[op](left, right)` work? How does `visit` find `visit_Condition`? |
| **Khaled Ghoneim** | Destructor 1: `__del__` and refcount | `__del__` in `core/devices/base_device.py`; `destructor()` in `core/memory_demo.py` | `python -m core.memory_demo` | When does `__del__` run? Why does `del light` print nothing while `other` still points to it? |
| **Omar Ali** | Destructor 3: references and copies | `references()`, `identity_vs_equality()`, `aliasing()`, `copying_rooms()`, `pass_by_object_reference()` in `core/memory_demo.py` | `python -m core.memory_demo` | `is` vs `==`? What does aliasing do? `copy` vs `deepcopy`? What is pass-by-object-reference? |
| **Mohamed Haggag** | Destructor 2: gc, cycles and Reset | `garbage_collector()`, `circular_references()` in `core/memory_demo.py`; `reset()` in `app.py` | `python -m core.memory_demo`, then press Reset in the app | Why can't a cycle be freed by refcount? What does `gc.collect()` do? Why do devices print "destroyed" on Reset? |
| **Mostafa Mohamed** | dis 3: closures and versions | `dis.dis(register_device)` in `core/bytecode_demo.py`; `core/registry.py` | `python -m core.bytecode_demo` | What are `MAKE_CELL`, `LOAD_CLOSURE`, `LOAD_DEREF` vs `LOAD_FAST` vs `LOAD_GLOBAL`? Why does the output differ on 3.12 and 3.13? |

Backup: each topic group covers for each other.
- `dis`: Ahmed Abdallah, Ahmed Essam, Mostafa.
- Destructor: Khaled, Omar, Mohamed.
- Dispatch tables: Ahmed Faraj, Basem.

The web app and UI are not part of the course. Use them only to show your topic working (section 3).

## 1. Set up (once)

```bash
git clone https://github.com/Ahmad-Faraj/smartsim-home-automation.git
cd smartsim-home-automation
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Already cloned? `git pull` to get the latest.

## 2. Check everything works (run before the exam)

```bash
python -m pytest -q                 # expect: 426 passed
python -m core.bytecode_demo        # Section 2
python -m core.memory_demo          # Lab 4
python -m core.scheduler            # Lab 5
python -m core.devices.smart_plug   # Lab 6
python -m core.dynamic_factory      # Lab 7
python app.py                       # then open http://127.0.0.1:5000
```

Checked on a fresh clone with Python 3.12 and 3.13.

## 3. The live demo (about 3 minutes)

Run `python app.py` and keep its terminal visible.

1. **Rule.** Open Rules in the sidebar and add `IF door_open THEN turn_on(hallway_light)`.
   Open the new Interpreter entry: these are the **tokens** (lexer) and the **AST** (parser).
2. **Fire it.** Click the front door on the plan and switch on **Door open**.
   The hallway light glows. The entry shows each `visit_...` call (the interpreter).
3. **Time.** Add `IF time == 22:00 THEN turn_off(all_lights)`, type `21:45` in the clock and press `+30 min`.
   The lights go off at 22:00 and the rooms turn dark.
4. **Command.** Type `set_brightness(hallway_light, 40)` in the Interpreter box and press Run.
5. **Error.** Add `IF door_open THEN fly(hallway_light)`. The red bar shows the error, and nothing is saved.
6. **Introspection.** Click a device and open **Python object**: its `type`, `__mro__` and attributes.
7. **Destructor.** Press **Reset**. The terminal prints `Device ... destroyed` for every old device.

## 4. Study plan

Everyone learns topics 1–3. Your own part is in the table at the top.

| # | Topic | Open | Run |
|---|---|---|---|
| 1 | `dis` (Section 2) | `core/bytecode_demo.py` | `python -m core.bytecode_demo` |
| 2 | `__del__`, memory (Lab 4) | `core/devices/base_device.py`, `core/memory_demo.py`, `reset()` in `app.py` | `python -m core.memory_demo` |
| 3 | Dispatch tables (Lab 5) | `SYMBOLS` in `core/language/lexer.py`, `COMPARISONS` in `core/language/interpreter.py` | |
| 4 | Closures, decorators (Lab 5) | `core/scheduler.py`, `core/registry.py` | `python -m core.scheduler` |
| 5 | ABC vs Protocol (Section 3) | `core/devices/base_device.py`, `core/protocols.py` | |
| 6 | Inheritance, MRO, introspection (Lab 6) | `core/devices/smart_plug.py`, `core/devices/inspector.py` | `python -m core.devices.smart_plug` |
| 7 | `type()`, `exec`, monkey-patching (Lab 7) | `core/dynamic_factory.py` | `python -m core.dynamic_factory` |
| 8 | Lexer → parser → AST → visitor (Labs 8–9) | `core/language/` | the live demo above |

### 4.1 Reading `dis`

`dis.dis(Light.turn_on)` on Python 3.12:

```python
def turn_on(self):              # line 12
    self.is_on = True           # line 13
    if self.brightness == 0:    # line 14
        self.brightness = 100   # line 15
```

```
 12           0 RESUME                   0

 13           2 LOAD_CONST               1 (True)
              4 LOAD_FAST                0 (self)
              6 STORE_ATTR               0 (is_on)

 14          16 LOAD_FAST                0 (self)
             18 LOAD_ATTR                2 (brightness)
             38 LOAD_CONST               2 (0)
             40 COMPARE_OP              40 (==)
             44 POP_JUMP_IF_FALSE        8 (to 62)

 15          46 LOAD_CONST               3 (100)
             48 LOAD_FAST                0 (self)
             50 STORE_ATTR               1 (brightness)
             60 RETURN_CONST             0 (None)

 14     >>   62 RETURN_CONST             0 (None)
```

- **Columns:** the source line, the byte offset, the opcode name, the arg (an index), and `(value)`, which is what that index means.
- **Arg indexes** point into the code object: `co_consts = (None, True, 0, 100)`,
  `co_varnames = ('self',)`, `co_names = ('is_on', 'brightness')`. `co_stacksize = 2`.
- **A stack machine:** LOAD pushes, STORE pops, and COMPARE_OP pops two values and pushes a bool.
  `>>` marks a jump target.
- **Offset gaps** (6 → 16) are hidden inline caches, new in 3.11. `RESUME` is a no-op start marker.
- **No `return`** still gives `RETURN_CONST None` (`LOAD_CONST None` + `RETURN_VALUE` before 3.12).
- **Variable kinds:** `LOAD_FAST` is a local, `LOAD_GLOBAL` a module name, and `LOAD_DEREF` a closure cell.
  See `register_device` in the same demo (`MAKE_CELL`, `LOAD_CLOSURE`, `MAKE_FUNCTION (closure)`).
- **Python 3.13+** hides the offsets and shows jumps as `L1:`. To see them, call
  `dis.dis(f, show_offsets=True)`. Opcode names change between versions, so say which version you ran.

Say it in one breath: *"Line 13 pushes True and self, then STORE_ATTR sets is_on.
Line 14 loads self.brightness and 0 and compares them. If the result is false it jumps to 62 and returns None.
Otherwise line 15 stores 100 in brightness and returns None."*

### 4.2 The destructor

```python
def __del__(self):  # core/devices/base_device.py
    try:
        print(f"Device {self.device_id} destroyed", flush=True)
    except Exception:  # print may already be gone at interpreter exit
        pass
```

- `del x` removes a **name**. The object is freed, and `__del__` runs, when its **refcount reaches 0**.
  In `memory_demo`, `other = light; del light` prints nothing. Only `del other` destroys it.
- `sys.getrefcount(x)` shows one extra, because the call's own argument is a reference.
- **Cycles** (`a.peer = b; b.peer = a`) never reach 0 by themselves. `gc.collect()` frees them.
- `__del__` is not guaranteed to run at interpreter exit, which is why ours uses try/except.
- **In the app:** Reset replaces `state["house"]`. The old devices lose their last reference and print "destroyed".
  `reset()` keeps only the device *names*, so it holds no references.
- Related Lab 4 ideas: `is` (identity, `id()`) vs `==` (value); aliasing; `copy.copy` (shallow) vs `copy.deepcopy`;
  pass-by-object-reference.

### 4.3 Dispatch tables

The lexer used to have one `elif` per symbol:

```python
elif char == ">":
    self._advance()
    if self._peek() == "=":
        self._advance()
        tokens.append(Token(TokenType.GTE, ">=", start))
    else:
        tokens.append(Token(TokenType.GT, ">", start))
elif char == "<":
    ...  # same again for <, =, !, (, ), ,
```

Now it uses one table and one lookup:

```python
SYMBOLS = {">=": TokenType.GTE, "<=": TokenType.LTE, "==": TokenType.EQ, "!=": TokenType.NEQ,
           ">": TokenType.GT, "<": TokenType.LT, "(": TokenType.LPAREN, ")": TokenType.RPAREN,
           ",": TokenType.COMMA}

def _read_symbol(self):
    start = self.pos
    for size in (2, 1):                      # longest match first
        text = self.text[start:start + size]
        token_type = SYMBOLS.get(text)
        if token_type is not None:
            self.pos += size
            return Token(token_type, text, start)
    char = self._peek()
    raise LexerError(HALF_OPERATORS.get(char, f"Unexpected character {char!r}"), start)
```

**Recipe for any if/elif chain:**
1. Find the value that each branch tests.
2. Make that value the key.
3. Make what the branch does the value (data, or a function).
4. Call `table.get(key)`, and use the old `else` as the fallback.

**Why it is better:**
- A new case is one line of data.
- The lookup takes O(1) time instead of testing each branch in turn.
- The table can be tested and inspected.

**Other tables in the project:**
- `COMPARISONS = {">": operator.gt, ...}`, called as `COMPARISONS[op](left, right)`. This works because functions are first-class objects.
- `SOURCE_WRITERS` in `ast_nodes.py`.
- The device registry (`@register_device("light")` fills a dict).
- `NodeVisitor.visit` (`getattr(self, "visit_" + name)`).
- `DEVICE_VIEWS` and `MARKERS` in `static/js/main.js`.

### 4.4 Topics 4–8 in one line each

- **Closures:** `every(minutes)` returns `is_due`, which keeps `last_run` after `every` returns. It needs `nonlocal` because it reassigns `last_run`.
- **Decorators:** a decorator takes a function and returns a wrapper. `@wraps` keeps `__name__` and `__doc__`.
  `register_device(kind)` is a decorator factory: one more outer function that holds the argument.
- **ABC vs Protocol:** an ABC is nominal (a class must inherit it, and a missing abstract method fails at instantiation).
  A Protocol is structural (any class with the right methods fits, and the type checker does the check).
- **MRO:** the MRO of `SmartPlug(EnergyMeter, Device)` is `SmartPlug → EnergyMeter → Device → ABC → object` (C3).
  `super()` follows the MRO. The inspector uses `type()`, `dir()`, `hasattr()` and `__mro__`, not if/elif on types.
- **Metaprogramming:** `type(name, (Device,), {...})` builds a class at runtime. `types.MethodType` patches one
  instance, and `Light.turn_on = fn` patches the whole class. `eval` returns the value of an expression;
  `exec` runs statements and returns None. `@time_it` wraps a call with `time.perf_counter`.
- **Pipeline:** text → `Lexer` (tokens) → `Parser` (recursive descent, AST) → `Validator` (names exist)
  → `Interpreter` (a NodeVisitor that calls `visit_<NodeName>`). The rules never use `eval`.

## 5. Likely questions

| Question | Short answer |
|---|---|
| What does `LOAD_FAST 0 (self)` do? | It pushes local number 0 (`co_varnames[0]`, which is `self`) onto the stack. |
| Why are the offsets 0, 2, 4, 16? | Each instruction is 2 bytes. Since 3.11, some opcodes have hidden caches after them. |
| Why `RETURN_CONST None` with no `return`? | Every function returns something, and the default is None. |
| When does `__del__` run? | When the refcount reaches 0, not on `del`. For cycles, when the gc collects them. It is not guaranteed at exit. |
| Where does it run in your app? | On Reset: the old house loses its last reference. |
| How do you turn this into a dispatch table? | The tested value becomes the key and the branch becomes the value. Call `.get(key, default)`. Show `SYMBOLS`. |
| Why `nonlocal` and not `global`? | The variable lives in the enclosing function. Without `nonlocal`, assigning to it creates a new local. |
| What if you forget `@wraps`? | The function reports the wrapper's name and docstring, which breaks introspection and debugging. |
| `is` or `==`? | `is` checks for the same object; `==` checks for the same value. Use `is` only for None and singletons. |
| Why not `eval` the rules? | It would be unsafe, because any Python could run. Our own parser accepts only our grammar and gives clear errors. |

## 6. More

- [architecture.md](architecture.md): how the pieces fit
- [grammar.md](grammar.md): the rule grammar
- [interpreter.md](interpreter.md): how rules run
- [api.md](api.md): the HTTP endpoints
