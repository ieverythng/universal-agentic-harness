(() => {
  "use strict";

  const fixtureNode = document.getElementById("trace-fixture");
  const statusNode = document.getElementById("result-count");
  const contextNode = document.getElementById("environment-context");
  const resultsNode = document.getElementById("results");
  const controls = {
    environment: document.getElementById("environment-filter"),
    scope: document.getElementById("scope-filter"),
    task: document.getElementById("task-filter"),
    trace: document.getElementById("trace-filter"),
    agent: document.getElementById("agent-filter"),
    status: document.getElementById("status-filter"),
    query: document.getElementById("query-filter"),
  };
  const fixture = JSON.parse(fixtureNode.textContent);

  if (fixture.data_label === "recorded") {
    document.getElementById("data-source").textContent = "Recorded ledger snapshot";
    document.getElementById("source-note").textContent = "Validated O1 ledger export. Browser filters select displayed events. Share this human report only with readers entitled to the full snapshot.";
    document.getElementById("trace-links").innerHTML = '<a href="index.html">Frame catalog</a> · <a href="trace-report.html">Full O1 report</a>';
  }

  function node(tag, className, value) {
    const result = document.createElement(tag);
    if (className) result.className = className;
    if (value !== undefined) result.textContent = String(value);
    return result;
  }

  function option(select, value, label) {
    const item = node("option", "", label);
    item.value = value;
    select.append(item);
  }

  function selectedRun() {
    return fixture.environment_runs.find(
      (run) => run.environment_run_id === controls.environment.value,
    );
  }

  function tracesFor(run) {
    return run.tasks.flatMap((task) =>
      task.traces.map((trace) => ({ task, trace })),
    );
  }

  function resetOptions(select, label, rows, key, text) {
    const previous = select.value;
    select.replaceChildren();
    option(select, "", label);
    rows.forEach((row) => option(select, row[key], text(row)));
    if ([...select.options].some((item) => item.value === previous)) {
      select.value = previous;
    }
  }

  function updateEnvironmentOptions() {
    resetOptions(
      controls.environment,
      "Choose an environment run",
      fixture.environment_runs,
      "environment_run_id",
      (run) => run.environment_run_id,
    );
    if (!controls.environment.value && controls.environment.options.length > 1) {
      controls.environment.selectedIndex = 1;
    }
  }

  function updateDependentOptions() {
    const run = selectedRun();
    const actorsOnly = controls.scope.value === "agents";
    for (const control of [controls.task, controls.trace, controls.status]) {
      control.disabled = actorsOnly;
      if (actorsOnly) control.value = "";
    }
    const taskRows = run ? run.tasks : [];
    resetOptions(controls.task, "All tasks", taskRows, "task_id", (task) => task.task_id);
    const taskId = controls.task.value;
    const traceRows = run
      ? tracesFor(run).filter(({ task }) => !taskId || task.task_id === taskId)
      : [];
    resetOptions(
      controls.trace,
      "All traces",
      traceRows.map(({ trace }) => trace),
      "trace_id",
      (trace) => trace.trace_id,
    );
    const actorRows = run ? run.agent_runs : [];
    resetOptions(
      controls.agent,
      "All agent runs",
      actorRows,
      "agent_run_id",
      (actor) => actor.agent_run_id,
    );
  }

  function searchText(value) {
    return JSON.stringify(value).toLowerCase();
  }

  function eventMatches(event, query, agentId) {
    if (agentId && event.agent_run_id !== agentId) return false;
    return !query || searchText(event).includes(query);
  }

  function eventCard(event) {
    const article = node("article", "event-card");
    const heading = node("h4", "", `${event.sequence}. ${event.event_type}`);
    article.append(heading);
    const facts = node("p", "event-facts");
    facts.append(node("span", "pill", event.event_scope));
    facts.append(node("span", "", event.recorded_at));
    if (event.agent_run_id) facts.append(node("code", "", event.agent_run_id));
    if (event.task_id) facts.append(node("code", "", `task ${event.task_id}`));
    if (event.trace_id) facts.append(node("code", "", `trace ${event.trace_id}`));
    article.append(facts);
    if (event.parent_event_id) {
      article.append(node("p", "muted", `Parent event: ${event.parent_event_id}`));
    }
    if (event.artifact_refs?.length) {
      article.append(node("p", "muted", `Artifact references: ${event.artifact_refs.join(", ")}`));
    }
    const details = node("details", "payload");
    details.append(node("summary", "", "Inspect raw event payload"));
    const pre = node("pre", "", JSON.stringify(JSON.parse(event.data_json), null, 2));
    details.append(pre);
    article.append(details);
    return article;
  }

  function traceCard(task, trace, query, agentId) {
    const matchingEvents = trace.events.filter((event) => eventMatches(event, query, agentId));
    if (query && matchingEvents.length === 0) return null;
    if (agentId && matchingEvents.length === 0) return null;
    const article = node("article", "record-card trace-card");
    const header = node("header", "record-header");
    header.append(node("h3", "", trace.trace_id));
    header.append(node("span", `status ${trace.status}`, trace.status));
    article.append(header);
    article.append(node("p", "", `Task ${task.task_id}`));
    article.append(node("p", "muted", `Projection label: ${trace.data_label}; failure stages: ${trace.failure_stages.join(", ") || "none recorded"}`));
    if (agentId || query) {
      article.append(node("p", "notice", `Showing ${matchingEvents.length} matching event(s). The displayed status is the full O1 projection status, not a status recomputed from this filter.`));
    }
    const events = node("div", "event-list");
    matchingEvents.forEach((event) => events.append(eventCard(event)));
    article.append(events);
    return article;
  }

  function agentCard(actor, query) {
    const matchingEvents = actor.events.filter((event) => eventMatches(event, query, ""));
    if (query && matchingEvents.length === 0) return null;
    const article = node("article", "record-card agent-card");
    const header = node("header", "record-header");
    header.append(node("h3", "", actor.agent_run_id));
    header.append(node("span", "pill", `${matchingEvents.length} event(s)`));
    article.append(header);
    article.append(node("p", "muted", "Actor view uses explicit agent_run_id. Actor-only events stay outside task traces."));
    const events = node("div", "event-list");
    matchingEvents.forEach((event) => events.append(eventCard(event)));
    article.append(events);
    return article;
  }

  function renderEnvironmentContext(runId) {
    contextNode.replaceChildren();
    const context = fixture.environment_contexts.find((item) => item.environment_run_id === runId);
    if (!context) {
      contextNode.append(node("p", "muted", "No environment context is supplied for this run."));
      return;
    }
    const card = node("section", "context-card");
    const header = node("header", "record-header");
    header.append(node("h3", "", context.label));
    header.append(node("span", "pill synthetic", context.source));
    card.append(header);
    card.append(node("p", "", `Fixture frame: ${context.frame_id}`));
    card.append(node("p", "", `Fixture registry: ${context.registry_version}`));
    card.append(node("p", "notice", "This alternate-frame specimen is synthetic. Its identifiers are fixture labels, not owner-issued profile, frame, registry, access, or capability records."));
    const list = node("ul", "object-list");
    context.objects.forEach((item) => {
      const li = node("li", "");
      li.append(node("code", "", item.object_id));
      li.append(node("span", "", ` ${item.label} (${item.source})`));
      list.append(li);
    });
    card.append(list);
    contextNode.append(card);
  }

  function render() {
    const run = selectedRun();
    resultsNode.replaceChildren();
    if (!run) {
      statusNode.textContent = "No environment run selected.";
      renderEnvironmentContext("");
      return;
    }
    renderEnvironmentContext(run.environment_run_id);
    const scope = controls.scope.value;
    const taskId = controls.task.value;
    const traceId = controls.trace.value;
    const agentId = controls.agent.value;
    const status = controls.status.value;
    const query = controls.query.value.trim().toLowerCase();
    let count = 0;

    if (scope !== "agents") {
      const section = node("section", "result-section");
      section.append(node("h2", "", "Task and trace projections"));
      for (const { task, trace } of tracesFor(run)) {
        if (taskId && task.task_id !== taskId) continue;
        if (traceId && trace.trace_id !== traceId) continue;
        if (status && trace.status !== status) continue;
        const card = traceCard(task, trace, query, agentId);
        if (card) {
          section.append(card);
          count += 1;
        }
      }
      if (section.querySelector(".record-card")) resultsNode.append(section);
      else if (scope === "traces") resultsNode.append(node("p", "empty", "No task traces match these presentation filters."));
    }

    if (scope !== "traces" && !taskId && !traceId && !status) {
      const section = node("section", "result-section");
      section.append(node("h2", "", "Agent-run projections"));
      run.agent_runs
        .filter((actor) => !agentId || actor.agent_run_id === agentId)
        .map((actor) => agentCard(actor, query))
        .filter(Boolean)
        .forEach((card) => {
          section.append(card);
          count += 1;
        });
      if (section.querySelector(".record-card")) resultsNode.append(section);
      else if (scope === "agents") resultsNode.append(node("p", "empty", "No agent runs match these presentation filters."));
    }

    statusNode.textContent = `${count} view(s) shown in ${run.environment_run_id}. All filters apply only to this static browser view.`;
  }

  updateEnvironmentOptions();
  updateDependentOptions();
  Object.values(controls).forEach((control) => {
    control.addEventListener("input", () => {
      if (control === controls.environment || control === controls.task || control === controls.scope) updateDependentOptions();
      render();
    });
    control.addEventListener("change", () => {
      if (control === controls.environment || control === controls.task || control === controls.scope) updateDependentOptions();
      render();
    });
  });
  render();
})();
