# usage: paperclean.py in.mp4 out.mp4 t0 t1 ymin  -> erases dark text printed on bright paper (inpaint) between t0..t1, rows >= ymin
import sys,cv2,numpy as np,subprocess
src,dst,t0,t1,ymin=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
cap=cv2.VideoCapture(src); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
k=cv2.getStructuringElement(cv2.MORPH_RECT,(13,13)); i=0
while True:
    ok,f=cap.read()
    if not ok: break
    t=i/fps; i+=1
    if t0<=t<=t1:
        roi=f[ymin:]
        hsv=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)
        paper=((hsv[...,1]<80)&(hsv[...,2]>115)).astype(np.uint8)*255
        paper=cv2.morphologyEx(paper,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(5,5)))
        closed=cv2.morphologyEx(paper,cv2.MORPH_CLOSE,k)
        g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY).astype(np.int16)
        bg=cv2.blur(g.astype(np.uint8),(15,15)).astype(np.int16)
        txt=((closed>0)&(g<bg-18)).astype(np.uint8)*255
        # keep only text-sized blobs (not big dark regions like hands' shadows)
        n,lab,st,_=cv2.connectedComponentsWithStats(txt)
        m=np.zeros_like(txt)
        for j in range(1,n):
            x,y,w,h,a=st[j]
            if h<=14 and a<=200: m[lab==j]=255
        m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_RECT,(3,3)))
        f[ymin:]=cv2.inpaint(roi,m,3,cv2.INPAINT_TELEA)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('ok',i)
