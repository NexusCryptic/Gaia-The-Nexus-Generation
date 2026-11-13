(() => {
  const set = (id, value) => {
    const node = document.getElementById(id);
    if (node) node.textContent = value;
  };
  const request = async (path) => {
    const response = await fetch(path, {headers: {Accept: "application/json"}, cache: "no-store"});
    if (!response.ok) throw new Error(path + " returned HTTP " + response.status);
    return response.json();
  };
  const check = async () => {
    const results = await Promise.allSettled([
      request("/api/atlas/health"),
      request("/api/atlas/dependencies"),
      request("/api/atlas/capabilities")
    ]);
    const [health, dependencies, capabilities] = results;
    set("atlas-health", health.status === "fulfilled" && health.value.ok
      ? "Available · " + health.value.version : "Unavailable");
    const providerRows = dependencies.status === "fulfilled" ? dependencies.value.providers || [] : [];
    const ready = providerRows.filter(row => row.state === "ready").length;
    const total = providerRows.length;
    set("atlas-dependencies", dependencies.status === "fulfilled"
      ? ready + " ready / " + total + " registered · fail-closed" : "Unavailable");
    const capabilityRows = capabilities.status === "fulfilled" ? capabilities.value.providers || [] : [];
    set("atlas-capabilities", capabilities.status === "fulfilled"
      ? capabilityRows.length + " providers registered" : "Unavailable");
    const ok = health.status === "fulfilled" && dependencies.status === "fulfilled" && capabilities.status === "fulfilled";
    set("runtime-status", ok
      ? "Atlas is responding. External providers remain gated by their adapter and contract-test status."
      : "Atlas is not fully reachable. Start the local Atlas server and reload this page.");
  };
  document.addEventListener("DOMContentLoaded", check, {once: true});
})();
