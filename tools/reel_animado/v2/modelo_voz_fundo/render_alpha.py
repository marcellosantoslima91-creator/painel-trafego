import sys, subprocess, os
from playwright.sync_api import sync_playwright
src=os.path.abspath(sys.argv[1]); bg=sys.argv[2]; out=sys.argv[3]; keys=os.environ.get("KEYS")
FPS=30
HIDE="""document.documentElement.style.background='transparent';document.body.style.background='transparent';
['bgwrap','city'].forEach(i=>{const e=document.getElementById(i);if(e)e.style.display='none'});
document.querySelectorAll('body > div.abs').forEach(e=>{if(!e.classList.contains('scene'))e.style.display='none'});
document.getElementById('snow').style.display='none';"""
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file://"+src); pg.wait_for_timeout(600); pg.evaluate(HIDE)
    D=pg.evaluate("window.D")
    if keys:
        for t in map(float,keys.split()):
            pg.evaluate(f"setTime({t})"); pg.screenshot(path=f"/tmp/ov_{t}.png",omit_background=True)
            subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(t),"-i",bg,"-i",f"/tmp/ov_{t}.png","-filter_complex","[0][1]overlay","-frames:v","1",f"{out}_key_{t}.jpg"],check=True)
        b.close(); sys.exit(0)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-i",bg,"-f","image2pipe","-framerate",str(FPS),"-c:v","png","-i","-",
        "-filter_complex","[0:v][1:v]overlay=shortest=1,format=yuv420p[v]","-map","[v]","-c:v","libx264","-crf","18","-preset","veryfast","-r",str(FPS),out],stdin=subprocess.PIPE)
    for f in range(round(D*FPS)):
        pg.evaluate(f"setTime({f/FPS})"); p.stdin.write(pg.screenshot(type="png",omit_background=True))
    p.stdin.close(); assert p.wait()==0
    b.close()
print("ok")
