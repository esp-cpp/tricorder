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
    def inset():
        data=surface()
        return [data[3*(240*y+x):3*(240*y+x)+3] for y in range(2,40) for x in range(201,239)]
    def zones():
        data=surface()
        cells=[]
        for row in range(8):
            for col in range(8):
                block={data[3*(240*y+x):3*(240*y+x)+3]
                       for x in range(203+4*col,207+4*col)
                       for y in range(5+4*row,9+4*row)}
                assert len(block)==1, (row,col,block)
                cells.append(block.pop())
        return cells
    cells=zones()
    assert len(set(cells))>10 and cells[7]==bytes(3) and cells.count(bytes(3))==1
    assert any(b>175 and r<90 for r,g,b in cells)
    assert any(r>200 and b<60 for r,g,b in cells)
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
    assert len(set(inset()))==1
    missing=tap('b',depth_mode=2)
    assert len(set(inset()))==1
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
    assert sum(r>240 and g<90 and b<90 for r,g,b in inset())>=8
    assert tap('.')['pixels']!=pose['pixels']
    held=tap('h',hold=1)
    assert tap('.')['pixels']==held['pixels']
    tap('h',hold=0)
    tap('q',alt=7)
    disturbed=tap('b')
    capture('disturbed',disturbed)
    assert len(set(inset()))==1
    missing=tap('b')
    assert missing['pixels']!=disturbed['pixels']
    assert tap('b')['pixels']!=missing['pixels']
    for page in range(8,12):
        tap('t',alt=page,holo=0)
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
    # Each record contains sensor values AND animation phase. Verify the graphic
    # between the header and footer survives a hold, page change and recall.
    for holo in (0,1):
        if holo:
            tap('N',holo=1)
        for i,name in enumerate(('life','geology','subspace','transport')):
            tap(str(i+1),alt=8+i,holo=holo)
            initial=surface()
            for _ in range((64,18,33,73)[i] if holo else 9):
                frame=tap('.')
            if holo and i!=1:
                assert frame['acquired'],name
            assert initial!=surface(),name
            if not holo and i==0:
                tap('g',motion=1,acquired=1)
                frame=tap('.',acquired=1)
                tap('g',motion=0)
            capture(('sim-' if holo else 'sci-')+name,frame)
            held=tap('h',hold=1)
            frozen=surface()
            assert tap('.')['pixels']==held['pixels']
            tap('n')
            tap('h',hold=0)
            tap('m')
            tap('p',review=1)
            if i==3 and not holo:
                # Records deliberately store a thumbnail. The lock geometry stays
                # at the same coordinates but camera detail must drop on recall.
                recalled=surface()
                def colors(p):
                    return len(set(zip(p[::3],p[1::3],p[2::3])))
                assert colors(frozen)>50 and colors(recalled)<20
                assert tap('.')['pixels']==tap('.')['pixels']
            elif i==3:
                # The live ACPT prompt starts at row 205. A saved lock has no prompt.
                assert surface()[:175*720]==frozen[:175*720],name
                assert surface()[175*720:]!=frozen[175*720:]
            else:
                assert surface()==frozen,name
            tap('a',review=0)
    tap('l',holo=0,alt=8)
    tap('4',alt=11)
    for _ in range(36):
        locked=tap('.')
        if locked['acquired']:
            capture('sci-transport',locked)
            break
    else:
        raise AssertionError('Stable transport never acquired')
    # The one-shot acquisition pulse expands while the target remains still.
    before=surface()
    tap('.',acquired=1)
    assert surface()!=before
    for _ in range(16):
        moving=tap('.')
        if not moving['acquired']:
            break
    assert not moving['acquired']
    capture('tracking',tap('.'))
    tap('h',hold=1)
    hold=tap('u',camera=0)
    assert tap('.')['pixels']==hold['pixels']
    assert tap('h',hold=0,acquired=0)['pixels']!=hold['pixels']
    tap('u',camera=1)
    bare=tap('b',depth_mode=1)
    assert tap('b',depth_mode=2)['pixels']!=bare['pixels']
    tap('b',depth_mode=0)
    tap('l',holo=1)
    tap('z',closed=1)
    tap('z',closed=0,holo=1,alt=11)
    # ACPT only transports from live lock. A chord or a recalled lock cannot start it.
    tap('a',beam=0)
    import time
    for holo in (1,0):
        if not holo:
            tap('l',holo=0)
        for _ in range(105):
            if tap('.')['acquired']:
                break
        else:
            raise AssertionError('No transport lock')
        tap('h',hold=1)
        tap('n')
        tap('p',review=1)
        tap('a',review=0,beam=0)
        tap('F',beam=0)
        start=time.monotonic()
        first=tap('a',hold=0,acquired=0)
        assert first['beam']>0
        if holo:
            tap('z',closed=1,beam=0)
            tap('z',closed=0,acquired=0)
            continue
        # Read the actual guest framebuffer before sending another command.
        def viewport():
            raw=(vm.work/'panel.ppm').read_bytes().split(b'\n',3)[3]
            def region(x,y,w,h):
                return b''.join(raw[(row*400+x)*3:(row*400+x+w)*3] for row in range(y,y+h))
            return region(110,103,20,21),region(15,63,50,7)
        capture('energize',first)
        cylinder,wall=viewport()
        assert sum(b>140 for b in cylinder[2::3])>180  # lit blue instrument
        assert tap('a')['beam']>=first['beam']
        stages=set()
        while time.monotonic()-start<9:
            frame=tap('.')
            ms=frame['beam']
            if not ms:
                break
            for threshold,name in ((800,'dematerialize'),(2440,'transit'),(3450,'complete')):
                if ms>=threshold and name not in stages:
                    capture(name,frame)
                    if name=='complete':
                        empty,live_wall=viewport()
                        assert max(empty[2::3])<110  # no instrument or beam left
                        assert any(r>180 for r in live_wall[::3])  # bench light
                        assert live_wall!=wall  # background kept advancing
                    stages.add(name)
        assert not frame['beam'] and not frame['acquired'] and len(stages)==3, stages
        print('PASS: ACPT transport, lock gating, abort and completion',round(time.monotonic()-start,2))
    print('PASS: LCARS Science + Holodeck, four scans, frozen and recalled scenes, faults and lid',flush=True)
    print('PASS: attitude, IMU, HOLD, overlay, depth, presence and camera, 14 keys, recall, CSV, ACPT combinations and simulated lid',flush=True)
