import subprocess, os, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P='/home/claude/painel-trafego/posts'
V={i:p for i,p in enumerate([P+'/2026-11-23-reel-cafe-3-erros/reel.mp4',P+'/2026-11-23-reel-resposta-rapida/reel.mp4',P+'/2026-11-24-reel-raio-certo/reel.mp4',P+'/2026-11-25-reel-impulsionar-mito/reel.mp4',P+'/2026-11-25-reel-oferta/reel.mp4',P+'/2026-11-26-reel-video-telemovel/reel.mp4',P+'/2026-11-27-reel-black-friday/reel.mp4',P+'/2026-11-28-reel-nao-mexer/reel.mp4',P+'/2026-11-29-reel-google-ou-meta/reel.mp4',P+'/2026-12-05-reel-a-ou-b/reel.mp4',P+'/2026-12-06-reel-a-ou-b-resposta/reel.mp4',P+'/2026-12-r-corrigir-anuncio/reel.mp4',P+'/2026-12-r-frase-resposta/reel.mp4',P+'/2026-12-r-perfil-antes-depois/reel.mp4',P+'/2026-12-r-pov-impulsionar/reel.mp4',P+'/2026-12-r-red-flags-gestor/reel.mp4',P+'/2026-12-r-tres-publicos/reel.mp4',P+'/reel-bastidores-briefing-ia/reel.mp4',P+'/2026-12-natal-gih/video.mp4','/home/claude/kmd_natal/Reel-Natal-KMD.mp4'])}
DUR={i:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p])) for i,p in V.items()}
B=60/124; FPS=30; W,H=1080,1920
os.makedirs('seg',exist_ok=True); os.makedirs('png',exist_ok=True)
ENC=['-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30','-an']
def ff(args,out):
    tmp=out+'.part.mp4'; subprocess.run(['ffmpeg','-y','-loglevel','error',*args,*ENC,tmp],check=True); os.rename(tmp,out)
def clipsrc(i,frac,d):
    t0=max(0,min(DUR[i]-d-0.05,DUR[i]*frac)); return ['-ss',f'{t0:.3f}','-t',f'{d:.3f}','-i',V[i]]
FONT=lambda n,s: ImageFont.truetype(n,s)
def text_png(path,lines,size=(W,H)):
    im=Image.new('RGBA',size,(0,0,0,0)); d=ImageDraw.Draw(im)
    for (txt,font,fs,y,fill,track) in lines:
        f=FONT(font,fs)
        # tracking
        if track:
            ws=[d.textlength(c,font=f) for c in txt]; tw=sum(ws)+track*(len(txt)-1); x=(size[0]-tw)/2
            for c,w in zip(txt,ws): d.text((x,y),c,font=f,fill=fill); x+=w+track
        else:
            tw=d.textlength(txt,font=f); d.text(((size[0]-tw)/2,y),txt,font=f,fill=fill)
    im.save(path)
def mask_png(path,lines):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for txt,fs,y in lines:
        f=FONT('anton.ttf',fs); tw=d.textlength(txt,font=f); d.text(((W-tw)/2,y),txt,font=f,fill=255)
    im.save(path)
segs=[]
def single(name,i,frac,d,flash=True,zoom=True):
    if os.path.exists(f'seg/{name}.mp4'): segs.append(f'seg/{name}.mp4'); return
    vf=f"scale=1134:2016,crop=1080:1920:'27*t/{d}':'48*t/{d}'" if zoom else "scale=1080:1920"
    if flash: vf+=",fade=in:st=0:d=0.10:color=white"
    out=f'seg/{name}.mp4'; ff([*clipsrc(i,frac,d),'-vf',vf+',setsar=1'],out); segs.append(out); return out
# --- A: intro masked 2026 RECAP (9 beats)
dA=9*B
mask_png('png/maskA.png',[('2026',470,330),('RECAP',330,920)])
text_png('png/introTxt.png',[("KMD MÍDIAS · O NOSSO ANO",'mont700.ttf',34,230,(255,255,255,255),10),("TRÁFEGO PAGO · CONTEÚDO · RESULTADOS",'mont500.ttf',28,1370,(255,90,95,255),6)])
# montage inside letters: 9 half-beat... use 9 cuts of 1 beat
parts=[(6,.4),(4,.3),(9,.5),(16,.6),(8,.3),(0,.5),(13,.6),(2,.3),(19,.8)]
for k,(i,fr) in enumerate(parts): ff([*clipsrc(i,fr,B),'-vf','scale=1080:1920,setsar=1'],f'seg/_a{k}.mp4')
open('seg/_a.txt','w').write(''.join(f"file '_a{k}.mp4'\n" for k in range(len(parts))))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','seg/_a.txt','-c','copy','seg/_amont.mp4'],check=True)
ff(['-i','seg/_amont.mp4','-loop','1','-i','png/maskA.png','-loop','1','-i','png/introTxt.png','-filter_complex',
    f"color=c=black:s=1080x1920:r=30:d={dA:.3f}[bg];[0:v]eq=saturation=1.3:contrast=1.1[m0];[1:v]format=gray[mk];[m0][mk]alphamerge[mt];[bg][mt]overlay=shortest=1[o1];[o1][2:v]overlay=shortest=1,scale=w='1080*(1+0.025*t/{dA:.3f})':h=-2:eval=frame,crop=1080:1920,fade=out:st={dA-0.12:.3f}:d=0.12:color=white,setsar=1",
    '-t',f'{dA:.3f}'],'seg/A.mp4'); segs.append('seg/A.mp4')
# --- B: 16 single cuts of 1 beat
cutsB=[(1,.15),(2,.5),(3,.45),(4,.25),(5,.6),(6,.7),(7,.25),(8,.2),(9,.3),(10,.3),(11,.3),(12,.3),(13,.25),(14,.7),(15,.25),(17,.45)]
for k,(i,fr) in enumerate(cutsB): single(f'B{k:02d}',i,fr,B)
# --- C: numbers (3 cards x 3 beats) over blurred clip
cards=[("+40","conteúdos criados",(11,.5)),("2","países: Portugal e Brasil",(16,.5)),("1","missão: pôr negócios a vender",(3,.6))]
for k,(big,small,(i,fr)) in enumerate(cards):
    text_png(f'png/C{k}.png',[(big,'anton.ttf',420,520,(255,255,255,255),0),(small.upper(),'mont700.ttf',40,1060,(255,214,140,255),3)])
    d=3*B
    ff([*clipsrc(i,fr,d),'-loop','1','-i',f'png/C{k}.png','-filter_complex',
        f"[0:v]scale=1080:1920,gblur=sigma=22,eq=saturation=1.2,drawbox=c=black@0.62:t=fill[b];[1:v]format=rgba,fade=in:st=0:d=0.18:alpha=1[t];[b][t]overlay=y='40*(1-min(t/0.3,1))':shortest=1,fade=in:st=0:d=0.08:color=white,setsar=1",'-t',f'{d:.3f}'],f'seg/C{k}.mp4'); segs.append(f'seg/C{k}.mp4')
# --- D: two 2x2 grids, 4 beats each
grids=[[(0,.6),(14,.3),(13,.7),(18,.8)],[(9,.6),(5,.35),(16,.8),(19,.5)]]
for g,items in enumerate(grids):
    d=4*B; ins=[]; fl=''
    for k,(i,fr) in enumerate(items):
        ins+=clipsrc(i,fr,d); fl+=f"[{k}:v]scale=536:952,pad=540:960:2:4:black[g{k}];"
    fl+="[g0][g1][g2][g3]xstack=inputs=4:layout=0_0|540_0|0_960|540_960,fade=in:st=0:d=0.1:color=white,setsar=1"
    ff([*ins,'-filter_complex',fl,'-t',f'{d:.3f}'],f'seg/D{g}.mp4'); segs.append(f'seg/D{g}.mp4')
# --- E: 8 half-beat cuts
cutsE=[(15,.6),(6,.3),(12,.6),(2,.7),(8,.6),(11,.75),(17,.75),(4,.6)]
for k,(i,fr) in enumerate(cutsE): single(f'E{k}',i,fr,B/2,flash=(k%2==0),zoom=False)
# --- F: outro 2027 masked + sempre a subir + logo (12 beats)
dF=12*B
mask_png('png/maskF.png',[('2027',520,360)])
logo=Image.open('logo_kmd.png').convert('RGBA'); lw=520; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
f=FONT('mont700.ttf',64); t='sempre a subir.'; tw=d.textlength(t,font=f); d.text(((W-tw)/2,1010),t,font=f,fill=(255,90,95,255))
f2=FONT('mont500.ttf',34); t2='Obrigado a quem cresceu connosco em 2026.'; tw=d.textlength(t2,font=f2); d.text(((W-tw)/2,1110),t2,font=f2,fill=(235,235,240,255))
im.alpha_composite(logo,((W-lw)//2,1380)); im.save('png/outroTxt.png')
ff([*clipsrc(19,.55,dF),'-loop','1','-i','png/maskF.png','-loop','1','-i','png/outroTxt.png','-filter_complex',
    f"color=c=black:s=1080x1920:r=30:d={dF:.3f}[bg];[0:v]scale=1080:1920,eq=saturation=1.4:contrast=1.1:brightness=0.12[m0];[1:v]format=gray[mk];[m0][mk]alphamerge[mt];[bg][mt]overlay=shortest=1[o1];[2:v]format=rgba,fade=in:st=0.9:d=0.5:alpha=1[tx];[o1][tx]overlay=shortest=1,fade=in:st=0:d=0.12:color=white,fade=out:st={dF-0.6:.3f}:d=0.6,setsar=1",'-t',f'{dF:.3f}'],'seg/F.mp4'); segs.append('seg/F.mp4')
# order
order=['seg/A.mp4']+[f'seg/B{k:02d}.mp4' for k in range(16)]+[f'seg/C{k}.mp4' for k in range(3)]+['seg/D0.mp4','seg/D1.mp4']+[f'seg/E{k}.mp4' for k in range(8)]+['seg/F.mp4']
open('seg/all.txt','w').write(''.join(f"file '{os.path.basename(s)}'\n" for s in order))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','seg/all.txt','-c','copy','video.mp4'],check=True)
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','video.mp4']))
print('video',D)
