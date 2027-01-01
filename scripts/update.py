"""schedule.json 을 보고 지금(JST)에 맞는 이미지를 counter.png 로 복사한다."""
import json, shutil, datetime, pathlib, io
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
JST = datetime.timezone(datetime.timedelta(hours=9))

def pick(cfg, now):
    start = datetime.datetime.strptime(cfg["start"], "%Y-%m-%d %H:%M").replace(tzinfo=JST)
    end = datetime.datetime.strptime(cfg["end"], "%Y-%m-%d %H:%M").replace(tzinfo=JST) + datetime.timedelta(seconds=59)
    if not (start <= now <= end):
        return cfg.get("off") or None
    slots = cfg.get("dates", {}).get(now.strftime("%Y-%m-%d"), cfg["default"])
    hm = now.strftime("%H:%M")
    chosen = None
    for s in sorted(slots, key=lambda s: s["from"]):
        if s["from"] <= hm:
            chosen = s["image"]
    return chosen or sorted(slots, key=lambda s: s["from"])[-1]["image"]

def main():
    cfg = json.loads((ROOT / "schedule.json").read_text(encoding="utf-8"))
    now = datetime.datetime.now(JST)
    src = pick(cfg, now)
    out = ROOT / "counter.png"
    if src:
        new = (ROOT / src).read_bytes()
    else:  # 기간 밖: 투명 1px
        buf = io.BytesIO(); Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(buf, "PNG"); new = buf.getvalue()
    if out.exists() and out.read_bytes() == new:
        print(f"{now:%Y-%m-%d %H:%M} JST 변경 없음 ({src})"); return
    out.write_bytes(new)
    print(f"{now:%Y-%m-%d %H:%M} JST → {src or '투명 1px'}")

if __name__ == "__main__":
    main()
