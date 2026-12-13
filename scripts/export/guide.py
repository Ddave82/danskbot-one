"""Typeset the three-page product guide using the same artwork as the site."""
from pathlib import Path
import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader

root,hero=map(Path,sys.argv[1:])
W,H=A4
ink='#18191b'
muted='#505256'
red='#c51c32'
white='#ffffff'

def label(x,y,text,size=11,colour=ink,bold=False):
    pdf.setFillColor(HexColor(colour))
    pdf.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    pdf.drawString(x,H-y,text)

def body(x,y,text,width=475,size=13,colour=muted):
    lines=simpleSplit(text,'Helvetica',size,width)
    for i,line in enumerate(lines):
        label(x,y+size*1.4*i,line,size,colour)
    return y+size*1.4*len(lines)

def block(x,y,w,h,colour):
    pdf.setFillColor(HexColor(colour))
    pdf.rect(x,H-y-h,w,h,stroke=0,fill=1)

def image(path,x,y,w,h):
    pdf.drawImage(str(path),x,H-y-h,width=w,height=h,mask='auto')

def mast(n,dark=False):
    colour=white if dark else ink
    block(37,34,22,16,red)
    block(44,34,2.4,16,white)
    block(37,40.8,22,2.4,white)
    label(67,48,'DanskBot',16,colour,True)
    label(476,47,'Be Here Studio',11,colour)
    if n>1:
        label(37,808,tr('DanskBot One    /    Designkoncept','DanskBot One    /    Design concept'),10,colour)
        label(522,808,f'0{n} / 03',10,colour)

for language in ['da','en']:
    def tr(da,en):
        return en if language=='en' else da

    dst=root/('danskbot-'+language+'.pdf')
    pdf=Canvas(str(dst),pagesize=A4,pageCompression=1)
    pdf.setAuthor('Be Here Studio')
    pdf.setTitle('DanskBot One | '+tr('Produktark','Product guide'))
    block(0,0,W,H,'#efefed')
    mast(1)
    label(35,145,'DanskBot One',62,ink,True)
    label(38,194,tr('Fremtiden flytter ind.','The future moves in.'),26)
    label(39,229,tr('Designkoncept   /   Humanoid husholdningsrobot','Design concept   /   Humanoid household robot'),12,muted)
    image(hero,0,H-W,W,W)
    pdf.showPage()

    mast(2)
    label(36,126,tr('Mere tid til hinanden.','More time for each other.'),40,ink,True)
    body(38,164,tr('Forestil dig en morgen, hvor du kan blive ved bordet lidt længere, mens One tager af bordet. Den tanke er udgangspunktet for vores vision om en hjælpende hånd i hjemmet.',
        'Imagine lingering over breakfast while One clears the table. That small moment is where our idea for a helping hand around the home began.'),499)
    image(root/'images/campaign/home.jpg',0,237,W,W*9/16)
    label(37,624,tr('Formet til hjemmet','At home by design'),20,ink,True)
    y=body(38,656,tr('Den lysegrå skal får en varm tone i dagslyset. Mørke led bryder silhuetten, og et lille Dannebrog følger brystets runding.',
        'Daylight brings out the warmth of the pale grey shell. Graphite joints define the silhouette. A small Danish flag follows the curve of the chest.'),310)
    body(38,y+16,tr('Tre små linser følger visirets overkant. Fra siden indrammer en lysring hovedets profil.',
        'Three lenses follow the upper edge of the visor. From the side, a ring of warm light outlines the head.'),310)
    image(root/'images/v67/profile.jpg',381,603,177,177)
    pdf.showPage()

    block(0,0,W,H,'#0e1115')
    mast(3,True)
    label(36,130,tr('Under skallen.','Beneath the shell.'),46,white,True)
    body(38,166,tr('Tre billeder fra samme vinkel viser forbindelsen mellem overfladen og de dele, der kunne ligge bag den.',
        'Three views from one angle show how the shell could fit around the components beneath it.'),485,13,'#c7cace')
    states=[
        ('shell',tr('Serviceklappen','Service hatch'),tr('Den smalle fuge lige under flaget følger brystets form.','A fine seam follows the curve of the chest just below the flag.')),
        ('xray',tr('Gennem skallen','Through the shell'),tr('Med en effekt som mat glas kan du se køleribberne og kablerne bag fronten.','A frosted glass effect reveals cooling fins and cables behind the front panel.')),
        ('board',tr('Bundkortet','Motherboard'),tr('Her er klappen løftet og køleprofilen flyttet til siden, så du kan se bundkortet.','The hatch is raised and the heat sink moved aside to show the board.'))]
    for i,(name,title,copy) in enumerate(states):
        x=24+i*185
        image(root/f'images/inside/{name}.jpg',x,230,178,213.6)
        label(x+7,481,f'0{i+1}',10,'#91e6f9',True)
        label(x+7,509,title,15,white,True)
        body(x+7,535,copy,156,11.5,'#c7cace')
    block(37,659,521,1,'#47484a')
    label(37,696,tr('Om konceptet','About the concept'),15,white,True)
    body(37,722,tr('DanskBot One er en fiktiv husholdningsrobot fra Be Here Studio. Billederne er 3D-visualiseringer. Funktionerne og opbygningen er idéer, der endnu ikke er afprøvet. One er ikke til salg.',
        'DanskBot One is a fictional household robot by Be Here Studio. The images are 3D renderings. The functions and internal layout are untested concepts. One is not available for purchase.'),495,12,'#c7cace')
    pdf.showPage()
    pdf.save()
    doc=PdfReader(dst)
    assert len(doc.pages)==3 and all('DanskBot' in p.extract_text() for p in doc.pages)
    print(language,dst.stat().st_size)

    import pypdfium2 as pdfium
    with pdfium.PdfDocument(dst) as pages:
        proof=Path(__file__).resolve().parents[2]/'tmp/pdfs'
        proof.mkdir(parents=True,exist_ok=True)
        for i in range(len(pages)):
            page=pages[i]
            if i==0:
                page.render(scale=.9999).to_pil().save(root/f'images/campaign/cover-{language}.jpg',quality=95)
            page.render(scale=.65).to_pil().save(proof/f'review-{language}-{i+1}.png')
            page.close()
