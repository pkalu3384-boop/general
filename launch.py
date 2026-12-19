import getpass, os, socket, threading, time, webbrowser
import uvicorn
from reader import engine

if __name__=='__main__':
    print('MedAtlas 3D | Local demo | Use de-identified documents only.')
    print('OCR:',engine() or 'Unavailable. Install Tesseract with English or use Paste text.')
    if not os.getenv('GEMINI_API_KEY','').strip():
        key=getpass.getpass('Optional Gemini key (hidden). Press Enter for local extraction only: ').strip()
        if key:os.environ['GEMINI_API_KEY']=key
    print('Gemini key supplied. Provider access checked on first request.' if os.getenv('GEMINI_API_KEY') else 'Local mode. Gemini disabled.')
    def open_ready():
        for _ in range(100):
            try:
                with socket.create_connection(('127.0.0.1',8000),timeout=.25):pass
                webbrowser.open('http://127.0.0.1:8000');return
            except OSError:time.sleep(.2)
    with socket.socket() as s:
        try:s.bind(('127.0.0.1',8000))
        except OSError:raise SystemExit('Port 8000 is busy. Stop the old server with Ctrl+C and try again.')
    threading.Thread(target=open_ready,daemon=True).start()
    uvicorn.run('app:app',host='127.0.0.1',port=8000,access_log=False)
