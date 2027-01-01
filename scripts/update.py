"""schedule.json / count.txt 를 보고 지금(JST)에 맞는 이미지를 counter.png 로 만든다.

우선순위
1) 행사 기간(start~end) 밖  → off 이미지 (없으면 투명 1px)
2) count.txt 에 오늘 날짜 숫자가 있으면 → 남은 수량 띠를 그려서 사용
3) 그 외 → 시간대별 이미지(default / dates)
"""
import json, datetime, pathlib, io, math, re
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
JST = datetime.timezone(datetime.timedelta(hours=9))
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
RED, NAVY, GOLD = (215, 53, 43), (31, 58, 104), (255, 224, 138)


def in_period(cfg, now):
    start = datetime.datetime.strptime(cfg["start"], "%Y-%m-%d %H:%M").replace(tzinfo=JST)
    end = datetime.datetime.strptime(cfg["end"], "%Y-%m-%d %H:%M").replace(tzinfo=JST) + datetime.timedelta(seconds=59)
    return start <= now <= end


def slot_image(cfg, now):
    slots = cfg.get("dates", {}).get(now.strftime("%Y-%m-%d"), cfg["default"])
    slots = sorted(slots, key=lambda s: s["from"])
    hm = now.strftime("%H:%M")
    chosen = slots[-1]["image"]
    for s in slots:
        if s["from"] <= hm:
            chosen = s["image"]
    return (ROOT / chosen).read_bytes(), chosen


def today_count(now):
    p = ROOT / "count.txt"
    if not p.exists():
        return None
    for line in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d{4}-\d{2}-\d{2})\s+(\d+)\s*$", line)
        if m and m.group(1) == now.strftime("%Y-%m-%d"):
            return int(m.group(2))
    return None


def count_image(remaining, now):
    if remaining >= 16:
        main, color = f"本日の先着GIFT 残り{math.ceil(remaining / 5) * 5}名以下", RED
    elif remaining >= 6:
        main, color = f"本日の先着GIFT 残り{remaining}名", RED
    elif remaining >= 1:
        main, color = "本日の先着GIFT 残りわずか！", RED
    else:
        main, color = "本日分終了｜明日0:00から再スタート", NAVY
    im = Image.new("RGB", (820, 100), color)
    d = ImageDraw.Draw(im)
    d.text((410, 44), main, font=ImageFont.truetype(FONT, 40, index=1), fill="white", anchor="mm")
    d.text((410, 84), f"※{now:%m/%d %H:%M}時点の目安です　※先着順・なくなり次第終了",
           font=ImageFont.truetype(FONT, 18, index=1), fill=(255, 215, 200) if color == RED else (200, 215, 240), anchor="mm")
    buf = io.BytesIO(); im.save(buf, "PNG")
    return buf.getvalue(), main


def main():
    cfg = json.loads((ROOT / "schedule.json").read_text(encoding="utf-8"))
    now = datetime.datetime.now(JST)
    if not in_period(cfg, now):
        off = cfg.get("off")
        if off:
            new, label = (ROOT / off).read_bytes(), off
        else:
            buf = io.BytesIO(); Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(buf, "PNG")
            new, label = buf.getvalue(), "투명 1px"
    else:
        n = today_count(now)
        if n is not None:
            new, label = count_image(max(cfg.get("quota", 100) - n, 0), now)
        else:
            new, label = slot_image(cfg, now)
    out = ROOT / "counter.png"
    if out.exists() and out.read_bytes() == new:
        print(f"{now:%Y-%m-%d %H:%M} JST 변경 없음 ({label})"); return
    out.write_bytes(new)
    print(f"{now:%Y-%m-%d %H:%M} JST → {label}")


if __name__ == "__main__":
    main()
