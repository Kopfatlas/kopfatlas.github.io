"""Nachbearbeitung: wärmer, weicher, kleiner Raum, einheitliche Lautheit. Eingabe: Float-Array mono."""
import numpy as np, pyloudnorm as ln
from scipy.signal import sosfiltfilt, butter, lfilter, fftconvolve, resample_poly
def shelf(x,sr,f0,db,typ):
    A=10**(db/40); w=2*np.pi*f0/sr; c,s=np.cos(w),np.sin(w); al=s/2*np.sqrt(2); q=2*np.sqrt(A)*al
    if typ=='hoch': b=[A*((A+1)+(A-1)*c+q),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-q)]; a=[(A+1)-(A-1)*c+q,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-q]
    else: b=[A*((A+1)-(A-1)*c+q),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-q)]; a=[(A+1)+(A-1)*c+q,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-q]
    return lfilter(np.array(b)/a[0],np.array(a)/a[0],x)
def raum(x,sr,anteil=.085,t60=.55):
    r=np.random.default_rng(7); n=int(sr*t60); h=r.standard_normal(n)*np.exp(-6.9*np.arange(n)/n); h=sosfiltfilt(butter(2,[180,3800],'band',fs=sr,output='sos'),h); v=int(sr*.018); h=np.concatenate([np.zeros(v),h]); h/=np.sqrt((h**2).sum())
    y=np.concatenate([x,np.zeros(len(h))]); w=fftconvolve(y,h)[:len(y)]; return y+anteil*w
def ess(x,sr):   # scharfe S-Laute abmildern
    b=sosfiltfilt(butter(2,[5200,11000],'band',fs=sr,output='sos'),x); e=np.sqrt(np.convolve(b**2,np.ones(int(sr*.006))/int(sr*.006),'same')); g=np.minimum(1,(.022/(e+1e-6))**.6); g=np.convolve(g,np.ones(int(sr*.004))/int(sr*.004),'same'); return x-b*(1-g)
def fein(x,sr,lufs=-21):
    x=sosfiltfilt(butter(2,70,'high',fs=sr,output='sos'),x); x=x/(np.abs(x).max()+1e-9)*.7; x=ess(x,sr); x=shelf(x,sr,210,2.2,'tief'); x=shelf(x,sr,4800,-3.5,'hoch'); x=raum(x,sr)
    m=ln.Meter(sr); y=x if len(x)>sr*.5 else np.pad(x,(0,sr)); x=x*10**((lufs-m.integrated_loudness(y))/20); p=np.abs(x).max(); return x if p<.8 else x*.8/p
