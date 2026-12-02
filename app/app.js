// Time logger: entries are kept in the browser's localStorage.
const STORAGE_KEY = "timelogger.entries";

// The columns of an entry. The table and the export both use this list,
// so a new column only has to be added here and in the form.
const COLUMNS = [
  { key: "date", label: "Date" },
  { key: "category", label: "Category" },
  { key: "task", label: "Task" },
  { key: "hours", label: "Hours", numeric: true },
];

const form = document.getElementById("entry-form");
const dateInput = document.getElementById("date");
const categoryInput = document.getElementById("category");
const taskInput = document.getElementById("task");
const hoursInput = document.getElementById("hours");
const table = document.getElementById("entries");
const emptyText = document.getElementById("empty");
const exportButton = document.getElementById("export");

function loadEntries() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
  } catch {
    return [];
  }
}

function saveEntries(entries) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
}

function sortedEntries() {
  return loadEntries().sort((a, b) => b.date.localeCompare(a.date));
}

function totalHours(entries) {
  return entries.reduce((sum, entry) => sum + entry.hours, 0);
}

function today() {
  return new Date().toISOString().slice(0, 10);
}

function cell(tag, text, numeric) {
  const element = document.createElement(tag);
  element.textContent = text;
  if (numeric) element.className = "num";
  return element;
}

function render() {
  const entries = sortedEntries();
  table.innerHTML = "";

  const head = table.createTHead().insertRow();
  for (const column of COLUMNS) head.appendChild(cell("th", column.label, column.numeric));
  head.appendChild(cell("th", ""));

  const body = table.createTBody();
  for (const entry of entries) {
    const row = body.insertRow();
    for (const column of COLUMNS) row.appendChild(cell("td", entry[column.key] ?? "", column.numeric));
    const action = document.createElement("td");
    const button = document.createElement("button");
    button.className = "delete";
    button.dataset.id = entry.id;
    button.textContent = "Delete";
    action.appendChild(button);
    row.appendChild(action);
  }

  const foot = table.createTFoot().insertRow();
  for (const column of COLUMNS) {
    const text = column.key === "hours" ? totalHours(entries) : column === COLUMNS[0] ? "Total" : "";
    foot.appendChild(cell("td", text, column.numeric));
  }
  foot.appendChild(cell("td", ""));

  const empty = entries.length === 0;
  emptyText.hidden = !empty;
  table.hidden = empty;
  exportButton.hidden = empty;
}

// Export: a tab-separated text file with one line per entry and a total line.
function exportEntries() {
  const entries = sortedEntries();
  const lines = [COLUMNS.map((column) => column.label).join("\t")];
  for (const entry of entries) {
    lines.push(COLUMNS.map((column) => String(entry[column.key] ?? "").replace(/\t/g, " ")).join("\t"));
  }
  lines.push(COLUMNS.map((column) =>
    column.key === "hours" ? totalHours(entries) : column === COLUMNS[0] ? "Total" : "").join("\t"));

  const blob = new Blob([lines.join("\n") + "\n"], { type: "text/plain" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `time-log-${today()}.txt`;
  link.click();
  URL.revokeObjectURL(link.href);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const entries = loadEntries();
  entries.push({
    id: crypto.randomUUID(),
    date: dateInput.value,
    category: categoryInput.value,
    task: taskInput.value.trim(),
    hours: Number(hoursInput.value),
  });
  saveEntries(entries);
  taskInput.value = "";
  hoursInput.value = "";
  render();
});

table.addEventListener("click", (event) => {
  const id = event.target.dataset.id;
  if (!id) return;
  if (!confirm("Delete this entry?")) return;
  saveEntries(loadEntries().filter((entry) => entry.id !== id));
  render();
});

exportButton.addEventListener("click", exportEntries);

dateInput.value = today();
render();
