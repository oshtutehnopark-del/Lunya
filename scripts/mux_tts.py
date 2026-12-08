import httpx, json, subprocess, wave, os, time
def make(lines, out, speaker=0, pitch=1.10, tempo=1.08):
    os.makedirs(out, exist_ok=True); dur={}
    for i,t in lines.items():
        for a in range(5):
            r=httpx.post("https://service.muxlisa.uz/api/v2/tts", json={"text":t,"speaker":speaker}, timeout=120)
            if r.status_code==200 and r.content[:4]==b"RIFF": break
            print("retry",i,r.status_code,r.text[:80],flush=True); time.sleep(5)
        raw=f"{out}/raw{i}.wav"; open(raw,"wb").write(r.content)
        af=(f"aresample=44100,asetrate={int(44100*pitch)},aresample=44100,atempo={tempo/pitch:.4f},"
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            "highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16")
        subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",af,"-ar","44100","-ac","1","-sample_fmt","s16",f"{out}/l{i}.wav"],check=True)
        with wave.open(f"{out}/l{i}.wav") as w: dur[i]=w.getnframes()/w.getframerate()
        print(i, round(dur[i],2), t, flush=True)
    json.dump(dur, open(f"{out}/dur.json","w"))
