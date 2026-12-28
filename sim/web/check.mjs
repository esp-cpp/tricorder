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
