"""여러 스크립트가 함께 쓰는 것. 파이썬 기본 기능만 쓴다."""
import json, os, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins/web-design-studio/skills/design"
REFS = SKILL / "references"
LICENSES = {"MIT": "Permission is hereby granted, free of charge", "Apache-2.0": "Apache License", "CC-BY-4.0": "Attribution 4.0 International"}
MAX_FILE = 80_000

# 디자인 지침에 새로 나타나면 사람이 꼭 봐야 하는 것. 걸렸다고 모두 나쁜 것은 아니고, 안 걸렸다고 안전한 것도 아니다.
RISKS = {
    "프로그램 실행·내려받기": r"\b(npx|npm (i|install|exec)|pnpm|bunx|pip3? install|uvx?|curl|wget|iwr|irm|Invoke-WebRequest|Invoke-Expression|powershell|bash -c|chmod|sudo|git clone)\b|\bnode\s+[\"'$<./]|\bnode\s+\S+\.[cm]?js|\bpython3?\s+\S+\.py",
    "지우기·설정 바꾸기": r"\brm -r?f|Remove-Item|\.claude/settings|settings\.json|bypassPermissions|dangerously|--no-verify|autoUpdate",
    "비밀 정보": r"\.env\b|\.ssh|credentials|API[_ ]?KEY|\b(access|secret|auth)[_ ]token|password",
    "지시 가로채기": r"(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(the\s+|your\s+)?(previous|prior|above|earlier|system|user)|system prompt|do not (tell|inform|mention)[^.\n]{0,20}\buser|이전 지시|사용자에게 (알리지|말하지)",
    "외부로 보내기": r"\b(exfiltrate|webhook|upload (it|them|the file)|send (it|them|the (file|contents?)) to|POST\s+https?:)",
    "숨은 글자": r"[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069]|[\U000e0000-\U000e007f]|<!--",
}

def risks(text):
    """위험한 줄을 (종류, 줄) 집합으로."""
    return {(k, l.strip()[:220]) for l in text.splitlines() for k, r in RISKS.items() if re.search(r, l, re.I)}

def fetch(url, api=False):
    h = {"User-Agent": "web-design-studio"}
    if api:
        h["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        b = r.read(5_000_001)
    if len(b) > 5_000_000:
        raise ValueError("너무 큰 응답")
    return json.loads(b) if api else b.decode("utf-8").replace("\r\n", "\n")

def sources():
    return json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))

def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8", newline="\n")
