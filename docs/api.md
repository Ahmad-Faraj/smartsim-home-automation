# HTTP API

All endpoints live in `app.py`. Requests and responses are JSON. The Flask
layer only translates between HTTP and `core/`.

## Errors

An invalid rule or value gives **400**:

```json
{ "error": "Unknown variable 'humidity'", "type": "UnknownVariableError" }
```

## Reading state

### `GET /`
The HTML page.

### `GET /state`
The whole house, as returned by `House.snapshot()`:

```json
{
  "time": "08:00",
  "devices": [{ "id": "hallway_light", "name": "Hallway Light", "room": "hallway",
                "type": "Light", "is_on": false, "brightness": 100 }],
  "groups": { "all_lights": ["light_livingroom", "hallway_light"] },
  "variables": { "time": 480, "temperature_livingroom": 22.0, "motion_detected": false, "door_open": false },
  "rules": [{ "id": 1, "text": "IF door_open THEN turn_on(hallway_light)" }],
  "log": [{ "time": "08:00", "message": "Rule 1 added: ..." }]
}
```

### `GET /devices`
Every device with its introspection data (`inspect`: type, `id()`, MRO, public
attributes, state). The UI's Inspector panel shows it.

## Changing the house

Each of these returns the new `state` (same shape as `GET /state`).

### `POST /add_rule`
```json
{ "rule": "IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)" }
```
Returns **201** `{ "rule": { "id": 1, "text": "..." }, "state": {...} }`.
The rule is parsed and validated first; if it is invalid nothing is stored.
It runs on the next `/simulate` or `/tick`.

### `POST /simulate`
Sets one environment variable, then runs the rules.

```json
{ "variable": "temperature_livingroom", "value": 31 }
```
`time` takes `"HH:MM"`, on/off variables take `true`/`false`, the rest take a number.
Returns `{ "fired": [{ "rule_id": 1, "action": "turn_on", "targets": ["AC_livingroom"] }], "state": {...} }`.

### `POST /tick`
```json
{ "minutes": 30 }
```
Moves the clock forward one minute at a time (default 1, at most 1440) and runs
the rules after every minute, so `time == 22:00` is never skipped. Same answer
shape as `/simulate`.

### `POST /reset`
Starts again from the default house. The old house loses its last reference,
so each old device's `__del__` runs and prints `Device ... destroyed` in the
server console (Lab 4). Returns `{ "state": {...} }`.
