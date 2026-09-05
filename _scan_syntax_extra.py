import re, json

src = open(r"C:\Users\lcm_m\PycharmProjects\yunmonote\tools\complete_i18n.py", encoding='utf-8').read()

# SYNTAX_EXTRA top-level language keys
i = src.index('SYNTAX_EXTRA')
seg = src[i:]
seg = seg[:seg.index('def main')]
print("=== SYNTAX_EXTRA language keys ===")
for m in re.finditer(r"^    '([A-Za-z0-9-]+)': \{", seg, re.M):
    print("   ", m.group(1))

# Does te-IN/ta-IN appear anywhere as translation key?
print("\nContains 'te-IN' tag:", "'te-IN'" in src)
print("Contains 'ta-IN' tag:", "'ta-IN'" in src)
print("Contains 'hi-IN' tag:", "'hi-IN'" in src)
