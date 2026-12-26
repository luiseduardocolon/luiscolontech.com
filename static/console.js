// The console on the front page: fetches the real files and shows the response.
const cmd = document.getElementById("cmd");
const run = document.getElementById("run");
const status = document.getElementById("status");
const body = document.getElementById("body");
const files = [...document.querySelectorAll(".files a")];
let current = files.find((a) => a.getAttribute("aria-current") === "true");
let latest = 0;

const TOKEN = /("(?:[^"\\]|\\.)*")(\s*:)?|\b\d+\b/g;

// Colours JSON by building text nodes, so nothing in a file is read as HTML.
function show(text, isJson) {
  body.replaceChildren();
  if (!isJson) {
    body.textContent = text;
    return;
  }
  let at = 0;
  for (const m of text.matchAll(TOKEN)) {
    body.append(text.slice(at, m.index));
    const span = document.createElement("span");
    span.className = m[2] ? "k" : m[1] ? "s" : "n";
    span.textContent = m[1] ?? m[0];
    body.append(span, m[2] ?? "");
    at = m.index + m[0].length;
  }
  body.append(text.slice(at));
}

async function request() {
  const id = ++latest;
  const path = current.getAttribute("href");
  run.setAttribute("aria-disabled", "true");
  status.textContent = `GET ${path}`;
  const began = performance.now();
  try {
    const res = await fetch(path, { cache: "no-store" });
    const text = await res.text();
    if (id !== latest) return;
    const ms = Math.round(performance.now() - began);
    const kb = (new Blob([text]).size / 1024).toFixed(1);
    status.textContent = `${res.status} ${res.ok ? "OK" : "Error"} in ${ms} ms, ${kb} KB`;
    if (res.ok) show(text, path.endsWith(".json"));
    body.parentElement.scrollTo(0, 0);
  } catch {
    if (id === latest) status.textContent = "The request didn’t get through. Check your connection and run it again.";
  } finally {
    if (id === latest) run.removeAttribute("aria-disabled");
  }
}

for (const link of files) {
  link.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    current.removeAttribute("aria-current");
    current = link;
    link.setAttribute("aria-current", "true");
    cmd.textContent = `curl -L luiscolontech.com${link.getAttribute("href")}`;
    request();
  });
}
run.addEventListener("click", () => {
  if (run.getAttribute("aria-disabled") !== "true") request();
});
run.hidden = false;
