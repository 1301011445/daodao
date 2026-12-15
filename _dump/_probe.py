import sys
try:
    from PIL import Image
except Exception as e:
    print("NOPIL",e); sys.exit(2)
for f in ["F:/Daodao/selfcheck_p8_stand.png","F:/Daodao/selfcheck_walk8_1.png"]:
    im=Image.open(f).convert("RGBA"); w,h=im.size; px=im.load()
    minx,miny,maxx,maxy=w,h,-1,-1; soft=0; tot=0
    for y in range(h):
        for x in range(w):
            a=px[x,y][3]
            if a>8:
                if x<minx: minx=x
                if x>maxx: maxx=x
                if y<miny: miny=y
                if y>maxy: maxy=y
                tot+=1
                if 8<a<247: soft+=1
    print("%s canvas=%dx%d bbox=(%d,%d)-(%d,%d) w=%d h=%d cx=%.1f canvas_cx=%.1f off=%.1f soft=%d/%d=%.1f%% bottomgap=%d" % (
        f.split("/")[-1], w,h,minx,miny,maxx,maxy,maxx-minx+1,maxy-miny+1,(minx+maxx)/2.0,w/2.0,(minx+maxx)/2.0-w/2.0,soft,tot,100.0*soft/max(1,tot),h-1-maxy))
