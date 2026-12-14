# HTTP API

All endpoints live in `app.py`. Requests and responses are JSON. The Flask
layer only translates between HTTP and `core/`; no behaviour lives in it.

Every request takes the app's lock, so the single `House` is never touched by
two requests at once.

## Errors

Every error leaves the API as JSON:

```json
{ "error": "Unknown variable 'humidity'", "type": "UnknownVariableError" }
```

| Status | When |
|---|---|
| 400 | A rule or a value is invalid (`SmartSimError` subclasses, `ValueError`, a body that is not a JSON object) |
| 404 | Unknown URL, unknown rule id, unknown device id |
| 405 | Wrong HTTP method for the URL |
| 500 | Unexpected bug. The message is always `"Internal server error"`; details stay in the server log |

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

It never runs rules and never changes anything.

### `GET /devices`
Every device with its introspection data (`inspect`: type, `id()`, MRO, public
attributes, state).

## Changing the house

`/simulate`, `/tick`, `/add_rule`, `/reset`, `/devices/<id>/action` and
`DELETE /rules/<id>` all return the new `state` (same shape as `GET /state`),
so the page does not need a second request.

### `POST /add_rule`
```json
{ "rule": "IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)" }
```
Returns **201** `{ "rule": { "id": 1, "text": "..." }, "state": {...} }`.
The rule is parsed and validated first; if it is invalid nothing is stored and
the answer is 400. A new rule does not run until the next `/simulate` or
`/tick`. Rules fire when their condition changes from false to true.

### `DELETE /rules/<id>`
Returns `{ "deleted": 1, "state": {...} }`. An unknown id gives 404.
Ids are never reused.

### `POST /simulate`
Sets one environment variable, then runs the rules.

```json
{ "variable": "temperature_livingroom", "value": 31 }
```
| Variable type | `value` |
|---|---|
| `time` | a string `"HH:MM"`, for example `"22:00"` |
| on/off variables (`door_open`, `motion_detected`) | `true` or `false` |
| numeric variables | a finite number (no strings, no booleans) |

Returns `{ "fired": [{ "rule_id": 1, "action": "turn_on", "targets": ["AC_livingroom"] }], "state": {...} }`.
A bad value or an unknown variable gives 400 and changes nothing.

### `POST /tick`
Moves the clock forward and runs the rules after **every minute**, so a rule
such as `time == 22:00` is never skipped.

```json
{ "minutes": 30 }
```
`minutes` is optional (default 1) and must be a whole number from 1 to 1440.
The body may be empty. The clock wraps after 23:59. The answer has the same
shape as `/simulate`.

### `POST /devices/<id>/action`
Runs one registered action on one device by hand (the UI buttons).

```json
{ "action": "set_brightness", "value": 40 }
```
`value` is left out for actions that take none (`turn_on`, `turn_off`).
Only the registered actions can be called (`turn_on`, `turn_off`,
`set_brightness`, `set_target_temp`), the same whitelist the rules use.
Groups such as `all_lights` are not accepted here.

Returns `{ "device": {...}, "state": {...} }`.
It does not move the clock and does not run the rules.

| Problem | Status | `type` |
|---|---|---|
| Unknown device | 404 | `UnknownTargetError` |
| Action not registered | 400 | `UnknownActionError` |
| Wrong number of values, or the device lacks that action | 400 | `ValidationError` |
| Value is not a finite number | 400 | `ValueError` |
| The device refuses the value (brightness 150) | 400 | `ActionError` |

### `POST /reset`
Throws the current house away and starts again from the default house: devices
back to their start state, time 08:00, no rules, empty log, rule ids from 1.
Returns `{ "state": {...} }`.
