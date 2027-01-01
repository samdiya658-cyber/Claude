
import cv2,sys,numpy as np
for a in sys.argv[1:]:
    p,_,r=a.partition("@"); s,e=map(float,r.split("-")) if r else (0,999)
    c=cv2.VideoCapture(p); fps=c.get(5); c.set(cv2.CAP_PROP_POS_MSEC,s*1000); g0=None;V=[]
    for _ in range(int(min((e-s)*fps,9999))):
        ok,f=c.read()
        if not ok:break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        if g0 is not None:
            k0=cv2.goodFeaturesToTrack(g0,300,.01,12); k,st,_=cv2.calcOpticalFlowPyrLK(g0,g,k0,None,winSize=(21,21)); V.append(np.median((k-k0)[st==1].reshape(-1,2),0))
        g0=g
    V=np.array(V); print(a.split("/")[-1],len(V),"biggest step",np.abs(V).max(0).round(2),"shake",np.diff(V,axis=0).std(0).round(3),flush=True)
