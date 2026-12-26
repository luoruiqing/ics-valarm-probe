#!/usr/bin/env python3
"""生成「别过期 · ICS VALARM 探针」日历文件（时间相对生成时刻）。

用法:
  python3 generate.py            # 生成 probe.ics，事件在 4/6/8 分钟后
  python3 generate.py --out x.ics
"""
import sys, datetime, argparse

def fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")

def build(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    base = (now + datetime.timedelta(minutes=1)).replace(second=0, microsecond=0)
    e1 = base + datetime.timedelta(minutes=3)   # 首个 VALARM 触发 ≈ 现在 +4 分钟
    e2 = base + datetime.timedelta(minutes=7)   # VALARM 提前 3 分钟 → ≈ 现在 +5 分钟
    e3 = base + datetime.timedelta(minutes=5)   # 无 VALARM 对照 ≈ 现在 +6 分钟
    stamp = fmt(now)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//BieGuoQi//ICS VALARM Probe//ZH",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:别过期·ICS 提醒验证",
        "X-WR-CALDESC:10 分钟验证系统日历是否触发订阅日历里的 VALARM",
        "REFRESH-INTERVAL;VALUE=DURATION:PT5M",
        "X-PUBLISHED-TTL:PT5M",
    ]

    def ev(uid, start, summary, desc, alarm=None):
        out = [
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
        if alarm:
            trigger, note = alarm
            out += [
                "BEGIN:VALARM",
                "ACTION:DISPLAY",
                f"DESCRIPTION:{note}",
                f"TRIGGER:{trigger}",
                "END:VALARM",
            ]
        out.append("END:VEVENT")
        return out

    # ① 到点触发（TRIGGER:PT0S）
    lines += ev(
        f"probe-1-alarm-at-{fmt(e1)}@bieguoqi.test",
        e1,
        "① VALARM 到点：应弹提醒",
        "验证①：事件里有 VALARM（TRIGGER:PT0S）。到点应弹一条系统日历提醒。",
        ("PT0S", "① VALARM 到点提醒"),
    )
    # ② 提前 3 分钟触发（TRIGGER:-PT3M）
    lines += ev(
        f"probe-2-alarm-early-{fmt(e2)}@bieguoqi.test",
        e2,
        "② VALARM 提前 3 分钟：应在开始前弹",
        "验证②：事件里的 VALARM 是 TRIGGER:-PT3M，应在开始前 3 分钟弹。",
        ("-PT3M", "② VALARM 提前 3 分钟提醒"),
    )
    # ③ 无 VALARM 对照
    lines += ev(
        f"probe-3-control-{fmt(e3)}@bieguoqi.test",
        e3,
        "③ 对照：没有 VALARM，不该弹",
        "验证③：事件里故意不放 VALARM。若它也弹，说明日历 App 用的是“默认提醒时间”而不是 ICS 里的 VALARM。",
    )
    lines.append("END:VCALENDAR")
    # RFC 5545: CRLF 换行
    return "\r\n".join(lines) + "\r\n", {"e1": e1, "e2": e2, "e3": e3, "alarm1": e1, "alarm2": e2 - datetime.timedelta(minutes=3)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="probe.ics")
    a = ap.parse_args()
    text, times = build()
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("wrote", a.out)
    for k, v in times.items():
        print(k, v.strftime("%Y-%m-%d %H:%M:%S UTC"), "| 北京时间", (v + datetime.timedelta(hours=8)).strftime("%H:%M:%S"))
