"""POST /reset and POST /devices/<id>/action."""

import pytest

from app import create_app
from core.house import build_default_house

HOT_RULE = "IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)"


@pytest.fixture
def house():
    return build_default_house()  # starts at 08:00


@pytest.fixture
def app(house):
    return create_app(house)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def state(app):
    return app.extensions["smartsim"]


def act(client, device_id, action, **extra):
    return client.post(f"/devices/{device_id}/action", json={"action": action, **extra})


# ---------- POST /reset ----------

def test_reset_returns_the_default_state(house, client):
    house.add_rule(HOT_RULE)
    house.get_device("hallway_light").turn_on()
    house.set_time(15, 30)
    response = client.post("/reset")
    assert response.status_code == 200
    assert response.get_json() == {"state": build_default_house().snapshot()}


def test_reset_replaces_the_house_and_the_engine(house, client, state):
    client.post("/reset")
    assert state.house is not house
    assert state.engine.house is state.house


def test_reset_leaves_the_old_house_alone(house, client, state):
    house.set_time(15, 30)
    client.post("/reset")
    client.post("/tick")
    assert state.house.time_text == "08:01"
    assert house.time_text == "15:30"


def test_rule_ids_start_again_after_a_reset(client):
    client.post("/add_rule", json={"rule": HOT_RULE})
    client.post("/reset")
    response = client.post("/add_rule", json={"rule": HOT_RULE})
    assert response.get_json()["rule"]["id"] == 1


def test_state_endpoints_use_the_new_house_after_a_reset(house, client):
    house.get_device("hallway_light").turn_on()
    client.post("/reset")
    data = client.get("/state").get_json()
    lights = {device["id"]: device for device in data["devices"]}
    assert lights["hallway_light"]["is_on"] is False


def test_reset_rejects_get(client):
    assert client.get("/reset").status_code == 405


# ---------- POST /devices/<id>/action ----------

def test_action_turns_a_light_on(house, client):
    response = act(client, "hallway_light", "turn_on")
    assert response.status_code == 200
    data = response.get_json()
    assert house.get_device("hallway_light").is_on is True
    assert data["device"] == house.get_device("hallway_light").to_dict()
    assert data["device"]["is_on"] is True
    assert data["state"] == house.snapshot()


def test_action_turns_a_light_off(house, client):
    house.get_device("hallway_light").turn_on()
    act(client, "hallway_light", "turn_off")
    assert house.get_device("hallway_light").is_on is False


def test_action_unlocks_the_door(house, client):
    response = act(client, "front_door", "turn_off")
    assert response.get_json()["device"]["is_locked"] is False


def test_action_sets_brightness(house, client):
    response = act(client, "hallway_light", "set_brightness", value=40)
    assert response.get_json()["device"]["brightness"] == 40
    assert house.get_device("hallway_light").is_on is True


def test_action_sets_target_temperature(house, client):
    response = act(client, "AC_livingroom", "set_target_temp", value=25)
    assert response.get_json()["device"]["target_temp"] == 25.0


def test_action_is_logged(house, client):
    act(client, "hallway_light", "turn_on")
    assert house.log[-1]["message"] == "Manual: turn_on(hallway_light)"


def test_action_does_not_move_the_clock_or_run_rules(house, client):
    house.add_rule("IF time == 08:00 THEN turn_on(hallway_light)")
    act(client, "front_door", "turn_off")
    assert house.time_text == "08:00"
    assert house.get_device("hallway_light").is_on is False


def test_action_unknown_device_returns_404(client):
    response = act(client, "ghost", "turn_on")
    assert response.status_code == 404
    assert response.get_json()["type"] == "UnknownTargetError"


def test_action_does_not_accept_a_group(client):
    assert act(client, "all_lights", "turn_on").status_code == 404


@pytest.mark.parametrize("name", ["explode", "trigger_motion", "__init__", "to_dict"])
def test_action_only_allows_registered_actions(client, name):
    response = act(client, "hallway_light", name)
    assert response.status_code == 400
    assert response.get_json()["type"] == "UnknownActionError"


def test_action_wrong_number_of_values_returns_400(client):
    missing = act(client, "hallway_light", "set_brightness")
    extra = act(client, "hallway_light", "turn_on", value=5)
    assert missing.status_code == extra.status_code == 400
    assert missing.get_json()["type"] == extra.get_json()["type"] == "ValidationError"


def test_action_device_that_lacks_the_action_returns_400(client):
    response = act(client, "front_door", "set_brightness", value=50)
    assert response.status_code == 400
    assert response.get_json()["type"] == "ValidationError"


def test_action_out_of_range_value_returns_400_and_changes_nothing(house, client):
    response = act(client, "hallway_light", "set_brightness", value=150)
    assert response.status_code == 400
    assert response.get_json()["type"] == "ActionError"
    assert house.get_device("hallway_light").brightness == 100


@pytest.mark.parametrize("value", ["50", True, None, [1]])
def test_action_value_must_be_a_number(house, client, value):
    response = act(client, "hallway_light", "set_brightness", value=value)
    assert response.status_code == 400
    assert response.get_json()["type"] == "ValueError"
    assert house.get_device("hallway_light").brightness == 100


@pytest.mark.parametrize("body", [{}, {"action": ""}, {"action": 5}, {"action": None}])
def test_action_needs_an_action_name(client, body):
    response = client.post("/devices/hallway_light/action", json=body)
    assert response.status_code == 400
    assert response.get_json()["type"] == "ValueError"


@pytest.mark.parametrize("body", [[], "turn_on"])
def test_action_rejects_a_body_that_is_not_an_object(client, body):
    assert client.post("/devices/hallway_light/action", json=body).status_code == 400


def test_action_rejects_a_missing_body(client):
    assert client.post("/devices/hallway_light/action").status_code == 400


def test_action_rejects_get(client):
    assert client.get("/devices/hallway_light/action").status_code == 405
