import assert from 'node:assert/strict';
import {instrument} from '../build/pages/adapter.mjs';

const step = await instrument();
const other = await instrument();
assert.equal(step('').status, 'I 0/0 READY');
for (const [id,key] of [...'mdcvyjq1234'].entries()) {
  const frame = step(key);
  assert.equal(frame.alt, id + 1);
  assert(frame.tft.some(Boolean) && frame.oled.some(Boolean));
}
assert.equal(step('a').beam, 0);
for (let i=0; i<50 && !step('.').acquired; ++i) {}
assert.equal(step('h').acquired, 1);
assert(step('a').beam > 0);
assert.equal(other('.').alt, 0);
const off = step('z');
assert.equal(off.beam, 0);
assert(off.tft.every(v=>!v) && off.oled.every(v=>!v));
step('z');
assert.equal(step('l').holo, 1);
for (let i=0; i<100 && !step('.').acquired; ++i) {}
assert(step('a').beam > 0);
await new Promise(resolve => setTimeout(resolve, 4100));
assert.equal(step('.').beam, 0);
assert.match(step('s').csv, /^SURVEY,/);
console.log('PASS: both displays, all views, isolated sessions, lid, Science and Holodeck transport, CSV');

// Replay only the advertised TFT spans, like the canvas and QEMU adapters.
const replay = await instrument();
const display = new Uint16Array(240*240);
let partial = false;
for (const key of '1l......2...3....4...zzyjvcm') {
  const {tft, spans} = replay(key);
  let updated = 0;
  for (let band = 0; band < 30; ++band) {
    const left = spans[2*band], right = spans[2*band+1];
    if (!right) continue;
    assert(left < right && right <= 240);
    updated += (right-left)*8;
    for (let y = band*8; y < band*8+8; ++y) {
      const start = y*240 + left;
      display.set(tft.subarray(start, y*240 + right), start);
    }
  }
  partial ||= updated > 0 && updated < display.length;
  assert.deepEqual(display, tft);
}
assert(partial);
console.log('PASS: TFT span replay across transitions and lid resets');

// Exercise the real canvas path, including putImageData's dirty rectangle. Verify
// a separate console against a full conversion of both native RGB565 buffers.
const canvas = new Uint8ClampedArray(400*240*4);
const context = {
  createImageData(width, height) {
    return {width, height, data: new Uint8ClampedArray(width*height*4)};
  },
  putImageData(image, dx, dy, x=0, y=0, w=image.width, h=image.height) {
    assert(x>=0 && y>=0 && x+w<=image.width && y+h<=image.height);
    for (let j=y; j<y+h; ++j) {
      const i = (j*image.width+x)*4;
      canvas.set(image.data.subarray(i, i+w*4), ((dy+j)*400+dx+x)*4);
    }
  }
};
globalThis.document = {createElement: () => ({getContext: () => context})};
const {browser} = await import('../build/pages/adapter.mjs');
const paint = await browser();
const reference = await instrument();
function compare(source, x, y, width) {
  for (let i=0; i<source.length; ++i) {
    const pos = ((y+Math.floor(i/width))*400+x+i%width)*4;
    const p = source[i];
    const r = p >>> 11, g = (p >>> 5)&63, b = p&31;
    if (canvas[pos] !== r*8+Math.floor(r/4) || canvas[pos+1] !== g*4+Math.floor(g/16) ||
        canvas[pos+2] !== b*8+Math.floor(b/4) || canvas[pos+3] !== 255)
      assert.fail('canvas mismatch at pixel '+i+' on display '+x);
  }
}
for (const key of 'mh.hmdcvyjq1234l...1234..z.z...mlh..h') {
  paint(key);
  const frame = reference(key);
  compare(frame.tft,0,0,240);
  compare(frame.oled,256,88,128);
}
console.log('PASS: full RGBA comparison of TFT and OLED on the incremental browser canvas');
