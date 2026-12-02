#!/usr/bin/env python3
"""kaynak/gpt-*.png sayfalarini ayri parcalara boler (alfa kanalina gore)."""
import cv2, numpy as np, os
K=os.path.dirname(os.path.abspath(__file__))
adlar={1:['yuz-adam','yuz-kadin','yuz-kopek','yuz-bebek','yuz-kiz','yuz-dede'],2:['sapka','boynuz','burun'],3:['elf-govde','elf-sapka','hediye-kutusu']}
for n,ad in adlar.items():
    im=cv2.imread(f'{K}/kaynak/gpt-{n}.png',cv2.IMREAD_UNCHANGED)
    a=im[:,:,3]; print(n,a.max())
    m=(a>40).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    k,lab,st,cen=cv2.connectedComponentsWithStats(m)
    big=[i for i in range(1,k) if st[i,4]>8000]
    rows=3 if n==1 else 1
    # siralama: satir sonra sutun
    H=im.shape[0]
    big.sort(key=lambda i:(int(cen[i][1]//(H/ (2 if n==1 else 1))),cen[i][0]))
    print(n,len(big),[tuple(st[i]) for i in big])
    for i,name in zip(big,ad):
        x,y,w,h,_=st[i]
        sel=(cv2.dilate((lab==i).astype(np.uint8),np.ones((9,9),np.uint8))>0)
        out=im[y:y+h,x:x+w].copy(); out[:,:,3]=np.where(sel[y:y+h,x:x+w],out[:,:,3],0)
        if n>1: out[:,:,3]=np.clip(out[:,:,3].astype(float)*255/a.max(),0,255).astype(np.uint8)
        cv2.imwrite(f'{K}/parca/{name}.png',out)
