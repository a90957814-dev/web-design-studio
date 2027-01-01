"""올리기 전 검사. 문제가 하나라도 있으면 실패한다."""
import json, re, subprocess, sys
from common import LICENSES, REFS, ROOT, SKILL, sources

bad = []
def need(c, m):
    if not c: bad.append(m)

for f in [".claude-plugin/marketplace.json", "plugins/web-design-studio/.claude-plugin/plugin.json", "catalog.json"]:
    try: json.loads((ROOT / f).read_text(encoding="utf-8"))
    except Exception as e: bad.append(f"{f}: {e}")
S = sources(); dests = {d for s in S for d in s["files"].values()}; have = {p.relative_to(REFS).as_posix() for p in REFS.rglob("*") if p.is_file()}
need(dests == have, f"가져온 파일이 목록과 다름: 없음 {sorted(dests - have)}, 남음 {sorted(have - dests)}")
for s in S:
    need(re.fullmatch(r"[0-9a-f]{40}", s["sha"]), f"{s['id']}: 버전이 고정되지 않음")
    p = ROOT / "licenses" / f"{s['id']}.txt"
    need(s["license"] in LICENSES and p.exists() and LICENSES[s["license"]] in p.read_text(encoding="utf-8"), f"{s['id']}: 라이선스 전문 확인 필요")
    need(s["repo"] in (ROOT / "README.md").read_text(encoding="utf-8"), f"{s['id']}: README에 출처가 없음")
sk = (SKILL / "SKILL.md").read_text(encoding="utf-8"); d = re.search(r"^description: (.+)$", sk, re.M)[1]
need(len(d) <= 200 and not re.search("[<>]", d), f"설명 길이 {len(d)}")
for f in SKILL.glob("*.md"):
    t = f.read_text(encoding="utf-8")
    for m in re.findall(r"`(?:references/)?((?:[\w-]+/)?[\w-]+\.md)`", t):
        need(m in dests or (SKILL / m).exists() or m in {"design-prompt.md"}, f"{f.name}: 없는 파일 {m}")
    if f.name == "SKILL.md":
        for x in sorted(dests): need(x in t, f"SKILL.md 표에 없는 파일 {x}")
# 개인정보: git에 올라갈 파일만 본다. 원본 라이선스와 지침에 있는 공개 이메일은 뺀다.
files = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
need(files, "git 목록을 읽지 못함")
SECRET = r"[A-Za-z]:[\\/]+Users[\\/]+\w|/(?:home|Users)/(?!runner)\w+/|gh[pousr]_\w{30}|github_pat_\w{20}|sk-[\w-]{30}|-----BEGIN [A-Z ]*PRIVATE"
MAIL = r"[\w.+-]+@(?:gmail|naver|daum|kakao|hanmail|outlook|hotmail|icloud)\.\w+"
for f in files:
    p = ROOT / f
    if not p.is_file(): continue
    need(p.suffix.lower() in {".md", ".json", ".py", ".mjs", ".js", ".ps1", ".html", ".yml", ".txt", ""} or p.name == ".gitignore", f"{f}: 올리지 않는 종류")
    t = p.read_text(encoding="utf-8", errors="replace"); own = not f.startswith(("licenses/", REFS.relative_to(ROOT).as_posix()))
    if f != "scripts/check.py": need(not re.search(SECRET, t), f"{f}: PC 주소나 열쇠처럼 보이는 글")
    if own: need(not re.search(MAIL, t), f"{f}: 이메일")
print("\n".join("문제: " + b for b in bad) or f"통과: 원본 {len(S)}곳, 지침 {len(dests)}개, 올릴 파일 {len(files)}개")
sys.exit(bool(bad))
