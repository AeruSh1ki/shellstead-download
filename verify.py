"""Validate the signed Windows distribution before publishing the two download files."""
import base64, hashlib, pathlib, subprocess, zipfile
from pathlib import Path
KEY = b"""-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEArGO8u1gX7reAcXzqWJNS
5O0Dy7MS3ic4C0HQ0UxXI5SkF8CWaGEo3Efre7MMdOlbh+vF42nsYghHTrP9AReG
zxfunOOiGNW75MkAP5a0UQDXuwSQpMQmkrA1OkFCgXV5YAVHGDec2P7of1SBduJ3
TZkTBVANlZQHlfXwnlpAW+KvK4UGyfJ/M+J97y89D3dxuKH4aCo0UV6vKrk77ZMa
uxS5ohIG8Mv8OwvGDU8yMjPT9AUdrDZA8SWP90/DVPykF/DIg7ld3+pvexqqNKFx
xVqfWnlHA6WUWl5CJzxJJegy/Ony7fDx5bfGaFgROJzHbxvt2t6o2cM2YG4o1RJt
bZXq7gwTuhBswKRsPHO+vzg7SY6R5QExvQXGpX8ta0fOG7IPI7ntMNZLs2oXNNn8
Mr0fuRaxvsBeOFHu7WCzbBFUB3QJDF8LxMRFAeNElP9GtQl5rXmpd0GixURiKk36
rTHW9WTwrXn5nVErYpfDkLs8niGGmjf92P3FXuj3nloVAgMBAAE=
-----END PUBLIC KEY-----"""
def check(condition):
    if not condition:
        raise ValueError("Invalid Shellstead distribution")
with zipfile.ZipFile("Shellstead-Site.zip") as z:
    names = ["public/index.html", "public/downloads/release.txt", "public/downloads/Shellstead.exe"]
    check(sorted(z.namelist()) == sorted(names))
    page, manifest, exe = [z.read(name) for name in names]
    data, sig = [base64.b64decode(x, validate=True) for x in manifest.strip().split(b".")]
    Path("release.pem").write_bytes(KEY)
    Path("signature.bin").write_bytes(sig)
    subprocess.run(["openssl","dgst","-sha256","-verify","release.pem","-signature","signature.bin"],input=data,check=True)
    number,game,launcher,size,digest,notes = data.decode().split("\n",5)
    check(int(number)>0 and len(exe)==int(size) and hashlib.sha256(exe).hexdigest().upper()==digest)
    check(b'downloads/Shellstead.exe' in page and b'href="play/' not in page)
    for name in names:
        z.extract(name)
    print("Verified Shellstead",game,"launcher",launcher,"build",number)
