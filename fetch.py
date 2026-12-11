import requests, zipfile, io, csv, datetime as dt

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0", "Referer": "https://www.nseindia.com/"})
try: s.get("https://www.nseindia.com", timeout=20)   # picks up cookies
except Exception: pass

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
today = dt.datetime.now(IST).date()
for i in range(7):                                    # skip weekends/holidays
    d = today - dt.timedelta(days=i)
    url = f"https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip"
    r = s.get(url, timeout=30)
    if r.status_code == 200 and r.content[:2] == b"PK":
        break
else:
    raise SystemExit("No Bhavcopy found")

z = zipfile.ZipFile(io.BytesIO(r.content))
rows = csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8"))
best = {}
for x in rows:
    isin = x["ISIN"].strip()
    if isin and (isin not in best or x["SctySrs"].strip() == "EQ"):
        best[isin] = x

with open("prices.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ISIN", "Symbol", "Series", "Close", "LastPrice", "Date"])
    for isin, x in best.items():
        w.writerow([isin, x["TckrSymb"], x["SctySrs"], x["ClsPric"], x["LastPric"], d.isoformat()])
