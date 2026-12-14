"""
SmartSim web app - the Flask layer over the House and the SimulationEngine.

Run with:  python app.py     then open http://127.0.0.1:5000

This file only translates between HTTP and the core. All behaviour lives in
core/.
"""

from flask import Flask, jsonify, render_template, request

from core.devices.inspector import inspect_device
from core.errors import SmartSimError
from core.house import build_default_house
from core.simulation_engine import SimulationEngine


def create_app(house=None) -> Flask:
    """App factory: each call gets its own house (tests can pass one in)."""
    app = Flask(__name__)
    house = house or build_default_house()
    state = {"house": house, "engine": SimulationEngine(house)}

    def response(fired=None):
        """The new house state, plus the rules that fired (if any)."""
        body = {"state": state["house"].snapshot()}
        if fired is not None:
            body["fired"] = [
                {"rule_id": r.rule_id, "action": r.action, "targets": list(r.targets)}
                for r in fired
            ]
        return jsonify(body)

    def body() -> dict:
        """The JSON request body, or {} if there is none."""
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}

    @app.errorhandler(SmartSimError)
    @app.errorhandler(ValueError)
    def bad_request(exc):
        return jsonify({"error": str(exc), "type": type(exc).__name__}), 400

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/state")
    def get_state():
        return jsonify(state["house"].snapshot())

    @app.get("/devices")
    def get_devices():
        devices = [
            {**device.to_dict(), "inspect": inspect_device(device)}
            for device in state["house"].devices.values()
        ]
        return jsonify({"devices": devices})

    @app.post("/add_rule")
    def add_rule():
        data = body()
        text = data.get("rule")
        if not isinstance(text, str) or not text.strip():
            raise ValueError('"rule" must be a non-empty string')
        rule = state["house"].add_rule(text)
        return jsonify({"rule": rule.to_dict(), "state": state["house"].snapshot()}), 201

    @app.post("/simulate")
    def simulate():
        data = body()
        if "variable" not in data or "value" not in data:
            raise ValueError('"variable" and "value" are required')
        return response(state["engine"].simulate(data["variable"], data["value"]))

    @app.post("/tick")
    def tick():
        data = body()
        return response(state["engine"].tick(data.get("minutes", 1)))

    @app.post("/reset")
    def reset():
        # The old house loses its last reference here, so every old
        # device's __del__ runs (Lab 4).
        state["house"] = build_default_house()
        state["engine"] = SimulationEngine(state["house"])
        return response()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
