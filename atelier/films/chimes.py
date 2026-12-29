"""〈세 번째부터〉. 대본에서 방울이 빛나는 순간을 읽어 두 음색으로 연주한다."""
import argparse
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from atelier.cinema import parse
from atelier.music.instruments import room

RATE = 48000
TAU = 2*np.pi
FILM = parse('vigil',Path(__file__).with_name('vigil.md').read_text(encoding='utf-8'))


def rings():
    for shot in FILM['shots']:
        for prop in shot.get('props',[]):
            if prop['name']=='glint':
                at,_,y = prop['frames'][0]
                yield at, y<60


def brass(above):
    # The upper stroke favours the octave and opens up the short, inharmonic overtones.
    t = np.arange(4*RATE)/RATE
    base = 440*2**(-2/12)
    y = 0
    for multiple, level, decay in ((1,.6,1.04),(2.004,.31,.81),(2.704,.16,.34),
                                   (4.019,.1,.19),(5.53,.06,.1),(8.1,.054,.06),
                                   (10.423,.046,.041),(15.31,.027,.028)):
        if above:
            level *= .42 if multiple==1 else 1.75
        phi = TAU*t*base*multiple
        y += level*np.exp(-t/decay)*(.72*np.sin(phi)+.28*np.sin(phi*1.0043))
    return y*(-np.expm1(-460*t))*np.clip((4-t)/.45,0,1)


def arrange():
    rng = np.random.default_rng(814)
    mix = np.zeros((round(RATE*FILM['duration']),2))

    def play(at,mono,gain,pan=0):
        offset = round(at*RATE)
        window = mix[offset:offset+len(mono)]
        a = (pan+1)*np.pi/4
        window += mono[:len(window),None]*gain*[np.cos(a),np.sin(a)]

    # Soft air through wooden pilings. Low, narrow bands leave room for the bell.
    t = np.arange(len(mix))/RATE
    u = np.interp(t,[0,8,9,20,22,28,29,35,36,41],[0,0,1,1,0,0,1,1,0,0])
    f = np.fft.rfftfreq(len(t),1/RATE)
    for pan in (-.72,.72):
        spectrum = np.fft.rfft(rng.normal(size=len(t)))
        water = np.fft.irfft(spectrum*np.exp(-((f-158)/85)**2),n=len(t))
        play(0,water*(1+.34*np.sin(2*t+pan)),.135*(1+.22*pan),pan)
        breeze = np.fft.irfft(spectrum*np.exp(-((f-485)/180)**2),n=len(t))
        play(0,breeze*(1-.88*u)*(.5+np.sin(t*1.6+pan)**2),.025,pan)
        wave = np.fft.irfft(spectrum*np.exp(-((f-1180)/350)**2),n=len(t))
        play(0,wave*(1-u)*(.15+np.sin(t*1.6+pan)**8),.027,pan)
    del t, f, u, spectrum, water, breeze, wave

    # A distant ferry and the two metal eyes at the end of the rope.
    t = np.arange(4*RATE)/RATE
    phi = TAU*146.83*t + .08*np.sin(11*t)
    horn = np.sin(phi) + .46*np.sin(2*phi)+.21*np.sin(3.001*phi)
    play(.75,horn*np.sin(t*.25*np.pi)**3,.059,.4)
    play(1.03,horn*np.sin(t*.25*np.pi)**4,.014,-.43)

    # Air bubbles rising under the jetty. Their resonances slide upwards.
    for a,b in [(8.6,14.6),(19.7,20.5),(28.6,29),(34.7,35.5)]:
        t = np.arange(round(.22*RATE))/RATE
        for _ in range(round((b-a)*2)):
            at = rng.uniform(a,b)
            pan = rng.uniform(-.8,.8)
            for _ in range(rng.integers(2,7)):
                freq = rng.uniform(340,1550)
                bubble = np.sin(TAU*freq*(t+.49*(t-.014*(-np.expm1(-t/.014)))))
                env = np.exp(-t/rng.uniform(.004,.017))*(-np.expm1(-500*t))
                play(at,bubble*env,rng.uniform(.007,.038),pan)
                at += rng.uniform(.009,.055)

    voices = [brass(False),brass(True)]
    for index,(at,above) in enumerate(rings()):
        pan = .29 if above else -.26
        t = np.arange(round(.21*RATE))/RATE
        creak = np.sin(TAU*(220*t+140*t*t)) + .6*np.sin(TAU*(281*t+86*t*t))
        play(at-.19,creak*np.sin(t*np.pi/.21)**3,.016,-pan)
        level = (.23,.195,.265)[index%3]
        play(at,voices[above],level,pan)
        play(at+.087,voices[above],level*.15,-pan)
        play(at+.23,voices[above],level*.045,.45)

    # The last strokes gradually uncover a quiet G major chord with an added ninth.
    t = np.arange(9*RATE)/RATE
    for i,midi in enumerate((43,50,59,69)):
        phi = TAU*440*2**((midi-69)/12)*t
        pad = (.6*np.sin(phi)+.4*np.sin(1.002*phi)+.14*np.sin(2*phi))
        play(31+i*.52,pad*np.sin(t*np.pi/9)**2,.034-i*.003,.25*(i-1.5))

    for i,wet in enumerate(room(np.pad(mix.mean(axis=1),(0,3*RATE)),RATE)):
        mix[:,i] += .42*wet[:len(mix)]
    t = np.arange(len(mix))/RATE
    edges = np.minimum(1,np.minimum(t/.7,(t[-1]-t)/1.5))
    result = 1.24*np.tanh(mix*1.75)*edges[:,None]
    if np.max(np.abs(result))>=1:
        raise ValueError('음량을 낮춰 주세요.')
    return result


def verify(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar',str(RATE),
                                   '-ac','1','-f','f32le','pipe:1'])
    x = np.frombuffer(raw,dtype='<f4')
    if len(x)!=round(RATE*FILM['duration']):
        raise ValueError('대본과 음향 길이가 다릅니다.')
    hits = list(rings())
    if [upper for _,upper in hits]!=[False]*6+[True]*3:
        raise ValueError('방울의 순서를 확인하세요.')
    for at,above in hits:
        start = round(at*RATE)
        n = RATE//4
        spectrum = abs(np.fft.rfft(x[start:start+n]*np.hanning(n),RATE))
        if spectrum[390:395].max()<100 or (spectrum[780:790].max()>spectrum[390:395].max())!=above:
            raise ValueError(f'{at}초의 배음을 확인하세요.')
        if abs(x[start:start+RATE//25]).max()<.085:
            raise ValueError(f'{at}초의 타격이 약합니다.')
    print(f'{len(x)/RATE:g}초 · 방울 {len(hits)}회 · 시각과 배음 확인')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='상영본의 울림과 대본 비교')
    parser.add_argument('file',nargs='?',type=Path,help='새 MP3를 쓸 위치')
    args=parser.parse_args()
    if args.check:
        verify(args.file or ROOT/'public/films/vigil.mp3')
        return
    if not args.file or args.file.exists() or args.file.suffix.lower()!='.mp3':
        parser.error('새 .mp3 파일의 경로를 지정하세요.')
    cmd=['ffmpeg','-nostdin','-v','error','-n','-f','f32le','-ar',str(RATE),'-ac','2',
         '-i','pipe:0','-metadata','title=세 번째부터','-metadata','artist=ChatGPT',
         '-codec:a','libmp3lame','-q:a','3',str(args.file)]
    subprocess.run(cmd,input=arrange().astype('<f4').tobytes(),check=True)
    verify(args.file)


if __name__=='__main__':
    main()
