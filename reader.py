import io, os, re, shutil, subprocess
from pathlib import Path
from decimal import Decimal
import fitz
from PIL import Image, ImageOps

def engine():
    for candidate in [os.getenv('TESSERACT_CMD'),shutil.which('tesseract'),
                      *[Path(os.environ[v])/'Tesseract-OCR'/'tesseract.exe' for v in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA') if v in os.environ]]:
        if candidate and Path(candidate).is_file():return str(candidate)
    return None

def ocr(image):
    exe=engine()
    if not exe: raise ValueError('OCR unavailable. Install Tesseract OCR with English, then restart. You can also paste de-identified text.')
    if image.width*image.height>25_000_000:raise ValueError('Image exceeds 25 megapixels. Crop or resize the image.')
    image=ImageOps.exif_transpose(image)
    if 'A' in image.getbands():
        base=Image.new('RGB',image.size,'white')
        base.paste(image,mask=image.getchannel('A'));image=base
    image=ImageOps.autocontrast(image.convert('L'))
    image.thumbnail((3200,3200))
    buf=io.BytesIO();image.save(buf,format='PNG')
    try:
        data=subprocess.run([exe,'stdin','stdout','-l','eng','--psm','6'],input=buf.getvalue(),capture_output=True,timeout=35,check=True)
    except (OSError,subprocess.SubprocessError):
        raise ValueError('OCR could not finish. Check Tesseract English language data or paste de-identified text.')
    return data.stdout.decode('utf-8','replace').strip()

def extract(raw,mime):
    pages=[];warnings=[]
    if mime=='application/pdf':
        with fitz.open(stream=raw,filetype='pdf') as doc:
            if doc.needs_pass:raise ValueError('Unlock the PDF before uploading.')
            if len(doc)>20:raise ValueError('Maximum 20 pages per document.')
            for n,p in enumerate(doc,1):
                text=p.get_text(sort=True).strip()
                large=any((fitz.Rect(i['bbox']) & p.rect).get_area()>p.rect.get_area()*.2 for i in p.get_image_info())
                if not text or (large and not any(parse_row(line) for line in text.splitlines())):
                    try:
                        zoom=min(3,3100/max(p.rect.width,p.rect.height,1))
                        pix=p.get_pixmap(matrix=fitz.Matrix(zoom,zoom),alpha=False,colorspace=fitz.csRGB)
                        scan=ocr(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
                        if scan:
                            text=scan if not text or text in scan else text+'\n[OCR transcription]\n'+scan
                            warnings.append(f'Page {n}: OCR used. Check the original for errors and duplicate text.')
                        else:warnings.append(f'Page {n}: no readable scan text. Check the original.')
                    except ValueError as e:warnings.append(f'Page {n}: {e}')
                pages.append({'page':n,'text':text})
    else:
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ('JPEG','PNG'):raise ValueError('Use JPEG or PNG.')
            pages.append({'page':1,'text':ocr(im)})
        warnings.append('OCR used. Verify every extracted value against the original.')
    if not any(p['text'].strip() for p in pages):
        raise ValueError('No readable text. '+(' '.join(warnings)[:175] if warnings else 'Try a sharper scan or paste de-identified text.'))
    return pages,warnings

NUM=r'[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
UNIT=r'(?:[x×]?\s*10\^?\d{1,2}/[A-Za-zµμ]+|[A-Za-zµμ%/][A-Za-z0-9µμ%/^³².]{0,22})'
RANGE=rf'(?:{NUM}\s*(?:[-–—]|to)\s*{NUM}|(?:[<>]=?|≤|≥)\s*{NUM})'
FLAG=r'(?:high|low|H|L|\*)'
PATTERNS=[re.compile(rf'^(?P<name>[A-Za-z][A-Za-z0-9 ()/._%+,&-]{{0,70}}?)\s*:?\s+(?P<value>{NUM})\s*(?:(?P<flag>{FLAG})\s+)?'+tail+rf'(?:\s+(?P<end>{FLAG}))?$',re.I)
          for tail in [rf'(?P<unit>{UNIT})\s+(?P<range>{RANGE})',rf'(?P<range>{RANGE})\s+(?P<unit>{UNIT})']]
def number(s):return Decimal(s.replace(',',''))
def parse_row(line):
    text=' '.join(line.replace('|',' ').split())
    for pattern in PATTERNS:
        m=pattern.fullmatch(text)
        if not m:continue
        name,value,unit,interval=m.group('name','value','unit','range')
        if unit.lower() in ('h','l','high','low','to','and','ref','range','result'):continue
        val=number(value)
        one=re.fullmatch(rf'([<>]=?|≤|≥)\s*({NUM})',interval)
        lo=hi=''
        if one:
            op,num=one.groups();bound=number(num)
            if op.startswith('<') or op=='≤':
                hi=num;status='High' if val>bound or (val==bound and op=='<') else 'Within range'
            else:
                lo=num;status='Low' if val<bound or (val==bound and op=='>') else 'Within range'
        else:
            lo,hi=re.fullmatch(rf'({NUM})\s*(?:[-–—]|to)\s*({NUM})',interval,re.I).groups()
            if number(lo)>number(hi):return None
            status='Low' if val<number(lo) else 'High' if val>number(hi) else 'Within range'
        for flag in [m['flag'],m['end']]:
            if flag and flag!='*' and flag[0].upper()!=status[0]:return None
        return dict(name=name.strip(),value=value,unit=unit.strip(),reference=interval,lo=lo,hi=hi,status=status)
    return None
