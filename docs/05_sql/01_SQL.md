# SQL

> **#12** ／ 講義6時間 + 課題2時間
> 前提知識: [Copilot Studio と Power Platform の管理](../04_power_platform/03_Copilot_Studio_and_Governance.md)（#11）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: **SQLite**（ファイル1つで動くデータベース）と、SQLite を画面で操作する **DB Browser for SQLite**（無料。Windows・Mac の両方で使える）
    - 公式のダウンロードページ: [DB Browser for SQLite - Downloads](https://sqlitebrowser.org/dl/)（確認日時点の最新版は 3.13.1）
        - Windows: **Standard installer for 64-bit Windows**（ファイル名の最後が `win64.msi`）を入れる。ARM 版の Windows は `arm64.msi`
        - Mac: **Universal** の `.dmg` を開き、アプリを「アプリケーション」フォルダにドラッグする（Intel・Apple シリコンのどちらでも動く）
    - SQLite そのものの公式サイト: [SQLite](https://www.sqlite.org/)（DB Browser for SQLite の中に入っているので、別に入れる必要はない）
    - 使うデータ: サンプル商事の4つの CSV（[customers.csv](https://techxdevhub.github.io/automation-lessons/assets/data/customers.csv)・[products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv)・[orders.csv](https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv)・[order_items.csv](https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv)）
    - 画面の言語は、パソコンの言語の設定に合わせて日本語で表示されます。この教材では、日本語の表示名のあとに（）で英語の表示名を書きます
    - 版や画面は変わることがあります。受講前に公式ページで最新の内容を確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | データベースの基本、DB Browser for SQLite の使い方、サンプルデータの読み込み、SELECT・WHERE・ORDER BY・LIMIT、関数（文字列・日付・CASE） | セクション1 |
| **10:30-12:00** | JOIN（内部結合・外部結合）、GROUP BY・集計関数・HAVING | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | サブクエリ、CREATE TABLE と制約（主キー・NOT NULL・UNIQUE・外部キー）、INSERT・UPDATE・DELETE | セクション3 |
| **14:30-16:00** | ビュー、トランザクション（BEGIN・COMMIT・ROLLBACK）、インデックスの考え方、SQL の読みやすい書き方 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- テーブル・行・列・主キー・外部キーを説明できる
- CSV をデータベースのテーブルに読み込み、件数を確かめられる
- SELECT・WHERE・ORDER BY・関数・JOIN・GROUP BY・HAVING・サブクエリで、必要なデータを取り出して集計できる
- CREATE TABLE（制約付き）・INSERT・UPDATE・DELETE でテーブルを作り、データを登録・変更できる
- ビュー・トランザクション・インデックスの役割を説明し、使える

---

## 【9:00-10:30】 セクション1: データベースの基本と SELECT

### 1.1 データベースとは（9:00-9:20）

#2〜#4 では、Excel や Access でデータを扱いました。Excel のシートにデータをためていくと、次のような困りごとが起きます。

| 困りごと | Excel のシート | データベース |
|---|---|---|
| 同じ顧客の名前が、受注ごとに少しずつ違う（「(株)」と「株式会社」） | 毎回手で入力するので起きやすい | 顧客は顧客のテーブルに1回だけ登録し、受注には顧客コードだけを持つ |
| 何万行になると重くなる | 開くだけで時間がかかる | 必要な行だけを取り出すので速い |
| 複数の人が同時に更新する | 上書きや競合が起きる | 同時に使うことを前提に作られている |
| 「必ず入れる」「重複させない」を守らせる | 入力規則で一部だけ | 制約（主キー・NOT NULL など）で必ず守らせる |
| 集計の手順を残す | 操作の手順は残りにくい | SQL の文として残り、何度でも同じ結果を出せる |

**データベース** は、データを整理してため、取り出せるようにする仕組みです。中でも、データを表の形で持つものを **リレーショナルデータベース**（RDB）と呼びます。業務システムのデータの多くは、RDB に入っています。

| 用語 | 意味 | サンプル商事の例 |
|---|---|---|
| テーブル | 1種類のデータを入れる表 | 顧客（customers）、受注（orders） |
| 行（レコード） | 1件分のデータ | 顧客 C001 の1行 |
| 列（カラム） | データの項目。列ごとに **データ型**（文字・整数など）を決める | 顧客名（customer_name）、単価（unit_price） |
| 主キー | 1行を特定するための列。重複も空も許さない | 顧客コード、受注番号 |
| 外部キー | ほかのテーブルの主キーを指す列 | 受注の顧客コードは、顧客の顧客コードを指す |
| SQL | データベースに命令する言語。「エス・キュー・エル」または「シークェル」と読む | `SELECT * FROM customers;` |

#### サンプル商事のデータ

この回から総合演習まで、同じ4つのテーブルを使います。

| テーブル | 内容 | 件数 | 列 |
|---|---|---|---|
| customers | 顧客 | 50 | customer_code（顧客コード）、customer_name（顧客名）、prefecture（都道府県）、industry（業種） |
| products | 商品 | 30 | product_code（商品コード）、product_name（商品名）、category（分類）、unit_price（単価） |
| orders | 受注（ヘッダー） | 1,000 | order_no（受注番号）、customer_code、order_date（受注日）、sales_rep（担当者） |
| order_items | 受注明細 | 2,685 | order_no、line_no（行番号）、product_code、quantity（数量）、amount（金額 = 数量 × 単価） |

```mermaid
flowchart LR
  C["customers（顧客）<br>主キー: customer_code"]
  O["orders（受注）<br>主キー: order_no<br>外部キー: customer_code"]
  I["order_items（受注明細）<br>主キー: order_no + line_no<br>外部キー: order_no, product_code"]
  P["products（商品）<br>主キー: product_code"]
  C -- "1人の顧客に<br>複数の受注" --> O
  O -- "1件の受注に<br>複数の明細" --> I
  P -- "1つの商品が<br>複数の明細に出る" --> I
```

受注を「ヘッダー」（誰が・いつ）と「明細」（何を・いくつ）に分けているのは、1件の受注に複数の商品が入るからです。order_items の主キーは、受注番号と行番号の **2つの列の組み合わせ** です（**複合主キー**）。

> 期間は 2025年1月〜2026年10月、担当者は 佐藤・鈴木・高橋・田中・伊藤・渡辺 の6人、商品の分類は 筆記具・紙製品・ファイル・事務用品・OA用品・家具 の6つです。

### 1.2 ハンズオン: DB Browser for SQLite とデータの読み込み（9:20-9:50）

**SQLite** は、データベース全体を **1つのファイル**（拡張子 `.db` など）に保存する、小さな RDB です。サーバーを用意しなくてよいので、スマートフォンのアプリや業務ツールの中でもよく使われています。**DB Browser for SQLite**（以下、DB Browser）は、そのファイルを画面で操作するためのツールです。

DB Browser の主な画面は、上部のタブで切り替えます。

| タブ | 使い方 |
|---|---|
| データベース構造（Database Structure） | テーブル・ビュー・インデックスの一覧と、列の定義を見る |
| データ閲覧（Browse Data） | テーブルの中身を表で見る。セルを直接書き換えることもできる |
| プラグマ編集（Edit Pragmas） | データベースの設定を見る（今回は使わない） |
| SQL実行（Execute SQL） | SQL を書いて実行し、結果を下に表示する。この回の作業のほとんどはここで行う |

ツールバーの **変更を書き込み**（Write Changes）と **変更を取り消し**（Revert Changes）は、4.2 で説明する「トランザクション」のボタンです。**データを変更したら、変更を書き込みを押すまでファイルには保存されない** ことを覚えておいてください。

#### 手順1：CSV をダウンロードする

!!! handson "ハンズオン：サンプルデータのダウンロード"
    1. 作業用のフォルダを作る（例：ドキュメントの中に `sql_practice`）
    2. 次の4つのリンクを、それぞれ右クリックして **名前を付けてリンク先を保存**（Mac の Safari は **リンク先のファイルをダウンロード**）を選び、作業用のフォルダに保存する（リンクを普通にクリックすると、ブラウザに中身が表示されるだけのことがある）
        - [customers.csv](https://techxdevhub.github.io/automation-lessons/assets/data/customers.csv)
        - [products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv)
        - [orders.csv](https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv)
        - [order_items.csv](https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv)
    3. ファイル名が `customers.csv` のようになっていることを確認する（`customers.csv.txt` などになっていたら、名前を直す）

CSV の1行目は列名、2行目からがデータです。文字コードは UTF-8 です。

```text
customer_code,customer_name,prefecture,industry
C001,みなと野企画,福岡県,サービス
C002,みどり台工業,福岡県,製造
```

#### 手順2：データベースを作り、テーブルを作る

CSV をそのまま読み込むこともできますが、それでは **主キー** が付かず、データ型も自動で決まります。実務では、先にテーブルの形（列名・データ型・主キー）を決めてから、データを入れます。

SQLite でよく使うデータ型は次のとおりです。

| データ型 | 入れるもの | 例 |
|---|---|---|
| TEXT | 文字列 | 顧客名、受注番号、日付（`2026-10-01` の形の文字列で持つ） |
| INTEGER | 整数 | 単価、数量、金額 |
| REAL | 小数 | 割合 |

> SQLite には日付専用の型がありません。日付は **`YYYY-MM-DD` の形の文字列** で持ちます。この形なら、文字列として比べても日付の前後が正しく比べられます。

!!! handson "ハンズオン：データベースとテーブルの作成"
    1. DB Browser を起動する
    2. **新しいデータベース**（New Database）をクリックし、作業用のフォルダに `sample_shoji.db` という名前で保存する
    3. 「テーブルの定義を編集」（Edit table definition）の画面が開いたら、**Cancel**（キャンセル）で閉じる（テーブルは SQL で作る）
    4. **SQL実行**（Execute SQL）のタブを開き、下の SQL を貼り付ける
    5. ツールバーの **▶**（すべて/選択したSQLを実行）をクリックする（キーボードでは **Ctrl + Return**。Mac は **Command + Return**）
    6. 下の欄に「エラーなしで実行が終了しました。」と表示されたら、**変更を書き込み**（Write Changes）をクリックする
    7. **データベース構造** のタブで、4つのテーブルができていることを確認する

```sql
-- 顧客
CREATE TABLE customers (
  customer_code TEXT PRIMARY KEY,
  customer_name TEXT NOT NULL,
  prefecture    TEXT,
  industry      TEXT
);

-- 商品
CREATE TABLE products (
  product_code TEXT PRIMARY KEY,
  product_name TEXT NOT NULL,
  category     TEXT,
  unit_price   INTEGER
);

-- 受注（ヘッダー）
CREATE TABLE orders (
  order_no      TEXT PRIMARY KEY,
  customer_code TEXT,
  order_date    TEXT,
  sales_rep     TEXT
);

-- 受注明細（受注番号と行番号の組み合わせが主キー）
CREATE TABLE order_items (
  order_no     TEXT,
  line_no      INTEGER,
  product_code TEXT,
  quantity     INTEGER,
  amount       INTEGER,
  PRIMARY KEY (order_no, line_no)
);
```

- `--` から行の終わりまでは **コメント**（SQL として無視される説明）
- 1つの文の終わりには `;`（セミコロン）を付ける。セミコロンで区切れば、複数の文をまとめて実行できる
- `PRIMARY KEY` は主キー、`NOT NULL` は「空を許さない」という **制約**（3.2 でくわしく説明する）
- SQL の命令（`CREATE TABLE` など）は大文字でも小文字でも動く。この教材では、命令を大文字、テーブル名・列名を小文字で書く

#### 手順3：CSV を読み込む

!!! handson "ハンズオン：CSV の読み込み"
    1. メニューの **ファイル**（File）→ **インポート**（Import）→ **CSVファイルからテーブルへ**（Table from CSV file...）を選ぶ
    2. 作業用のフォルダの `customers.csv` を選んで開く
    3. 「CSVファイルをインポート」の画面で、次を確認する
        - **テーブル名**：`customers`（ファイル名から自動で入る。手順2で作ったテーブルと同じ名前にする）
        - **先頭行をカラム名に**（Column names in first line）：チェックを入れる
        - **フィールド区切り**（Field separator）：`,`（カンマ）
        - **エンコーディング**：UTF-8
        - 下のプレビューに、列名と日本語が正しく表示されている
    4. **OK** をクリックする
    5. 「名前が 'customers' のテーブルは既に存在しています。データをこれにインポートしますか?」と聞かれたら、**Yes** をクリックする（手順2で作ったテーブルに入れる）
    6. 同じ手順で、`products.csv`、`orders.csv`、`order_items.csv` も読み込む
    7. **変更を書き込み** をクリックする

「カラムの数が一致する場合のみ可能です」というメッセージが出たときは、テーブルの列の数と CSV の列の数が合っていません。手順2の SQL を見直してください。

#### 手順4：件数を確かめる

データを読み込んだら、**必ず件数を確かめます**。読み込みの漏れや、1行目（列名）をデータとして読んでしまう間違いに気づけます。**SQL実行** のタブで、次の SQL を実行してください（前に書いた SQL は消してから貼り付ける）。

```sql
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items;
```

結果：

| table_name | row_count |
|---|---|
| customers | 50 |
| products | 30 |
| orders | 1000 |
| order_items | 2685 |

- `COUNT(*)` は行の数を数える関数、`AS` は結果の列に名前を付ける書き方
- `UNION ALL` は、複数の SELECT の結果を縦につなげる

件数が 51・31・1001・2686 になっていたら、1行目の列名もデータとして入っています。テーブルの中身を消して（`DELETE FROM customers;` など。3.3 で説明します）、**先頭行をカラム名に** にチェックを入れて読み込み直してください。

### 1.3 SELECT・WHERE・ORDER BY・LIMIT（9:50-10:10）

データを取り出す文が **SELECT** です。基本の形は次のとおりです。

```sql
SELECT 取り出す列
FROM テーブル
WHERE 行の条件
ORDER BY 並べ替える列
LIMIT 件数;
```

#### すべての列を取り出す

```sql
SELECT * FROM customers LIMIT 5;
```

| customer_code | customer_name | prefecture | industry |
|---|---|---|---|
| C001 | みなと野企画 | 福岡県 | サービス |
| C002 | みどり台工業 | 福岡県 | 製造 |
| C003 | もみじ谷クリニック | 北海道 | 医療 |
| C004 | こもれび学園 | 神奈川県 | 教育 |
| C005 | そよかぜ物産 | 大阪府 | 卸売 |

`*` は「すべての列」、`LIMIT 5` は「先頭の5行だけ」という意味です。中身を確かめるときは、`LIMIT` を付けて少しだけ見る習慣をつけましょう。

#### 列を選ぶ・条件で絞る

```sql
SELECT customer_code, customer_name, industry
FROM customers
WHERE prefecture = '東京都';
```

| customer_code | customer_name | industry |
|---|---|---|
| C015 | ふたばサービス | サービス |
| C020 | ほしぞら製作所 | 製造 |
| C030 | そよかぜスクール | 教育 |
| C038 | たちばな物産 | 卸売 |
| C040 | ふたばストア | 小売 |
| C041 | こだまスクール | 教育 |

- 文字列は `'`（シングルクォート）で囲む。数値は囲まない
- 列名を `,` で区切って並べると、その列だけ・その順番で取り出せる

#### 条件の書き方

| 書き方 | 意味 | 例 |
|---|---|---|
| `=`、`<>` | 等しい、等しくない | `industry <> '製造'` |
| `>`、`>=`、`<`、`<=` | 大小 | `unit_price >= 5000` |
| `AND`、`OR`、`NOT` | かつ、または、否定 | `prefecture = '東京都' AND industry = '教育'` |
| `BETWEEN a AND b` | a 以上 b 以下 | `order_date BETWEEN '2026-10-01' AND '2026-10-31'` |
| `IN (…)` | どれかに等しい | `sales_rep IN ('佐藤', '鈴木')` |
| `LIKE` | パターンに合う。`%` は0文字以上の任意の文字、`_` は任意の1文字 | `customer_name LIKE '%クリニック'` |
| `IS NULL`、`IS NOT NULL` | 値が空（NULL）か | `department IS NULL` |

```sql
-- 単価が5,000円以上の商品を、単価の高い順に
SELECT product_code, product_name, unit_price
FROM products
WHERE unit_price >= 5000
ORDER BY unit_price DESC;
```

| product_code | product_name | unit_price |
|---|---|---|
| P028 | 収納キャビネット | 24000 |
| P027 | オフィスチェア | 18000 |
| P029 | ホワイトボード 900mm | 12000 |
| P023 | トナーカートリッジ 黒 | 9800 |
| P024 | インクカートリッジ 4色 | 5400 |

```sql
-- 2026年10月の、佐藤さんと鈴木さんの受注
SELECT order_no, customer_code, order_date, sales_rep
FROM orders
WHERE order_date BETWEEN '2026-10-01' AND '2026-10-31'
  AND sales_rep IN ('佐藤', '鈴木')
ORDER BY order_date, order_no;
```

結果は **21件** です（先頭の5件）。

| order_no | customer_code | order_date | sales_rep |
|---|---|---|---|
| SO202600464 | C025 | 2026-10-01 | 佐藤 |
| SO202600465 | C032 | 2026-10-02 | 鈴木 |
| SO202600467 | C026 | 2026-10-05 | 鈴木 |
| SO202600469 | C001 | 2026-10-05 | 佐藤 |
| SO202600473 | C020 | 2026-10-06 | 鈴木 |

```sql
-- 名前が「クリニック」で終わる顧客
SELECT customer_code, customer_name
FROM customers
WHERE customer_name LIKE '%クリニック';
```

| customer_code | customer_name |
|---|---|
| C003 | もみじ谷クリニック |
| C012 | あさひ丘クリニック |
| C014 | ひかり野クリニック |

#### 並べ替え

`ORDER BY` は、`ASC`（小さい順。省略したときはこちら）と `DESC`（大きい順）を指定します。複数の列を並べると、最初の列が同じ行の中で、次の列で並べます。

```sql
SELECT product_code, product_name, category, unit_price
FROM products
ORDER BY category, unit_price DESC
LIMIT 8;
```

| product_code | product_name | category | unit_price |
|---|---|---|---|
| P023 | トナーカートリッジ 黒 | OA用品 | 9800 |
| P024 | インクカートリッジ 4色 | OA用品 | 5400 |
| P026 | マウス 無線 | OA用品 | 2200 |
| P025 | USBメモリ 64GB | OA用品 | 1500 |
| P016 | ドキュメントボックス | ファイル | 1200 |
| P015 | リングファイル A4 | ファイル | 480 |
| P013 | クリアファイル A4 10枚 | ファイル | 330 |
| P014 | フラットファイル A4 | ファイル | 90 |

> 文字列の並び順は、文字の番号（文字コード）の順です。英字 → カタカナ → 漢字 の順になり、「あいうえお順」にはなりません。決まった順番で並べたいときは、並び順の列（例：分類の表示順）を別に持ちます。

**重複をなくす** ときは `DISTINCT` を使います。`SELECT DISTINCT category FROM products;` は、6つの分類を1行ずつ返します。

### 1.4 関数（10:10-10:30）

**関数** は、値を受け取って加工した結果を返すものです。`関数名(値)` の形で書きます。

#### 計算と文字列の関数

```sql
SELECT
  customer_code,
  customer_name,
  customer_name || '（' || prefecture || '）' AS display_name,
  length(customer_name) AS name_length
FROM customers
LIMIT 3;
```

| customer_code | customer_name | display_name | name_length |
|---|---|---|---|
| C001 | みなと野企画 | みなと野企画（福岡県） | 6 |
| C002 | みどり台工業 | みどり台工業（福岡県） | 6 |
| C003 | もみじ谷クリニック | もみじ谷クリニック（北海道） | 9 |

| 関数・演算子 | 意味 | 例と結果 |
|---|---|---|
| `\|\|` | 文字列をつなげる | `'C' \|\| '001'` → `C001` |
| `length(文字列)` | 文字数 | `length('みなと野企画')` → 6 |
| `substr(文字列, 開始, 文字数)` | 一部を取り出す（開始は1から数える） | `substr('2026-10-01', 1, 7)` → `2026-10` |
| `replace(文字列, 探す, 置き換える)` | 置き換え | `replace('封筒 長形3号', ' ', '')` → `封筒長形3号` |
| `upper`、`lower` | 英字を大文字・小文字に | `upper('so')` → `SO` |
| `trim(文字列)` | 前後の空白を取る | `trim(' C001 ')` → `C001` |
| `round(数値, 桁)` | 四捨五入 | `round(1234.5)` → 1235.0 |
| `+ - * /` | 計算 | `amount * 1.1` |

> **整数どうしの割り算は、小数点以下が切り捨てられます。** `7 / 2` は 3 です。割合を出すときは `7 * 1.0 / 2`（→ 3.5）や `7 * 100.0 / 2` のように、片方を小数にします。

#### 日付の関数

SQLite の日付は `YYYY-MM-DD` の文字列なので、文字列の関数と日付の関数のどちらでも扱えます。

```sql
SELECT
  order_no,
  order_date,
  substr(order_date, 1, 7) AS order_month,
  strftime('%Y', order_date) AS order_year,
  date(order_date, '+30 days') AS due_date
FROM orders
LIMIT 3;
```

| order_no | order_date | order_month | order_year | due_date |
|---|---|---|---|---|
| SO202500001 | 2025-01-02 | 2025-01 | 2025 | 2025-02-01 |
| SO202500002 | 2025-01-03 | 2025-01 | 2025 | 2025-02-02 |
| SO202500003 | 2025-01-03 | 2025-01 | 2025 | 2025-02-02 |

| 関数 | 意味 |
|---|---|
| `date(日付, '+30 days')` | 日付の計算。`'-1 month'`、`'start of month'`（月初）なども使える |
| `strftime('%Y-%m', 日付)` | 日付を決まった形の文字列にする。`%Y` 年、`%m` 月、`%d` 日 |
| `date('now')` | 今日の日付（世界標準時） |
| `julianday(日付)` | 日付を数値にする。`julianday('2026-10-31') - julianday(order_date)` で経過日数 |

日付の関数は、データベースの製品ごとに名前が違います（#13 の BigQuery では `FORMAT_DATE` や `DATE_ADD` を使います）。**考え方は同じで、関数名だけが違う** と考えてください。

#### CASE：条件で値を変える

```sql
SELECT
  product_code,
  product_name,
  unit_price,
  CASE
    WHEN unit_price >= 10000 THEN '高額'
    WHEN unit_price >= 1000 THEN '中額'
    ELSE '低額'
  END AS price_rank
FROM products
ORDER BY unit_price DESC
LIMIT 6;
```

| product_code | product_name | unit_price | price_rank |
|---|---|---|---|
| P028 | 収納キャビネット | 24000 | 高額 |
| P027 | オフィスチェア | 18000 | 高額 |
| P029 | ホワイトボード 900mm | 12000 | 高額 |
| P023 | トナーカートリッジ 黒 | 9800 | 中額 |
| P024 | インクカートリッジ 4色 | 5400 | 中額 |
| P008 | コピー用紙 A4 5冊箱 | 2600 | 中額 |

`CASE` は、上の `WHEN` から順に調べ、最初に当てはまったものの `THEN` の値を返します。どれにも当てはまらないときは `ELSE` の値です。Excel の `IFS` 関数に近い働きです。

---

## 【10:30-12:00】 セクション2: JOIN と集計

### 2.1 JOIN の考え方（10:30-10:50）

受注（orders）には顧客コードしかありません。顧客名を一緒に見たいときは、顧客（customers）と **つなげる** 必要があります。これが **JOIN**（結合）です。Excel の `VLOOKUP` で別のシートから値を持ってくる操作に近いものです。

```mermaid
flowchart LR
  subgraph S1["orders"]
    O1["SO202500001 / C011"]
    O2["SO202500002 / C015"]
  end
  subgraph S2["customers"]
    C1["C011 / さくら坂スクール"]
    C2["C015 / ふたばサービス"]
  end
  O1 -- "customer_code が同じ" --> C1
  O2 -- "customer_code が同じ" --> C2
```

| 種類 | 書き方 | 結果に残る行 |
|---|---|---|
| 内部結合 | `INNER JOIN`（`JOIN` だけでも同じ） | 両方のテーブルに相手がいる行だけ |
| 左外部結合 | `LEFT JOIN` | 左（先に書いた方）のテーブルの行はすべて。相手がいなければ、相手の列は NULL（空） |

> 右外部結合（`RIGHT JOIN`）や完全外部結合（`FULL JOIN`）もありますが、実務では「主にしたいテーブルを左に書いて `LEFT JOIN`」がほとんどです。

### 2.2 ハンズオン: 内部結合（10:50-11:10）

```sql
SELECT
  o.order_no,
  o.order_date,
  o.customer_code,
  c.customer_name,
  o.sales_rep
FROM orders AS o
INNER JOIN customers AS c ON o.customer_code = c.customer_code
ORDER BY o.order_no
LIMIT 3;
```

| order_no | order_date | customer_code | customer_name | sales_rep |
|---|---|---|---|---|
| SO202500001 | 2025-01-02 | C011 | さくら坂スクール | 伊藤 |
| SO202500002 | 2025-01-03 | C015 | ふたばサービス | 高橋 |
| SO202500003 | 2025-01-03 | C017 | はるかぜ製作所 | 伊藤 |

- `FROM orders AS o` の `o` は、テーブルの **別名**。`o.order_no` は「orders の order_no」という意味
- `ON` のあとに、つなげる条件（どの列が同じものをつなぐか）を書く
- customer_code は両方のテーブルにあるので、`o.` や `c.` を付けないと「どちらの列かわからない」というエラーになる

4つのテーブルをつなげると、受注明細に顧客名と商品名を付けた一覧ができます。

```sql
SELECT
  o.order_no,
  o.order_date,
  c.customer_name,
  i.line_no,
  p.product_name,
  i.quantity,
  i.amount
FROM orders AS o
INNER JOIN customers AS c ON o.customer_code = c.customer_code
INNER JOIN order_items AS i ON o.order_no = i.order_no
INNER JOIN products AS p ON i.product_code = p.product_code
WHERE o.order_no = 'SO202600464'
ORDER BY i.line_no;
```

| order_no | order_date | customer_name | line_no | product_name | quantity | amount |
|---|---|---|---|---|---|---|
| SO202600464 | 2026-10-01 | わかばストア | 1 | シャープペンシル 0.5mm | 18 | 6300 |
| SO202600464 | 2026-10-01 | わかばストア | 2 | マウス 無線 | 3 | 6600 |

**受注と明細をつなげると、行の数は明細の数になります。** 受注1件に明細が2行あれば、受注の情報が2行に繰り返し出ます。この性質は、次の集計で大事になります。

### 2.3 外部結合：相手がいない行を見つける（11:10-11:25）

「2026年10月に1回も売れなかった商品」を探します。売れた商品は受注明細にありますが、**売れなかった商品は受注明細にない** ので、内部結合では見つかりません。商品を左にして `LEFT JOIN` し、相手が NULL の行を探します。

```sql
SELECT p.product_code, p.product_name, oct.order_no
FROM products AS p
LEFT JOIN (
  SELECT i.product_code, i.order_no
  FROM order_items AS i
  INNER JOIN orders AS o ON i.order_no = o.order_no
  WHERE o.order_date BETWEEN '2026-10-01' AND '2026-10-31'
) AS oct ON p.product_code = oct.product_code
WHERE oct.order_no IS NULL;
```

| product_code | product_name | order_no |
|---|---|---|
| P017 | ホッチキス | （NULL） |

`( … ) AS oct` の部分は、「2026年10月の明細」を先に取り出した **サブクエリ** です（3.1 でくわしく説明します）。相手がいなかった行は、相手の列（`oct.order_no`）が **NULL** になるので、`IS NULL` で見つけられます。

> **NULL は「値がない」という特別な状態** です。`= NULL` では比べられず、必ず `IS NULL` / `IS NOT NULL` を使います。また、NULL を含む計算の結果は NULL になります。

### 2.4 GROUP BY と集計関数（11:25-11:45）

| 集計関数 | 意味 |
|---|---|
| `COUNT(*)` | 行の数 |
| `COUNT(列)` | その列が NULL でない行の数 |
| `COUNT(DISTINCT 列)` | その列の、重複をなくした値の数 |
| `SUM(列)` | 合計 |
| `AVG(列)` | 平均 |
| `MIN(列)`、`MAX(列)` | 最小、最大 |

```sql
SELECT
  COUNT(*) AS line_count,
  SUM(amount) AS total_amount,
  AVG(amount) AS avg_amount,
  MIN(amount) AS min_amount,
  MAX(amount) AS max_amount
FROM order_items;
```

| line_count | total_amount | avg_amount | min_amount | max_amount |
|---|---|---|---|---|
| 2685 | 42582940 | 15859.5679702048 | 450 | 98000 |

全期間の売上は 42,582,940 円です。この数字は、ほかの集計の結果を確かめるときの基準になります（月別の合計を足すと、この数字になるはず）。

**GROUP BY** を使うと、グループごとに集計できます。Excel のピボットテーブルの「行」に項目を置く操作に近いものです。

```sql
-- 担当者ごとの受注件数
SELECT sales_rep, COUNT(*) AS order_count
FROM orders
GROUP BY sales_rep
ORDER BY order_count DESC;
```

| sales_rep | order_count |
|---|---|
| 鈴木 | 209 |
| 佐藤 | 207 |
| 伊藤 | 170 |
| 高橋 | 139 |
| 渡辺 | 139 |
| 田中 | 136 |

```sql
-- 2026年の月別の受注件数と売上
SELECT
  substr(o.order_date, 1, 7) AS order_month,
  COUNT(DISTINCT o.order_no) AS order_count,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
WHERE o.order_date >= '2026-01-01'
GROUP BY substr(o.order_date, 1, 7)
ORDER BY order_month;
```

| order_month | order_count | sales_amount |
|---|---|---|
| 2026-01 | 51 | 2134420 |
| 2026-02 | 45 | 1710650 |
| 2026-03 | 47 | 2284980 |

（全10行のうち先頭の3行。10月は 57件・2,228,650 円）

ここで `COUNT(*)` ではなく `COUNT(DISTINCT o.order_no)` を使っているのは、2.2 で見たように **結合すると受注の行が明細の数だけ増える** からです。

```sql
SELECT COUNT(*) AS rows_after_join, COUNT(DISTINCT o.order_no) AS order_count
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no;
```

| rows_after_join | order_count |
|---|---|
| 2685 | 1000 |

`COUNT(*)` では 2,685（明細の数）になり、受注の件数（1,000）にはなりません。**「何の件数を数えたいのか」と「結合したあとの1行は何か」を必ず確かめる** のが、集計で間違えないコツです。

```sql
-- 商品分類ごとの数量と売上
SELECT
  p.category,
  SUM(i.quantity) AS total_quantity,
  SUM(i.amount) AS sales_amount
FROM order_items AS i
INNER JOIN products AS p ON i.product_code = p.product_code
GROUP BY p.category
ORDER BY sales_amount DESC;
```

| category | total_quantity | sales_amount |
|---|---|---|
| 家具 | 2679 | 11894220 |
| OA用品 | 1982 | 9383300 |
| 紙製品 | 12946 | 6522100 |
| 事務用品 | 12791 | 6310740 |
| 筆記具 | 15399 | 5668930 |
| ファイル | 7735 | 2803650 |

6つの分類の売上を足すと 42,582,940 円になり、全体の合計と一致します。

### 2.5 HAVING と SQL の処理の順番（11:45-12:00）

**グループにしたあとの集計結果で絞る** ときは、`WHERE` ではなく `HAVING` を使います。

```sql
-- 全期間の売上が135万円以上の顧客
SELECT
  c.customer_code,
  c.customer_name,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN customers AS c ON o.customer_code = c.customer_code
INNER JOIN order_items AS i ON o.order_no = i.order_no
GROUP BY c.customer_code, c.customer_name
HAVING SUM(i.amount) >= 1350000
ORDER BY sales_amount DESC;
```

| customer_code | customer_name | sales_amount |
|---|---|---|
| C040 | ふたばストア | 1517410 |
| C012 | あさひ丘クリニック | 1473150 |
| C005 | そよかぜ物産 | 1422650 |
| C050 | わかばメディカル | 1397900 |
| C023 | なぎさ商会 | 1383120 |
| C029 | こもれび企画 | 1372980 |
| C036 | さくら坂ストア | 1353580 |

SQL は、書く順番と **処理される順番** が違います。

| 処理の順番 | 句 | すること |
|---|---|---|
| 1 | FROM・JOIN | テーブルをつなげる |
| 2 | WHERE | 行を絞る（グループにする前） |
| 3 | GROUP BY | グループにまとめる |
| 4 | HAVING | グループを絞る（集計した後） |
| 5 | SELECT | 列を選び、計算する |
| 6 | ORDER BY | 並べ替える |
| 7 | LIMIT | 件数を絞る |

この順番から、次のことがわかります。

- `WHERE SUM(amount) >= 1350000` はエラーになる（WHERE の時点では、まだ集計していない）
- 集計の前に絞れる条件（期間など）は `WHERE` に書く。集計する行が減るので速い
- `GROUP BY` を使うときの `SELECT` には、**GROUP BY に書いた列** と **集計関数** だけを書く。SQLite はそれ以外の列を書いてもエラーにしないが、どの行の値が出るかが決まらない。ほかのデータベース（#13 の BigQuery など）ではエラーになる

---

## 【13:00-14:30】 セクション3: サブクエリとデータの変更

### 3.1 サブクエリ（13:00-13:30）

SQL の中に入れた SELECT を **サブクエリ** と呼びます。置く場所によって3つの使い方があります。

#### ① 1つの値として使う

```sql
-- 平均単価より高い商品
SELECT product_code, product_name, unit_price
FROM products
WHERE unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY unit_price DESC;
```

`(SELECT AVG(unit_price) FROM products)` は 2899.66666666667 という1つの値を返します。結果は次の5件です。

| product_code | product_name | unit_price |
|---|---|---|
| P028 | 収納キャビネット | 24000 |
| P027 | オフィスチェア | 18000 |
| P029 | ホワイトボード 900mm | 12000 |
| P023 | トナーカートリッジ 黒 | 9800 |
| P024 | インクカートリッジ 4色 | 5400 |

#### ② 値の一覧として IN で使う

```sql
-- 2026年10月に家具を買った顧客
SELECT customer_code, customer_name, prefecture
FROM customers
WHERE customer_code IN (
  SELECT o.customer_code
  FROM orders AS o
  INNER JOIN order_items AS i ON o.order_no = i.order_no
  INNER JOIN products AS p ON i.product_code = p.product_code
  WHERE p.category = '家具'
    AND o.order_date BETWEEN '2026-10-01' AND '2026-10-31'
)
ORDER BY customer_code;
```

結果は **14件** です（先頭の5件）。

| customer_code | customer_name | prefecture |
|---|---|---|
| C004 | こもれび学園 | 神奈川県 |
| C008 | すずらん文具店 | 宮城県 |
| C009 | あかね工業 | 愛知県 |
| C011 | さくら坂スクール | 埼玉県 |
| C013 | たちばな企画 | 神奈川県 |

同じことを JOIN で書くと、1社が家具を何回も買っていれば同じ顧客が何行も出ます。`IN` を使うと、顧客は1行ずつになります。

`NOT IN` にすると「〜しなかった」を探せます。全期間で一度も家具を買っていない顧客は、C002 みどり台工業、C017 はるかぜ製作所、C047 いずみ物産 の3社です。

```sql
SELECT customer_code, customer_name
FROM customers
WHERE customer_code NOT IN (
  SELECT o.customer_code
  FROM orders AS o
  INNER JOIN order_items AS i ON o.order_no = i.order_no
  INNER JOIN products AS p ON i.product_code = p.product_code
  WHERE p.category = '家具'
);
```

> **注意**：`NOT IN` のサブクエリの結果に NULL が1つでも入っていると、結果は0件になります。NULL が入りうる列では、`WHERE 列 IS NOT NULL` をサブクエリに足すか、`NOT EXISTS` を使います。

#### ③ 表として FROM で使う

「担当者ごとの、受注1件あたりの平均金額」を出すには、先に **受注ごとの金額** を出し、それを担当者ごとに平均します。2段階の集計は、サブクエリを FROM に置いて書きます。

```sql
SELECT
  sales_rep,
  COUNT(*) AS order_count,
  ROUND(AVG(order_amount)) AS avg_order_amount
FROM (
  SELECT o.order_no, o.sales_rep, SUM(i.amount) AS order_amount
  FROM orders AS o
  INNER JOIN order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, o.sales_rep
) AS t
GROUP BY sales_rep
ORDER BY avg_order_amount DESC;
```

| sales_rep | order_count | avg_order_amount |
|---|---|---|
| 渡辺 | 139 | 46660.0 |
| 田中 | 136 | 46029.0 |
| 高橋 | 139 | 43456.0 |
| 伊藤 | 170 | 43363.0 |
| 佐藤 | 207 | 40792.0 |
| 鈴木 | 209 | 38187.0 |

受注の件数が多い鈴木さん・佐藤さんは、1件あたりの金額は小さめだとわかります。内側の SELECT だけを選んで実行すると（DB Browser では、選んだ部分だけを実行できる）、途中の結果を確かめられます。**複雑な SQL は、内側から1つずつ実行して確かめる** のが基本です。

> 2段階以上になると、サブクエリは読みにくくなります。#13 では、同じことを読みやすく書ける **WITH 句（CTE）** を学びます。

### 3.2 CREATE TABLE と制約（13:30-14:00）

新しいテーブルを作ります。題材は「顧客の担当者（お客様側の窓口の人）」のテーブルです。

```sql
CREATE TABLE customer_contacts (
  contact_id    INTEGER PRIMARY KEY,
  customer_code TEXT    NOT NULL REFERENCES customers (customer_code),
  contact_name  TEXT    NOT NULL,
  department    TEXT,
  email         TEXT    NOT NULL UNIQUE,
  is_primary    INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0, 1))
);
```

| 制約 | 意味 | この例 |
|---|---|---|
| `PRIMARY KEY` | 主キー。重複を許さない | contact_id。SQLite では `INTEGER PRIMARY KEY` の列を省略して登録すると、番号が自動で入る |
| `NOT NULL` | 空を許さない | 顧客コード・名前・メールアドレスは必ず入れる |
| `UNIQUE` | 重複を許さない（主キー以外） | 同じメールアドレスを2人に登録させない |
| `REFERENCES`（外部キー） | ほかのテーブルにある値しか入れられない | customers にない顧客コードは入れられない |
| `DEFAULT` | 省略したときの値 | is_primary（主担当か）は、省略すると 0 |
| `CHECK` | 条件に合う値しか入れられない | is_primary は 0 か 1 だけ |

**制約は、データの間違いをデータベースの側で止める仕組み** です。画面やプログラムでチェックしても、別の経路（CSV の読み込みなど）から間違ったデータが入ることがあります。データベースの制約は、どの経路から入れても効きます。

> **外部キーのチェックについて**：SQLite は、外部キーのチェックを `PRAGMA foreign_keys = ON;` という設定で有効にします。DB Browser は、この設定を最初から有効にして開きます（**編集**（Edit）→ **設定**（Preferences）の **データベース** のタブにある **外部キー** のチェック。Mac ではアプリ名のメニューに設定があることがある）。ほかのツールから SQLite を使うときは、無効のことがあるので注意してください。

!!! handson "ハンズオン：テーブルの作成"
    1. **SQL実行** のタブで、上の `CREATE TABLE customer_contacts …` を実行する
    2. **データベース構造** のタブで、customer_contacts ができていることを確認する
    3. **変更を書き込み** をクリックする

### 3.3 INSERT・UPDATE・DELETE（14:00-14:30）

#### INSERT：行を追加する

```sql
-- 1行ずつ
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, department, email, is_primary)
VALUES (1, 'C001', '山本 花子', '総務課', 'yamamoto@minatono.example.jp', 1);

-- 複数行をまとめて
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, department, email, is_primary)
VALUES
  (2, 'C001', '中村 一郎', '経理課', 'nakamura@minatono.example.jp', 0),
  (3, 'C015', '小林 直美', '管理部', 'kobayashi@futaba-s.example.jp', 1),
  (4, 'C040', '加藤 健', '店舗運営部', 'kato@futaba-store.example.jp', 1);

-- 省略した列には、DEFAULT の値か NULL が入る。contact_id は自動で 5 になる
INSERT INTO customer_contacts (customer_code, contact_name, email)
VALUES ('C023', '吉田 真理', 'yoshida@nagisa.example.jp');

SELECT * FROM customer_contacts;
```

| contact_id | customer_code | contact_name | department | email | is_primary |
|---|---|---|---|---|---|
| 1 | C001 | 山本 花子 | 総務課 | yamamoto@minatono.example.jp | 1 |
| 2 | C001 | 中村 一郎 | 経理課 | nakamura@minatono.example.jp | 0 |
| 3 | C015 | 小林 直美 | 管理部 | kobayashi@futaba-s.example.jp | 1 |
| 4 | C040 | 加藤 健 | 店舗運営部 | kato@futaba-store.example.jp | 1 |
| 5 | C023 | 吉田 真理 | （NULL） | yoshida@nagisa.example.jp | 0 |

> 名前・メールアドレスは架空のものです。`example.jp` は、例として使うために予約されているドメインです。

`INSERT INTO テーブル (列, …)` の **列名は必ず書きます**。省略するとテーブルの列の順番で入るので、あとで列が増えたときに壊れます。

#### 制約に反するデータを入れてみる

次の5つの INSERT を **1つずつ** 実行し、エラーのメッセージを確かめてください（どれも登録されません）。

```sql
-- ① 名前がない → NOT NULL constraint failed: customer_contacts.contact_name
INSERT INTO customer_contacts (contact_id, customer_code, email)
VALUES (6, 'C002', 'test1@midoridai.example.jp');

-- ② メールアドレスが重複 → UNIQUE constraint failed: customer_contacts.email
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, email)
VALUES (7, 'C002', '山田 太郎', 'yamamoto@minatono.example.jp');

-- ③ 主キーが重複 → UNIQUE constraint failed: customer_contacts.contact_id
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, email)
VALUES (1, 'C002', '山田 太郎', 'yamada@midoridai.example.jp');

-- ④ 存在しない顧客 → FOREIGN KEY constraint failed
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, email)
VALUES (8, 'C999', '山田 太郎', 'yamada@midoridai.example.jp');

-- ⑤ 0・1 以外 → CHECK constraint failed: is_primary IN (0, 1)
INSERT INTO customer_contacts (contact_id, customer_code, contact_name, email, is_primary)
VALUES (9, 'C002', '山田 太郎', 'yamada@midoridai.example.jp', 2);
```

エラーのメッセージには、**どの制約に反したか**（と、どの列か）が書かれています。データの登録でエラーが出たら、まずメッセージのこの部分を読みます。

#### UPDATE：値を変える

```sql
UPDATE customer_contacts
SET department = '総務部'
WHERE contact_id = 1;

UPDATE customer_contacts
SET is_primary = 1
WHERE contact_id = 5;
```

**UPDATE と DELETE は、WHERE を忘れるとすべての行が対象になります。** `UPDATE customer_contacts SET department = '総務部';` を実行すると、全員の部署が「総務部」になります。実務では、次の順番を守ります。

1. 同じ WHERE で **SELECT** して、対象の行と件数を確かめる
2. SELECT を UPDATE / DELETE に書き換えて実行する
3. もう一度 SELECT して、結果を確かめる
4. 問題がなければ確定する（4.2 のトランザクション）

#### DELETE：行を消す

```sql
-- 1. 消す前に確かめる
SELECT * FROM customer_contacts WHERE contact_id = 2;

-- 2. 消す
DELETE FROM customer_contacts WHERE contact_id = 2;

-- 3. 結果を確かめる
SELECT * FROM customer_contacts;
```

| contact_id | customer_code | contact_name | department | email | is_primary |
|---|---|---|---|---|---|
| 1 | C001 | 山本 花子 | 総務部 | yamamoto@minatono.example.jp | 1 |
| 3 | C015 | 小林 直美 | 管理部 | kobayashi@futaba-s.example.jp | 1 |
| 4 | C040 | 加藤 健 | 店舗運営部 | kato@futaba-store.example.jp | 1 |
| 5 | C023 | 吉田 真理 | （NULL） | yoshida@nagisa.example.jp | 1 |

外部キーは、**親の行を消すとき** にも効きます。担当者が登録されている顧客 C015 を消そうとすると、エラーになります。

```sql
-- → FOREIGN KEY constraint failed（C015 を指している担当者がいるため）
DELETE FROM customers WHERE customer_code = 'C015';
```

!!! handson "ハンズオン：データの変更の確定"
    1. ここまでの INSERT・UPDATE・DELETE を実行し、結果が上の表と同じになったことを確認する
    2. **変更を書き込み** をクリックする

---

## 【14:30-16:00】 セクション4: ビュー・トランザクション・インデックス

### 4.1 ビュー（14:30-14:55）

4つのテーブルをつなげる JOIN は、毎回書くと長くなります。よく使う SELECT に名前を付けて保存したものが **ビュー** です。ビューは、テーブルと同じように `FROM` に書けます。

```sql
CREATE VIEW v_order_details AS
SELECT
  o.order_no,
  i.line_no,
  o.order_date,
  substr(o.order_date, 1, 7) AS order_month,
  o.customer_code,
  c.customer_name,
  c.prefecture,
  c.industry,
  o.sales_rep,
  i.product_code,
  p.product_name,
  p.category,
  p.unit_price,
  i.quantity,
  i.amount
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
INNER JOIN customers AS c ON o.customer_code = c.customer_code
INNER JOIN products AS p ON i.product_code = p.product_code;
```

!!! handson "ハンズオン：ビューの作成と利用"
    1. 上の `CREATE VIEW` を実行し、**変更を書き込み** をクリックする
    2. **データベース構造** のタブの「ビュー」に v_order_details があることを確認する
    3. `SELECT COUNT(*) FROM v_order_details;` を実行し、2685 になることを確認する（明細の件数と同じ）
    4. 下の SQL を実行する

```sql
-- 2026年1〜10月の、業種別の売上
SELECT industry, SUM(amount) AS sales_amount
FROM v_order_details
WHERE order_month BETWEEN '2026-01' AND '2026-10'
GROUP BY industry
ORDER BY sales_amount DESC;
```

| industry | sales_amount |
|---|---|
| 小売 | 6108220 |
| 教育 | 4629710 |
| 卸売 | 3545420 |
| 医療 | 3352770 |
| サービス | 2638600 |
| 製造 | 2119470 |

ビューの特徴は次のとおりです。

| 特徴 | 説明 |
|---|---|
| データは持たない | ビューに保存されるのは SQL だけ。使うたびに元のテーブルから取り出すので、元のデータが変われば結果も変わる |
| 使う人の SQL が短くなる | JOIN を知らない人でも、ビューから集計できる |
| 見せる列を絞れる | 個人情報などの列を外したビューだけを見せる、という使い方ができる |
| 定義を1か所で直せる | 「売上の計算に返品を引く」などの変更を、ビューを直すだけで全員の集計に反映できる |

ビューは、#13 以降のデータ基盤や、#20 の BI ツールでもよく使います。BI ツールは「集計しやすい形に整えたビュー」につなぐのが基本です。

> ビューを作り直すときは、`DROP VIEW v_order_details;` で消してから、もう一度 `CREATE VIEW` を実行します。

### 4.2 トランザクション（14:55-15:25）

「受注を取り消す」には、受注明細の行を消して、受注の行も消す必要があります。**明細だけ消えて、受注が残った** という中途半端な状態になると、データが壊れます。

**トランザクション** は、複数の変更を **「全部成功するか、全部なかったことにするか」** のまとまりにする仕組みです。

| 文 | 意味 |
|---|---|
| `BEGIN;`（`BEGIN TRANSACTION;`） | トランザクションを始める。ここからの変更は、まだ確定しない |
| `COMMIT;` | 確定する。ほかの人からも見えるようになり、ファイルに保存される |
| `ROLLBACK;` | 取り消す。BEGIN のあとの変更が、すべてなかったことになる |

```sql
BEGIN;

DELETE FROM order_items WHERE order_no = 'SO202600464';
DELETE FROM orders WHERE order_no = 'SO202600464';

-- ここで確かめる：受注は 999 件、明細は 2683 件になっている
SELECT COUNT(*) AS order_count FROM orders;
SELECT COUNT(*) AS item_count FROM order_items;

ROLLBACK;   -- 取り消す（確定するなら COMMIT;）

-- 受注は 1000 件、明細は 2685 件に戻っている
SELECT COUNT(*) AS order_count FROM orders;
SELECT COUNT(*) AS item_count FROM order_items;
```

```mermaid
sequenceDiagram
  participant U as 利用者
  participant D as データベース
  U->>D: BEGIN
  U->>D: 明細を削除（2行）
  U->>D: 受注を削除（1行）
  Note over D: まだ確定していない
  alt 問題がない
    U->>D: COMMIT（確定）
  else 間違いに気づいた・途中でエラー
    U->>D: ROLLBACK（全部取り消す）
  end
```

#### DB Browser でのトランザクション

DB Browser は、**SQL を実行すると、自動でトランザクションを始めます**。そのため、ボタンが BEGIN・COMMIT・ROLLBACK の代わりになります。

| SQL | DB Browser での操作 |
|---|---|
| `BEGIN;` | 変更する SQL を実行すると、自動で始まる |
| `COMMIT;` | **変更を書き込み**（Write Changes）。キーボードでは **Ctrl + S**（Mac は **Command + S**） |
| `ROLLBACK;` | **変更を取り消し**（Revert Changes） |

DB Browser の **SQL実行** では、SQL の先頭の `BEGIN TRANSACTION;` と最後の `COMMIT;` は読み飛ばされ、確定は **変更を書き込み** で行います。途中に `BEGIN;` を書くと「cannot start a transaction within a transaction（トランザクションの中で、別のトランザクションは始められない）」というエラーになります。そのため、DB Browser では上の SQL の `BEGIN;` と `ROLLBACK;` の代わりにボタンを使います。

!!! handson "ハンズオン：変更の取り消し"
    1. 変更がすべて書き込まれていることを確認する（**変更を書き込み** のボタンが押せない状態になっている）
    2. **SQL実行** のタブで、次の2行を実行する

        ```sql
        DELETE FROM order_items WHERE order_no = 'SO202600464';
        DELETE FROM orders WHERE order_no = 'SO202600464';
        ```

    3. `SELECT COUNT(*) FROM orders;` を実行し、999 になっていることを確認する
    4. **変更を取り消し**（Revert Changes）をクリックし、「最後の保存後に行われたすべての変更を元に戻しますか?」という確認で **Yes** を選ぶ
    5. もう一度 `SELECT COUNT(*) FROM orders;` を実行し、1000 に戻っていることを確認する

!!! note "参考：コマンドで BEGIN・ROLLBACK を試す"
    Mac には、SQLite をコマンドで操作する `sqlite3` が最初から入っています。**ターミナル** で作業用のフォルダに移動し、`sqlite3 sample_shoji.db` と入力すると、上の `BEGIN; … ROLLBACK;` の SQL をそのまま実行できます（終わるときは `.quit`）。Windows では、[SQLite の公式ダウンロードページ](https://www.sqlite.org/download.html) の「Precompiled Binaries for Windows」にある **sqlite-tools** の zip を展開すると使えます。DB Browser でデータベースを開いたまま、コマンドで変更しないでください（同じファイルを2つのツールで同時に変更すると、片方が待たされたりエラーになったりします）。

#### 実務でのトランザクション

- 業務システムのプログラムは、「受注と明細の登録」「在庫を減らして出荷を記録」のような **一連の変更を1つのトランザクション** にする
- 本番のデータを手で直すときは、**BEGIN → 変更 → SELECT で確かめる → COMMIT** の順にする。おかしければ ROLLBACK する
- トランザクションを開いたままにすると、ほかの人の変更が待たされることがある。**確かめたら、すぐに COMMIT か ROLLBACK をする**

### 4.3 インデックスの考え方（15:25-15:45）

**インデックス** は、本の巻末の索引のようなものです。索引がなければ、ある言葉を探すのに全ページを読む必要がありますが、索引があれば、すぐにページがわかります。

SQLite では、SQL の前に `EXPLAIN QUERY PLAN` を付けると、**データベースがどのように探すか**（実行計画）を見られます。

```sql
EXPLAIN QUERY PLAN
SELECT * FROM orders WHERE customer_code = 'C001';
```

結果：`SCAN orders` …… orders を **最初から最後まで全部読む**（全件走査）

```sql
CREATE INDEX idx_orders_customer_code ON orders (customer_code);

EXPLAIN QUERY PLAN
SELECT * FROM orders WHERE customer_code = 'C001';
```

結果：`SEARCH orders USING INDEX idx_orders_customer_code (customer_code=?)` …… インデックスを使って **必要な行だけを探す**

主キーには、自動でインデックスが作られます。`WHERE order_no = 'SO202600464'` の実行計画は、`SEARCH orders USING INDEX sqlite_autoindex_orders_1 (order_no=?)` になります。

| インデックスを作るとよい列 | 作りすぎに注意する理由 |
|---|---|
| WHERE でよく絞る列（顧客コード、受注日） | INSERT・UPDATE・DELETE のたびに、インデックスも更新される（遅くなる） |
| JOIN でつなぐ列（外部キー） | インデックスの分だけ、ファイルが大きくなる |
| 件数が多いテーブルの列 | 数十件・数百件のテーブルでは、全部読んでも速いので効果がない |

今回のデータ（受注 1,000件）では、インデックスがあってもなくても一瞬で終わります。何百万件のテーブルで「検索が遅い」という問い合わせがあったときに、まず実行計画を見て、全件走査になっていないかを調べる、という使い方を覚えておいてください。

> #13 の BigQuery のような分析用のデータ基盤には、このようなインデックスはありません。代わりに、読む列を減らす・パーティションで読む範囲を減らす、という考え方をします。

### 4.4 SQL の読みやすい書き方（15:45-16:00）

SQL は、書いた本人以外の人（数か月後の自分を含む）が読み、直します。次の2つは同じ結果を返しますが、読みやすさが大きく違います。

```sql
select c.customer_name,sum(i.amount) from orders o join customers c on o.customer_code=c.customer_code join order_items i on o.order_no=i.order_no where o.order_date>='2026-01-01' group by c.customer_name order by 2 desc limit 5;
```

```sql
-- 2026年の顧客別の売上（上位5社）
SELECT
  c.customer_name,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN customers AS c ON o.customer_code = c.customer_code
INNER JOIN order_items AS i ON o.order_no = i.order_no
WHERE o.order_date >= '2026-01-01'
GROUP BY c.customer_name
ORDER BY sales_amount DESC
LIMIT 5;
```

| ルール | 理由 |
|---|---|
| 命令（SELECT・FROM など）は大文字、テーブル名・列名は小文字 | 命令と名前を見分けやすい |
| 句ごとに改行し、列は1行に1つ | 列の追加・削除がしやすく、変更の差分も見やすい |
| 計算した列には必ず `AS` で名前を付ける | 結果の列名がわかり、`ORDER BY 2` のような番号に頼らずに済む |
| テーブルの別名は、意味のわかる短い名前（orders → o） | `a`、`b` では、どのテーブルかわからない |
| 結合は `INNER JOIN … ON` で書く | 結合の条件と、絞り込みの条件（WHERE）が分かれる |
| 先頭にコメントで「何を求める SQL か」を書く | 目的がわかれば、正しいかを確かめられる |
| 結果の確かめ方を決めておく | 件数や合計（42,582,940 円）など、正しい値がわかっているもので確かめる |

**名前の付け方** もそろえます。この教材では、テーブル名は複数形（customers）、ビューは `v_` で始める、金額は `_amount`、件数は `_count` で終わる、としています。チームで決まりがあれば、それに従います。

---

## 【16:00-18:00】 課題

DB Browser で、ここまで使った `sample_shoji.db` を開いて取り組んでください。

### 課題1: 返品テーブルを作り、データを登録・更新する（40分）

サンプル商事では、返品を Excel で管理しています。これをデータベースで管理するため、**返品（returns）** のテーブルを作ります。

**(1)** 次の SQL を実行して、テーブルを作り、データを登録してください。返品は受注明細の1行に対して登録するので、外部キーは **受注番号と行番号の組み合わせ** で受注明細を指しています。

```sql
CREATE TABLE returns (
  return_id   INTEGER PRIMARY KEY,
  order_no    TEXT    NOT NULL,
  line_no     INTEGER NOT NULL,
  return_date TEXT    NOT NULL,
  quantity    INTEGER NOT NULL CHECK (quantity > 0),
  reason      TEXT    NOT NULL,
  status      TEXT    NOT NULL DEFAULT '受付'
              CHECK (status IN ('受付', '検品済', '返金済')),
  FOREIGN KEY (order_no, line_no) REFERENCES order_items (order_no, line_no)
);

INSERT INTO returns (return_id, order_no, line_no, return_date, quantity, reason, status)
VALUES
  (1, 'SO202600464', 2, '2026-10-06', 1, '初期不良', '返金済'),
  (2, 'SO202600467', 2, '2026-10-09', 1, '配送時の破損', '検品済'),
  (3, 'SO202600470', 2, '2026-10-10', 2, '注文の間違い', '受付'),
  (4, 'SO202600472', 3, '2026-10-12', 10, '注文の間違い', '受付'),
  (5, 'SO202600475', 1, '2026-10-14', 1, '配送時の破損', '受付');
```

**(2)** 次の返品を、`return_id` と `status` を省略して登録してください。登録された return_id と status を確かめます。

- 受注番号 SO202600478 の3行目、返品日 2026-10-16、数量 5、理由「注文の間違い」

**(3)** 次の3つの返品は、登録できないはずです。実際に INSERT を実行して、それぞれどの制約で止まるかを確かめてください。

- SO202600464 の **9行目**（そのような明細はない）
- SO202600464 の1行目、数量 **0**
- SO202600464 の1行目、数量 1、状態「**完了**」

**(4)** 次の変更をしてください。

- 返品 3 と 5 の検品が終わったので、状態を「検品済」にする
- 返品 4 の数量は 10 ではなく 8 だった

**(5)** (2) で登録した返品は、お客様の取り消しで返品しないことになりました。削除してください。

**(6)** 返品ごとの **返金額**（返品数量 × 販売したときの単価）を、商品名と一緒に出してください。販売したときの単価は、受注明細の `amount / quantity` で求めます（商品マスタの単価は、あとで変わることがあるため）。

**(7)** 返品数量が、受注明細の数量より多い返品を見つける SQL を書いてください。そのうえで、SO202600469 の2行目（受注数量 4）に、返品数量 6 の返品を登録し、その SQL で見つかることを確かめてから、その返品を削除してください。

最後に **変更を書き込み** をクリックします。

<details markdown>
<summary>解答例</summary>

**(2)**

```sql
INSERT INTO returns (order_no, line_no, return_date, quantity, reason)
VALUES ('SO202600478', 3, '2026-10-16', 5, '注文の間違い');

SELECT * FROM returns WHERE return_id = 6;
```

| return_id | order_no | line_no | return_date | quantity | reason | status |
|---|---|---|---|---|---|---|
| 6 | SO202600478 | 3 | 2026-10-16 | 5 | 注文の間違い | 受付 |

return_id は、今ある最大の番号 + 1 の **6** が自動で入り、status には DEFAULT の「受付」が入ります。

**(3)**

```sql
-- FOREIGN KEY constraint failed（SO202600464 に9行目はない）
INSERT INTO returns (order_no, line_no, return_date, quantity, reason)
VALUES ('SO202600464', 9, '2026-10-16', 1, '初期不良');

-- CHECK constraint failed: quantity > 0
INSERT INTO returns (order_no, line_no, return_date, quantity, reason)
VALUES ('SO202600464', 1, '2026-10-16', 0, '初期不良');

-- CHECK constraint failed: status IN ('受付', '検品済', '返金済')
INSERT INTO returns (order_no, line_no, return_date, quantity, reason, status)
VALUES ('SO202600464', 1, '2026-10-16', 1, '初期不良', '完了');
```

**(4)**

```sql
UPDATE returns SET status = '検品済' WHERE return_id IN (3, 5);
UPDATE returns SET quantity = 8 WHERE return_id = 4;

SELECT return_id, quantity, status FROM returns ORDER BY return_id;
```

| return_id | quantity | status |
|---|---|---|
| 1 | 1 | 返金済 |
| 2 | 1 | 検品済 |
| 3 | 2 | 検品済 |
| 4 | 8 | 受付 |
| 5 | 1 | 検品済 |
| 6 | 5 | 受付 |

**(5)**

```sql
SELECT * FROM returns WHERE return_id = 6;   -- 消す前に確かめる
DELETE FROM returns WHERE return_id = 6;
SELECT COUNT(*) FROM returns;                -- 5 になる
```

**(6)**

```sql
SELECT
  r.return_id,
  r.order_no,
  r.line_no,
  p.product_name,
  r.quantity AS return_quantity,
  i.amount / i.quantity AS unit_price,
  r.quantity * (i.amount / i.quantity) AS refund_amount,
  r.status
FROM returns AS r
INNER JOIN order_items AS i
  ON r.order_no = i.order_no
 AND r.line_no = i.line_no
INNER JOIN products AS p ON i.product_code = p.product_code
ORDER BY r.return_id;
```

| return_id | order_no | line_no | product_name | return_quantity | unit_price | refund_amount | status |
|---|---|---|---|---|---|---|---|
| 1 | SO202600464 | 2 | マウス 無線 | 1 | 2200 | 2200 | 返金済 |
| 2 | SO202600467 | 2 | 収納キャビネット | 1 | 24000 | 24000 | 検品済 |
| 3 | SO202600470 | 2 | マウス 無線 | 2 | 2200 | 4400 | 検品済 |
| 4 | SO202600472 | 3 | 付箋 75mm角 | 8 | 220 | 1760 | 受付 |
| 5 | SO202600475 | 1 | ホワイトボード 900mm | 1 | 12000 | 12000 | 検品済 |

返金額の合計は 44,360 円です。複合主キーを指す結合では、**ON に2つの列の条件を AND で両方書く** のがポイントです（片方だけだと、ほかの受注の行とつながってしまう）。

**(7)**

```sql
-- 数量の多すぎる返品を見つける
SELECT
  r.return_id,
  r.order_no,
  r.line_no,
  r.quantity AS return_quantity,
  i.quantity AS order_quantity
FROM returns AS r
INNER JOIN order_items AS i
  ON r.order_no = i.order_no
 AND r.line_no = i.line_no
WHERE r.quantity > i.quantity;
```

(1)〜(5) のあとでは、結果は0件です。次の返品を登録すると、エラーにならずに登録されます。

```sql
INSERT INTO returns (order_no, line_no, return_date, quantity, reason)
VALUES ('SO202600469', 2, '2026-10-16', 6, '初期不良');
```

もう一度、上の SELECT を実行すると、次の1件が見つかります。

| return_id | order_no | line_no | return_quantity | order_quantity |
|---|---|---|---|---|
| 6 | SO202600469 | 2 | 6 | 4 |

```sql
DELETE FROM returns WHERE return_id = 6;
```

**考え方のポイント**：`CHECK` 制約は、**同じ行の中の値** しか調べられません。「受注明細の数量以下」のように **別のテーブルの値と比べるルール** は、制約では守らせられないので、登録する画面やプログラムでチェックするか、(7) のような確認の SQL を定期的に実行して見つけます。また、(5) で消した return_id 6 が (7) でもう一度使われたように、`INTEGER PRIMARY KEY` の自動の番号は、消した番号を使い回すことがあります。

**確認ポイント**

- [ ] (3) の3つが、それぞれ外部キー・CHECK（数量）・CHECK（状態）で止まったか
- [ ] UPDATE・DELETE の前に、同じ WHERE で SELECT して対象を確かめたか
- [ ] (6) で、商品マスタの単価ではなく、販売したときの単価を使ったか
- [ ] 最後に **変更を書き込み** をしたか

</details>

### 課題2: 売上の集計クエリ10問（60分）

次の10問の SQL を書いてください。結果の件数や、先頭の行が解答例と同じになることを確かめます。

1. **2025年の月別** の受注件数と売上金額（12行）
2. 全期間の **顧客別の売上の上位10社**（顧客コード・顧客名・売上金額）
3. **商品分類別** の売上金額と、全体に占める割合（%、小数第1位まで）
4. 全期間の **売上金額の上位10商品**（商品コード・商品名・数量の合計・売上金額）
5. **2026年1〜10月の担当者別** の受注件数と売上金額（売上の大きい順）
6. **都道府県別** の顧客数と売上金額
7. 受注1件の金額（明細の合計）が **15万円以上の受注**（受注番号・受注日・顧客コード・受注金額、金額の大きい順）
8. **2026年10月に受注がなかった顧客**（顧客コード・顧客名）
9. **前年同月との比較**：1〜10月の各月について、2025年の売上・2026年の売上・前年同月比（%、小数第1位まで）
10. **業種別の受注1件あたりの平均金額**（業種・受注件数・平均金額。平均金額の大きい順）

<details markdown>
<summary>解答例</summary>

**1. 2025年の月別の受注件数と売上金額**

```sql
SELECT
  substr(o.order_date, 1, 7) AS order_month,
  COUNT(DISTINCT o.order_no) AS order_count,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
WHERE o.order_date BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY order_month
ORDER BY order_month;
```

| order_month | order_count | sales_amount |
|---|---|---|
| 2025-01 | 31 | 1257240 |
| 2025-02 | 30 | 1117080 |
| 2025-03 | 52 | 1942970 |

（全12行のうち先頭の3行。最も大きいのは 2025-10 の 64件・3,010,310 円、12か月の合計は 20,188,750 円）

**2. 顧客別の売上の上位10社**

```sql
SELECT
  c.customer_code,
  c.customer_name,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN customers AS c ON o.customer_code = c.customer_code
INNER JOIN order_items AS i ON o.order_no = i.order_no
GROUP BY c.customer_code, c.customer_name
ORDER BY sales_amount DESC
LIMIT 10;
```

| customer_code | customer_name | sales_amount |
|---|---|---|
| C040 | ふたばストア | 1517410 |
| C012 | あさひ丘クリニック | 1473150 |
| C005 | そよかぜ物産 | 1422650 |

（10行のうち先頭の3行。10位は C020 ほしぞら製作所 1,246,150 円）

**3. 商品分類別の売上金額と割合**

```sql
SELECT
  p.category,
  SUM(i.amount) AS sales_amount,
  ROUND(SUM(i.amount) * 100.0 / (SELECT SUM(amount) FROM order_items), 1) AS share_percent
FROM order_items AS i
INNER JOIN products AS p ON i.product_code = p.product_code
GROUP BY p.category
ORDER BY sales_amount DESC;
```

| category | sales_amount | share_percent |
|---|---|---|
| 家具 | 11894220 | 27.9 |
| OA用品 | 9383300 | 22.0 |
| 紙製品 | 6522100 | 15.3 |
| 事務用品 | 6310740 | 14.8 |
| 筆記具 | 5668930 | 13.3 |
| ファイル | 2803650 | 6.6 |

全体の合計はサブクエリで求めます。`100.0` と小数にしているのは、整数どうしの割り算で切り捨てられないようにするためです。

**4. 売上金額の上位10商品**

```sql
SELECT
  p.product_code,
  p.product_name,
  SUM(i.quantity) AS total_quantity,
  SUM(i.amount) AS sales_amount
FROM order_items AS i
INNER JOIN products AS p ON i.product_code = p.product_code
GROUP BY p.product_code, p.product_name
ORDER BY sales_amount DESC
LIMIT 10;
```

| product_code | product_name | total_quantity | sales_amount |
|---|---|---|---|
| P023 | トナーカートリッジ 黒 | 510 | 4998000 |
| P028 | 収納キャビネット | 189 | 4536000 |
| P027 | オフィスチェア | 175 | 3150000 |

（10行のうち先頭の3行。10位は P017 ホッチキス 2,208個・1,545,600 円）

**5. 2026年1〜10月の担当者別**

```sql
SELECT
  o.sales_rep,
  COUNT(DISTINCT o.order_no) AS order_count,
  SUM(i.amount) AS sales_amount
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
WHERE o.order_date BETWEEN '2026-01-01' AND '2026-10-31'
GROUP BY o.sales_rep
ORDER BY sales_amount DESC;
```

| sales_rep | order_count | sales_amount |
|---|---|---|
| 佐藤 | 101 | 4561510 |
| 伊藤 | 92 | 4142210 |
| 渡辺 | 78 | 3701760 |
| 田中 | 80 | 3384690 |
| 高橋 | 73 | 3338230 |
| 鈴木 | 96 | 3265790 |

**6. 都道府県別の顧客数と売上金額**

```sql
SELECT
  c.prefecture,
  COUNT(DISTINCT c.customer_code) AS customer_count,
  SUM(i.amount) AS sales_amount
FROM customers AS c
INNER JOIN orders AS o ON c.customer_code = o.customer_code
INNER JOIN order_items AS i ON o.order_no = i.order_no
GROUP BY c.prefecture
ORDER BY sales_amount DESC;
```

| prefecture | customer_count | sales_amount |
|---|---|---|
| 大阪府 | 8 | 5415840 |
| 東京都 | 6 | 5395740 |
| 宮城県 | 4 | 4853050 |

（全10行のうち先頭の3行。最も少ないのは 千葉県 3社・2,520,800 円）

顧客数は、結合で増えた行を数えないように `COUNT(DISTINCT c.customer_code)` にします。

**7. 受注金額が15万円以上の受注**

```sql
SELECT
  o.order_no,
  o.order_date,
  o.customer_code,
  SUM(i.amount) AS order_amount
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
GROUP BY o.order_no, o.order_date, o.customer_code
HAVING SUM(i.amount) >= 150000
ORDER BY order_amount DESC;
```

| order_no | order_date | customer_code | order_amount |
|---|---|---|---|
| SO202600111 | 2026-03-10 | C013 | 176600 |
| SO202500372 | 2025-10-21 | C010 | 171200 |
| SO202500202 | 2025-06-12 | C029 | 162630 |
| SO202600380 | 2026-08-13 | C027 | 161550 |
| SO202600214 | 2026-05-13 | C011 | 153380 |
| SO202500472 | 2025-12-24 | C007 | 152000 |

**8. 2026年10月に受注がなかった顧客**

```sql
SELECT customer_code, customer_name
FROM customers
WHERE customer_code NOT IN (
  SELECT customer_code
  FROM orders
  WHERE order_date BETWEEN '2026-10-01' AND '2026-10-31'
)
ORDER BY customer_code;
```

結果は **21件** です（先頭の5件）。

| customer_code | customer_name |
|---|---|
| C002 | みどり台工業 |
| C003 | もみじ谷クリニック |
| C010 | つばさ学園 |
| C014 | ひかり野クリニック |
| C015 | ふたばサービス |

`LEFT JOIN` と `IS NULL` でも書けます（2.3 と同じ考え方）。

**9. 前年同月との比較**

```sql
SELECT
  substr(o.order_date, 6, 2) AS month,
  SUM(CASE WHEN o.order_date LIKE '2025-%' THEN i.amount ELSE 0 END) AS sales_2025,
  SUM(CASE WHEN o.order_date LIKE '2026-%' THEN i.amount ELSE 0 END) AS sales_2026,
  ROUND(
    SUM(CASE WHEN o.order_date LIKE '2026-%' THEN i.amount ELSE 0 END) * 100.0
    / SUM(CASE WHEN o.order_date LIKE '2025-%' THEN i.amount ELSE 0 END),
    1
  ) AS yoy_percent
FROM orders AS o
INNER JOIN order_items AS i ON o.order_no = i.order_no
WHERE substr(o.order_date, 6, 2) BETWEEN '01' AND '10'
GROUP BY month
ORDER BY month;
```

| month | sales_2025 | sales_2026 | yoy_percent |
|---|---|---|---|
| 01 | 1257240 | 2134420 | 169.8 |
| 02 | 1117080 | 1710650 | 153.1 |
| 03 | 1942970 | 2284980 | 117.6 |
| 04 | 1618560 | 2178730 | 134.6 |
| 05 | 1485420 | 2388040 | 160.8 |
| 06 | 1558710 | 2134360 | 136.9 |
| 07 | 1434540 | 2589330 | 180.5 |
| 08 | 1227970 | 2086900 | 169.9 |
| 09 | 2069260 | 2658130 | 128.5 |
| 10 | 3010310 | 2228650 | 74.0 |

`SUM(CASE WHEN … THEN 金額 ELSE 0 END)` は、**条件に合う行の金額だけを足す** 書き方で、行を列に並べ替える（ピボットする）ときによく使います。10月だけ前年を下回っているのは、2025年10月の売上が特に大きかったためです。#13 では、同じことを **ウィンドウ関数（LAG）** でも書きます。

**10. 業種別の受注1件あたりの平均金額**

```sql
SELECT
  industry,
  COUNT(*) AS order_count,
  ROUND(AVG(order_amount)) AS avg_order_amount
FROM (
  SELECT
    o.order_no,
    c.industry,
    SUM(i.amount) AS order_amount
  FROM orders AS o
  INNER JOIN customers AS c ON o.customer_code = c.customer_code
  INNER JOIN order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, c.industry
) AS t
GROUP BY industry
ORDER BY avg_order_amount DESC;
```

| industry | order_count | avg_order_amount |
|---|---|---|
| サービス | 108 | 45765.0 |
| 小売 | 243 | 44425.0 |
| 医療 | 184 | 43627.0 |
| 卸売 | 162 | 42480.0 |
| 教育 | 192 | 40098.0 |
| 製造 | 111 | 38172.0 |

明細のまま `AVG(i.amount)` にすると、「明細1行あたりの平均」になってしまいます。先に受注ごとに合計してから平均するのがポイントです。

**確認ポイント**

- [ ] 受注の件数を数えるとき、`COUNT(DISTINCT o.order_no)` を使ったか
- [ ] 期間の条件を WHERE、集計結果の条件を HAVING に書き分けたか
- [ ] 割合の計算で、整数どうしの割り算にしていないか
- [ ] 合計を 42,582,940 円（全期間）と比べるなど、結果を確かめたか

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 今回学んだ SQL の文（SELECT・JOIN・GROUP BY・サブクエリ・CREATE TABLE・INSERT・UPDATE・DELETE・ビュー・トランザクション）を、それぞれ1行で説明する
2. 課題2で、結果が解答例と合わなかった問題と、その原因（結合で行が増えた、WHERE と HAVING を間違えた など）
3. Excel や Access で行っていた作業のうち、SQL に置き換えられそうなもの

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| データの調査 | 「この顧客の受注が画面に出ない」などの問い合わせで、SELECT と JOIN でデータを調べる。外部結合で「相手がいないデータ」を見つける |
| 集計・レポートの作成 | 月別・顧客別・商品別の集計は、GROUP BY と JOIN の組み合わせ。BI ツールに渡すデータも、SQL やビューで整える |
| 新規の自動化 | RPA や Power Automate から、データベースに SQL を投げて結果を受け取る。#7 の UiPath で取り出したデータを、テーブルに登録することもある |
| 改修 | テーブルに列や制約を追加する。ビューを直して、集計の定義を変える |
| 運用保守 | 本番のデータを直すときは、SELECT で対象を確かめ、トランザクションの中で UPDATE・DELETE をする。検索が遅いときは実行計画を見る |
| テスト | テストデータを INSERT で作る。処理の前後で件数や合計を SQL で比べて、正しく動いたかを確かめる |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- SQL（SELECT・JOIN・GROUP BY・HAVING・サブクエリ）による売上データの抽出と集計（研修）
- テーブルの設計と作成（主キー・外部キー・NOT NULL・UNIQUE・CHECK の制約）、INSERT・UPDATE・DELETE によるデータの登録・更新（研修）
- ビューの作成、トランザクション（COMMIT・ROLLBACK）を使ったデータの変更、実行計画の確認（研修）
- SQLite・DB Browser for SQLite を使った CSV の取り込みとデータの確認（研修）

---

## 今回のまとめ

### 学習した内容

#### データベースの基本
- テーブル・行・列・データ型・主キー・外部キー
- 受注のヘッダーと明細を分ける理由、複合主キー
- CSV を読み込んだら、件数を確かめる

#### データを取り出す
- SELECT・WHERE・ORDER BY・LIMIT・DISTINCT
- 文字列・日付・計算の関数、CASE
- INNER JOIN と LEFT JOIN、NULL と IS NULL
- 集計関数と GROUP BY・HAVING、SQL の処理の順番
- サブクエリ（1つの値・IN・FROM の中）

#### データを変える
- CREATE TABLE と制約（PRIMARY KEY・NOT NULL・UNIQUE・REFERENCES・DEFAULT・CHECK）
- INSERT・UPDATE・DELETE と、「先に SELECT で確かめる」手順
- ビュー、トランザクション（BEGIN・COMMIT・ROLLBACK）、インデックスと実行計画

### 重要なポイント

1. **結合したあとの1行が何かを確かめる** — 受注と明細を結合すると、行は明細の数になる。受注の件数は `COUNT(DISTINCT 受注番号)`
2. **WHERE は集計の前、HAVING は集計の後** — SQL は FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY の順に処理される
3. **UPDATE・DELETE は、同じ WHERE の SELECT で確かめてから** — WHERE を忘れると全件が変わる
4. **制約で、間違ったデータを入口で止める** — ただし、別のテーブルと比べるルールは制約では守れない
5. **結果は、わかっている数字で確かめる** — 件数（1,000件・2,685件）や総売上（42,582,940 円）と比べる

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| 読み込んだ件数が1件多い | 1行目の列名をデータとして読んでいる。**先頭行をカラム名に** にチェックを入れる |
| 変更したのに、DB Browser を開き直すと元に戻っている | **変更を書き込み** を押していない。DB Browser は、書き込むまでファイルに保存しない |
| `ambiguous column name: customer_code` | 同じ名前の列が複数のテーブルにある。`o.customer_code` のように、テーブルの別名を付ける |
| 受注件数が明細の件数（2,685）になる | 結合で行が増えている。`COUNT(DISTINCT o.order_no)` を使う |
| `misuse of aggregate: SUM()` | WHERE に集計関数を書いている。HAVING に書く |
| `WHERE department = NULL` で0件になる | NULL は `=` で比べられない。`IS NULL` を使う |
| 割合が 0 になる | 整数どうしの割り算で切り捨てられている。`* 100.0` で小数にする |
| `cannot start a transaction within a transaction` | DB Browser は自動でトランザクションを始めている。BEGIN は書かず、**変更を書き込み** / **変更を取り消し** を使う |
| 日付の範囲で最終日が抜ける | 日時（時刻付き）の列では `BETWEEN '…' AND '2026-10-31'` だと 10月31日 0時までになる。今回の日付だけの列では問題ないが、日時の列では `< '2026-11-01'` と書く |

### 次回の予告

次回（#13）から、**データ基盤** の章に入ります。

- データ基盤の全体像：DWH・データレイク・データマート、ETL と ELT、業務システムのデータベースとの違い（行指向と列指向）
- BigQuery のサンドボックスで、今回と同じ4つの CSV を読み込む
- 処理するデータの量と料金の考え方
- **ウィンドウ関数**（順位・累計・移動平均・前月比）と **WITH 句（CTE）**

今回学んだ SELECT・JOIN・GROUP BY は、BigQuery でもほとんどそのまま使えます。関数の名前など、違うところを比べながら進めます。
