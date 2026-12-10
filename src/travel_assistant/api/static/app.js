import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11.4.0/dist/mermaid.esm.min.mjs";
let threadId = null;
const $ = (id) => document.getElementById(id);
const status = (t) => ($("status").textContent = t);

async function post(url, body) {
  status("Working…");
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  status("");
  if (!r.ok) { status("Error: " + (await r.text())); throw new Error("request failed"); }
  return r.json();
}

function renderTrace(d) {
  const ran = d.guardrail_allowed;
  $("trace").hidden = !ran;
  if (!ran) return;
  $("agents").textContent = [...d.selected_agents, "itinerary_agent"].join(" → ");
  $("reasoning").textContent = d.supervisor_reasoning;
  $("constraints").textContent = "Constraints: " + JSON.stringify(d.trip_constraints);
  for (const [id, key] of [["flights", "flight_results"], ["hotels", "hotel_results"],
                           ["weather", "weather_results"], ["budget", "budget_results"]]) {
    $(id).textContent = d[key] || "(not run)";
    $(id).parentElement.hidden = !d[key];
  }
  $("calls").textContent = `LLM calls: ${d.llm_calls}`;
}

function render(d) {
  threadId = d.thread_id;
  renderTrace(d);
  if (!d.guardrail_allowed) { $("review").hidden = true; $("result").hidden = false; $("final").textContent = "🚫 " + d.answer; return; }
  $("review").hidden = !d.requires_approval;
  $("result").hidden = d.requires_approval;
  if (d.requires_approval) $("draft").textContent = d.answer;
  else $("final").textContent = d.answer;
}

$("plan").addEventListener("submit", async (e) => {
  e.preventDefault();
  render(await post("/api/travel", { message: $("msg").value }));
});
const review = (approved) => async () =>
  render(await post("/api/travel/approve", { thread_id: threadId, approved, feedback: $("feedback").value }));
$("approve").addEventListener("click", review(true));
$("revise").addEventListener("click", review(false));

async function drawWorkflow() {
  try {
    const { mermaid: src } = await (await fetch("/api/graph")).json();
    mermaid.initialize({ startOnLoad: false, theme: "dark" });
    const { svg } = await mermaid.render("wf", src);
    $("diagram").innerHTML = svg;
  } catch (e) { $("diagram").textContent = "Could not render diagram."; }
}
drawWorkflow();
