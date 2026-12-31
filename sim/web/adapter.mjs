import createModule from './tricorder.mjs';

const fields = ('closed alt hold rf alert stream volume scans review motion radar camera ' +
                'depth_mode holo acquired beam').split(' ');

// Same wire format as the guest UART. Only the two RGB565 buffers bypass it.
export async function instrument() {
  const module = await createModule();
  return key => {
    const parts = module.UTF8ToString(module._step((key || '.').charCodeAt(0))).split(' ');
    const state = Object.fromEntries(fields.map((name, i) => [name, Number(parts[i])]));
    const pixels = (address, count) => module.HEAPU16.subarray(address >>> 1, (address >>> 1) + count);
    return {...state, status: parts.slice(fields.length).join(' '), transport_video: true, spans: pixels(module._spans(), 60),
            csv: module.UTF8ToString(module._csv()), tft: pixels(module._tft(), 240*240),
            oled: pixels(module._oled(), 128*64)};
  };
}

export async function browser() {
  const step = await instrument();
  const canvas = document.createElement('canvas');
  canvas.width = 400;
  canvas.height = 240;
  const context = canvas.getContext('2d');
  const main = context.createImageData(240, 240);
  const lower = context.createImageData(128, 64);
  function paint(source, image, x, y, spans) {
    const data = image.data;
    for (let y0 = 0; y0 < image.height; y0 += 8) {
      const left = spans ? spans[y0/4] : 0;
      const right = spans ? spans[y0/4+1] : image.width;
      if (left >= right) continue;
      for (let row = y0; row < y0 + 8; ++row) {
        for (let col = left; col < right; ++col) {
          const i = row * image.width + col;
          const p = source[i], r = p >> 11, g = p >> 5 & 63, b = p & 31;
          data[i*4] = r << 3 | r >> 2;
          data[i*4+1] = g << 2 | g >> 4;
          data[i*4+2] = b << 3 | b >> 2;
          data[i*4+3] = 255;
        }
      }
      if (spans) context.putImageData(image, x, y, left, y0, right - left, 8);
    }
    if (!spans) context.putImageData(image, x, y);
  }
  return key => {
    const {tft, oled, spans, ...s} = step(key);
    paint(tft, main, 0, 0, spans);
    paint(oled, lower, 256, 88);
    return {s, image: canvas};
  };
}
