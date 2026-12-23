"""PNG frames -> assets/hero.json: {shot: [[webp, x, y, w, h], ...]} in the card's 860 x 1200 units, cropped to what is drawn."""
import base64,glob,io,json,os,re,sys
from PIL import Image
out={}
for f in sorted(glob.glob('out/*_??.png')):
    n=re.match(r'(\w+)_\d\d',os.path.basename(f)).group(1); im=Image.open(f).convert('RGBA'); k=860/im.width; b=im.getchannel('A').point(lambda a:255*(a>8)).getbbox(); c=im.crop(b)
    if n=='deck': c=c.resize((round(c.width*.32),round(c.height*.32)),Image.LANCZOS)
    o=io.BytesIO(); c.save(o,'WEBP',quality=50,alpha_quality=80,method=6)
    out.setdefault(n,[]).append([base64.b64encode(o.getvalue()).decode()]+[round(v*k,1) for v in (b[0],b[1],b[2]-b[0],b[3]-b[1])])
json.dump(out,open(sys.argv[1],'w'))
for n,a in out.items(): print(n,len(a),sum(len(x[0]) for x in a)//1024,'KB',a[-1][1:])
