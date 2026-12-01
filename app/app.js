// Time logger: entries are kept in the browser's localStorage.
const STORAGE_KEY = "timelogger.entries";

const form = document.getElementById("entry-form");
const dateInput = document.getElementById("date");
const taskInput = document.getElementById("task");
const hoursInput = document.getElementById("hours");
const tbody = document.querySelector("#entries tbody");
const totalCell = document.getElementById("total");
const emptyText = document.getElementById("empty");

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

function today() {
  return new Date().toISOString().slice(0, 10);
}

function render() {
  const entries = loadEntries().sort((a, b) => b.date.localeCompare(a.date));
  tbody.innerHTML = "";
  let total = 0;

  for (const entry of entries) {
    total += entry.hours;
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${entry.date}</td>
      <td></td>
      <td class="num">${entry.hours}</td>
      <td><button class="delete" data-id="${entry.id}">Delete</button></td>`;
    row.children[1].textContent = entry.task;
    tbody.appendChild(row);
  }

  totalCell.textContent = total;
  emptyText.hidden = entries.length > 0;
  document.getElementById("entries").hidden = entries.length === 0;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const entries = loadEntries();
  entries.push({
    id: crypto.randomUUID(),
    date: dateInput.value,
    task: taskInput.value.trim(),
    hours: Number(hoursInput.value),
  });
  saveEntries(entries);
  taskInput.value = "";
  hoursInput.value = "";
  render();
});

tbody.addEventListener("click", (event) => {
  const id = event.target.dataset.id;
  if (!id) return;
  if (!confirm("Delete this entry?")) return;
  saveEntries(loadEntries().filter((entry) => entry.id !== id));
  render();
});

dateInput.value = today();
render();
