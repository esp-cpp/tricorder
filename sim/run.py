"""Serve live ESP32-S3 display captures. The only input to the guest is a UART key."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'
KEYS = 'mhw apstxfnrkie FRPTN l1234z.cdgouvbyjq'.replace(' ', '')


def png(ppm):
    # QMP screendump uses binary PPM by default. No external image library needed.
    kind, size, peak, pixels = ppm.split(b'\n', 3)
    if (kind, size, peak, len(pixels)) != (b'P6', b'400 240', b'255', 400*240*3):
        raise ValueError(f'Unexpected framebuffer {kind} {size} {peak} {len(pixels)}')

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data))

    rows = b''.join(b'\0'+pixels[i:i+1200] for i in range(0, len(pixels), 1200))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>2I5B', 400,240,8,2,0,0,0))
            + chunk(b'IDAT', zlib.compress(rows, 3)) + chunk(b'IEND', b''))


def executable():
    name = 'qemu-system-xtensa'
    found = shutil.which(name)
    if found:
        return found
    local = HERE.parent / 'build/esp/tools/qemu-xtensa'
    return str(next(local.rglob(name+'.exe'), name))


class Machine:
    def __init__(self, work):
        self.work = work
        self.lock = threading.Lock()
        self.csv = ''
        image = bytearray(b'\xff' * (4 << 20))
        manifest = json.loads((BUILD/'flasher_args.json').read_text())
        for offset, name in manifest['flash_files'].items():
            data = (BUILD/name).read_bytes()
            start = int(offset, 0)
            image[start:start+len(data)] = data
        (work/'flash.bin').write_bytes(image)
        # Same virtual chip revision as IDF 6.1's qemu_ext.py. No physical eFuse access.
        fuse = bytearray(1024)
        fuse[38] = 12
        (work/'efuse.bin').write_bytes(fuse)
        with socket.socket() as uart:
            uart.bind(('127.0.0.1',0))
            uart.listen(1)
            uart.settimeout(15)
            port = uart.getsockname()[1]
            cmd = [executable(), '-M','esp32s3','-m','32M','-nic','none',
                   '-drive','file=flash.bin,if=mtd,format=raw',
                   '-drive','file=efuse.bin,if=none,format=raw,id=efuse',
                   '-global','driver=nvram.esp32s3.efuse,property=drive,value=efuse',
                   '-global','driver=timer.esp32s3.timg,property=wdt_disable,value=true',
                   '-display','sdl','-serial',f'tcp:127.0.0.1:{port}','-qmp','stdio']
            env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_RENDER_DRIVER='software',
                       SDL_AUDIODRIVER='dummy')
            self.proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         env=env, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                self.uart, _ = uart.accept()
                self.uart.settimeout(20)
                self.reader = self.uart.makefile('rb')
                hello = json.loads(self.proc.stdout.readline())
                if 'QMP' not in hello:
                    raise RuntimeError(hello)
                self.command('qmp_capabilities')
                self.state = self.press('')
            except BaseException:
                self.close()
                raise

    def close(self):
        self.proc.terminate()
        self.proc.wait(timeout=5)
        if hasattr(self,'reader'):
            self.reader.close()
            self.uart.close()

    def command(self, name, **args):
        self.proc.stdin.write(json.dumps(dict(execute=name, arguments=args)).encode()+b'\n')
        self.proc.stdin.flush()
        while True:
            answer = json.loads(self.proc.stdout.readline())
            if 'return' in answer:
                return
            if 'error' in answer:
                raise RuntimeError(answer)

    def press(self, key):
        with self.lock:
            if key:
                assert len(key)==1 and key in KEYS
                self.uart.sendall(key.encode('ascii'))
            while True:
                line = self.reader.readline()
                if not line:
                    raise RuntimeError('QEMU serial connection closed')
                line = line.decode(errors='replace').replace('\x1b[0m','').strip()
                if line.startswith('SURVEY,'):
                    self.csv = line
                if line.startswith('SURVEY_UI '):
                    break
                if not key:
                    print(line, flush=True)
            _, *values = line.split(' ', 17)
            names = ['closed','alt','hold','rf','alert','stream','volume','scans','review','motion','radar','camera','depth_mode','holo','acquired','beam']
            snapshot = dict(zip(names, map(int,values[:16])))
            snapshot.update(status=values[-1],csv=self.csv,transport_video=True)
            self.command('screendump',filename='panel.ppm')
            picture = png((self.work/'panel.ppm').read_bytes())
            snapshot['pixels'] = base64.b64encode(picture).decode()
            self.state = snapshot
            return snapshot


class Handler(BaseHTTPRequestHandler):
    def send(self, kind, data):
        self.send_response(200)
        self.send_header('Content-Type',kind)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path=='/':
            self.send('text/html; charset=utf-8',(HERE/'console.html').read_bytes())
        elif self.path in ('/save.wav','/scan.wav','/tick.wav','/boot.wav','/transport.wav'):
            self.send('audio/wav',(HERE.parent/'main'/self.path[1:]).read_bytes())
        elif self.path=='/screen':
            self.send('application/json',json.dumps(self.server.vm.state).encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if (self.path!='/key' or self.headers.get('Content-Length')!='1' or
            self.headers.get('X-Tricorder')!='key' or
            self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}'):
            return self.send_error(400)
        key=self.rfile.read(1).decode('ascii','ignore')
        if len(key)!=1 or key not in KEYS:
            return self.send_error(400)
        self.send('application/json',json.dumps(self.server.vm.press(key)).encode())

    def log_message(self, *args):
        pass


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8077)
    parser.add_argument('--test',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=BUILD) as directory:
        vm=Machine(Path(directory))
        try:
            if args.test:
                from check import verify
                verify(vm)
            else:
                with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
                    server.vm=vm
                    print(f'Tricorder ready at http://127.0.0.1:{server.server_port}/',flush=True)
                    server.serve_forever()
        finally:
            vm.close()
