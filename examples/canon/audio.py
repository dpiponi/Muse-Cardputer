"""Stream a minute of stereo PCM to disk, keeping only overlapping sounds."""
from array import array
from collections import deque
from math import exp, sin, tau
from random import Random
import sys
import wave

RATE = 22050


def _voice(midi, voice, sustain, organ, beat):
    omega = tau*440*2**((midi-69)/12)
    for i in range(round((sustain+1.5)*RATE)):
        t = i/RATE
        p = omega*t
        if organ:
            env = (1-exp(-t/.035))*exp(-max(0, t-.93*sustain)/.23)
            tone = sin(p)+.39*sin(2*p)+.16*sin(4*p)
            if voice == 0:
                tone += .37*sin(1.005*p)+.14*sin(3*p)
            elif voice == 1:
                tone += .52*sin(.995*p)+.32*sin(3*p)
            else:
                tone += .55*sin(2*p)+.31*sin(3*p)
            env *= .72+.28*sin(tau*t/beat+tau/4)
        else:
            env = (1-exp(-t/.012))*exp(-.69*t-max(0, t-sustain)/.14)
            if voice == 0:
                tone = sin(p+.45*exp(-5*t)*sin(2*p))+.24*sin(2.002*p)
            elif voice == 1:
                tone = sin(p)+.38*sin(2*p)+.24*sin(3*p)
            else:
                tone = .82*sin(p)+.51*sin(2*p)+.22*sin(4*p)
        yield tone*env


def _bell():
    partials = ((.5, .34), (1, 1), (2, .48), (2.4, .28), (3.01, .32), (5.43, .12))
    for i in range(6*RATE):
        t = i/RATE
        yield .35*(1-exp(-t/.004))*sum(g*sin(tau*146.83*r*t)*exp(-t*r*.39)
                                         for r, g in partials)


def _drum(hz, rng):
    for i in range(round(.8*RATE)):
        t = i/RATE
        hit = sin(tau*hz*t+9*(1-exp(-t*34)))+.32*rng.gauss(0, 1)*exp(-t*35)
        yield hit*exp(-t*7)*(1-exp(-t*800))


def render(stream, arrivals, organ, path):
    beat = 60/(96 if organ else 112)
    fade = 2 if organ else (1 if arrivals else 3)
    echoes = ((.053, .18), (.097, .16), (.167, .17), (.281, .16),
              (.39, .15), (.63, .11), (.91, .08)) if organ else (
                  (.081, .12), (.19, .09), (.37, .07))
    taps = [(2*round(delay*RATE), gain) for delay, gain in echoes]
    rng = Random(3)
    history = deque(maxlen=9)
    buf = array('f', [0])*(16*RATE)

    def mix(samples, left, right, offset=0):
        j = 2*round(offset*beat*RATE)
        for x in samples:
            buf[j] += left*x
            buf[j+1] += right*x
            j += 2

    with wave.open(str(path), 'wb') as out:
        out.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        start = 0
        for bar in range(24 if organ else 28):
            for k, offset in enumerate((0, 1.5, 2, 3)):
                tick = 4*bar+k
                if arrivals and tick > arrivals[-1]:
                    break
                history.appendleft(next(stream))
                length = (1.5, .5, 1, 1)[k]*(1 if organ else .89)
                if tick in arrivals:
                    if organ:
                        mix(_bell(), 1, 1, offset)
                    if tick == arrivals[-1]:
                        length = 4
                for v in range(min(bar+1, 3)):
                    note = history[4*v]-12*v
                    gain = (.33, .33, .48)[v] if organ else (1, .71, .88, .78)[k]
                    l, r = ((1, .55), (.55, 1), (.8, .8))[v]
                    mix(_voice(note, v, length*beat, organ, beat), gain*l, gain*r, offset)
            if organ and 4 <= bar < 23:
                for pos, hz, gain in ((0, 52, .82), (2, 81, .45), (3.5, 94, .24)):
                    if pos != 3.5 or bar % 2:
                        mix(_drum(hz, rng), gain, gain, pos)

            end = round((bar+1)*4*beat*RATE)
            size = 2*(end-start)
            pcm = array('h')
            for j in range(0, size, 2):
                l, r = buf[j], buf[j+1]
                for lag, gain in taps:
                    buf[j+lag] += gain*r
                    buf[j+lag+1] += gain*l
                level = (5800 if organ else 4200)*min(1, (60*RATE-start-j//2)/(fade*RATE))
                pcm.append(max(-32768, min(32767, round(level*l))))
                pcm.append(max(-32768, min(32767, round(level*r))))
            if sys.byteorder == 'big':
                pcm.byteswap()
            out.writeframesraw(pcm.tobytes())
            del buf[:size]
            buf.extend(array('f', [0])*size)
            start = end
