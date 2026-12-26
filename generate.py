#!/usr/bin/env python3
"""别过期 · ICS VALARM 探针生成器

生成一份只读日历订阅用的 .ics，用来回答：
  iPhone / Android 的系统日历订阅了这份日历时，会不会按 ICS 里的 VALARM 弹提醒？

两种模式：
  clean    （默认）此刻 +4 / +6 / +8 分钟各一个事件，适合当场 10 分钟验证
  rolling  接下来 --span 分钟内每 --step 分钟一组：① 带 VALARM ② 无 VALARM 对照
           由 GitHub Actions 每 30 分钟重跑，任何时刻订阅都等得到下一组

用法:
  python3 generate.py --out probe.ics
  python3 generate.py --mode rolling --span 120 --step 10 --out probe.ics
"""
import argparse, datetime

UTC = datetime.timezone.utc
BJ = datetime.timezone(datetime.timedelta(hours=8))


def fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")


def fold(line):
    """RFC 5545 75 字节折行（按 UTF-8 字节，不拆多字节字符）。"""
    b = line.encode("utf-8")
    if len(b) <= 75:
        return line
    out, cur, cur_b = [], "", 0
    for ch in line:
        cb = len(ch.encode("utf-8"))
        if cur_b + cb > 74:
            out.append(cur)
            cur, cur_b = " ", 1
        cur += ch
        cur_b += cb
    out.append(cur)
    return "\r\n".join(out)


def hhmm(dt):
    return dt.astimezone(BJ).strftime("%H:%M")


def build(mode="clean", span=120, step=10, now=None):
    now = (now or datetime.datetime.now(UTC)).replace(microsecond=0)

    def next_slot(after, minutes):
        base = (after + datetime.timedelta(minutes=minutes)).replace(second=0)
        return base

    events = []
    if mode == "clean":
        b = next_slot(now, 1)
        events.append((b + datetime.timedelta(minutes=3), "PT0S", "① 到点应弹（带 VALARM）",
                       "带 VALARM，TRIGGER:PT0S，到点应弹", "① VALARM 到点提醒"))
        events.append((b + datetime.timedelta(minutes=6), "-PT3M", "② 提前3分弹（带 VALARM）",
                       "带 VALARM，TRIGGER:-PT3M，开始前 3 分钟弹", "② VALARM 提前 3 分"))
        events.append((b + datetime.timedelta(minutes=5), None, "③ 对照 不该弹（无 VALARM）",
                       "没有 VALARM。若它也弹=用了默认提醒", None))
    else:
        slot = next_slot(now, 3)
        end = now + datetime.timedelta(minutes=span)
        while slot <= end:
            events.append((slot, "PT0S", f"① {hhmm(slot)} 应弹（带 VALARM）",
                           f"带 VALARM TRIGGER:PT0S，{hhmm(slot)} 应弹", f"① VALARM 到点 {hhmm(slot)}"))
            events.append((slot, None, f"② {hhmm(slot)} 不该弹（无 VALARM）",
                           f"无 VALARM 对照。若也弹=用了默认提醒时间", None))
            slot += datetime.timedelta(minutes=step)

    stamp = fmt(now)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//BieGuoQi//ICS VALARM Probe//ZH",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:别过期·ICS 提醒验证",
        "X-WR-CALDESC:验证系统日历是否触发订阅日历里的 VALARM",
        "REFRESH-INTERVAL;VALUE=DURATION:PT5M",
        "X-PUBLISHED-TTL:PT5M",
    ]
    for i, (start, trig, summary, desc, alarm_note) in enumerate(events):
        uid = f"probe-{mode}-{i}-{fmt(start)}@bieguoqi.test"
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{fmt(start)}",
            f"DTEND:{fmt(start + datetime.timedelta(minutes=15))}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
            "STATUS:CONFIRMED",
            "SEQUENCE:0",
            "TRANSP:OPAQUE",
        ]
        if trig:
            lines += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{alarm_note}", f"TRIGGER:{trig}", "END:VALARM"]
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n", events


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["clean", "rolling"], default="clean")
    ap.add_argument("--span", type=int, default=120)
    ap.add_argument("--step", type=int, default=10)
    ap.add_argument("--out", default="probe.ics")
    a = ap.parse_args()
    text, evs = build(a.mode, a.span, a.step)
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"wrote {a.out} mode={a.mode} events={len(evs)}")
    for start, trig, summary, *_ in evs[:6]:
        print(" ", start.astimezone(BJ).strftime("%m-%d %H:%M"), "VALARM" if trig else "control", summary)
