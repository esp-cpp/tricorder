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
    print('PASS: 14 keys, recall, CSV, ACPT combinations and simulated lid',flush=True)
