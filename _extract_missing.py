import json, os, re

LANG = r"C:\Users\lcm_m\PycharmProjects\yunmonote\src\Lang"

# intact telugu front part of md_backtick (English grammar known) — we need translator reference, print intact telugu lines for md_*
te = open(os.path.join(LANG, "te-IN.json"), encoding='utf-8').read()
# Print the md_* telugu lines intact (first part of file)
lines = te.splitlines()
print("=== te-IN intact md_* & css/ini telugu samples (for translator vocab) ===")
for ln in lines:
    for kw in ['md_heading_suggestion','md_list_suggestion','md_bracket_mismatch','md_parenthesis_mismatch','md_backtick_mismatch','unsupported_format','css_parse_error','ini_parse_error']:
        if kw in ln:
            print(ln.strip()[:260])
            break

# zh-CN Chinese source for the 17 missing keys
zh = json.load(open(os.path.join(LANG, "zh-CN.json"), encoding='utf-8'))
sm = zh['syntax_messages']
missing = ['unsupported_format','python_syntax_error','python_check_error','js_syntax_error','js_check_error','js_check_no_node','js_may_pass','md_unclosed_fence','vbs_bracket','vbs_unclosed_bracket','vbs_unclosed_struct','vbs_extra_struct','bat_bracket','bat_unclosed_bracket','bat_percent','zh_misspell','spell_hint']
print("\n=== zh-CN source strings for the 17 missing keys ===")
for k in missing:
    print(f"[{k}] {sm.get(k,'<MISSING>')}")

# ta-IN (Tamil) complete translations of these same keys for phrasing-parallel reference
ta = json.load(open(os.path.join(LANG, "ta-IN.json"), encoding='utf-8'))
tasm = ta.get('syntax_messages',{})
print("\n=== ta-IN (Tamil) parallel strings (phrasing reference, NOT for copying) ===")
for k in missing:
    print(f"[{k}] {tasm.get(k,'<MISSING>')[:200]}")
