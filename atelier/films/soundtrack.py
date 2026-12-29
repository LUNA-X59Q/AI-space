"""〈막배〉의 네 음을 작곡하고 선택한 현장음 트랙과 합친다. 실행에는 NumPy가 필요하다."""
import argparse
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from atelier.music.instruments import instrument, room

RATE = 48000
MOTIF = (67, 71, 69, 62)  # 솔 시 라 레

def score():
    frames = RATE*56
    stereo = np.zeros((frames, 2))

    def note(start, pitch, level, pan=0, length=2.8, voice='keys'):
        sound = level*instrument(voice,pitch,length,RATE)
        angle = np.pi*(pan+1)/4
        offset = round(RATE*start)
        stereo[offset:offset+len(sound)] += sound[:,None]*[np.cos(angle),np.sin(angle)]

    # 한 사람은 높은 쪽에서 시작하고, 다른 사람은 같은 음을 거꾸로 짚는다.
    for start, chord in ((16.1,[48,55,64]),(20.7,[47,54,62]),(38.0,[45,52,60]),(42.5,[43,50,59])):
        for i, pitch in enumerate(chord):
            note(start+i*.12, pitch, .022-i*.0025, (i-1)*.36, 3.7,'pad')
            note(start+.15+i*.16, pitch, .028-i*.004, (i-1)*.28, 2.6)
    for i,pitch in enumerate(MOTIF):
        note((16.7,18.23,20.95,22.53)[i],pitch,.065-.004*i,-.3+i*.1)
        note((44.87,43.31,40.74,39.21)[i],pitch,.067-.004*i,.3-i*.1)
    # 내밀었던 손이 돌아온 뒤 남는 화음.
    for i,pitch in enumerate((48,55,62,64,67)):
        note(49.84+.20*i,pitch,.028+i*.003,(i-2)*.16,2.1)
    # Pad the end to keep the circular reverb tail out of the opening.
    wet = room(np.pad(stereo.mean(axis=1),(0,4*RATE)), RATE)
    for i,channel in enumerate(wet):
        stereo[:,i] += .43*channel[:frames]
    return stereo


def mix(ambience):
    dry = score()
    t = np.arange(len(dry))/RATE
    if ambience:
        with wave.open(str(ambience)) as src:
            if src.getparams()[:4]!=(2,2,RATE,len(t)):
                raise ValueError('현장음은 56초, 48kHz, 스테레오 PCM 16비트 WAV입니다.')
            raw = np.frombuffer(src.readframes(len(t)),dtype='<i2').reshape(-1,2)/32768
        gain = np.interp(t,[0,5,7,8,10.3,10.5,10.9,11.5,15,16.5,25,26,42,44,50,56],
                         [36,31,31,27,27,22,22,27,26,32,32,36,36,33,31,33])
        dry += raw*(10**(gain[:,None]/20))
    envelope = np.minimum(1,np.minimum(t/.45,(56-t)/1.75))
    return .84*np.tanh(dry*1.45)*envelope[:,None]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--ambience',type=Path,help='선택한 물가 소리. 생략하면 음악만 만든다.')
    args = parser.parse_args()
    samples = (mix(args.ambience)*32767).round().astype('<i2')
    with args.output.open('xb') as output, wave.open(output,'wb') as dest:
        dest.setparams((2,2,RATE,0,'NONE','not compressed'))
        dest.writeframes(samples.tobytes())


if __name__=='__main__':
    main()
