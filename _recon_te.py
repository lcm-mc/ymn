import json, os, re

LANG = r"C:\Users\lcm_m\PycharmProjects\yunmonote\src\Lang"
te = open(os.path.join(LANG, "te-IN.json"), encoding='utf-8').read()
# repair truncation for structural analysis: append closing to the dangling string has bogus middle
# Instead find all keys that appear (regex on key lines) in intact region, in order
def keys_of(raw):
    pat = re.compile(r'"([A-Za-z0-9_]+)"\s*:')
    return pat.findall(raw)
keys = keys_of(te)
print("te-IN total keys seen (may double count across trunc? no):", len(keys))

# unique section for md_backtick context
for k in ['syntax_messages']:
    pass

# print last 40 keys to see the frontier
print("=== LAST 45 KEYS in te-IN (frontier of truncation) ===")
for k in keys[-45:]:
    print("   ", k)

# zh-CN full syntax_messages key order
zh = json.load(open(os.path.join(LANG, "zh-CN.json"), encoding='utf-8'))
print("\n=== zh-CN syntax_messages key order ===")
print(list(zh.get('syntax_messages', {}).keys()))
