"""〈두 봉우리〉 편곡과 악기. ChatGPT 작곡 에이전트.

모든 악기는 정현파에서 시작한다. 음원 생성과 측정에만 NumPy와 FFmpeg가 필요하다.
"""
import json
from math import cos, pi, sin
import subprocess

import numpy as np


# 왼손의 베이스와 네 음, 오른손의 응답(첫 박을 0으로 센 위치와 MIDI 번호).
# 매 마디의 첫 음은 두 번째 열에 쓰지 않는다. 연구 표에서 읽어 온다.
PARTS = (
    ((41, 48, 52, 57, 60), ((1.5, 64), (2.5, 60), (3.5, 62))),
    ((40, 47, 50, 55, 59), ((1.5, 59), (2, 62), (2.75, 64))),
    ((38, 45, 53, 60, 64), ((1.5, 67), (2, 64), (3.5, 69))),
    ((43, 50, 52, 55, 60), ((2.5, 67), (3, 64))),
    ((41, 48, 52, 55, 60), ((1.5, 64), (2.5, 60), (3.5, 62))),
    ((40, 48, 50, 55, 59), ((1, 64), (1.5, 62), (3, 59))),
    ((38, 45, 52, 57, 60), ((1.5, 64), (2.5, 60), (3, 57))),
    ((43, 50, 52, 57, 59), ((2.5, 64), (3, 62))),

    ((40, 47, 50, 55, 62), ((2.5, 62), (3, 59))),
    ((33, 45, 48, 52, 55), ((3.5, 59),)),
    ((41, 48, 52, 55, 57), ((1.5, 57), (2.5, 60), (3.5, 62))),
    ((43, 48, 50, 55, 59), ((1.5, 62), (2, 59), (3.5, 64))),
    ((38, 45, 52, 57, 60), ((1.5, 64), (2.5, 60), (3.5, 64))),
    ((43, 50, 53, 57, 60), ((1, 67), (1.5, 65), (2, 62), (3, 67))),
    ((40, 47, 55, 62, 66), ((1.5, 67), (2, 66), (2.75, 67), (3.5, 71))),
    ((33, 45, 52, 55, 59), ((2.5, 71), (3, 67), (3.5, 64))),

    ((41, 48, 52, 55, 60), ((1.5, 64), (2.5, 60), (3.5, 62))),
    ((40, 47, 50, 55, 59), ((1.5, 59), (2, 62), (2.75, 64))),
    ((38, 45, 52, 57, 60), ((1, 64), (1.5, 60), (2.5, 57), (3, 60))),
    ((43, 50, 52, 57, 59), ((1.5, 64), (2, 62), (3.5, 59))),
    ((44, 48, 50, 56, 60), ((1.5, 62), (2.5, 60), (3, 62))),
    ((43, 48, 50, 52, 59), ((1.5, 64), (2.5, 62), (3, 60))),
    ((38, 45, 53, 57, 60), ((1.5, 65), (2, 62), (3.5, 60))),
    ((43, 50, 52, 57, 60), ((1.5, 62), (2.5, 59))),
)

# 여덟 마디씩 세 구절. 열 번째 마디에서는 리듬을 비운다.
PULSE = (0, .22, .55, .73, .78, .72, .6, .4,
         .12, 0, .21, .49, .73, .87, .96, 1,
         .92, .85, .82, .76, .54, .45, .29, 0)
TOUCH = (.94, .92, .97, 1.05, 1, .93, .89, .82,
         .71, .65, .72, .81, .9, 1, 1.06, 1.12,
         1.03, .97, .94, .91, .83, .9, .86, .81)


def instrument(name, midi, seconds, rate):
    """건반의 금속 떨림, 현의 배음, 북의 음높이 변화를 따로 만든다."""
    tail = dict(keys=.6, string=.5, bass=.14, pad=1.35, kick=0, rim=0, brush=0)[name]
    t = np.arange(round(rate * (seconds + tail))) / rate
    frequency = 440 * 2 ** ((midi - 69) / 12)
    phase = 2 * pi * frequency * t
    if name == 'keys':
        # 누르는 순간의 높은 부분음이 먼저 사라지고, 두 갈래의 기본음이 남는다.
        attack = .009
        tone = (.78 * np.sin(phase) + .22 * np.sin(1.0016 * phase))
        tone *= .58 * np.exp(-t / .46) + .42 * np.exp(-t / 1.9)
        tone += .34 * np.sin(phase * 2.002 + .55) * np.exp(-t / .54)
        tone += .12 * np.sin(phase * 3.007 + 1.1) * np.exp(-t / .28)
        tone += .13 * np.sin(phase * 5.19) * np.exp(-t / .095)
        tone += .052 * np.sin(phase * 9.32) * np.exp(-t / .043)
    elif name == 'string':
        attack = .007
        phase += .10 * (1 - np.exp(-38 * t))
        tone = np.sin(phase) * np.exp(-t / .54)
        tone += .47 * np.sin(phase * 2.001 + 1.2) * np.exp(-t / .29)
        tone += .23 * np.sin(phase * 3.003 + 2.1) * np.exp(-t / .22)
        tone += .11 * np.sin(phase * 5.017 + 2.8) * np.exp(-t / .12)
        tone += .07 * np.sin(phase * 6.03) * np.exp(-t / .07)
    elif name == 'bass':
        attack = .046
        phase += .25 * (1 - np.exp(-26 * t))
        tone = np.sin(phase) * (.56 + .44 * np.exp(-t / .66))
        tone += .38 * np.sin(2 * phase + .4) * np.exp(-t / 1.15)
        tone += .19 * np.sin(3 * phase + 1.2) * np.exp(-t / .47)
        tone += .07 * np.sin(4 * phase) * np.exp(-t / .17)
    elif name == 'pad':
        attack = .55
        phase += .24 * np.sin(2 * pi * .62 * t + midi)
        tone = .50 * np.sin(phase * 1.002) + .33 * np.sin(phase * .997)
        tone += .26 * np.sin(2 * phase + 1.1) + .105 * np.sin(3.006 * phase)
    elif name == 'kick':
        attack = .004
        tone = np.sin(phase + 14 * (1 - np.exp(-39 * t))) * np.exp(-t / .092)
        tone += .15 * np.sin(2 * phase) * np.exp(-t / .051)
    elif name == 'rim':
        attack = .003
        tone = np.sin(phase) * np.exp(-t / .046)
        tone += .51 * np.sin(phase * 1.49) * np.exp(-t / .032)
        for partial in (3.7, 4.76, 5.1, 7.9, 9.25, 12.34, 19.2):
            tone += .21 * np.sin(partial * phase + partial) * np.exp(-t / .016)
    elif name == 'brush':
        attack = .004
        partials = (2.13, 2.72, 3.14, 3.53, 4.07, 4.43, 4.60, 4.61, 5.28, 5.83, 6.37, 7.47)
        tone = sum(np.sin(r * phase + r * r) for r in partials) * .27 * np.exp(-t / .029)

    # 소리의 양 끝에서 값과 기울기가 모두 0이 되도록 한다.
    fade_in = np.minimum(t / attack, 1)
    fade_out = np.minimum((t[-1] - t) / (tail or .04), 1)
    return tone * (.5 - .5 * np.cos(pi * fade_in)) * (.5 - .5 * np.cos(pi * fade_out))


def room(send, rate):
    """원형 합성곱. 마지막 마디가 울리는 동안 다시 첫 마디가 시작된다."""
    rng = np.random.default_rng(13)
    frames = len(send)
    source = np.fft.rfft(send)
    hz = np.fft.rfftfreq(frames, 1 / rate)
    source *= (1 - np.exp(-(hz / 180) ** 2)) * np.exp(-(hz / 3900) ** 2)
    t = np.arange(rate * 3) / rate
    response = (1 - np.exp(-40 * t)) * np.exp(-2.7 * t)
    for early, late in ((.033, .059), (.042, .071)):
        # 난수는 공간의 반사 계수에만 쓴다. 입력이 없으면 잔향도 없다.
        impulse = rng.standard_normal(len(t)) * response
        impulse *= .86 / np.sqrt(np.sum(impulse ** 2))
        impulse[round(early * rate)] += .39
        impulse[round(late * rate)] -= .23
        spectrum = np.fft.rfft(impulse, frames)
        yield np.fft.irfft(source * spectrum, frames)


def arrange(data, rate):
    beat = 60 / data['bpm']
    frames = round(rate * data['duration'])
    dry = np.zeros((frames, 2))
    send = np.zeros(frames)
    echo = np.zeros(frames)

    def play(name, midi, position, length, level, pan=0, wet=0):
        sound = level * instrument(name, midi, length * beat, rate)
        start = round(position * beat * rate) % frames
        angle = (pan + 1) * pi / 4
        # 꼬리는 자르지 않고 맨 앞에 이어서 더한다.
        while sound.size:
            count = min(frames - start, len(sound))
            part = slice(start, start + count)
            dry[part, 0] += sound[:count] * cos(angle)
            dry[part, 1] += sound[:count] * sin(angle)
            send[part] += sound[:count] * wet
            if name == 'keys':
                echo[part] += sound[:count]
            sound = sound[count:]
            start = 0

    for i, ((angle, increase, lead), (chord, answer), pulse, touch) in enumerate(
            zip(data['bars'], PARTS, PULSE, TOUCH, strict=True)):
        start = 4 * i
        side = sin(angle * pi / 180)
        phrase = ((0, lead),) + answer
        for j, (at, note) in enumerate(phrase):
            until = phrase[j + 1][0] if j + 1 < len(phrase) else 4
            swing = .036 if at % 1 == .5 else 0
            strength = 1 if not j else (.64 if at % 1 else .73) + .06 * sin(i + j)
            play('keys', note, start + at + swing, .83 * (until - at),
                 .252 * touch * strength, .18 * side, .33)

        # 연구자가 더 촘촘히 조사한 구간. 한 박 늦게 한 옥타브 위에서 메아리친다.
        if increase > 1100:
            play('string', lead + 12, start + 1.03, 1.7, .037 * touch, -.63 * side, .45)

        root, *voices = chord
        play('bass', root, start + .03, 3.48 - pulse * 1.17, .153 * touch)
        if pulse >= .5:
            play('bass', root + (12 if i % 3 else 0), start + 2.56, .82, .095)
        for k, note in enumerate(voices):
            pan = (-.68, .55, -.51, .73)[k]
            play('pad', note, start + .033 * k, 3.38, .048 * touch, pan, .31)
            play('string', note, start + .055 + .026 * k, 1.36, .047 * touch, pan * .75, .24)

        # 높은 쪽에서 낮은 쪽으로 한 번, 다음 마디에서는 반대로 뜯는다.
        pattern = (2, 1, 0, 3) if i % 2 == 0 else (1, 2, 3, 0)
        for k, at in enumerate((.56, 1.27, 2.03, 3.05)):
            if (pulse > .3 or k in (0, 2)) and i not in (9, 23):
                note = voices[pattern[k]] + (12 if k == 2 and pulse > .6 else 0)
                play('string', note, start + at, .86, .066 * touch, -.47, .35)

        if pulse:
            play('kick', 33, start, .65, .187 * pulse)
            if i % 4 != 3:
                play('kick', 33, start + (2.55 if i % 2 else 2), .58, .139 * pulse)
            for at in (1.026, 3.032):
                play('rim', 55, start + at + .007 * sin(4 * i + at), .3, .057 * pulse, .27, .32)
            for eighth in range(1, 8):
                at = eighth * .5 + .047 * (eighth % 2)
                strength = .6 + .4 * (eighth % 2) + .12 * sin(i + eighth)
                play('brush', 87, start + at, .24, .014 * pulse * strength, -.34, .12)

    for channel, reverb in enumerate(room(send, rate)):
        dry[:, channel] += reverb
        offset = round((.75 + .5 * channel) * beat * rate)
        dry[:, channel] += (.148 - .04 * channel) * np.roll(echo, offset)

    return master(1.206 * dry, rate)


def master(dry, rate):
    # 북과 건반이 겹쳐 유난히 큰 순간의 앞뒤만 살짝 줄인다.
    # 좌우에 같은 곡선을 써서 음상의 위치와 파형을 보존한다.
    gain = np.ones(len(dry))
    amplitude = np.max(np.abs(dry), axis=1)
    width = round(.073 * rate)
    shoulder = .5 + .5 * np.cos(np.linspace(-pi, pi, 2 * width + 1))
    for center in np.flatnonzero(amplitude > .57):
        left, right = max(0, center - width), min(len(dry), center + width + 1)
        taper = shoulder[left - center + width:right - center + width]
        local = 1 - taper * (1 - .57 / amplitude[center])
        gain[left:right] = np.minimum(gain[left:right], local)
    dry *= gain[:, None]

    # 양끝 1 ms는 0, 그 안쪽 8 ms는 코사인 곡선으로 연결한다.
    edge = round(.009 * rate)
    ramp = .5 - .5 * np.cos(np.maximum(0, np.linspace(-1 / 8, 1, edge)) * pi)
    dry[:edge] *= ramp[:, None]
    dry[-edge:] *= ramp[::-1, None]
    return dry


def measure(path, data, rate):
    """MP3를 다시 풀어 길이, 첫 박의 음, 음량과 이음매를 확인한다."""
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-i', str(path)]
    stream = subprocess.check_output(cmd + ['-v', 'error', '-f', 'f32le', 'pipe:1'])
    pcm = np.frombuffer(stream, dtype='<f4').reshape(-1, 2)
    if len(pcm) != round(data['duration'] * rate):
        raise ValueError('악보와 재생 길이가 다릅니다.')

    # 각 마디의 첫 0.5초에서 A3~C5의 반음 중 가장 강한 기본음을 찾는다.
    notes = np.arange(57, 73)
    bins = np.rint(2 * 440 * 2 ** ((notes - 69) / 12)).astype(int)
    window = np.hanning(rate // 2)
    for i, (angle, _, expected) in enumerate(data['bars']):
        offset = round(i * data['barSeconds'] * rate)
        mono = pcm[offset:offset + len(window)].mean(axis=1)
        spectrum = np.abs(np.fft.rfft(mono * window, n=2 * rate))
        heard = notes[np.argmax(spectrum[bins])]
        if heard != expected:
            raise ValueError(f'{angle}°의 첫 음이 MIDI {expected} 대신 {heard}로 들립니다.')

    jump = np.max(np.abs(pcm[-1] - pcm[0]))
    result = subprocess.run(cmd + ['-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                            check=True, capture_output=True, text=True)
    levels = json.loads(result.stderr[result.stderr.rfind('{'):result.stderr.rfind('}') + 1])
    loudness, peak = float(levels['input_i']), float(levels['input_tp'])
    print(f'첫 박 {len(data["bars"])}개 확인, {len(pcm) / rate:g} s, '
          f'{path.stat().st_size:,} bytes, {loudness:g} LUFS, '
          f'{peak:g} dBTP, LRA {levels["input_lra"]} LU, 이음매 {jump:.6f}')
    if not (-20 < loudness < -17 and peak < -1 and jump < .003):
        raise ValueError('라디오의 다른 곡과 음량, 피크, 이음매를 비교해 주세요.')
