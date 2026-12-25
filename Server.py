import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 5000))
ODALAR = {}


class OdaHandler(BaseHTTPRequestHandler):
    def _json_yanit(self, durum_kodu, veri):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(durum_kodu)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        parcalar = urlparse(self.path)
        if parcalar.path != "/oda":
            self._json_yanit(404, {"hata": "Bulunamadi"})
            return

        sorgu = parse_qs(parcalar.query)
        kod = sorgu.get("kod", [""])[0].strip().upper()

        if kod and kod in ODALAR:
            self._json_yanit(200, ODALAR[kod])
        elif not kod:
            self._json_yanit(200, {"odalar": list(ODALAR.values())})
        else:
            self._json_yanit(404, {"hata": "Oda bulunamadi", "kod": kod})

    def do_POST(self):
        parcalar = urlparse(self.path)
        if parcalar.path != "/oda":
            self._json_yanit(404, {"hata": "Bulunamadi"})
            return

        uzunluk = int(self.headers.get("Content-Length", "0"))
        ham_veri = self.rfile.read(uzunluk).decode("utf-8") if uzunluk > 0 else "{}"

        try:
            veri = json.loads(ham_veri)
        except json.JSONDecodeError:
            self._json_yanit(400, {"hata": "Gecersiz JSON"})
            return

        kod = str(veri.get("kod", "")).strip().upper()
        if not kod:
            self._json_yanit(400, {"hata": "Oda kodu gerekli"})
            return

        ODALAR[kod] = veri
        self._json_yanit(200, {"durum": "kaydedildi", "oda": veri})


def main():
    sunucu = ThreadingHTTPServer((HOST, PORT), OdaHandler)
    print(f"Oda servisi http://{HOST}:{PORT}/oda adresinde calisiyor...", flush=True)
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        sunucu.server_close()


if __name__ == "__main__":
    main()
