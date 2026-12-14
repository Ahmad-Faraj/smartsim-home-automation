"use strict";

/* SmartSim front end: shows the house and sends rules, values and clock ticks.
   Plain JavaScript, no frameworks. All text from the server is put on the page
   with textContent, never parsed as HTML, because rules and log lines are
   written by the user. */

const ROOM_NAMES = { livingroom: "Living room" };

/* One view function per device type: it turns a device from /state into what
   the card shows. A new device type only needs a new entry here. tone is
   "on" (active), "alert" (needs attention) or "idle". */
const DEVICE_VIEWS = {
  Light(device) {
    return {
      tone: device.is_on ? "on" : "idle",
      state: device.is_on ? "On" : "Off",
      detail: `Brightness ${device.brightness}%`,
      level: device.is_on ? device.brightness : 0,
    };
  },
  Thermostat(device) {
    return {
      tone: device.is_on ? "on" : "idle",
      state: device.is_on ? "On" : "Off",
      detail: `Now ${device.current_temp}\u00B0C, target ${device.target_temp}\u00B0C`,
    };
  },
  Lock(device) {
    return {
      tone: device.is_locked ? "idle" : "alert",
      state: device.is_locked ? "Locked" : "Unlocked",
      detail: "",
    };
  },
  MotionSensor(device) {
    return {
      tone: device.motion_detected ? "alert" : "idle",
      state: device.motion_detected ? "Motion detected" : "No motion",
      detail: device.active ? "Sensor on" : "Sensor off",
    };
  },
};

/* ---------- small helpers ---------- */

function byId(id) {
  return document.getElementById(id);
}

/* el("p", { className: "x", text: "hi", attrs: { id: "y" } }, child, child) */
function el(tag, options, ...children) {
  const node = document.createElement(tag);
  const { className, text, attrs } = options || {};
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  if (attrs) {
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  }
  for (const child of children) {
    if (child) node.appendChild(child);
  }
  return node;
}

function roomLabel(room) {
  if (ROOM_NAMES[room]) return ROOM_NAMES[room];
  const words = String(room).replace(/_/g, " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

/* ---------- talking to the server ---------- */

/* Resolves with the parsed JSON, or throws an Error whose message is the
   "error" text sent by the API (see docs/api.md). */
async function api(method, path, body) {
  const init = { method, headers: {} };
  if (body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(path, init);
  } catch (error) {
    throw new Error("Cannot reach the SmartSim server. Check that it is still running.");
  }

  let data = null;
  try {
    data = await response.json();
  } catch (error) {
    data = null; // the body was not JSON
  }

  if (!response.ok) {
    throw new Error(data && data.error ? data.error : `Request failed (${response.status})`);
  }
  return data;
}

function showError(message) {
  const bar = byId("app-error");
  bar.textContent = message;
  bar.hidden = false;
}

function clearError() {
  const bar = byId("app-error");
  bar.textContent = "";
  bar.hidden = true;
}

/* ---------- drawing the page ---------- */

function renderClock(state) {
  byId("clock").textContent = state.time;
}

function deviceCard(device) {
  const makeView = DEVICE_VIEWS[device.type];
  const view = makeView
    ? makeView(device)
    : { tone: "idle", state: device.type, detail: "" };

  const card = el(
    "article",
    { className: "device", attrs: { "data-device-id": device.id, "data-tone": view.tone, tabindex: "0" } },
    el("h4", { text: device.name }),
    el("p", { className: "device-state", text: view.state }),
  );
  if (view.detail) card.appendChild(el("p", { className: "device-detail", text: view.detail }));
  if (view.level !== undefined) {
    const fill = el("span");
    fill.style.width = `${Math.max(0, Math.min(100, view.level))}%`;
    card.appendChild(el("div", { className: "level", attrs: { "aria-hidden": "true" } }, fill));
  }
  return card;
}

function renderFloorPlan(state) {
  // Rooms come from the devices, in the order they first appear.
  const rooms = new Map();
  for (const device of state.devices) {
    if (!rooms.has(device.room)) rooms.set(device.room, []);
    rooms.get(device.room).push(device);
  }

  const nodes = [];
  for (const [room, devices] of rooms) {
    const section = el("section", { className: "room", attrs: { "data-room": room } },
      el("h3", { text: roomLabel(room) }));
    for (const device of devices) section.appendChild(deviceCard(device));
    nodes.push(section);
  }
  if (nodes.length === 0) nodes.push(el("p", { className: "empty", text: "This house has no devices." }));
  byId("floor-plan").replaceChildren(...nodes);
}

function formatVariable(name, value, state) {
  if (name === "time") return state.time; // the API stores minutes, show HH:MM
  if (typeof value === "boolean") return value ? "yes" : "no";
  return String(value);
}

function renderEnvironment(state) {
  const rows = Object.entries(state.variables).map(([name, value]) =>
    el("div", { className: "env-row" },
      el("dt", {}, el("code", { text: name })),
      el("dd", { text: formatVariable(name, value, state) }),
    ),
  );
  byId("env-list").replaceChildren(...rows);
}

function renderRules(state) {
  const items = state.rules.map((rule) =>
    el("li", { className: "rule", attrs: { "data-rule-id": rule.id } },
      el("span", { className: "rule-id", text: `#${rule.id}` }),
      el("code", { text: rule.text }),
    ),
  );
  if (items.length === 0) items.push(el("li", { className: "empty", text: "No rules yet." }));
  byId("rules-list").replaceChildren(...items);
}

function renderLog(state) {
  // The server sends the oldest entry first; show the newest on top.
  const items = [...state.log].reverse().map((entry) =>
    el("li", { className: "log-entry" },
      el("span", { className: "log-time", text: entry.time }),
      el("span", { className: "log-message", text: entry.message }),
    ),
  );
  if (items.length === 0) items.push(el("li", { className: "empty", text: "Nothing has happened yet." }));
  byId("log-list").replaceChildren(...items);
}

function renderVariableChoices(state) {
  const select = byId("sim-variable");
  const chosen = select.value;
  select.replaceChildren(...Object.keys(state.variables).map((name) =>
    el("option", { text: name, attrs: { value: name } })));
  if (chosen) select.value = chosen;
}

function render(state) {
  latestState = state;
  renderVariableChoices(state);
  renderClock(state);
  renderFloorPlan(state);
  renderEnvironment(state);
  renderRules(state);
  renderLog(state);
}

/* ---------- actions ---------- */

let latestState = null;

/* Text from the value box -> the JSON type /simulate expects. */
function parseValue(name, text) {
  const current = latestState ? latestState.variables[name] : undefined;
  if (name === "time") return text.trim();
  if (typeof current === "boolean") return ["true", "yes", "on", "1"].includes(text.trim().toLowerCase());
  return Number(text);
}

/* Runs one API call, redraws the page with the state it returns. */
async function send(method, path, body) {
  try {
    const data = await api(method, path, body);
    render(data.state);
    clearError();
    return true;
  } catch (error) {
    showError(error.message);
    return false;
  }
}

async function inspect(deviceId) {
  try {
    const { devices } = await api("GET", "/devices");
    const device = devices.find((d) => d.id === deviceId);
    if (!device) return;
    const info = device.inspect;
    const rows = [
      ["type", info.type],
      ["id()", String(info.id)],
      ["MRO", info.mro.join(" \u2192 ")],
      ["attributes", info.public_attributes.join(", ")],
    ].map(([name, value]) => el("div", { className: "env-row" },
      el("dt", {}, el("code", { text: name })), el("dd", { text: value })));
    byId("inspector").replaceChildren(el("dd", { text: device.name }), ...rows);
  } catch (error) {
    showError(error.message);
  }
}

/* ---------- start ---------- */

async function load() {
  try {
    render(await api("GET", "/state"));
    clearError();
  } catch (error) {
    showError(error.message);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  byId("rule-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = byId("rule-input");
    if (await send("POST", "/add_rule", { rule: input.value })) input.value = "";
  });

  byId("sim-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const variable = byId("sim-variable").value;
    await send("POST", "/simulate", { variable, value: parseValue(variable, byId("sim-value").value) });
  });

  byId("tick-1").addEventListener("click", () => send("POST", "/tick", { minutes: 1 }));
  byId("tick-30").addEventListener("click", () => send("POST", "/tick", { minutes: 30 }));
  byId("reset").addEventListener("click", () => send("POST", "/reset"));

  byId("floor-plan").addEventListener("click", (event) => {
    const card = event.target.closest(".device");
    if (card) inspect(card.dataset.deviceId);
  });
  byId("floor-plan").addEventListener("keydown", (event) => {
    const card = event.target.closest(".device");
    if (card && (event.key === "Enter" || event.key === " ")) {
      event.preventDefault();
      inspect(card.dataset.deviceId);
    }
  });

  load();
});
