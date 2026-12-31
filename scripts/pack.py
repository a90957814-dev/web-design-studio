"""클로드 앱에 올릴 ZIP을 만든다. python scripts/pack.py <결과.zip>"""
import pathlib, sys, zipfile
from common import ROOT, SKILL

out, name = pathlib.Path(sys.argv[1]), "web-design-studio"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SKILL.rglob("*")):
        rel = p.relative_to(SKILL).as_posix()
        if not p.is_file() or rel.startswith("preview/"): continue  # 앱에서는 아티팩트를 쓴다
        t = p.read_text(encoding="utf-8")
        if rel == "SKILL.md": t = t.replace("\nname: design\n", f"\nname: {name}\n", 1)
        z.writestr(f"{name}/{rel}", t)
    for p in sorted((ROOT / "licenses").glob("*.txt")): z.write(p, f"{name}/licenses/{p.name}")
    for f in ("LICENSE", "sources.json"): z.write(ROOT / f, f"{name}/{f}")
z = zipfile.ZipFile(out); assert z.testzip() is None and f"\nname: {name}\n" in z.read(f"{name}/SKILL.md").decode()
print(out.name, len(z.namelist()), "개", out.stat().st_size // 1024, "KB")
