"""サンプル商事の販売データと、RPA 練習用の Web ページを作るスクリプト。

使い方（リポジトリのルートで実行）:
    python3 tools/generate_sample_data.py

出力:
    docs/assets/data/customers.csv     顧客
    docs/assets/data/products.csv      商品
    docs/assets/data/orders.csv        受注
    docs/assets/data/order_items.csv   受注明細
    docs/practice/sales/...            RPA 練習用の売上明細ページ（月別・50行ごとのページ分け）

乱数の種を固定しているので、何度実行しても同じデータになる。
"""
import csv
import html
import os
import random
from datetime import date, timedelta

random.seed(20261209)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs", "assets", "data")
SITE = os.path.join(ROOT, "docs", "practice", "sales")

PREFS = ["東京都", "神奈川県", "埼玉県", "千葉県", "大阪府", "愛知県", "福岡県", "北海道", "宮城県", "広島県"]
INDUSTRIES = ["小売", "卸売", "製造", "サービス", "教育", "医療"]
HEADS = ["あおば", "みどり台", "さくら坂", "ひかり野", "つばさ", "かえで", "こだま", "はるかぜ", "ほしぞら", "わかば",
         "しらかば", "なぎさ", "あさひ丘", "いずみ", "もみじ谷", "すずらん", "やまびこ", "ゆうなぎ", "あかね", "こもれび",
         "そよかぜ", "たちばな", "なでしこ", "ふたば", "みなと野"]
TAILS = {"小売": ["文具店", "ストア"], "卸売": ["商会", "物産"], "製造": ["工業", "製作所"],
         "サービス": ["サービス", "企画"], "教育": ["学園", "スクール"], "医療": ["クリニック", "メディカル"]}
REPS = ["佐藤", "鈴木", "高橋", "田中", "伊藤", "渡辺"]

PRODUCTS = [
    # (分類, 商品名, 単価)
    ("筆記具", "ゲルインクボールペン 黒", 120), ("筆記具", "ゲルインクボールペン 赤", 120),
    ("筆記具", "油性ボールペン 10本セット", 900), ("筆記具", "シャープペンシル 0.5mm", 350),
    ("筆記具", "蛍光ペン 5色セット", 600), ("筆記具", "油性マーカー 太字", 180),
    ("紙製品", "コピー用紙 A4 500枚", 550), ("紙製品", "コピー用紙 A4 5冊箱", 2600),
    ("紙製品", "キャンパスノート B5", 160), ("紙製品", "付箋 75mm角", 220),
    ("紙製品", "封筒 長形3号 100枚", 800), ("紙製品", "レポート用紙 A4", 280),
    ("ファイル", "クリアファイル A4 10枚", 330), ("ファイル", "フラットファイル A4", 90),
    ("ファイル", "リングファイル A4", 480), ("ファイル", "ドキュメントボックス", 1200),
    ("事務用品", "ホッチキス", 700), ("事務用品", "ホッチキス針 1000本", 150),
    ("事務用品", "はさみ", 450), ("事務用品", "テープのり", 380),
    ("事務用品", "電卓 12桁", 1800), ("事務用品", "朱肉", 650),
    ("OA用品", "トナーカートリッジ 黒", 9800), ("OA用品", "インクカートリッジ 4色", 5400),
    ("OA用品", "USBメモリ 64GB", 1500), ("OA用品", "マウス 無線", 2200),
    ("家具", "オフィスチェア", 18000), ("家具", "収納キャビネット", 24000),
    ("家具", "ホワイトボード 900mm", 12000), ("家具", "デスクトレー", 980),
]


def write_csv(name, header, rows):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# 顧客
customers = []
heads = HEADS[:]
random.shuffle(heads)
for i in range(50):
    ind = random.choice(INDUSTRIES)
    name = f"{heads[i % len(heads)]}{random.choice(TAILS[ind])}"
    if i >= len(heads):
        name = f"{heads[i % len(heads)]}{TAILS[ind][1]}"
        if any(c[1] == name for c in customers):
            name = f"{heads[i % len(heads)]}{TAILS[ind][0]}"
    if any(c[1] == name for c in customers):
        name += "東"
    customers.append((f"C{i + 1:03d}", name, random.choice(PREFS), ind))
write_csv("customers.csv", ["customer_code", "customer_name", "prefecture", "industry"], customers)

# 商品
products = [(f"P{i + 1:03d}", n, c, p) for i, (c, n, p) in enumerate(PRODUCTS)]
write_csv("products.csv", ["product_code", "product_name", "category", "unit_price"], products)

# 受注（2025-01-01〜2026-10-31、土日を除く。後ろの月ほど少し多い）
start, end = date(2025, 1, 1), date(2026, 10, 31)
days = [start + timedelta(d) for d in range((end - start).days + 1)]
days = [d for d in days if d.weekday() < 5]
weights = [1.0 + 0.4 * (i / len(days)) + (0.3 if d.month in (3, 9, 12) else 0) for i, d in enumerate(days)]
order_dates = sorted(random.choices(days, weights=weights, k=1000))
cust_weights = [random.uniform(0.3, 3.0) for _ in customers]
rep_of = {c[0]: REPS[i % len(REPS)] for i, c in enumerate(customers)}

orders, items = [], []
seq = {}
for d in order_dates:
    seq[d.year] = seq.get(d.year, 0) + 1
    no = f"SO{d.year}{seq[d.year]:05d}"
    cust = random.choices(customers, weights=cust_weights)[0]
    orders.append((no, cust[0], d.isoformat(), rep_of[cust[0]]))
    n_lines = random.choices([1, 2, 3, 4, 5], weights=[2, 3, 3, 2, 1])[0]
    for line, prod in enumerate(random.sample(products, n_lines), start=1):
        price = prod[3]
        qty = random.randint(1, 3) if price >= 10000 else random.randint(1, 10) if price >= 1000 else random.randint(5, 50)
        items.append((no, line, prod[0], qty, qty * price))
write_csv("orders.csv", ["order_no", "customer_code", "order_date", "sales_rep"], orders)
write_csv("order_items.csv", ["order_no", "line_no", "product_code", "quantity", "amount"], items)

# RPA 練習用ページ（月別の売上明細。50行ごとにページを分ける）
cust_by = {c[0]: c for c in customers}
prod_by = {p[0]: p for p in products}
order_by = {o[0]: o for o in orders}
by_month = {}
for it in items:
    o = order_by[it[0]]
    by_month.setdefault(o[2][:7], []).append((o[0], it[1], o[2], o[1], cust_by[o[1]][1], it[2], prod_by[it[2]][1], it[3], it[4]))

STYLE = """body{font-family:sans-serif;margin:2em;color:#222}table{border-collapse:collapse}
th,td{border:1px solid #999;padding:4px 8px}th{background:#e8eaf6}td.num{text-align:right}
nav a,nav span{margin-right:1em}.note{color:#666;font-size:90%}"""
NOTE = '<p class="note">研修用の練習ページです。表示しているのは架空の会社のデータです。</p>'


def page(title, body):
    return (f'<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n<title>{html.escape(title)}</title>\n'
            f'<style>{STYLE}</style>\n</head>\n<body>\n<h1>{html.escape(title)}</h1>\n{NOTE}\n{body}\n</body>\n</html>\n')


months = sorted(by_month)
opts = "\n".join(f'<option value="{m}">{m[:4]}年{int(m[5:])}月</option>' for m in months)
index_body = f"""<form id="search" onsubmit="location.href=document.getElementById('month').value + '/page-1.html'; return false;">
<label for="month">対象月</label>
<select id="month" name="month">
{opts}
</select>
<button type="submit" id="show">表示</button>
</form>
<h2>月の一覧</h2>
<ul>
""" + "\n".join(f'<li><a href="{m}/page-1.html">{m[:4]}年{int(m[5:])}月（{len(by_month[m])}件）</a></li>' for m in months) + "\n</ul>"
os.makedirs(SITE, exist_ok=True)
with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
    f.write(page("サンプル商事 売上明細照会", index_body))

PER = 50
for m in months:
    rows = by_month[m]
    pages = (len(rows) + PER - 1) // PER
    os.makedirs(os.path.join(SITE, m), exist_ok=True)
    for p in range(1, pages + 1):
        chunk = rows[(p - 1) * PER:p * PER]
        trs = "\n".join(
            f'<tr><td>{r[0]}</td><td class="num">{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{html.escape(r[4])}</td>'
            f'<td>{r[5]}</td><td>{html.escape(r[6])}</td><td class="num">{r[7]}</td><td class="num">{r[8]}</td></tr>'
            for r in chunk)
        prev = f'<a id="prev" href="page-{p - 1}.html">前へ</a>' if p > 1 else '<span>前へ</span>'
        nxt = f'<a id="next" href="page-{p + 1}.html">次へ</a>' if p < pages else '<span>次へ</span>'
        body = (f'<p><a href="../index.html">月の選択に戻る</a></p>\n'
                f'<p id="summary">{m[:4]}年{int(m[5:])}月：全{len(rows)}件（{p}/{pages}ページ）</p>\n'
                f'<table id="sales">\n<thead><tr><th>受注番号</th><th>行番号</th><th>受注日</th><th>顧客コード</th><th>顧客名</th>'
                f'<th>商品コード</th><th>商品名</th><th>数量</th><th>金額</th></tr></thead>\n<tbody>\n{trs}\n</tbody>\n</table>\n'
                f'<nav>{prev}{nxt}</nav>')
        with open(os.path.join(SITE, m, f"page-{p}.html"), "w", encoding="utf-8") as f:
            f.write(page(f"売上明細 {m[:4]}年{int(m[5:])}月", body))

print(f"customers={len(customers)} products={len(products)} orders={len(orders)} items={len(items)} months={len(months)}")
