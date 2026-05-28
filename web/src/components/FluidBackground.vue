<template>
  <canvas ref="canvasRef" class="fluid-bg"></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue";

const canvasRef = ref(null);
let animId = null;

// Simplex-like noise using 3D gradient vectors
const perm = new Uint8Array(512);
const grad3 = [
  [1, 1, 0], [-1, 1, 0], [1, -1, 0], [-1, -1, 0],
  [1, 0, 1], [-1, 0, 1], [1, 0, -1], [-1, 0, -1],
  [0, 1, 1], [0, -1, 1], [0, 1, -1], [0, -1, -1],
];

for (let i = 0; i < 256; i++) perm[i] = i;
for (let i = 255; i > 0; i--) {
  const j = Math.floor(Math.random() * (i + 1));
  [perm[i], perm[j]] = [perm[j], perm[i]];
}
for (let i = 0; i < 256; i++) perm[i + 256] = perm[i];

const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
const lerp = (a, b, t) => a + t * (b - a);
const dot = (g, x, y, z) => g[0] * x + g[1] * y + g[2] * z;

const noise3D = (x, y, z) => {
  const X = Math.floor(x) & 255;
  const Y = Math.floor(y) & 255;
  const Z = Math.floor(z) & 255;
  const u = fade(x - Math.floor(x));
  const v = fade(y - Math.floor(y));
  const w = fade(z - Math.floor(z));
  const A = perm[X] + Y;
  const AA = perm[A] + Z;
  const AB = perm[A + 1] + Z;
  const B = perm[X + 1] + Y;
  const BA = perm[B] + Z;
  const BB = perm[B + 1] + Z;
  return lerp(
    lerp(
      lerp(dot(grad3[perm[AA] % 12], u, v, w), dot(grad3[perm[BA] % 12], u - 1, v, w), u),
      lerp(dot(grad3[perm[AB] % 12], u, v - 1, w), dot(grad3[perm[BB] % 12], u - 1, v - 1, w), u),
      v
    ),
    lerp(
      lerp(dot(grad3[perm[AA + 1] % 12], u, v, w - 1), dot(grad3[perm[BA + 1] % 12], u - 1, v, w - 1), u),
      lerp(dot(grad3[perm[AB + 1] % 12], u, v - 1, w - 1), dot(grad3[perm[BB + 1] % 12], u - 1, v - 1, w - 1), u),
      v
    ),
    w
  );
};

onMounted(() => {
  const canvas = canvasRef.value;
  if (!canvas) return;

  const ctx = canvas.getContext("2d");
  let time = 0;

  const resize = () => {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    ctx.scale(dpr, dpr);
  };

  resize();
  window.addEventListener("resize", resize);

  const palette = [
    [10 / 255, 15 / 255, 42 / 255],   // dark navy
    [15 / 255, 25 / 255, 60 / 255],   // deep blue
    [20 / 255, 35 / 255, 80 / 255],   // midnight blue
    [59 / 255, 82 / 255, 150 / 255],  // muted blue
    [30 / 255, 50 / 255, 100 / 255],  // steel blue
  ];

  const draw = () => {
    const w = canvas.width / (window.devicePixelRatio || 1);
    const h = canvas.height / (window.devicePixelRatio || 1);
    time += 0.003;

    // Sample noise at grid points and render quads
    const step = 4; // pixel step — lower = sharper, higher = faster
    const cols = Math.ceil(w / step);
    const rows = Math.ceil(h / step);

    // Pre-compute noise values
    const field = [];
    const zBase = time * 0.15;
    for (let r = 0; r <= rows; r++) {
      field[r] = [];
      for (let c = 0; c <= cols; c++) {
        const nx = c * 0.015;
        const ny = r * 0.015;
        field[r][c] = noise3D(nx + time * 0.08, ny, zBase + nx * 0.02);
      }
    }

    const imageData = ctx.createImageData(cols + 1, rows + 1);
    const data = imageData.data;

    for (let r = 0; r <= rows; r++) {
      for (let c = 0; c <= cols; c++) {
        const n = field[r][c];
        const idx = (r * (cols + 1) + c) * 4;

        // Map noise to palette blend
        const t = (n + 1) * 0.5; // 0..1

        // Multi-layer palette mixing
        let rCol = 0, gCol = 0, bCol = 0;
        const layers = 3;
        for (let i = 0; i < layers; i++) {
          const phase = t + i / layers + time * 0.02;
          const weight = (Math.sin(phase * Math.PI * 2) + 1) * 0.5;
          const pi = (i + Math.floor(t * 4)) % palette.length;
          const [pr, pg, pb] = palette[pi];
          rCol += pr * weight;
          gCol += pg * weight;
          bCol += pb * weight;
        }

        // Normalize and apply contrast
        const totalWeight = layers * 0.5;
        rCol = Math.min(1, rCol / totalWeight);
        gCol = Math.min(1, gCol / totalWeight);
        bCol = Math.min(1, bCol / totalWeight);

        // Add subtle bright core from noise peaks
        const bright = Math.max(0, (n - 0.3) * 0.8);
        rCol = rCol + bright * 0.15;
        gCol = gCol + bright * 0.02;
        bCol = bCol + bright * 0.01;

        data[idx] = Math.min(255, rCol * 255);
        data[idx + 1] = Math.min(255, gCol * 255);
        data[idx + 2] = Math.min(255, bCol * 255);
        data[idx + 3] = 255;
      }
    }

    // Put scaled image data, then draw it stretched to canvas
    const tempCanvas = document.createElement("canvas");
    tempCanvas.width = cols + 1;
    tempCanvas.height = rows + 1;
    const tempCtx = tempCanvas.getContext("2d");
    tempCtx.putImageData(imageData, 0, 0);

    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(tempCanvas, 0, 0, w, h);

    animId = requestAnimationFrame(draw);
  };

  draw();

  onUnmounted(() => {
    cancelAnimationFrame(animId);
    window.removeEventListener("resize", resize);
  });
});
</script>

<style scoped>
.fluid-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 0;
  will-change: transform;
}
</style>
