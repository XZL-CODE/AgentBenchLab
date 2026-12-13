// All coordinates describe the cover illustration on a 420 × 250 artboard.
export function drawNotebook(canvas) {
  const ctx = canvas.getContext("2d");
  canvas.width = 840;
  canvas.height = 500;
  ctx.scale(2, 2);
  ctx.lineJoin = "round";
  ctx.lineCap = "round";

  function polygon(points, color, outline, width = 1) {
    ctx.beginPath();
    points.forEach(([x, y], index) => {
      if (index) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    });
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    if (outline) {
      ctx.strokeStyle = outline;
      ctx.lineWidth = width;
      ctx.stroke();
    }
  }

  function line(x, y, endX, endY, color, width = 1) {
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(endX, endY);
    ctx.lineWidth = width;
    ctx.strokeStyle = color;
    ctx.stroke();
  }

  function star(x, y, radius) {
    const points = Array.from({ length: 8 }, (_, i) => {
      const angle = i * Math.PI / 4;
      const r = i % 2 ? radius / 4 : radius;
      return [x + Math.cos(angle) * r, y + Math.sin(angle) * r];
    });
    polygon(points, "#8267c5");
  }

  ctx.save();
  ctx.translate(233, 170);
  ctx.rotate(-0.22);
  ctx.scale(1, 0.23);
  const shadow = ctx.createRadialGradient(0, 0, 5, 0, 0, 165);
  shadow.addColorStop(0, "#67508e44");
  shadow.addColorStop(1, "#67508e00");
  ctx.fillStyle = shadow;
  ctx.fillRect(-166, -166, 332, 332);
  ctx.restore();

  // The bottom cover, paper edges and ribbon share the notebook perspective.
  polygon([[57, 123], [250, 62], [355, 142], [159, 215]], "#7052ab", "#574680", 1.6);
  polygon([[56, 118], [248, 58], [355, 136], [158, 209]], "#a38cd0", "#705a9e");
  polygon([[62, 112], [158, 146], [158, 204], [62, 125]], "#eee8fa", "#9281ad");
  polygon([[158, 148], [346, 122], [350, 135], [158, 204]], "#e3d9ee", "#9281ad");
  for (let i = 0; i < 4; i++) {
    line(65, 116 + i * 2.1, 157, 193 + i * 2.1, "#b4a6c5");
    line(161, 193 + i * 2.1, 345, 128 + i * 2.1, "#b3a4c3");
  }
  polygon([[208, 179], [223, 174], [241, 191], [230, 191], [226, 197]], "#8662c7", "#6f51ab");

  // Affine page planes keep the ruled lines and hand-drawn diagram aligned.
  ctx.save();
  ctx.transform(0.94, -0.33, 0.79, 0.68, 54, 114);
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.quadraticCurveTo(41, -16, 99, 1);
  ctx.lineTo(99, 127);
  ctx.quadraticCurveTo(50, 110, 0, 126);
  ctx.closePath();
  ctx.fillStyle = "#fffdf5";
  ctx.fill();
  ctx.strokeStyle = "#897a9d";
  ctx.stroke();
  for (let i = 0; i < 7; i++) {
    ctx.beginPath();
    ctx.moveTo(12, 43 + i * 9);
    ctx.quadraticCurveTo(37, 36 + i * 9, i === 6 ? 58 : 83, 41 + i * 9);
    ctx.strokeStyle = "#c7bfd0";
    ctx.stroke();
  }
  line(13, 20, 52, 17, "#9884ae", 3);
  line(13, 27, 66, 25, "#c5b5d4", 2);
  ctx.restore();

  ctx.save();
  ctx.transform(0.94, -0.33, 0.79, 0.68, 147, 82);
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.quadraticCurveTo(25, -17, 111, -12);
  ctx.lineTo(111, 114);
  ctx.quadraticCurveTo(45, 110, 0, 127);
  ctx.closePath();
  ctx.fillStyle = "#fffcf5";
  ctx.fill();
  ctx.strokeStyle = "#897a9d";
  ctx.stroke();
  for (let i = 0; i < 4; i++) {
    line(17, 63 + i * 9, i === 3 ? 65 : 94, 57 + i * 9, "#c7bfd0");
  }
  // A small landscape sketched on the right-hand page.
  polygon([[17, 43], [40, 18], [55, 33], [67, 16], [93, 41]], "#e3d9f2", "#a48dbb");
  line(18, 48, 93, 44, "#b8a9c9");
  ctx.beginPath();
  ctx.arc(80, 10, 5, 0, Math.PI * 2);
  ctx.fillStyle = "#eed18c";
  ctx.fill();
  ctx.restore();

  // A folded bookmark peeks out of the top edge.
  polygon([[206, 57], [224, 51], [241, 64], [231, 63], [228, 69]], "#baa1d9", "#9984b6");
  ctx.save();
  ctx.translate(250, 211);
  ctx.rotate(-0.53);
  polygon([[0, 0], [107, 0], [107, 7], [0, 7]], "#8e72bb", "#70558e");
  polygon([[0, 1], [105, 1], [105, 3], [0, 3]], "#cdb7df");
  polygon([[0, 0], [-14, 3.5], [0, 7]], "#dfc39e", "#927d78");
  polygon([[-14, 3.5], [-9, 2], [-9, 5]], "#51445d");
  polygon([[104, 0], [110, 0], [110, 7], [104, 7]], "#ddd3d8", "#8d7e96");
  ctx.restore();
  star(73, 72, 8);
  star(327, 72, 11);
  star(350, 88, 4);
  star(112, 197, 5);
}
