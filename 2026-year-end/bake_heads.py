import json,base64,io,re,sys
sys.path.insert(0,'/home/user/atlas')
from PIL import Image, ImageDraw
sys.argv=["b","/tmp/x"]; import build
d=json.load(open('/mnt/user-data/uploads/Claude/Atlas 2026 Newsletter/atlas-assets.json'))
W,H,S=182,220,3  # 1x size, supersample
def slug(n): return re.sub(r'[^a-z]+','-',n.split(',')[0].lower()).strip('-')
for name,_,_,src in build.TEAM+build.EIRS:
    if src.startswith('@@LOCAL@@'): im=Image.open('images/'+src[9:])
    else: im=Image.open(io.BytesIO(base64.b64decode(d[src].split(',',1)[1])))
    im=im.convert('RGB')
    big=(W*S,H*S); im=im.resize(big,Image.LANCZOS)
    r=12*S; bw=1*S
    canvas=Image.new('RGB',big,'#FFFFFF')
    mask=Image.new('L',big,0); ImageDraw.Draw(mask).rounded_rectangle([0,0,big[0]-1,big[1]-1],r,fill=255)
    canvas.paste(im,(0,0),mask)
    ImageDraw.Draw(canvas).rounded_rectangle([0,0,big[0]-1,big[1]-1],r,outline='#D5DAE0',width=bw)
    out=canvas.resize((W*2,H*2),Image.LANCZOS)
    out.save(f'images/head-{slug(name)}.jpg',quality=88,optimize=True,progressive=True)
    print(slug(name))
