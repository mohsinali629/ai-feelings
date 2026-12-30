const $ = (id) => document.getElementById(id);
const token = location.hash.slice(1) || sessionStorage.getItem("token");
history.replaceState(null, "", location.pathname);
if (token) sessionStorage.setItem("token", token);
async function api(path, method = "GET", body) {
  const response = await fetch("/v1/" + path, {
    method,
    body: JSON.stringify(body),
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
    },
  });
  if (!response.ok)
    throw Error(
      response.status === 401
        ? "Open the private link printed by the demo server."
        : "Could not process this request.",
    );
  return response.json();
}
const scenarios = {
  Praise: "You did an amazing job!",
  Conflict: "You are completely useless.",
  Apology: "I'm sorry for shouting.",
  "Good news": "I got the job!",
  Loss: "My friend passed away.",
  Joke: "Just kidding 😂",
  Mixed: "I won, but I'm nervous.",
};
const replies = {
  warm: "Thanks for saying that. What would you like to do next?",
  gentle: "That sounds difficult. Would it help to talk through what happened?",
  composed: "What should I change to make this more useful?",
  professional: "Which detail should we focus on?",
  calm: "Thanks for clearing that up. Let's continue.",
  bright: "That's wonderful news! Congratulations.",
  playful: "You got me there!",
  reflective: "Let's take this one step at a time.",
  neutral: "How can I help?",
};
for (const name of "balanced friendly sensitive calm professional cheerful introverted extroverted humorous confident caring serious patient playful".split(
  " ",
))
  $("persona").add(new Option(name, name));
for (const [label, text] of Object.entries(scenarios)) {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = () => {
    $("message").value = text;
    document.querySelector("form").requestSubmit();
  };
  $("scenarios").append(b);
}
function node(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}
async function refresh(result) {
  const r = result || (await api("state")),
    v = r.voice_guidance;
  $("raw").textContent = JSON.stringify(r, null, 2);
  $("persona").value = r.personality;
  $("mood").textContent = r.mood;
  $("guidance").textContent = r.response_guidance;
  $("bars").replaceChildren();
  for (const [name, value] of Object.entries(r.emotions).slice(0, 8)) {
    const bar = node("div", name.replaceAll("_", " "));
    bar.className = "bar";
    const m = node("meter", "");
    m.value = value;
    m.setAttribute("aria-label", name);
    bar.append(m, node("span", Math.round(value * 100) + "%"));
    $("bars").append(bar);
  }
  if (!Object.keys(r.emotions).length)
    $("bars").textContent = "Neutral · waiting for a turn";
  $("metrics").replaceChildren();
  for (const [key, value] of Object.entries({
    Pitch: v.pitch_multiplier + "×",
    Tempo: v.speed_multiplier + "×",
    Pause: v.pause_ms + " ms",
  })) {
    const el = node("div", value);
    el.prepend(node("small", key.toUpperCase()));
    $("metrics").append(el);
  }
  $("cues").textContent = [
    v.style,
    v.emphasis + " emphasis",
    v.volume_multiplier + "× volume",
    v.turn_delay_ms + " ms turn delay",
    v.laughter ? "optional chuckle" : "",
    v.yield_floor ? "yield floor" : "",
  ]
    .filter(Boolean)
    .join(" · ");
  $("reply").hidden = !result;
  $("example").textContent = replies[v.style];
  const rows = (await api("export")).history || [];
  $("history").replaceChildren(
    ...rows.map((h) =>
      node(
        "li",
        h.kinds.join(" + ") +
          " · " +
          Math.round(h.importance * 100) +
          "% significance",
      ),
    ),
  );
  $("history").scrollTop = $("history").scrollHeight;
  const g = $("graph");
  g.replaceChildren();
  for (const [axis, color] of [
    ["valence", "#35795b"],
    ["arousal", "#bc632a"],
  ]) {
    const line = document.createElementNS(g.namespaceURI, "polyline");
    line.setAttribute(
      "points",
      [
        "0,55",
        ...rows.map((h, i) =>
          [((i + 1) * 398) / rows.length, 55 - 52 * h.dimensions[axis]].join(
            ",",
          ),
        ),
      ].join(" "),
    );
    line.setAttribute("fill", "none");
    line.setAttribute("stroke", color);
    line.setAttribute("stroke-width", 3);
    g.append(line);
  }
}
let queue = Promise.resolve();
function schedule(task) {
  queue = queue
    .then(async () => {
      $("error").textContent = "";
      await task();
    })
    .catch((e) => ($("error").textContent = e.message));
}
document.querySelector("form").onsubmit = (e) => {
  e.preventDefault();
  const message = $("message").value;
  if (!message.trim()) return;
  const interruptions = Number($("interrupt").checked);
  $("message").value = "";
  schedule(async () =>
    refresh(
      await api("interactions", "POST", { message, audio: { interruptions } }),
    ),
  );
};
$("persona").onchange = () =>
  schedule(async () => {
    await api("personality", "PUT", { personality: $("persona").value });
    await refresh();
  });
$("clear").onclick = () =>
  schedule(async () => {
    await api("memory", "DELETE");
    await refresh();
  });
$("reset").onclick = () =>
  schedule(async () => {
    await api("reset", "POST");
    $("interrupt").checked = false;
    $("message").value = "";
    await refresh();
  });
schedule(() => refresh());
