// Time the same WASM step that supplies the two RGB565 buffers to the browser.
import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {instrument} from '../build/pages/adapter.mjs';

const warmup = 100;
const samples = 500;
const scans = ['Life', 'Geology', 'Subspace', 'Transport'];
console.log(`Node ${process.version}, ${warmup} warm-up steps and ${samples} samples per scene`);
console.log('Mode       Page         Median ms    P95 ms    Mean TFT pixels');
for (const mode of ['Science', 'Holodeck']) {
  for (const [index, page] of scans.entries()) {
    const step = await instrument();
    if (mode === 'Holodeck') step('l');
    const start = step(String(index + 1));
    assert.equal(start.alt, 8 + index);
    assert.equal(start.holo, Number(mode === 'Holodeck'));
    for (let i = 0; i < warmup; ++i) step('.');
    const times = [];
    let pixels = 0;
    for (let i = 0; i < samples; ++i) {
      const before = performance.now();
      const frame = step('.');
      times.push(performance.now() - before);
      // Read borrowed strip bounds before the next step replaces them.
      for (let j = 0; j < frame.spans.length; j += 2) {
        const left = frame.spans[j], right = frame.spans[j + 1];
        if (!right) continue;
        assert(left < right && right <= 240);
        pixels += (right - left) * 8;
      }
    }
    times.sort((a, b) => a - b);
    const median = (times[samples / 2 - 1] + times[samples / 2]) / 2;
    const p95 = times[Math.ceil(samples * 0.95) - 1];
    console.log(mode.padEnd(10), page.padEnd(12), median.toFixed(3).padStart(9),
                p95.toFixed(3).padStart(9), Math.round(pixels / samples).toString().padStart(18));
  }
}
