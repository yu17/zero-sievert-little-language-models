"""Generate the game's voice bank and offline player. Python stdlib + ffmpeg.
No recorded samples, game data, model downloads or network access.
"""
from array import array
import base64
import json
from math import cos, exp, pi, sin, sqrt, tanh
from pathlib import Path
from random import Random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'design' / 'voices'
RATE = 44100
# Resonances in Hz. Each syllable moves between two mouth shapes.
VOWEL = dict(a=(820,1280,2850), i=(345,2320,3200), e=(540,1990,2700),
             u=(370,890,2240), o=(550,970,2510), m=(285,1090,2350),
             n=(345,1540,2770), y=(420,1780,2620))
# A motif is a series of (onset, vowel pair, milliseconds, pitch contour in Hz,
# following gap in milliseconds). These are target listening pitches.
PARTS = {
    'deepseek': (1.14, 5.5, 'Round vowels with a little upward wobble', [
        [('m','uo',154,(305,400,337),20), ('b','ua',174,(314,381,470),0)],
        [('b','ou',118,(378,408,340),14), ('m','om',161,(350,329,255),0)],
        [('m','mu',202,(246,315,379),38), ('w','uo',147,(359,429,456),0)]]),
    'gpt': (1.01, 1.4, 'Low and measured, with a second thought', [
        [('h','ae',184,(246,300,271),24), ('l','ou',162,(262,247,196),0)],
        [('m','ma',125,(245,263,273),36), ('t','an',133,(275,246,206),0)],
        [('h','em',150,(237,247,216),88), ('b','ea',97,(240,278,275),20),
         ('t','ei',137,(273,306,325),0)]]),
    'claude': (1.10, 0.9, 'Crisp consonants and a dry downward finish', [
        [('t','ei',103,(374,349,339),37), ('l','an',137,(330,309,226),0)],
        [('k','ea',90,(355,336,300),15), ('t','en',90,(283,265,221),0)],
        [('h','mm',112,(278,260,244),80), ('t','ie',149,(309,367,344),0)]]),
    'gemini': (1.26, 4.2, 'Fast skipping notes, bright and curious', [
        [('p','ia',87,(384,451,489),12), ('k','ie',77,(428,472,412),9),
         ('r','ai',116,(390,555,590),0)],
        [('t','ia',80,(492,516,475),11), ('p','ei',104,(489,411,343),0)],
        [('n','ye',105,(330,376,440),16), ('r','ii',77,(481,514,480),18),
         ('p','io',139,(495,569,641),0)]])
}

# Two compact calls per companion plus three softer breaths. The calls are
# deliberately usable at either end of the game's pitch range.
EXTRA = {
    'deepseek': [
        [('b','ua',158,(325,458,343),0)],
        [('w','uo',110,(317,388,370),20), ('b','ou',114,(397,356,292),0)],
        [('h','ou',253,(344,306,229),0)],
        [('m','mo',137,(246,292,320),9), ('m','um',130,(329,266,245),0)],
        [('h','uo',90,(307,351,317),54), ('h','um',111,(284,276,234),0)]],
    'gpt': [
        [('h','an',179,(212,308,234),0)],
        [('d','oa',112,(253,290,286),35), ('m','en',134,(290,252,210),0)],
        [('h','am',245,(246,214,179),0)],
        [('m','mu',176,(207,238,213),33), ('m','mm',112,(217,202,180),0)],
        [('h','om',130,(220,225,199),62), ('h','em',112,(218,197,174),0)]],
    'claude': [
        [('t','ae',123,(369,302,227),0)],
        [('k','ia',86,(317,381,323),30), ('t','ai',106,(337,299,229),0)],
        [('h','en',174,(301,268,199),0)],
        [('m','mm',185,(244,292,204),0)],
        [('h','ee',99,(267,251,236),43), ('h','en',92,(243,223,197),0)]],
    'gemini': [
        [('n','ya',123,(398,615,501),0)],
        [('p','io',76,(414,559,491),20), ('r','ie',110,(497,537,409),0)],
        [('n','yu',193,(355,448,292),0)],
        [('m','mi',119,(369,447,535),0)],
        [('h','ia',82,(388,447,390),26), ('n','yu',105,(436,390,353),0)]]
}


def silence(ms):
    return [0.] * round(ms*RATE/1000)


def syllable(onset, vowels, ms, contour, gap, scale, vibrato, rng):
    # Excite parallel, moving formant filters with a differentiated glottal
    # pulse. A little air noise and lengthening nasal onsets soften the attacks.
    f0, f1, f2 = contour
    total = round(RATE*ms/1000)
    start, end = (VOWEL[c] for c in vowels)
    opening = dict(m='m', n='n', w='u', l='y', r='y').get(onset)
    last = prev = phase = 0.
    y1, y2 = [0.]*3, [0.]*3
    radii = [exp(-pi*b/RATE) for b in (140,205,305)]
    vals = []
    hard = onset in 'ptkbd'
    for j in range(total):
        t, u = j/RATE, j/total
        f = f0*(1-u)**2 + 2*f1*u*(1-u) + f2*u*u
        f *= 1 + .0025*sin(211*t) + vibrato*.0024*sin(2*pi*7.4*t)
        phase = (phase + f/RATE) % 1
        g = (1-cos(2*pi*phase/.69))*.5 if phase < .69 else 0
        noise = rng.uniform(-1,1)
        signal = (g-last)*RATE/(5*f) + .045*noise
        last = g
        if onset == 'h' and t < .042:
            signal = signal*min(1,t/.042) + .49*noise*(1-t/.042)
        if hard and t < .017:
            signal = (.48 if onset=='b' else 1.1)*noise*exp(-t*162)
        change = .5-.5*cos(pi*u)
        blend = min(1,t/(.044 if onset in 'mn' else .023))
        voice = 0.
        for k,(a,b,r,gain) in enumerate(zip(start,end,radii,(1.,.54,.24))):
            hz = a*(1-change)+b*change
            if opening:
                hz = VOWEL[opening][k]*(1-blend)+hz*blend
            omega = 2*pi*hz*scale/RATE
            value = (2*r*cos(omega)*y1[k] - r*r*y2[k] +
                     (1-r)*sin(omega)*signal)
            y2[k], y1[k] = y1[k], value
            voice += gain*value
        if hard and t<.014:
            voice += (.013 if onset=='b' else .04)*(noise-prev)*exp(-150*t)
        prev = noise
        env = min(1, t/(.002 if hard else .014), (ms/1000-t)/.027)
        if onset=='r' and .018<t<.034:
            env *= 1-.78*sin(pi*(t-.018)/.016)
        vals.append(voice*env*(1-.21*u))
    rms = sqrt(sum(x*x for x in vals)/len(vals))
    return [.55*tanh(x*.205/rms) for x in vals] + silence(gap)


def special(key, scale, vib, rng):
    """Gemini has separate native slots for alarm, injury and contentment."""
    if key in ('ouch','yelping'):
        contour = (546,866,326) if key=='ouch' else (421,915,571)
        return syllable('k','ia' if key=='ouch' else 'ae', 172 if key=='ouch' else 215,
                        contour,0,scale,vib*1.8,rng)
    if key in ('hiss','snap'):
        # Sharp sibilant onset followed by a falling, whispered vowel.
        ms=286 if key=='hiss' else 213
        out=syllable('h','ie',ms,(446,333,252),0,scale,vib,rng)
        low=high=0.
        for i,x in enumerate(out):
            n=rng.uniform(-1,1)
            low+=.37*(n-low)
            high+=.78*(n-high)
            u=i/len(out)
            env=min(1,u*24)*(1-u)**.65
            out[i]=env*(high-low+x*.84)
        return out
    if key in ('trill','rumble'):
        # A soft two-stroke purr, gently pulsing at 24 or 28 Hz.
        period = 28 if key=='trill' else 24
        out=syllable('m','mu' if key=='trill' else 'mm',604 if key=='trill' else 728,
                     (234,309,198) if key=='trill' else (203,163,172),0,scale,vib,rng)
        for i,x in enumerate(out):
            t=i/RATE
            pulse=sin(pi*period*t+.31*sin(15*t))**4
            env=sin(pi*i/len(out))**.42
            out[i]=(x+.033*sin(2*pi*146*t))*env*(.32+.88*pulse)
        return out
    raise ValueError(key)


def level(samples, db):
    rms=sqrt(sum(x*x for x in samples)/len(samples))
    gain=min(10**(db/20)/rms,.79/max(map(abs,samples)))
    return [x*gain for x in samples]


def encode(samples, codec, playback=1.0):
    pcm = array('h',(round(x*32767) for x in samples))
    if sys.byteorder != 'little':
        pcm.byteswap()
    audio = ['-c:a','libmp3lame','-b:a','128k','-f','mp3'] if codec=='mp3' else [
        '-c:a','libvorbis','-q:a','5','-f','ogg']
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-f','s16le','-ar',str(round(RATE/playback)),
                           '-ac','1','-i','pipe:0','-ar',str(RATE),*audio,'pipe:1'], input=pcm.tobytes(),
                          capture_output=True,check=True).stdout


def main():
    OUT.mkdir(exist_ok=True)
    chars = json.loads((ROOT/'content/characters.json').read_text())
    preview = (ROOT/'Preview.html').read_text().split('const data=',1)[1].split(';\nconst el=',1)[0]
    atlas = json.loads(preview)['atlas']
    banks = json.loads((ROOT/'content/voices.json').read_text())
    targets = {'bark':-20,'pant':-26,'meow':-20,'mew':-23,
               'hiss':-20,'screech':-19,'purr':-23}
    cards, reel, count = [], silence(125), 0
    for actor,(scale,vib,description,phrases) in PARTS.items():
        c=chars[actor]
        gestures=dict(zip(('hello','reply','question','quick','double','sigh','hum','puff'),
                          phrases+EXTRA[actor],strict=True))
        clips=[]
        for slot,keys in banks[c['like']].items():
            # The same bark plays around 1.25x in a normal greeting, lower
            # for a warning and higher for hurt. Bake in inverse compensation.
            rate=1.25 if slot=='bark' else 1.0
            for key in keys:
                rng=Random(actor+'-'+key)
                if key in gestures:
                    raw=[]
                    for part in gestures[key]:
                        raw+=syllable(*part,scale,vib,rng)
                else:
                    raw=special(key,scale,vib,rng)
                wave=silence(10)+level(raw,targets[slot])+silence(28)
                ogg=encode(wave,'ogg',rate)
                (OUT/f'{actor}-{key}.ogg').write_bytes(ogg)
                mp3=base64.b64encode(encode(wave,'mp3',rate)).decode()
                clips.append(dict(key=key,slot=slot,rate=rate,src=mp3))
                count+=1
                if key in ('hello','reply','question','hum','hiss','ouch','trill'):
                    reel+=wave+silence(185)
        reel+=silence(405)
        cards.append(dict(name=c['name'],color=c['color'],description=description,
                          art=atlas[actor]['adult']['idle']['src'],clips=clips))
    (OUT/'listening-reel.mp3').write_bytes(encode(reel,'mp3'))
    html=(ROOT/'tools/voices.html').read_text().replace('/* ROSTER */',json.dumps(cards,ensure_ascii=False))
    (OUT/'index.html').write_text(html)
    print(f'{count} clips, {len(reel)/RATE:.1f} s reel and offline player in {OUT}')


if __name__=='__main__':
    main()
