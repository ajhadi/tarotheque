// Reads masks from stdin, writes Potrace paths to stdout.
import { createRequire } from 'node:module';
globalThis.require = createRequire(import.meta.url); globalThis.__dirname = '.';
// Input frame: 5 float64 (w, h, turd, alphamax, tol) + w*h bytes (1 = ink). Output frame: uint32 length + text.
globalThis.ImageData ??= class ImageData { constructor(data, width, height) { this.data = data; this.width = width; this.height = height; } };
const { potrace, init } = await import('esm-potrace-wasm');
await init();
let buf = Buffer.alloc(0), chunks = [], have = 0;
const it = process.stdin[Symbol.asyncIterator]();
async function read(n) {
  while (have < n) {
    const { value, done } = await it.next();
    if (done) return null;
    chunks.push(value); have += value.length;
  }
  buf = Buffer.concat(chunks);
  const out = buf.subarray(0, n), rest = buf.subarray(n);
  chunks = [rest]; have = rest.length;
  return out;
}
for (;;) {
  const head = await read(40);
  if (!head) break;
  const [w, h, turdsize, alphamax, opttolerance] = [0, 1, 2, 3, 4].map(i => head.readDoubleLE(i * 8));
  const m = await read(w * h);
  const px = new Uint8ClampedArray(w * h * 4);
  for (let i = 0, j = 0; i < m.length; i++, j += 4) { px[j] = px[j + 1] = px[j + 2] = m[i] ? 0 : 255; px[j + 3] = 255; }
  const r = await potrace(new ImageData(px, w, h), { turdsize, turnpolicy: 4, alphamax, opticurve: 1, opttolerance, pathonly: true, extractcolors: false });
  const out = Buffer.from(Array.isArray(r) ? r.join('') : r);
  const len = Buffer.alloc(4); len.writeUInt32LE(out.length);
  process.stdout.write(len); process.stdout.write(out);
}
