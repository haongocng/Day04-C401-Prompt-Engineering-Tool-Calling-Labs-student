import json
with open('runs/v0_B_base_openrouter_20260602T141829645808.json', encoding='utf-8') as f:
    d = json.load(f)
with open('failures.txt', 'w', encoding='utf-8') as out:
    for r in d['results']:
        if not r['result'].get('passed'):
            out.write(f"ID: {r.get('id')}\n")
            out.write(f"Input: {r.get('input')}\n")
            out.write(f"Expect: {r.get('expect')}\n")
            out.write(f"Actual calls: {r['result'].get('actual_tool_calls')}\n")
            out.write(f"Failures: {r['result'].get('failures')}\n")
            out.write("---\n")
