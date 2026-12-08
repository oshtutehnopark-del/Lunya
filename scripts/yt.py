import json, os, sys, httpx
S="/tmp/claude-0/-home-user/96502a5f-267a-5e70-abdd-8e11d247afa6/scratchpad"
def token():
    t=json.load(open(f"{S}/.yt_token.json")); cid=open(f"{S}/.yt_client_id").read().strip()
    r=httpx.post("https://oauth2.googleapis.com/token", data={"client_id":cid,"refresh_token":t["refresh_token"],"grant_type":"refresh_token"}, timeout=60)
    r.raise_for_status(); return r.json()["access_token"]
def H(): return {"Authorization":"Bearer "+token()}
def channel():
    r=httpx.get("https://www.googleapis.com/youtube/v3/channels", params={"part":"snippet,statistics,status","mine":"true"}, headers=H(), timeout=60); return r.json()
def upload(path, title, desc, tags, privacy="public"):
    h=H(); meta={"snippet":{"title":title,"description":desc,"tags":tags,"categoryId":"27","defaultLanguage":"ru","defaultAudioLanguage":"ru"},
      "status":{"privacyStatus":privacy,"selfDeclaredMadeForKids":True,"containsSyntheticMedia":True,"embeddable":True}}
    size=os.path.getsize(path)
    r=httpx.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", headers={**h,"Content-Type":"application/json; charset=UTF-8","X-Upload-Content-Type":"video/mp4","X-Upload-Content-Length":str(size)}, content=json.dumps(meta).encode(), timeout=60)
    r.raise_for_status(); url=r.headers["Location"]
    with open(path,"rb") as f: r2=httpx.put(url, headers={**h,"Content-Type":"video/mp4"}, content=f.read(), timeout=600)
    return r2.json()
def thumb(vid, img):
    r=httpx.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", headers={**H(),"Content-Type":"image/jpeg"}, content=open(img,"rb").read(), timeout=120); return r.status_code, r.text[:200]
if __name__=="__main__":
    c=channel(); 
    for it in c.get("items",[]): print(it["id"], it["snippet"]["title"], it["statistics"].get("videoCount"), "videos", it["status"].get("madeForKids"))
    if "error" in c: print(c["error"].get("message"))
