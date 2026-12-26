# ICS VALARM 探针（别过期 · 票 01）

验证 **iPhone / Android 的系统日历订阅一份 HTTPS 的 `.ics` 后，事件里的 `VALARM` 到点会不会弹系统提醒**。
结论决定 v16 里「ICS 日历订阅」能不能当提醒降级通道（票 07 做不做）。

## 订阅链接（直接拿去用）

- **滚动版（一直有效）**：<https://luoruiqing.github.io/ics-valarm-probe/probe.ics>
  - GitHub Actions 每 30 分钟重跑 `generate.py`，文件里铺了**未来 2 小时、每 10 分钟一组**的事件：
    - `① HH:MM 应弹（带 VALARM）` —— 带 `VALARM ACTION:DISPLAY / TRIGGER:PT0S`
    - `② HH:MM 不该弹（无 VALARM）` —— 同一时刻、**故意不放** `VALARM`（对照组）
  - 订阅后等下一个 `HH:MM`（最多 10 分钟）就能观察。
- 备用 CDN（`text/calendar`）：<https://cdn.jsdelivr.net/gh/luoruiqing/ics-valarm-probe@main/probe.ics>
  - jsDelivr 会缓存，时效不如上面的 Pages 链接；只在 Pages 打不开时用。
- 按需版（当场 10 分钟验证，精确 3 个事件）：本机 `python3 generate.py --mode clean --out probe-clean.ics`
  - ① 到点触发（`TRIGGER:PT0S`）② 提前 3 分钟触发（`TRIGGER:-PT3M`）③ 无 VALARM 对照
  - 时间 = 生成时刻 +4 / +5 / +6 分钟；**要自己上传到任意公网 HTTPS**（手机拉不到局域网）。
  - 直接改本仓库里的 `probe-clean.ics` 也行（需 `gh api` 更新，时间和文件内 DTSTAMP 要对得上）。

## 10 分钟步骤

### iPhone（系统日历）

1. 设置 → App → 日历 → 日历账户 → 添加账户 → **其他** → **添加已订阅的日历**（或直接在 Safari 打开链接点它）。
2. 填上面的 `.ics` 链接（https），保存。
3. 打开日历 App → 底部「日历」→「别过期·ICS 提醒验证」旁 ⓘ → 确认 **日程提醒** 是**开**的。
4. 锁屏等到点，记录 **① 有没有弹**、**② 有没有弹**，截图。
5. 顺手记一下：设置 → App → 日历 → 默认提醒时间 → 「日程」当时选的是什么。

### Android

1. 系统日历 App → 设置 / 账户 → **通过网址订阅**（各家叫法：订阅日历 / 添加订阅日历 / 通过 URL 添加，通常在日历设置里）。
   - Google 日历 App **不能**直接加 URL 订阅，要电脑网页版「其他日历 → 通过网址添加」。
   - 一定要选「订阅」，**不要选导入**（导入 = 复制成本地事件，测不出订阅行为）。
2. 粘贴同一个链接。
3. 锁屏等到点，记录 ① / ②，截图。

## 结果怎么判

| 观察 | 含义 | 对票 07 的影响 |
| --- | --- | --- |
| ① 弹、② 不弹 | ICS 里的 `VALARM` 被系统日历尊重 | 可以当降级通道 |
| ① ② 同时弹 | 客户端不理 `VALARM`，按「默认提醒时间」弹 | 仍可指定「事件当天的默认提醒」，但触发时间不由我们控制（取决于用户默认设置）；要评估是否可接受 |
| ① ② 都不弹 / 拉不到文件 | 该平台订阅提醒不可用 | 该平台隐藏 ICS 入口，降级只剩首屏横幅 |
| 文件拉不到（提示页/HTML） | 域名被拦 | 等备案域名；CloudBase 默认域名可能返回提示页 |

## 记录表（测完回填）

| 平台 | 机型 | 系统版本 | 日历 App | ① 带 VALARM | ② 无 VALARM 对照 | 截图 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | | | 系统日历 | ⚪ | ⚪ | | 默认提醒时间＝？ |
| Android | | | | ⚪ | ⚪ | | |

加测（CloudBase 部署后）：默认域名 `/api/ics` 能不能被系统日历拉到 → ⚪

## 已知的平台事实（有出处）

- **iOS 支持订阅外部 .ics**：iPhone 使用手册 · 设置多个日历：「你可以为创建**或订阅的**日历打开日程通知」。
  <https://support.apple.com/zh-cn/guide/iphone/iph3d1110d4/ios>
- **iOS 订阅路径**：设置 → App → 日历 → 日历账户 → 添加账户 → 其他 → 添加已订阅的日历。
  <https://support.apple.com/zh-cn/guide/iphone/ipha0d932e96/ios>
- **iOS 的坑（社区，2020）**：有人说 iOS 13 起订阅日历走的是「默认提醒时间」，不是 ICS 里的 VALARM（所以有 ② 对照事件）。
  <https://apple.stackexchange.com/questions/48014>
- **Google 日历 App 不能加 URL 订阅**：「You can't subscribe to a calendar in the Google Calendar app for Android, iPhone, or iPad.」
  <https://support.google.com/calendar/answer/37100>
- **请求头**：订阅端点要返回 `text/calendar; charset=utf-8`（jsDelivr 实测是 `text/calendar; charset=utf-8`；GitHub raw 是 `text/plain`，可能被拒）。
- **国产 ROM 订阅入口不齐**：社区整理（tech-launch-calendar）说小米 / 华为 / 荣耀 / OPPO / vivo 自带日历「多数不支持 URL 订阅」，也有说小米在「日历 → 设置 → 日程导入 → URL 导入」。→ 真机第一步先确认有没有「订阅」入口，没有就记「该平台无此入口」。
- **iOS 默认提醒时间**：社区（Ask Different 2020、Reddit r/ios 2023）都说 iOS 13+ 订阅日历用的是「设置 → 日历 → 默认提醒时间 → 日程」而不是 ICS 里的 VALARM；默认值若是「无」，订阅日历就不会弹。所以记表时一定把这一项抄下来。
- 日期的「日历 App 刷新间隔」：iOS 订阅日历最快也要几分钟才拉到一次，`REFRESH-INTERVAL` / `X-PUBLISHED-TTL:PT5M` 已写进文件，但不保证被采纳。
