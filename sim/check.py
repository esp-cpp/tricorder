"""Exercise the whole serial/UI/framebuffer path against a freshly booted guest."""
import base64
from pathlib import Path

def verify(vm):
    start=vm.state
    def tap(key, **expected):
        result=vm.press(key)
        print(key,result["status"],flush=True)
        for k,v in expected.items():
            assert result[k]==v,(key,k,v,result[k])
        return result
    assert start['status']=='I 0/0 READY'
    path=Path(__file__).parent/'build'
    (path/'field.png').write_bytes(base64.b64decode(start['pixels']))
    radio=tap('m',alt=1)
    assert radio['pixels']!=start['pixels']
    tap('w',rf=0)
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    tap('w',rf=1)
    def capture(name,state):
        (path/(name+'.png')).write_bytes(base64.b64decode(state['pixels']))
    tap('t',alt=2)
    tap('.')
    clear=tap('.')
    moving=tap('g',motion=1)
    assert moving['pixels']!=clear['pixels']
    capture('radar',moving)
    tap('o',radar=0)
    tap('o',radar=1)
    tap('.')
    tap('.')
    cam=tap('m',alt=3)
    capture('camera',cam)
    assert tap('.')['pixels']!=cam['pixels']
    hold=tap('h',hold=1)
    assert tap('.')['pixels']==hold['pixels']
    tap('h',hold=0)
    lost=tap('u',camera=0)
    assert lost['pixels']!=cam['pixels']
    tap('u',camera=1)
    tap('d',alt=2)
    tap('g',motion=0)
    tap('c',alt=3)
    depth=tap('t',alt=4)
    capture('depth',depth)
    # Inspect only the renderer viewport, excluding the changing text and OLED.
    def surface():
        pixels=(vm.work/'panel.ppm').read_bytes().split(b'\n',3)[3]
        return b''.join(pixels[y*1200:y*1200+720] for y in range(30,210))
    original=surface()
    assert len(set(zip(original[::3],original[1::3],original[2::3])))>=10
    assert tap('.')['pixels']!=depth['pixels']
    assert surface()!=original
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    tap('v',alt=4)
    tap('z',closed=1)
    tap('z',closed=0,alt=4)
    blank=tap('b',depth_mode=1)
    missing=tap('b',depth_mode=2)
    assert len({blank['pixels'],missing['pixels'],depth['pixels']})==3
    tap('b',depth_mode=0)
    field=tap('t',alt=0)
    saved=tap('n',status='I 0/1 SAVED')
    # INPUT changes only the status row, so this tests the OLED transfer.
    assert field['pixels']!=saved['pixels']
    tap('.')
    tap('n',status='I 0/2 SAVED')
    tap('p',status='I 2/2 RECALL',review=1)
    tap('r',status='I 1/2 PREV')
    tap('f',status='I 2/2 NEXT')
    tap('k',status='I 1/1 ERASED')
    tap('e',status='E 0/0 BANK E')
    tap('i',status='I 0/1 BANK I')
    tap('x',alert=1)
    tap('a',alert=0)
    assert tap('s',stream=1)['csv'].startswith('SURVEY,')
    tap('F',volume=30)
    tap('R',volume=20)
    tap('P',scans=0)
    tap('T',status='I 0/1 PLAY')
    dark=tap('z',closed=1)
    assert tap('m',alt=0)['pixels']==dark['pixels']
    assert tap('z',closed=0)['pixels']!=dark['pixels']
    print('PASS: depth, presence and camera, 14 keys, recall, CSV, ACPT combinations and simulated lid',flush=True)
