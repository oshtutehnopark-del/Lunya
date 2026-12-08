import certifi; certifi.where=lambda: "/root/.ccr/ca-bundle.crt"
import asyncio, edge_tts, subprocess, json, sys, wave
def make(lines, out, voice="uz-UZ-MadinaNeural", pitch="+30Hz", rate="-8%"):
    dur={}
    for i,t in lines.items():
        mp=f"{out}/l{i}.mp3"; asyncio.run(edge_tts.Communicate(t, voice, pitch=pitch, rate=rate).save(mp))
        subprocess.run(["ffmpeg","-v","error","-y","-i",mp,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16","-ar","44100","-ac","1","-sample_fmt","s16",f"{out}/l{i}.wav"],check=True)
        with wave.open(f"{out}/l{i}.wav") as w: dur[i]=w.getnframes()/w.getframerate()
        print(i, round(dur[i],2), t, flush=True)
    json.dump(dur, open(f"{out}/dur.json","w"))
