const paths = {
  sun: "M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0",
  library: "M3 4h4v16H3zM10 4h3v16h-3zM15.5 5l3.5-.8 3 15-3.5.8z",
  shield: "M12 2l8 3v6q0 7-8 11-8-4-8-11V5zM8.7 11.8l2.2 2.3 4.8-5",
  settings:
    "M9.5 4l.6-2h3.8l.6 2 3 1.7 2.1-.4 1.9 3.4-1.5 1.8v3l1.5 1.8-1.9 3.4-2.1-.4-3 1.7-.6 2h-3.8l-.6-2-3-1.7-2.1.4-1.9-3.4L4 13.5v-3L2.5 8.7l1.9-3.4 2.1.4zM15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0",
  plus: "M12 5v14M5 12h14",
  arrow: "M4 12h16m-6-6 6 6-6 6",
  right: "M9 6l6 6-6 6",
  cycle: "M20 11a8 8 0 0 0-14-4L4 9m0-5v5h5m-5 4a8 8 0 0 0 14 4l2-2m0 5v-5h-5",
  spark: "M10 5Q11 12 18 13Q11 14 10 21Q9 14 2 13Q9 12 10 5ZM19 2v6m-3-3h6",
  close: "M5 5l14 14M19 5 5 19",
  stack: "M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5",
  trash: "M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7",
  search: "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6",
  copy: "M9 9h12v12H9zM15 6V3H3v12h3",
  pencil: "M4 16L16 4q1-1 2 0l2 2q1 1 0 2L8 20l-5 1zM14 6l4 4",
  check: "M4 12l5 5L20 6",
  bookmark: "M5 4q0-1 1-1h12q1 0 1 1v17l-7-5-7 5z",
};

export function icon(name) {
  return `<svg
    aria-hidden="true"
    class="icon"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
  >
    <path d="${paths[name]}"></path>
  </svg>`;
}
