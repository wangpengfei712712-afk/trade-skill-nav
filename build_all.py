# -*- coding: utf-8 -*-
"""外贸 Skill 导航（全流程宽口径 2000+）。
板块：外贸专项 + 客户开发与销售 + 跨境电商平台运营 + 通用提效工具。
剔除纯国内电商平台（淘宝/京东/拼多多/抖音小店/小红书/闲鱼/快手/视频号）条目。
"""
import re, json, os, datetime, collections

ROOT = r"D:\WorkBuddy\trade-nav-2000"

# ---------- 数据源 ----------
html = open(r"D:\WorkBuddy\ecom-skill-nav\index.html", encoding="utf-8").read()
m = re.search(r"const DATA\s*=\s*(\[.*?\]);\n", html, re.S)
ecom = json.loads(m.group(1))
trade = json.load(open(r"D:\WorkBuddy\trade-skill-nav\data.json", encoding="utf-8"))
sales = json.load(open(r"D:\WorkBuddy\role-skill-nav\data.json", encoding="utf-8"))
print("源数据 电商:", len(ecom), "外贸:", len(trade), "销售:", len(sales))

DOMESTIC = {"淘宝", "京东", "拼多多", "抖音小店", "小红书", "闲鱼", "快手", "视频号"}

def norm_license(l):
    if not l or l in ("NOASSERTION", "Unknown", "unknown"):
        return "未标注"
    return l

def base_item(x, g):
    d = x.get("d") or ""
    if d.lstrip().startswith("#"):
        d = d.lstrip("# ").strip()
    if d == x.get("s"):
        d = ""
    return {
        "t": x["t"], "n": x["n"], "s": x["s"], "d": d,
        "g": g, "c": x["c"],
        "tg": [p for p in (x.get("p") or []) if p != "通用"],
        "r": x["r"], "ru": x["ru"], "u": x.get("u") or "",
        "dir": x.get("dir") or "", "st": x.get("st") or 0,
        "l": norm_license(x.get("l")),
    }

items = []
for x in trade:
    items.append(base_item(x, "外贸专项"))
for x in sales:
    items.append(base_item(x, "客户开发与销售"))

drop = 0
for x in ecom:
    tags = [p for p in (x.get("p") or []) if p != "通用"]
    if tags and all(t in DOMESTIC for t in tags):
        drop += 1
        continue  # 纯国内电商，与外贸无关，剔除
    if any(t not in DOMESTIC for t in tags):
        items.append(base_item(x, "跨境电商平台运营"))
    else:
        items.append(base_item(x, "通用提效工具"))
print("电商剔除纯国内条目:", drop)

# ---------- 去重 ----------
seen, uniq, dup = set(), [], 0
for x in items:
    key = x["u"] or (x["r"] + "/" + x["dir"])
    if key in seen:
        dup += 1
        continue
    seen.add(key)
    x["id"] = x["g"] + "--" + x["r"].replace("/", "--") + "--" + x["n"]
    uniq.append(x)
print("合并:", len(items), "去重删除:", dup, "唯一:", len(uniq))
gc = collections.Counter(x["g"] for x in uniq)
print("板块分布:", dict(gc))
print("仓库数:", len({x["r"] for x in uniq}))

ORDER = ["外贸专项", "客户开发与销售", "跨境电商平台运营", "通用提效工具"]
today = datetime.date.today().isoformat()

data_js = json.dumps(uniq, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
order_js = json.dumps(ORDER, ensure_ascii=False, separators=(",", ":"))
tpl_src = open(os.path.join(ROOT, "template.html"), encoding="utf-8").read()

out = (tpl_src.replace("__DATA__", data_js)
              .replace("__ORDER__", order_js)
              .replace("__N__", str(len(uniq)))
              .replace("__R__", str(len({x["r"] for x in uniq})))
              .replace("__DATE__", today)
              .replace("__G1__", str(gc["外贸专项"]))
              .replace("__G2__", str(gc["客户开发与销售"]))
              .replace("__G3__", str(gc["跨境电商平台运营"]))
              .replace("__G4__", str(gc["通用提效工具"]))
              .replace("__DROP__", str(drop)))

OUT = os.path.join(ROOT, "index.html")
open(OUT, "w", encoding="utf-8").write(out)
print("written:", OUT, round(os.path.getsize(OUT) / 1024, 1), "KB")
