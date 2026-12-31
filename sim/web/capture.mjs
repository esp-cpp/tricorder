// Four raw TFT streams side by side. See sim/README.md for encoding.
import {instrument} from '../build/pages/adapter.mjs';
import {writeFileSync} from 'node:fs';

const screens = [];
for (const key of ['1', '2', '3', '4']) {
  const next = await instrument();
  next('l');
  next(key);
  screens.push(next);
}
const data = new Uint16Array(480 * 480 * 80);
for (let n = 0; n < 80; ++n) {
  for (let i = 0; i < 4; ++i) {
    const {tft, holo, alt} = screens[i]('.');
    if (!holo || alt !== 8 + i) throw Error('Unexpected scan page');
    const start = 480 * (n * 480 + (i >> 1) * 240) + (i % 2) * 240;
    for (let y = 0; y < 240; ++y)
      data.set(tft.subarray(240 * y, 240 * y + 240), start + 480 * y);
  }
}
writeFileSync(new URL('../build/lcars.rgb565', import.meta.url), data);
