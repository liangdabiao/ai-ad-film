#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""广告分镜表生成与机械核对工具。

两个子命令：

  plan    生成 AIDA 节拍时间分配与镜头骨架（输出 JSON 骨架 + Markdown 表格）
  review  核对已有的分镜 JSON：镜号连续且不缺号、时间码从 0 开始且不重叠、
          总时长一致、beat 值合法、前三秒是否有镜头、AIDA 四段是否都被镜头覆盖

标准库实现，无第三方依赖。

分镜 JSON 结构（每镜一个对象）：

  [
    {
      "shot": 1,
      "start": 0.0,
      "duration": 3.2,
      "beat": "attention",        # attention | interest | desire | action
      "visual": "画面描述",
      "dialogue": "台词或空串",
      "subtitle": "字幕或空串",
      "sfx": "音效或空串",
      "transition": "切 / 叠 / 淡出"
    }
  ]

用法：
  python ad_timeline.py plan --duration 30 --beats attention:3,interest:10,desire:12,action:5
  python ad_timeline.py plan --duration 45 --preset scene --json > shots.json
  python ad_timeline.py review shots.json --duration 30

退出码：0 = 通过；1 = review 发现必须修复项；2 = 用法或输入错误（文件不存在、
JSON 不合法、时长非正等），以一行中文提示输出到 stderr，不抛 traceback。
分镜 JSON 兼容带 UTF-8 BOM 的文件（Windows 记事本保存的格式）。
"""

import argparse
import json
import math
import sys

BEATS = ("attention", "interest", "desire", "action")
BEAT_CN = {
    "attention": "注意",
    "interest": "兴趣",
    "desire": "欲望",
    "action": "行动",
}
BEAT_DESC = {
    "attention": "抓住注意力（前 3 秒决定观众划不划走）",
    "interest": "让人看懂（把功能放进具体场景演出来）",
    "desire": "建立欲望（让观众想要这个结果）",
    "action": "留下印象（记住产品与卖点，做出行动）",
}


class SkillError(Exception):
    """可预期的输入错误：以一行中文提示退出（退出码 2），不抛 traceback。"""


def parse_beats(spec):
    """'attention:3,interest:10' -> {'attention': 3.0, ...}"""
    out = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" not in part:
            raise SkillError("节拍格式应为 attention:3,interest:10 收到: %s" % part)
        name, secs = part.split(":", 1)
        name = name.strip().lower()
        if name not in BEATS:
            raise SkillError("未知节拍 %r，可选: %s" % (name, ", ".join(BEATS)))
        try:
            secs = float(secs)
        except ValueError:
            raise SkillError("节拍 %s 的秒数不是数字: %r" % (name, secs))
        if secs <= 0:
            raise SkillError("节拍 %s 的秒数必须为正数，收到: %s" % (name, secs))
        out[name] = secs
    missing = [b for b in BEATS if b not in out]
    if missing:
        raise SkillError("缺少节拍: %s" % ", ".join(missing))
    return out


def default_scene_beats(duration):
    """场景短片的默认节拍分配（秒），合计严格等于 duration。"""
    attention = min(3.0, duration * 0.2)
    action = min(7.0, duration * 0.25)
    mid = duration - attention - action
    return {"attention": attention, "interest": mid * 0.45, "desire": mid * 0.55, "action": action}


def default_pr_beats(duration):
    """长篇产品 PR 的默认节拍分配（秒），合计严格等于 duration。"""
    intro = min(15.0, duration * 0.08)
    outro = min(30.0, duration * 0.15)
    mid = duration - intro - outro
    return {"attention": intro, "interest": mid * 0.45, "desire": mid * 0.55, "action": outro}


def fmt_time(t):
    m = int(t // 60)
    s = t - m * 60
    return "%02d:%05.2f" % (m, s)


def build_plan(beats, shots_per_beat):
    """按节拍生成镜头骨架。shots_per_beat 为 int 或 {beat: int}。"""
    if isinstance(shots_per_beat, int):
        shots_per_beat = {"beat": shots_per_beat}
    shots = []
    n = 1
    cursor = 0.0
    for beat in BEATS:
        total = beats[beat]
        count = max(1, shots_per_beat.get(beat, shots_per_beat.get("beat", 1)))
        each = total / count
        for _ in range(count):
            dur = each
            shots.append({
                "shot": n,
                "start": round(cursor, 3),
                "duration": round(dur, 3),
                "beat": beat,
                "visual": "",
                "dialogue": "",
                "subtitle": "",
                "sfx": "",
                "transition": "",
            })
            cursor += dur
            n += 1
    return shots


def cmd_plan(args):
    if args.duration <= 0:
        raise SkillError("--duration 必须为正数，收到: %s" % args.duration)
    if args.shots_per_beat < 1:
        print("提示: --shots-per-beat 最小为 1，已按 1 处理", file=sys.stderr)

    if args.beats:
        beats = parse_beats(args.beats)
    elif args.preset == "pr":
        beats = default_pr_beats(args.duration)
    else:
        beats = default_scene_beats(args.duration)

    total = sum(beats.values())
    if abs(total - args.duration) > 0.05:
        print("提示: 节拍合计 %.2fs 与声明时长 %.2fs 不一致，已按节拍实际值生成" % (total, args.duration),
              file=sys.stderr)

    shots = build_plan(beats, {"beat": args.shots_per_beat})

    if args.json:
        print(json.dumps(shots, ensure_ascii=False, indent=2))
        return 0

    label = "自定义节拍" if args.beats else "%s 片型" % args.preset
    print("# 广告分镜表骨架（%s，总时长 %.2fs）\n" % (label, total))
    print("| 镜号 | 时间码 | 时长 | AIDA 拍 | 画面 | 台词 | 字幕 | 音效 | 转场 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in shots:
        end = s["start"] + s["duration"]
        print("| %d | %s - %s | %.1fs | %s | %s | %s | %s | %s | %s |" % (
            s["shot"], fmt_time(s["start"]), fmt_time(end), s["duration"],
            BEAT_CN[s["beat"]], s["visual"] or "　", s["dialogue"] or "—",
            s["subtitle"] or "—", s["sfx"] or "—", s["transition"] or "—"))

    print("\n## AIDA 节拍说明\n")
    for beat in BEATS:
        print("- **%s（%.1fs）**：%s" % (BEAT_CN[beat], beats[beat], BEAT_DESC[beat]))
    print("\n> 画面/台词/字幕/音效/转场为空白，需要人工填写；填完用 `review` 子命令核对。")
    return 0


def load_shots(path):
    """读取并基本校验分镜 JSON。任何问题都以 SkillError 抛出。"""
    try:
        # utf-8-sig 兼容 Windows 记事本保存的带 BOM 文件
        with open(path, "r", encoding="utf-8-sig") as f:
            shots = json.load(f)
    except OSError as e:
        raise SkillError("无法读取分镜文件 %r：%s" % (path, e.strerror or e))
    except UnicodeDecodeError as e:
        raise SkillError("分镜文件不是 UTF-8 编码（%s），请先转成 UTF-8 再试" % e)
    except json.JSONDecodeError as e:
        raise SkillError("分镜文件不是合法 JSON：%s" % e)
    if not isinstance(shots, list) or not shots:
        raise SkillError("分镜文件为空或格式不对（应为非空 JSON 数组）")
    for i, s in enumerate(shots):
        if not isinstance(s, dict):
            raise SkillError("第 %d 项不是 JSON 对象" % (i + 1))
    return shots


def cmd_review(args):
    shots = load_shots(args.file)
    problems = []
    warnings = []

    # 字段完整性 + 镜号连续
    for i, s in enumerate(shots):
        expected = i + 1
        if "shot" not in s:
            problems.append("第 %d 镜缺少字段 shot" % expected)
        elif s["shot"] != expected:
            problems.append("第 %d 镜镜号不连续：应为 %d，实际 %s" % (expected, expected, s["shot"]))
        for key in ("start", "duration", "beat"):
            if key not in s:
                problems.append("第 %d 镜缺少字段 %s" % (expected, key))

    # beat 值合法性
    for i, s in enumerate(shots):
        beat = s.get("beat")
        if beat is not None and beat not in BEATS:
            problems.append("第 %d 镜 beat 值未知: %r（可选: %s）" % (i + 1, beat, ", ".join(BEATS)))

    # 时间码数值：合法数字、起点非负、时长为正
    timings = []  # (镜号, start, duration)，仅收数值合法的镜头
    for i, s in enumerate(shots):
        expected = i + 1
        if "start" not in s or "duration" not in s:
            continue  # 缺字段已在上面报过
        try:
            start = float(s["start"])
            dur = float(s["duration"])
        except (TypeError, ValueError):
            problems.append("第 %d 镜 start/duration 不是数字：start=%r, duration=%r"
                            % (expected, s.get("start"), s.get("duration")))
            continue
        if not (math.isfinite(start) and math.isfinite(dur)):
            problems.append("第 %d 镜 start/duration 不是有限数字：start=%r, duration=%r"
                            % (expected, s.get("start"), s.get("duration")))
            continue
        if start < 0:
            problems.append("第 %d 镜起点为负: %.2f" % (expected, start))
        if dur <= 0:
            problems.append("第 %d 镜时长非正: %s" % (expected, dur))
        timings.append((expected, start, dur))

    # 时间码衔接：第一镜必须从 0 开始，之后每镜紧接上一镜
    cursor = 0.0
    for expected, start, dur in timings:
        if abs(start - cursor) > 0.02:
            problems.append("第 %d 镜时间码断裂/重叠：应为起点 %.2f，实际 %.2f" % (expected, cursor, start))
        cursor = max(cursor, start + dur)
    total = cursor

    # 总时长 vs 声明
    if args.duration is not None:
        if abs(total - args.duration) > 0.05:
            problems.append("总时长 %.2fs 与声明时长 %.2fs 不一致" % (total, args.duration))
    else:
        warnings.append("未声明总时长（--duration），实际分镜总长 %.2fs" % total)

    # 前三秒是否有镜头
    first3 = [(exp, start, dur) for exp, start, dur in timings
              if start < 3.0 and start + dur > 0.0]
    if total > 0 and not first3:
        problems.append("前三秒没有任何镜头覆盖，注意力节拍缺失")
    elif first3:
        first_exp = min(first3, key=lambda t: t[1])[0]
        if not (shots[first_exp - 1].get("visual") or "").strip():
            warnings.append("前三秒首个镜头的「画面」为空，无法判断钩子是否成立")

    # AIDA 覆盖（只统计合法 beat）
    covered = set(s.get("beat") for s in shots if s.get("beat") in BEATS)
    for beat in BEATS:
        if beat not in covered:
            warnings.append("AIDA「%s」段没有任何镜头" % BEAT_CN[beat])

    beat_counts = {}
    for s in shots:
        b = s.get("beat")
        if b in BEATS:
            beat_counts[b] = beat_counts.get(b, 0) + 1

    print("# 分镜核对结果\n")
    print("- 镜头数：%d" % len(shots))
    print("- 分镜总时长：%.2fs" % total)
    if beat_counts:
        print("- 各节拍镜头数：%s" % ", ".join(
            "%s=%d" % (BEAT_CN[b], beat_counts[b]) for b in BEATS if b in beat_counts))
    else:
        print("- 各节拍镜头数：无（beat 缺失或不合法）")
    print("- 前三秒镜头数：%d" % len(first3))

    if problems:
        print("\n## 必须修复\n")
        for p in problems:
            print("- [ ] %s" % p)
    else:
        print("\n## 机械核对：通过\n")

    if warnings:
        print("\n## 需要人工判断\n")
        for w in warnings:
            print("- [ ] %s" % w)

    print("\n> 机械核对只查结构。内容是否讲清卖点、钩子是否成立、界面是否准确，"
          "仍需按 `references/review-checklist.md` 逐条人工过。")

    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(
        description="广告分镜表生成与核对",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("plan", help="生成 AIDA 节拍与镜头骨架")
    p.add_argument("--duration", type=float, required=True, help="片子总时长（秒），必须为正数")
    p.add_argument("--preset", choices=["scene", "pr"], default="scene",
                   help="scene=场景短片默认分配；pr=长篇产品 PR 默认分配")
    p.add_argument("--beats", help="手动指定节拍，如 attention:3,interest:10,desire:12,action:5")
    p.add_argument("--shots-per-beat", type=int, default=1,
                   help="每个节拍拆成几个镜头（默认 1，最小 1）")
    p.add_argument("--json", action="store_true", help="输出 JSON 而非 Markdown 表格")
    p.set_defaults(func=cmd_plan)

    r = sub.add_parser("review", help="核对已有分镜 JSON")
    r.add_argument("file", help="分镜 JSON 文件路径")
    r.add_argument("--duration", type=float, help="声明的总时长（秒），给则做一致性核对")
    r.set_defaults(func=cmd_review)

    args = ap.parse_args()
    try:
        sys.exit(args.func(args))
    except SkillError as e:
        print("错误：%s" % e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
