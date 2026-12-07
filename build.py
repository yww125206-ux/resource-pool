#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资源池检索站构建脚本
解析 ~/workspace/research_notes/*/catalog.md（表格 / 列表 / 卡片 三种体例）
输出 entries.json（全量统一 JSON）+ index.html（单文件静态站，数据内嵌）
解析不了的行跳过并计数，绝不编造。
"""
import json
import os
import re
import sys

SRC = os.path.expanduser("~/workspace/research_notes")
OUT_DIR = os.path.expanduser("~/workspace/resource-pool-site")

# 目录名 -> 类目名（据 INDEX.md）
CATS = {
    "fmhy-harvest-20261205": "FMHY 全站搬运",
    "free-for-dev-harvest-20261205": "free-for.dev 搬运",
    "ai-bot-harvest-20261205": "AI 工具集搬运",
    "selfhosted-harvest-20261205": "自托管开源搬运",
    "enzj-harvest-20261206": "AI 工具箱搬运",
    "chongbuluo-harvest-20261206": "虫部落搬运",
    "laolarou-harvest-20261206": "老腊肉资源铺搬运",
    "learning-harvest-20261205": "学习与编程书",
    "ebooks-docs-20261206": "电子书与开放文档",
    "science-data-20261206": "天文与科学数据",
    "open-data-academic-20261205": "开放数据与学术",
    "finance-data-20261206": "金融经济公开数据",
    "law-gov-20261206": "法律与政务公开",
    "exams-career-20261206": "考试与职业资格",
    "kids-education-20261206": "儿童教育",
    "language-learning-20261206": "语言学习",
    "podcasts-audio-20261206": "播客与有声",
    "music-audio-20261205": "音乐与音效",
    "music-learning-20261206": "乐谱与音乐学习",
    "video-assets-20261206": "视频素材与剪辑",
    "design-assets-20261205": "设计素材",
    "photo-stocks-20261206": "摄影图库",
    "3d-models-20261206": "3D 模型与打印",
    "travel-maps-20261205": "旅行与地图",
    "gis-data-20261206": "GIS 与地图数据",
    "health-fitness-20261205": "健康健身",
    "recipes-life-20261206": "菜谱与生活",
    "home-life-skills-20261206": "家居生活技能",
    "agriculture-20261206": "农业与农村",
    "sports-outdoors-20261206": "体育与户外",
    "accessibility-elderly-20261206": "无障碍与适老",
    "games-assets-20261206": "开源游戏与游戏素材",
    "news-archives-20261206": "新闻与杂志档案",
    "pets-20261206": "宠物",
    "weather-disaster-20261206": "气象与灾害",
    "auto-data-20261206": "汽车数据与维修",
    "diy-crafts-20261206": "手工 DIY 与木工",
    "history-archives-20261206": "历史档案与地方志",
    "religion-philosophy-20261206": "宗教哲学公开典籍",
    "medicine-pharmacy-20261206": "医疗药品与疾病查询",
    "camping-20261206": "露营与户外装备",
    "patents-trademarks-20261206": "专利与商标查询",
    "parenting-20261206": "母婴育儿",
    "adult-education-20261206": "成人职业教育与公开课",
    "gardening-20261206": "园艺",
    "legal-streaming-20261205": "合法影视来源",
    "office-templates-20261205": "办公模板",
    "stem-education-20261207": "STEM 与科学教育",
    "home-renovation-20261207": "家居装修与房产",
    "job-hunting-20261207": "求职招聘与职业规划",
    "site-visual-assets-20261205": "官网视觉素材",
}

URL_RE = re.compile(r"https?://[^\s\)\]｜|）>\"']+")
MDLINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
DOMAIN_RE = re.compile(r"^([a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,})(/[^\s|]*)?")

stats = {"parsed": 0, "skipped": 0}
per_file = {}


def clean(text):
    if text is None:
        return ""
    t = text.strip()
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = t.replace("`", "")
    return t.strip()


def extract_url(cell):
    """从单元格提取 URL；支持 markdown 链接、裸 URL、裸域名。返回 (url, name_from_link)"""
    if not cell:
        return "", ""
    m = MDLINK_RE.search(cell)
    if m:
        return m.group(2).rstrip(".,;"), m.group(1)
    m = URL_RE.search(cell)
    if m:
        return m.group(0).rstrip(".,;"), ""
    m = DOMAIN_RE.match(cell.strip())
    if m:
        return "https://" + m.group(0).rstrip(".,;"), ""
    return "", ""


def clean_name(cell):
    """名称单元格：若是 markdown 链接则取链接文字"""
    if not cell:
        return ""
    m = MDLINK_RE.search(cell)
    if m:
        return clean(m.group(1))
    return clean(cell)


def bucket_of(license_text, commercial_text):
    """商用档位四档：可商用 / 需署名 / 仅个人 / 待核实。只依据原文措辞，不推断。"""
    t = (commercial_text or "").strip()
    lic = (license_text or "").strip()
    # 1) 先看显式「可否商用」列
    if t:
        if any(k in t for k in ("不可商用", "不可", "仅个人", "个人学习", "个人使用", "非商用", "不适用")):
            if "不适用" not in t:
                return "仅个人"
        if "署名" in t:
            return "需署名"
        if "须授权" in t or "需授权" in t or "受限" in t:
            return "仅个人"
        if "可商用" in t or "✅" in t or t in ("是", "可", "可以", "支持"):
            return "可商用"
        if t == "否":
            return "仅个人"
    both = lic + " " + t
    # 2) 待核实优先于含糊推断
    if "待核实" in both or "待核" in both:
        return "待核实"
    # 3) 由授权文本判断
    if "BY-NC" in lic or "CC BY-NC" in lic:
        return "仅个人"
    if "CC BY" in lic or "署名" in lic:
        return "需署名"
    if any(k in lic for k in ("CC0", "公版", "MIT", "GPL", "Apache", "BSD", "Unlicense", "LGPL", "MPL", "ISC")):
        return "可商用"
    if "免费可商用" in lic or "可商用" in lic:
        return "可商用"
    if any(k in lic for k in ("不可商用", "仅个人")):
        return "仅个人"
    return "待核实"


def verify_of(cell):
    """验活等级 A/B/C 归一化；无依据返回空串"""
    if not cell:
        return ""
    t = cell.strip()
    m = re.match(r"^([ABC])\b", t) or re.match(r"^([ABC])\s*级", t) or re.search(r"([ABC])\s*级", t)
    if m:
        return m.group(1)
    if "待核实" in t or "待复核" in t or "待补验" in t:
        return "C"
    if "交叉确认" in t or "交叉" in t:
        return "B"
    if "直连" in t or "直开" in t or "已验" in t or "抽样" in t:
        return "A"
    return ""


def map_columns(headers):
    """表头 -> 字段映射（按优先级）"""
    cols = {}
    norm = [re.sub(r"\s+", "", h) for h in headers]
    for i, h in enumerate(norm):
        if "名称" in h and "name" not in cols:
            cols["name"] = i
    if "name" not in cols:
        for i, h in enumerate(norm):
            if h in ("代表作", "站点/资源") :
                cols["name"] = i
                break
    for i, h in enumerate(norm):
        if h == "#":
            continue
        if ("链接" in h or "网址" in h or "域名" in h or h == "直达") and "url" not in cols:
            cols["url"] = i
    # 简介
    for i, h in enumerate(norm):
        if any(k in h for k in ("简介", "用途", "说明", "一句话")) and "desc" not in cols:
            cols["desc"] = i
    # 授权（多候选按优先级）
    lic_prio = ["来源性质/授权", "授权", "许可证", "免费范围", "来源性质", "免费模式", "标签"]
    lic_cols = []
    for prio in lic_prio:
        for i, h in enumerate(norm):
            if prio in h and i not in lic_cols and i != cols.get("desc") and i != cols.get("name") and i != cols.get("url"):
                lic_cols.append(i)
                break
    if lic_cols:
        cols["license"] = lic_cols[0]
        if len(lic_cols) > 1:
            cols["license2"] = lic_cols[1]
    for i, h in enumerate(norm):
        if "商用" in h and "commercial" not in cols:
            cols["commercial"] = i
    for i, h in enumerate(norm):
        if ("验活" in h or h == "验证") and "日期" not in h and "verify" not in cols:
            cols["verify"] = i
    # desc 兜底：free-for-dev 的「免费额度要点」
    if "desc" not in cols:
        for i, h in enumerate(norm):
            if "免费额度" in h:
                cols["desc"] = i
                break
    return cols


def section_excluded(section):
    """仅当小节本身是「剔除/失效清单」时才排除；标题里顺带提及『已剔除失效』的正常小节不排除"""
    s = section.strip()
    if re.match(r"^(已剔除|剔除|失效|已失效|移除)", s):
        return True
    return bool(re.search(r"(剔除|失效|下线|移除).{0,4}(清单|条目|名单|列表)", s))


EXCLUDE_SECTION = ()  # 兼容旧引用，实际判断走 section_excluded()


def parse_table_rows(lines, batch, category, entries):
    i = 0
    section = ""
    sub_url = ""
    n = len(lines)
    while i < n:
        line = lines[i]
        if line.startswith("## "):
            section = line[3:].strip()
            sub_url = ""
        if line.startswith("### "):
            section = line[4:].strip()
            u, _ = extract_url(line)
            if not u and batch.startswith("laolarou"):
                mm = re.search(r"category-(\d+)", line)
                if mm:  # 文件内两处明示的全称规律：category-NN.html
                    u = f"https://www.laolarouzy.com/category-{mm.group(1)}.html"
            sub_url = u
        if line.lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]) and "---" in lines[i + 1]:
            headers = [clean(c) for c in line.strip().strip("|").split("|")]
            cols = map_columns(headers)
            i += 2
            excluded = section_excluded(section)
            while i < n and lines[i].lstrip().startswith("|"):
                raw = lines[i]
                cells = [c.strip() for c in raw.strip().strip("|").split("|")]
                i += 1
                if "name" not in cols or len(cells) <= max(cols.values()):
                    stats["skipped"] += 1
                    continue
                if excluded:
                    stats["skipped"] += 1
                    continue
                name = clean_name(cells[cols["name"]])
                url, link_name = ("", "")
                if "url" in cols and len(cells) > cols["url"]:
                    url, link_name = extract_url(cells[cols["url"]])
                if not url and sub_url:
                    url = sub_url
                if not url:
                    # URL 可能藏在名称的 markdown 链接里（news-archives 体例）
                    url, ln = extract_url(cells[cols["name"]])
                    if ln:
                        link_name = ln
                if not name and link_name:
                    name = clean(link_name)
                if not name or not url:
                    stats["skipped"] += 1
                    continue
                desc = clean(cells[cols["desc"]]) if "desc" in cols and len(cells) > cols["desc"] else ""
                lic = clean(cells[cols["license"]]) if "license" in cols and len(cells) > cols["license"] else ""
                if "license2" in cols and len(cells) > cols["license2"]:
                    extra = clean(cells[cols["license2"]])
                    if extra and extra not in lic:
                        lic = (lic + " · " + extra) if lic else extra
                commercial = clean(cells[cols["commercial"]]) if "commercial" in cols and len(cells) > cols["commercial"] else ""
                verify = verify_of(cells[cols["verify"]]) if "verify" in cols and len(cells) > cols["verify"] else ""
                entries.append(make_entry(name, url, desc, category, lic, commercial, verify, batch, section))
                stats["parsed"] += 1
            continue
        i += 1


LIST_RE = re.compile(r"^-\s*★?\s*\*\*(.+?)\*\*\s*[—–]\s*(.+)$")


def parse_list_lines(lines, batch, category, entries):
    section = ""
    for line in lines:
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        m = LIST_RE.match(line.strip())
        if not m:
            continue
        if section_excluded(section):
            stats["skipped"] += 1
            continue
        name = clean(m.group(1))
        rest = m.group(2)
        parts = [p.strip() for p in rest.split("｜")]
        url = ""
        url_idx = -1
        for idx, p in enumerate(parts):
            u, _ = extract_url(p)
            if u:
                url, url_idx = u, idx
                break
        if not name or not url:
            stats["skipped"] += 1
            continue
        lic = ""
        desc_parts = []
        for idx, p in enumerate(parts):
            if idx == url_idx:
                continue
            if idx == url_idx - 1:
                lic = clean(p)
            elif idx < url_idx:
                desc_parts.append(p)
        desc = clean(" ".join(desc_parts))
        entries.append(make_entry(name, url, desc, category, lic, "", "", batch, section))
        stats["parsed"] += 1


FIELD_RE = re.compile(r"^-\s*(?:\*\*)?([^：:*]{2,10}?)(?:\*\*)?[：:]\s*(.*)$")


def parse_cards(lines, batch, category, entries):
    section = ""
    card = None
    cards = []

    def flush():
        if card:
            cards.append(card)

    for line in lines:
        if line.startswith("## "):
            flush()
            card = None
            section = line[3:].strip()
            continue
        if line.startswith("### "):
            flush()
            title = re.sub(r"^\d+[\.、]\s*", "", line[4:].strip())
            card = {"name": clean(title), "fields": {}, "section": section}
            continue
        if card is not None:
            m = FIELD_RE.match(line.strip())
            if m:
                card["fields"][m.group(1).strip()] = m.group(2).strip()
    flush()
    for c in cards:
        f = c["fields"]
        url = ""
        if "链接" in f:
            url, _ = extract_url(f["链接"])
        if not url and "图片页" in f:
            url, _ = extract_url(f["图片页"])
        if not url and "直链" in f:
            url, _ = extract_url(f["直链"])
        if not c["name"] or not url:
            if f:  # 有字段的卡片才算候选条目
                stats["skipped"] += 1
            continue
        if section_excluded(c["section"]):
            stats["skipped"] += 1
            continue
        desc = clean(f.get("简介", "") or f.get("画面", ""))
        lic = clean(f.get("来源性质", "") or f.get("授权", ""))
        verify = verify_of(f.get("验活等级", "") or f.get("验活", ""))
        entries.append(make_entry(c["name"], url, desc, category, lic, "", verify, batch, c["section"]))
        stats["parsed"] += 1


def make_entry(name, url, desc, category, lic, commercial, verify, batch, section):
    return {
        "name": name[:80],
        "url": url,
        "desc": desc,
        "category": category,
        "license": lic[:60],
        "commercial": commercial,
        "bucket": bucket_of(lic, commercial),
        "verify": verify,
        "batch": batch,
        "section": re.sub(r"^[一二三四五六七八九十\d、\.\s]+", "", section)[:30],
    }


def main():
    entries = []
    files = sorted(
        d for d in os.listdir(SRC)
        if os.path.isdir(os.path.join(SRC, d)) and os.path.exists(os.path.join(SRC, d, "catalog.md"))
    )
    for d in files:
        category = CATS.get(d, d)
        path = os.path.join(SRC, d, "catalog.md")
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        before = stats["parsed"]
        parse_table_rows(lines, d, category, entries)
        parse_list_lines(lines, d, category, entries)
        parse_cards(lines, d, category, entries)
        per_file[d] = stats["parsed"] - before
    # Curated, schema-compatible additions live beside this script.
    batch_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "batches")
    seen_urls = {entry["url"] for entry in entries}
    if os.path.isdir(batch_dir):
        for filename in sorted(os.listdir(batch_dir)):
            if not filename.endswith(".json"):
                continue
            with open(os.path.join(batch_dir, filename), encoding="utf-8") as fh:
                batch = json.load(fh)
            added = 0
            for entry in batch:
                if entry["url"] in seen_urls:
                    continue
                entries.append(entry)
                seen_urls.add(entry["url"])
                added += 1
            per_file[filename[:-5]] = added
            stats["parsed"] += added
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "entries.json"), "w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=1)
    print(f"files={len(files)} parsed={stats['parsed']} skipped={stats['skipped']}")
    for d, c in sorted(per_file.items(), key=lambda x: -x[1]):
        print(f"  {c:6d}  {d}")
    # 供 build_html 使用
    with open(os.path.join(OUT_DIR, "_entries.pkl.json"), "w", encoding="utf-8") as fh:
        json.dump({"entries": entries, "cats": CATS}, fh, ensure_ascii=False)


if __name__ == "__main__":
    main()
