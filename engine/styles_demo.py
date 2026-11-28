from PIL import Image
from .doctor import ROOT,MODELS,bake,encode
from .draw import frame,STYLES

def main():
    bake()
    beat=dict(title='Following an orbit',action='orbit',labels=['Central body','Orbiting body'],text='Watch the smaller body change direction as it moves around the centre.')
    sheet=Image.new('RGB',(4*240,426))
    for i,style in enumerate(STYLES):
        encode(ROOT/f'style-{style}.mp4',beat,style,300,360)
        sheet.paste(frame(beat,style,.35,MODELS,360).resize((240,426)),(240*i,0))
    sheet.save(ROOT/'styles.jpg')
if __name__=='__main__': main()
