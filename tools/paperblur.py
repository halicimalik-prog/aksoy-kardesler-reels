# usage: paperblur.py in out t0 t1 ymin : defocus bright paper area (depth-of-field look) to hide garbled print
import sys,cv2,numpy as np,subprocess
src,dst,t0,t1,ymin=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
cap=cv2.VideoCapture(src); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
i=0
while True:
    ok,f=cap.read()
    if not ok: break
    t=i/fps; i+=1
    if t0<=t<=t1:
        roi=f[ymin:]
        hsv=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)
        paper=((hsv[...,1]<80)&(hsv[...,2]>115)).astype(np.uint8)*255
        paper=cv2.morphologyEx(paper,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(9,9)))
        paper=cv2.morphologyEx(paper,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(15,15)))
        paper=cv2.morphologyEx(paper,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(181,11)))
        paper=cv2.dilate(paper,cv2.getStructuringElement(cv2.MORPH_RECT,(9,9)))
        n,lab,st,_=cv2.connectedComponentsWithStats(paper)
        m=np.zeros_like(paper)
        for j in range(1,n):
            if st[j][4]>6000: m[lab==j]=255
        m=cv2.GaussianBlur(m,(15,15),0).astype(np.float32)[...,None]/255
        b=cv2.GaussianBlur(roi,(0,0),9)
        f[ymin:]=(roi*(1-m)+b*m).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('ok',i)
