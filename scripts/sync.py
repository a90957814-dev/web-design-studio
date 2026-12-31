"""원본 스킬 가져오기.
  python scripts/sync.py            sources.json에 적힌 버전을 그대로 가져온다
  python scripts/sync.py --latest   원본이 바뀌었으면 새 버전으로 고치고 update-report.md를 쓴다
내용은 글로만 다루고, 가져온 것을 실행하지 않는다."""
import concurrent.futures as cf, difflib, json, re, sys
from common import LICENSES, MAX_FILE, REFS, ROOT, fetch, risks, sources, write

def clean(t):
    return re.sub(r"\A---\n.*?\n---\n+", "", t, flags=re.S)

def pull(s, sha):
    raw = lambda p: fetch(f"https://raw.githubusercontent.com/{s['repo']}/{sha}/{p}")
    with cf.ThreadPoolExecutor(8) as ex:
        lic = ex.submit(raw, s["license_path"])
        got = {d: clean(t) for d, t in zip(s["files"].values(), ex.map(raw, s["files"]))}
    if LICENSES[s["license"]] not in lic.result():
        raise ValueError("라이선스가 바뀐 것 같음")
    for d, t in got.items():
        if len(t.strip()) < 200 or len(t) > MAX_FILE:
            raise ValueError(f"{d} 크기가 이상함 ({len(t)}자)")
    return got, lic.result()

def store(s, got, lic):
    for d, t in got.items():
        write(REFS / d, t)
    write(ROOT / "licenses" / f"{s['id']}.txt", lic)

def quote(lines):
    """원본의 글이 승인 요청에서 링크나 호출로 살아나지 않게 코드로 가둔다."""
    return "\n".join("    " + l.replace("@", "@\u200a") for l in lines)

def main():
    S, latest, report, failed = sources(), "--latest" in sys.argv, [], []
    for s in S:
        try:
            if not latest:
                store(s, *pull(s, s["sha"])); print("가져옴", s["id"]); continue
            sha = fetch(f"https://api.github.com/repos/{s['repo']}/commits/HEAD", api=True)["sha"]
            if not re.fullmatch(r"[0-9a-f]{40}", sha) or sha == s["sha"]:
                print("그대로", s["id"]); continue
            got, lic = pull(s, sha)
            old = {d: (REFS / d).read_text(encoding="utf-8") if (REFS / d).exists() else "" for d in got}
            changed = [d for d in got if got[d] != old[d]]
            if not changed:
                print("쓰는 파일은 그대로", s["id"]); continue
            part = [f"## {s['id']}", f"[원본에서 바뀐 내용 보기](https://github.com/{s['repo']}/compare/{s['sha']}...{sha})", ""]
            warn = []
            for d in changed:
                diff = [l for l in difflib.ndiff(old[d].splitlines(), got[d].splitlines())]
                part.append(f"- `{d}`: {sum(l[0] == '+' for l in diff)}줄 추가, {sum(l[0] == '-' for l in diff)}줄 삭제")
                warn += [f"[{k}] {l}" for k, l in sorted(risks(got[d]) - risks(old[d]))]
            part += ["", "**⚠️ 꼭 읽어 볼 새 문장**", "", quote(warn[:40])] if warn else ["", "검사에 걸린 새 문장은 없어요. 그래도 위 링크에서 한 번 훑어봐 주세요."]
            if len(warn) > 40:
                part.append(f"\n외 {len(warn) - 40}개")
            store(s, got, lic); s["sha"] = sha; report.append("\n".join(part)); print("새 버전", s["id"], "경고", len(warn))
        except Exception as e:
            failed.append(f"- {s['id']}: {type(e).__name__}: {e}"); print("건너뜀", s["id"], e)
    if latest:
        if report:
            write(ROOT / "sources.json", json.dumps(S, ensure_ascii=False, indent=2) + "\n")
        if report or failed:
            write(ROOT / "update-report.md", "쓰고 있는 디자인 스킬의 원본이 바뀌었어요. 승인하면 이 스킬을 쓰는 모두에게 전달돼요.\n\n" + "\n\n".join(report) + ("\n\n## 가져오지 못한 것\n\n이전 버전을 그대로 써요.\n\n" + quote(failed) if failed else "") + "\n")
    elif failed:
        sys.exit("\n".join(failed))

if __name__ == "__main__":
    main()
