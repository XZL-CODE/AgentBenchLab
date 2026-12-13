const paths = {
  desk: "M3 4h7v7H3z M14 4h7v7h-7z M3 15h7v6H3z M14 15h7v6h-7z",
  pages: "M6 3h13a1 1 0 0 1 1 1v15H7a2 2 0 0 1-2-2V4a1 1 0 0 1 1-1z M8 22h13 M9 7h7 M9 11h5",
  notes: "M4 5h14v15H4z M8 3v4 M14 3v4 M8 11h6 M8 15h4 M20 8l2 2",
  plus: "M12 5v14 M5 12h14",
  arrow: "M4 12h15 M13 6l6 6-6 6",
  next: "M9 5l7 7-7 7",
  close: "M6 6l12 12 M18 6L6 18",
  sun: "M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z M12 2v2 M12 20v2 M2 12h2 M20 12h2 M5 5l1.5 1.5 M17.5 17.5L19 19 M5 19l1.5-1.5 M17.5 6.5L19 5",
  clock: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z M12 7v5l3 2",
  leaf: "M5 19C0 9 10 4 20 4c0 11-5 17-13 13 M4 21L15 10",
  book: "M12 6C8 3 5 4 2 4v14c4-1 7 0 10 2 3-2 6-3 10-2V4c-4 0-7 0-10 2z M12 6v14",
  bulb: "M8 16c0-3-3-4-3-8a7 7 0 0 1 14 0c0 4-3 5-3 8z M9 19h6 M10 22h4",
  paper: "M5 2h10l4 4v16H5z M14 2v5h5 M8 12h8 M8 16h6",
  device: "M3 4h18v13H3z M8 21h8 M12 17v4",
  search: "M16 10a6 6 0 1 1-12 0 6 6 0 0 1 12 0z M15 15l6 6",
  pen: "M4 16L16 4a2 2 0 0 1 4 4L8 20l-5 1z M14 6l4 4",
  remove: "M4 6h16 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7",
  check: "M4 12l5 5L20 6",
  stack: "M3 8l9-5 9 5-9 5z M3 12l9 5 9-5 M3 16l9 5 9-5",
  menu: "M3 6h18 M3 12h18 M3 18h18"
};

export function icon(name, size = 18) {
  return `
    <svg
      width="${size}"
      height="${size}"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="1.65"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="${paths[name]}"></path>
    </svg>`;
}
