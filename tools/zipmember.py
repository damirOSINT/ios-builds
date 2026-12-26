"""Fetch one member of a remote zip with HTTP range requests: zipmember.py URL MEMBER OUT"""
import io, shutil, sys, time, urllib.request, zipfile


class Remote(io.RawIOBase):
    def __init__(self, url):
        r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": "curl/8"}), timeout=60)
        self.url, self.size, self.pos = r.geturl(), int(r.headers["Content-Length"]), 0

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def readinto(self, buf):
        n = min(len(buf), self.size - self.pos)
        if n <= 0: return 0
        for i in range(5):
            try:
                q = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}", "User-Agent": "curl/8"})
                data = urllib.request.urlopen(q, timeout=120).read()
                break
            except OSError:
                if i == 4: raise
                time.sleep(3)
        buf[:len(data)] = data
        self.pos += len(data)
        return len(data)


url, member, out = sys.argv[1:4]
z = zipfile.ZipFile(io.BufferedReader(Remote(url), 8 << 20))
with z.open(member) as s, open(out, "wb") as d:
    shutil.copyfileobj(s, d, 4 << 20)
print(member, z.getinfo(member).file_size)
