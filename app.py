"""
SmartSim web app - the Flask layer over the House and the SimulationEngine.

Run with:  python app.py     then open http://127.0.0.1:5000

This file only translates between HTTP and the core. All behaviour lives in
core/.
"""

import os
import threading

from flask import Flask, jsonify, render_template
from werkzeug.exceptions import HTTPException

from core.devices.inspector import inspect_device
from core.errors import SmartSimError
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

    return app


def error_response(message: str, error_type: str, status: int):
    return jsonify({"error": message, "type": error_type}), status


def register_error_handlers(app: Flask) -> None:
    """Every error leaves the API as JSON: {"error": ..., "type": ...}."""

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
