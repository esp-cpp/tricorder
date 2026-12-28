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
    fusion=tap('t',alt=5)
    capture('overlay',fusion)
    image=surface()
    # Foreground dots should land on the camera's gold target.
    assert tap('y',alt=5)['pixels']==fusion['pixels']
    tap('b',depth_mode=1)
    bare=surface()
    assert bare!=image
    # Each red center must fall on the independent near target. A missing
    # baseline shifts it ~16 pixels at 250 mm and misses this test.
    def rgb(frame,x,y):
        pos=3*((y-30)*240+x)
        return frame[pos:pos+3]
    def red(p):
        return p[0]>230 and p[1]<90 and p[2]<80
    close=[]
    for y in range(32,208):
        for x in range(2,238):
            if all(red(rgb(image,x+dx,y+dy)) for dx in (-1,0,1) for dy in (-1,0,1)):
                close.append((x,y))
                assert rgb(bare,x,y)[0]>55,(x,y)
    assert 9<=len(close)<=25,close
    tap('b',depth_mode=2)
    assert surface()==bare
    tap('b',depth_mode=0)
    assert surface()==image
    tap('u',camera=0)
    assert surface()!=image
    tap('u',camera=1)
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    assert surface()!=image
    tap('z',closed=1)
    tap('z',alt=5,closed=0)
    imu=tap('t',alt=6)
    capture('imu',imu)
    assert tap('.')['pixels']!=imu['pixels']
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    tap('j',alt=6)
    pose=tap('t',alt=7)
    capture('attitude',pose)
    assert tap('.')['pixels']!=pose['pixels']
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    tap('q',alt=7)
    disturbed=tap('b')
    capture('disturbed',disturbed)
    missing=tap('b')
    assert missing['pixels']!=disturbed['pixels']
    assert tap('b')['pixels']!=missing['pixels']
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
    print('PASS: attitude, IMU, HOLD, overlay, depth, presence and camera, 14 keys, recall, CSV, ACPT combinations and simulated lid',flush=True)
