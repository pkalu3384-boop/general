import tempfile, os, io
os.environ['MED_DATA_DIR']=tempfile.mkdtemp()
os.environ.pop('GEMINI_API_KEY',None)
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from app import app
c=TestClient(app)
assert c.get('/dashboard',follow_redirects=False).status_code==307
assert c.post('/api/demo/login',json={'email':'demo','password':'x'}).status_code==200
assert c.get('/dashboard').status_code==200
assert c.post('/api/sample',json={}).status_code==200
s=c.get('/api/state').json();assert len(s['reports'])==2
p=s['patients'][0]['id'];r=s['reports'][0];rid=r['id']
assert len(r['analysis']['rows'])==3,r['analysis']
assert len(c.get('/api/compare/'+p).json()['groups'])==3
assert c.get('/api/report/'+rid+'/pdf').content.startswith(b'%PDF')
assert c.get('/api/report/'+rid+'/original').content.startswith(b'%PDF')
assert c.post('/api/ai',json={'patient':p,'report':rid,'kind':'insights','consent':True}).status_code==503
other=TestClient(app);other.post('/api/demo/login',json={'email':'other','password':'x'})
assert other.get('/api/report/'+rid+'/original').status_code==404
assert other.get('/api/state').json()['reports']==[]
im=Image.new('RGB',(1000,240),'white');draw=ImageDraw.Draw(im)
try:
 from PIL import ImageFont
 font=ImageFont.truetype('DejaVuSans.ttf',32)
except Exception:font=None
draw.text((25,40),'Hemoglobin 11.0 g/dL 12.0 - 15.5',fill='black',font=font)
b=io.BytesIO();im.save(b,format='PNG')
response=c.post('/api/upload',files={'file':('sample.png',b.getvalue(),'image/png')},data={'patient_id':p,'reportdate':'2025-10-01','lab':'Synthetic lab','confirmed':'yes'})
assert response.status_code==200,response.text
image_report=next(x for x in c.get('/api/state').json()['reports'] if x['id']==response.json()['id'])
assert 'OCR used' in image_report['analysis']['warnings'][0]
assert c.delete('/api/report/'+response.json()['id']).status_code==200
assert c.post('/api/logout',json={}).status_code==200
assert c.get('/api/state').status_code==401
print('PASS: demo login, synthetic PDFs, parser, comparison, OCR upload, export, AI missing-key, isolation, deletion, logout.')
