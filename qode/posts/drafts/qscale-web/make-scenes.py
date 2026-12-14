import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
I="/usr/share/fonts/opentype/inter/"; M="/usr/share/fonts/truetype/jetbrains-mono/"
def f(n,s): return ImageFont.truetype(I+n,s)
def m(n,s): return ImageFont.truetype(M+n,s)
ACC=(96,165,250); NAVY=(9,16,32); CARD=(20,30,52); LINE=(44,60,92); WH=(240,244,250); GR=(150,165,190); GREEN=(74,222,128)
out=sys.argv[1]; src=sys.argv[2]
def bg():
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line((x,0,x,H),fill=(14,23,42))
    for y in range(0,H,60): d.line((0,y,W,y),fill=(14,23,42))
    glow=Image.new("L",(W,H),0); ImageDraw.Draw(glow).ellipse((140,180,940,980),fill=90)
    glow=glow.filter(ImageFilter.GaussianBlur(160))
    im=Image.composite(Image.new("RGB",(W,H),(30,58,120)),im,glow)
    return im
def browser(d,box,url="app.perusahaan-anda/timbang"):
    x0,y0,x1,y1=box
    d.rounded_rectangle(box,radius=28,fill=CARD,outline=LINE,width=3)
    d.rounded_rectangle((x0,y0,x1,y0+70),radius=28,fill=(28,40,66))
    d.rectangle((x0,y0+40,x1,y0+70),fill=(28,40,66))
    for i,c in enumerate([(248,113,113),(250,204,21),(74,222,128)]):
        d.ellipse((x0+28+i*34,y0+24,x0+48+i*34,y0+44),fill=c)
    d.rounded_rectangle((x0+150,y0+16,x1-30,y0+54),radius=19,fill=(14,22,40))
    d.text((x0+172,y0+22),url,font=f("Inter-Regular.otf",24),fill=GR)
    return y0+70
def scale_draw(d,cx,cy,w=420,item=True):
    # simple scale + camera illustration
    d.rounded_rectangle((cx-w//2,cy,cx+w//2,cy+60),radius=14,fill=(170,180,196))
    d.rounded_rectangle((cx-w//2+30,cy-14,cx+w//2-30,cy+4),radius=6,fill=(210,218,230))
    d.rounded_rectangle((cx-110,cy+18,cx+110,cy+48),radius=6,fill=(12,20,36))
    if item:
        d.rounded_rectangle((cx-70,cy-64,cx+70,cy-14),radius=10,fill=(234,190,72),outline=(250,214,120),width=3)
s=0
def save(im):
    global s; s+=1; im.save(f"{out}/scene-{s:02d}.jpg",quality=92)
# 1 hook: browser with scale reading
im=bg(); d=ImageDraw.Draw(im)
top=browser(d,(90,230,990,1060))
d.text((140,top+40),"Pencatatan Emas",font=f("Inter-Bold.otf",40),fill=WH)
d.text((140,top+96),"Berat",font=f("Inter-Medium.otf",28),fill=GR)
d.text((140,top+130),"12,48 g",font=f("InterDisplay-Bold.otf",120),fill=WH)
d.rounded_rectangle((140,top+290,330,top+340),radius=25,fill=(22,78,52)); d.text((166,top+298),"STABIL",font=f("Inter-Bold.otf",30),fill=GREEN)
scale_draw(d,540,top+560)
save(im)
# 2 camera permission (real screenshot)
im=bg(); d=ImageDraw.Draw(im)
top=browser(d,(90,230,990,1060))
shot=Image.open(f"{src}/image1.png").convert("RGB")
r=800/shot.width; shot=shot.resize((800,int(shot.height*r)),Image.LANCZOS)
im.paste(shot,(140,top+70))
save(im)
# 3 serial port (real screenshot, device list blurred)
im=bg(); d=ImageDraw.Draw(im)
shot=Image.open(f"{src}/image2.jpg").convert("RGB").crop((46,0,946,890))
reg=(44,105,857,742); blur=shot.crop(reg).filter(ImageFilter.GaussianBlur(14)); shot.paste(blur,reg[:2])
sd=ImageDraw.Draw(shot)
sd.rounded_rectangle((54,262,847,330),radius=8,fill=(30,58,110),outline=ACC,width=4)
sd.text((78,278),"USB Serial  -  Qscale",font=f("Inter-SemiBold.otf",30),fill=WH)
r=900/shot.width; shot=shot.resize((900,int(shot.height*r)),Image.LANCZOS)
im.paste(shot,(90,260))
save(im)
# 4 weight capture
im=bg(); d=ImageDraw.Draw(im)
top=browser(d,(90,230,990,1060))
d.text((140,top+40),"Taruh barang di timbangan",font=f("Inter-SemiBold.otf",36),fill=WH)
scale_draw(d,540,top+330)
d.rounded_rectangle((140,top+480,940,top+580),radius=16,fill=(14,22,40),outline=ACC,width=3)
d.text((170,top+500),"Berat:  12,48 g",font=m("JetBrainsMono-Bold.ttf",48),fill=WH)
d.rounded_rectangle((140,top+620,400,top+700),radius=40,fill=ACC); d.text((190,top+638),"Timbang",font=f("Inter-Bold.otf",36),fill=NAVY)
d.text((520,top+640),"> stabil, tercatat",font=m("JetBrainsMono-Regular.ttf",34),fill=GREEN)
save(im)
# 5 photo evidence
im=bg(); d=ImageDraw.Draw(im)
top=browser(d,(90,230,990,1060))
d.rounded_rectangle((140,top+40,940,top+470),radius=18,fill=(30,40,60))
d.rectangle((140+300,top+40,140+500,top+470),fill=(36,48,72))
scale_draw(d,540,top+340,w=360)
for (x,y) in [(160,top+60),(900,top+60),(160,top+430),(900,top+430)]:
    d.line((x,y,x+(20 if x<500 else -0),y),fill=WH,width=4)
d.rounded_rectangle((160,top+60,250,top+100),radius=8,fill=(220,38,38)); d.text((174,top+64),"REC",font=f("Inter-Bold.otf",26),fill=WH)
d.text((140,top+510),"Foto bukti",font=f("Inter-Medium.otf",30),fill=GR)
d.text((140,top+552),"tersimpan bersama data berat",font=f("Inter-SemiBold.otf",38),fill=WH)
d.rounded_rectangle((140,top+630,220,top+700),radius=14,fill=(22,78,52)); d.text((158,top+634),"OK",font=f("Inter-Bold.otf",40),fill=GREEN)
save(im)
# 6 code
im=bg(); d=ImageDraw.Draw(im)
d.rounded_rectangle((90,260,990,1040),radius=28,fill=(12,18,32),outline=LINE,width=3)
code=[("// sambungkan ke sistem web Anda",GR),("const scale = new Qscale();",WH),("",WH),("scale.request();",WH),("",WH),("scale.capture().then(berat => {",WH),("  form.berat.value = berat;",ACC),("});",WH),("",WH),("scale.takePicture();",WH)]
y=320
for t,c in code:
    d.text((140,y),t,font=m("JetBrainsMono-Regular.ttf",38),fill=c); y+=68
save(im)
