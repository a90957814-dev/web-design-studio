"""인기 있는 웹디자인 스킬을 찾아 catalog.json에 적는다.
남이 쓴 설명글은 목록에 옮기지 않는다. 클로드가 읽는 파일이라 지시문이 섞이면 위험하다."""
import datetime as dt, json, re, sys, time, urllib.parse
from common import LICENSES, ROOT, fetch, sources, write

STARS, MIN_AGE, MAX_IDLE = 5000, 60, 180
QUERIES = [f"{w} in:name,description,topics" for w in ("skill design", "skills design", "skill ui", "skill frontend")]
DESIGN = re.compile(r"\b(ui|ux|web ?design|websites?|landing pages?|frontend|front-end|interfaces?|design (skills?|engineer\w*|intelligence|system|taste|reviewer)|art direction|typography|motion design|web animation)\b", re.I)
SKILLISH = re.compile(r"\bskills?\b", re.I)
OTHER = re.compile(r"\b(awesome|curated|collection|list of|video|films?|logo|pptx|powerpoint|slides?|readme|security|red ?team|mcp server|job|trading|game|agency|system design|boilerplate|saas|api|sdk|\d{2,},?\d* (\w+ ){0,3}skills)\b", re.I)

def ok(x, today):
    """search API 결과 하나가 조건에 맞는지. 아니면 이유를 돌려준다."""
    head = f"{x['name'].replace('-', ' ')} {x.get('description') or ''}"
    day = lambda k: (today - dt.date.fromisoformat(x[k][:10])).days
    if x["stargazers_count"] < STARS: return "별이 적음"
    if day("created_at") < MIN_AGE: return "너무 새것"
    if day("pushed_at") > MAX_IDLE: return "오래 안 고침"
    if x.get("archived") or x.get("fork"): return "보관됐거나 복사본"
    if (x.get("license") or {}).get("spdx_id") not in LICENSES: return "라이선스"
    if not DESIGN.search(head) or not SKILLISH.search(head) or len(x.get('description') or '') < 20: return "주제가 다름"
    if OTHER.search(head): return "웹디자인 전용이 아님"
    return None

def main():
    today, seen, errors = dt.datetime.now(dt.timezone.utc).date(), {}, 0
    for q in QUERIES:
        u = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": f"{q} stars:>={STARS}", "sort": "stars", "per_page": 50})
        try:
            for x in fetch(u, api=True)["items"]: seen[x["full_name"]] = x
        except Exception as e:
            errors += 1; print("검색 실패", q, e)
        time.sleep(1)
    if errors > len(QUERIES) // 2:
        sys.exit("검색이 절반 넘게 실패해서 목록을 고치지 않았어요.")
    using, picked = {s["repo"].lower() for s in sources()}, []
    for r in sorted(using - {k.lower() for k in seen}):  # 이미 쓰는 것은 검색에 안 걸려도 별 수를 적는다
        try: seen[r] = fetch(f"https://api.github.com/repos/{r}", api=True)
        except Exception as e: print("못 봄", r, e)
    for x in sorted(seen.values(), key=lambda x: -x["stargazers_count"]):
        mine = x["full_name"].lower() in using
        why = None if mine else ok(x, today)
        if not why and not mine:
            try:
                tree = fetch(f"https://api.github.com/repos/{x['full_name']}/git/trees/{urllib.parse.quote(x['default_branch'], safe='')}?recursive=1", api=True)["tree"]
                if not any(t["path"].split("/")[-1] == "SKILL.md" for t in tree): why = "스킬 파일이 없음"
            except Exception as e:
                why = f"파일을 못 봄 {e}"
        print("넣음" if not why else f"뺌({why})", x["full_name"], x["stargazers_count"])
        if not why:
            picked.append({"repo": x["full_name"], "url": f"https://github.com/{x['full_name']}", "stars": x["stargazers_count"], "license": (x.get("license") or {}).get("spdx_id") or "저장소 확인", "using": mine})
    old = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8")) if (ROOT / "catalog.json").exists() else {"skills": []}
    first = {k["repo"]: k["found"] for k in old["skills"]}
    for k in picked: k["found"] = first.get(k["repo"], today.isoformat())
    if not picked:
        sys.exit("하나도 못 찾아서 목록을 고치지 않았어요.")
    write(ROOT / "catalog.json", json.dumps({"checked": today.isoformat(), "note": "조건만 통과한 목록. 내용은 검토하지 않았다.", "skills": picked}, ensure_ascii=False, indent=2) + "\n")

if __name__ == "__main__":
    main()
