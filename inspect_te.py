import json, os, sys
SRC = r"C:\Users\lcm_m\PycharmProjects\yunmonote\src"
lang = r"C:\Users\lcm_m\PycharmProjects\yunmonote\src\Lang"
f = os.path.join(lang, "te-IN.json")

raw = open(f, "rb").read()
print("FILE SIZE bytes:", len(raw))
# Try decode utf-8
for enc in ["utf-8", "utf-16", "utf-16-le", "latin-1", "gbk", "cp1252"]:
    try:
        open(f, encoding=enc).read()
        print("clean decode:", enc)
    except Exception as e:
        print("fail decode:", enc, str(e)[:60])

# Print the tail of decoded text region around truncation
try:
    txt = open(f, encoding="utf-8").read()
    print("decoded utf-8 len:", len(txt))
    print("===== LAST 400 CHARS of desired content =====")
    # show bytes near end
except Exception as e:
    print("utf-8 open fails", e)
    txt = None

# Show last 400 bytes raw
print("===== LAST 400 BYTES (raw) =====")
print(repr(raw[-400:]))

# json parse
try:
    data = json.load(open(f, encoding="utf-8"))
    print("JSON PARSE OK, top-level keys:", list(data.keys())[:5])
except Exception as e:
    print("JSON parse FAIL:", e)
    # locate error char
