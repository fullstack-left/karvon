"""Har faylni o'lchaydi: LUFS, cho'qqi, crest, markaz (centroid), hujum vaqti, boshi/oxiri jimligi, sikl choki."""
from umumiy import *
import glob
def olch(p):
    inf = json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=sample_rate,channels","-of","json",p],capture_output=True,text=True).stdout)["streams"][0]
    sr = int(inf["sample_rate"]); ch = int(inf["channels"]); x = oqi(p, sr, ch); m = x if ch == 1 else x.mean(1)
    pk = 20*np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max()+1e-9); r = 20*np.log10(rms(m)+1e-9)
    F = np.fft.rfftfreq(len(m), 1/sr); X = np.abs(np.fft.rfft(m))**2; cen = np.sum(F*X)/np.sum(X); geo = np.exp(np.mean(np.log(X[1:]+1e-20)))/np.mean(X[1:])
    n = max(8, int(.002*sr)); e = np.sqrt(np.convolve(m**2, np.ones(n)/n, "same")); i = int(np.argmax(e)); a = e[:i+1]; t10 = np.argmax(a > e[i]*.1); t90 = np.argmax(a > e[i]*.9); at = (t90-t10)/sr*1000
    bosh = np.argmax(e > e[i]*db(-40))/sr*1000; ox = 20*np.log10(np.abs(m[-int(.005*sr):]).max()+1e-9)
    d = dict(nom=os.path.relpath(p, OUT)[:-4], s=round(len(m)/sr, 2), sr=sr, ch=ch, kb=os.path.getsize(p)//1024, I=round(lufs(x, sr), 1), M=round(lufs_max(x, sr), 1), tp=round(pk, 1), crest=round(20*np.log10(np.abs(m).max()+1e-9)-r, 1), markaz=int(cen), tekislik=round(float(geo), 4), hujum=round(at, 1), bosh=round(bosh, 1), oxir=round(ox))
    if "sikl" in p or "muhit" in p or "musiqa" in p:
        dj = np.abs(m[0]-m[-1]); loc = np.abs(np.diff(np.concatenate([m[-4000:], m[:4000]]))); d["chok"] = round(float(dj/(np.percentile(loc, 99)+1e-9)), 2)   # <=1: ulanish oddiy namunalar farqidan oshmaydi
        k = int(.25*sr); d["chok_db"] = round(20*np.log10(rms(m[:k])/rms(m[-k:])), 1)
    return d
if __name__ == "__main__":
    fs = sorted(glob.glob(OUT+"/*/*.ogg")); fs = [f for f in fs if not sys.argv[1:] or any(a in f for a in sys.argv[1:])]
    R = [olch(f) for f in fs]; json.dump(R, open("/tmp/ovoz_ish/olchov.json", "w"))
    print(f"{'nom':34}{'s':>6}{'sr':>6}{'ch':>3}{'kB':>5}{'I':>7}{'Mmax':>7}{'TP':>6}{'crst':>6}{'markz':>6}{'hujum':>7}{'bosh':>6}{'oxir':>6} chok")
    for d in R: print(f"{d['nom']:34}{d['s']:6}{d['sr']:6}{d['ch']:3}{d['kb']:5}{d['I']:7}{d['M']:7}{d['tp']:6}{d['crest']:6}{d['markaz']:6}{d['hujum']:7}{d['bosh']:6}{d['oxir']:6} {d.get('chok','')} {d.get('chok_db','')}")
    print("jami kB", sum(d["kb"] for d in R))
