# floor mapping: each frame -> frame 330, on carpet only
import cv2,numpy as np
c=cv2.VideoCapture("sdr.mkv");F=[]
while 1:
    ok,f=c.read()
    if not ok:break
    F.append(f)
R=330; s=cv2.SIFT_create(4000,contrastThreshold=.015)
def feat(f):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); m=np.zeros_like(g); m[560:]=255; hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); return s.detectAndCompute(g,m)
idx=list(range(0,372,6)); K={i:feat(F[i]) for i in idx+[R]}; H={R:np.eye(3)}
def step(a,b):
    m=[x for x,y in cv2.BFMatcher().knnMatch(K[a][1],K[b][1],k=2) if x.distance<.75*y.distance]
    return cv2.findHomography(np.float32([K[a][0][x.queryIdx].pt for x in m]),np.float32([K[b][0][x.trainIdx].pt for x in m]),cv2.USAC_MAGSAC,2.0)
out={}
for i in idx:
    h,q=step(i,R); p=cv2.perspectiveTransform(np.float32([[[100,700]],[[1340,700]],[[100,800]],[[1340,800]]]),h)[:,0] if h is not None else None
    print(i,int(q.sum()) if q is not None else 0,p.round().astype(int).tolist() if p is not None else None); out[i]=h
np.save("H.npy",np.array([out[i] for i in idx]))
