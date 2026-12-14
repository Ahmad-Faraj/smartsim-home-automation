"""
SmartSim web app - the Flask layer over the House and the SimulationEngine.

Run with:  python app.py     then open http://127.0.0.1:5000

This file only translates between HTTP and the core. All behaviour lives in
core/.
"""

import os
import threading

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from core.devices.inspector import inspect_device
from core.errors import SmartSimError, UnknownRuleError, UnknownTargetError
from core.house import build_default_house
from core.simulation_engine import SimulationEngine


class SmartSimState:
    """Everything one running app owns: a house, its engine and a lock."""

    def __init__(self, house):
        self.house = house
        self.engine = SimulationEngine(house)
        # Flask serves requests on several threads; the House is not
        # thread-safe, so every request takes this lock while it uses it.
        self.lock = threading.RLock()

    def reset(self) -> None:
        """Throw the house away and start again from the default one."""
        self.house = build_default_house()
        self.engine = SimulationEngine(self.house)


def create_app(house=None) -> Flask:
    """App factory: each call gets its own house, with no global state."""
    app = Flask(__name__)
    state = SmartSimState(build_default_house() if house is None else house)
    app.extensions["smartsim"] = state
    register_error_handlers(app)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/state")
    def get_state():
        with state.lock:
            return jsonify(state.house.snapshot())

    @app.get("/devices")
    def get_devices():
        with state.lock:
            devices = [
                {**device.to_dict(), "inspect": inspect_device(device)}
                for device in state.house.devices.values()
            ]
        return jsonify({"devices": devices})

    @app.post("/add_rule")
    def add_rule():
        data = read_json_object()
        text = data.get("rule")
        if not isinstance(text, str) or not text.strip():
            raise ValueError('"rule" must be a non-empty string')
        with state.lock:
            rule = state.house.add_rule(text)
            return jsonify({"rule": rule.to_dict(), "state": state.house.snapshot()}), 201

    @app.delete("/rules/<int:rule_id>")
    def delete_rule(rule_id):
        with state.lock:
            state.house.remove_rule(rule_id)
            return jsonify({"deleted": rule_id, "state": state.house.snapshot()})

    @app.post("/devices/<device_id>/action")
    def device_action(device_id):
        data = read_json_object()
        action = data.get("action")
        if not isinstance(action, str) or not action:
            raise ValueError('"action" must be a non-empty string')
        values = [data["value"]] if "value" in data else []
        with state.lock:
            try:
                device = state.house.get_device(device_id)
            except UnknownTargetError as exc:
                return error_response(str(exc), type(exc).__name__, 404)
            state.house.run_action(device_id, action, *values)
            return jsonify(
                {"device": device.to_dict(), "state": state.house.snapshot()}
            )

    @app.post("/reset")
    def reset():
        with state.lock:
            state.reset()
            return jsonify({"state": state.house.snapshot()})

    @app.post("/simulate")
    def simulate():
        data = read_json_object()
        variable = data.get("variable")
        if not isinstance(variable, str) or not variable:
            raise ValueError('"variable" must be a non-empty string')
        if "value" not in data:
            raise ValueError('"value" is required')
        with state.lock:
            fired = state.engine.simulate(variable, data["value"])
            return jsonify(simulation_response(state, fired))

    @app.post("/tick")
    def tick():
        data = read_json_object(required=False)
        with state.lock:
            fired = state.engine.tick(data.get("minutes", 1))
            return jsonify(simulation_response(state, fired))

    return app


def read_json_object(required: bool = True) -> dict:
    """The request body as a dict. An empty body counts as {} if not required."""
    if not required and not request.get_data():
        return {}
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")
    return data


def simulation_response(state, fired: list) -> dict:
    """What /simulate and /tick return: the rules that fired + the new state."""
    return {
        "fired": [
            {
                "rule_id": result.rule_id,
                "action": result.action,
                "targets": list(result.targets),
            }
            for result in fired
        ],
        "state": state.house.snapshot(),
    }


def error_response(message: str, error_type: str, status: int):
    return jsonify({"error": message, "type": error_type}), status


def register_error_handlers(app: Flask) -> None:
    """Every error leaves the API as JSON: {"error": ..., "type": ...}."""

    @app.errorhandler(UnknownRuleError)
    def rule_not_found(exc):
        return error_response(str(exc), type(exc).__name__, 404)

    @app.errorhandler(SmartSimError)
    @app.errorhandler(ValueError)
    def bad_request(exc):
        return error_response(str(exc), type(exc).__name__, 400)

    @app.errorhandler(HTTPException)
    def http_error(exc):
        return error_response(exc.description, type(exc).__name__, exc.code)

    @app.errorhandler(Exception)
    def unexpected_error(exc):
        app.logger.exception("Unexpected error")  # details stay on the server
        return error_response("Internal server error", "InternalError", 500)


app = create_app()


if __name__ == "__main__":
    debug = os.environ.get("SMARTSIM_DEBUG", "").lower() in ("1", "true", "yes")
    app.run(host="127.0.0.1", port=5000, debug=debug)
