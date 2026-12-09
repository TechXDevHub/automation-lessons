# Databricks

> **#16** ／ 講義6時間 + 課題2時間
> 前提知識: [Snowflake②：変換処理と運用](03_Snowflake_Transform.md)（#15）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: **Databricks Free Edition**（Databricks を個人で学ぶための無料の環境）
    - 公式の案内: [Databricks Free Edition](https://www.databricks.com/learn/free-edition)
    - 公式の説明: [Sign up for Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)、[Free Edition limitations（制限）](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
    - 条件:
        - 無料。クレジットカードは不要
        - **商用利用は不可**（学習・個人の利用のためのもの）。会社の実データを入れないこと
        - 計算機は **サーバーレスだけ**（自分で計算機の大きさを決めることはできない）。SQL ウェアハウスは1つ（2X-Small）まで、ジョブは同時に5タスクまで
        - 1日の利用量には上限があり、超えるとその日（場合によってはその月）は計算機が止まる。データと設定は消えない
        - **長い間使わないと、アカウントが削除されることがある**（期間は公式に明記されていない）
        - 使える言語は Python と SQL（R と Scala は使えない）
    - この回の前日までに登録してください。条件は変わることがあります。登録する前に、公式ページで最新の内容を確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | Databricks の仕組み（データレイクハウス）、Free Edition の開始、ワークスペースの画面 | セクション1 |
| **10:30-12:00** | ノートブック、ファイルのアップロード、テーブルの作成、SQL での集計 | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | Python（PySpark）の DataFrame：読み込み・絞り込み・結合・集計・書き出し | セクション3 |
| **14:30-16:00** | ジョブでの定期実行。3つのデータ基盤の比較表を作る | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- Databricks の構成（ワークスペース・ノートブック・カタログ・コンピュート）と、データレイクハウスの考え方を説明できる
- ファイルをボリュームにアップロードし、画面と SQL の両方でテーブルを作れる
- ノートブックで、SQL と Python（PySpark）を使ってデータを加工・集計し、テーブルに保存できる
- ノートブックをジョブにして、スケジュールで動かせる
- BigQuery・Snowflake・Databricks の違いと使い分けを説明できる

---

## 【9:00-10:30】 セクション1: Databricks の仕組みと Free Edition の開始

### 1.1 Databricks とデータレイクハウス（9:00-9:30）

**Databricks**（データブリックス）は、大量のデータの加工・分析・機械学習を、1つの場所で行うためのクラウドのサービスです。**Apache Spark**（アパッチ スパーク）という、たくさんの計算機で分担してデータを処理する仕組みが中心にあります。

#13 では、データの置き場所として **データウェアハウス**（DWH）と **データレイク** を学びました。Databricks は、この2つを合わせた **データレイクハウス** という考え方をとっています。

| 項目 | データウェアハウス（BigQuery・Snowflake） | データレイク | データレイクハウス（Databricks） |
|---|---|---|---|
| データの置き場所 | サービスの中（形式はサービスが管理） | クラウドのストレージ（S3 など）にファイルのまま | クラウドのストレージに、**表の形式のファイル**（Delta Lake）で置く |
| 置けるデータ | 表の形のデータが中心 | 何でも（CSV、JSON、画像、ログ） | 何でも置け、表のデータは表として扱える |
| SQL での集計 | 得意 | 苦手（ファイルを読むだけ） | 得意 |
| 更新・削除・履歴 | できる | 苦手（ファイルの上書き） | できる（Delta Lake の機能） |
| 機械学習・Python | 別の仕組みと組み合わせる | ファイルを直接読める | 同じ場所で Python・機械学習ができる |

```mermaid
flowchart LR
  subgraph S1["クラウドのストレージ"]
    F1["CSV・JSON・画像など<br>（ボリュームに置く）"]
    F2["Delta Lake のテーブル<br>（Parquet ファイル＋変更の記録）"]
  end
  subgraph S2["Databricks"]
    N["ノートブック<br>（Python・SQL）"]
    Q["SQL エディタ<br>（SQL ウェアハウス）"]
    J["ジョブ<br>（定期実行）"]
  end
  F1 --> N
  N --> F2
  F2 --> Q
  J --> N
```

#### Delta Lake

**Delta Lake** は、Databricks のテーブルの標準の保存形式です。データ自体は **Parquet**（パーケイ。列ごとに圧縮して保存するファイルの形式）で保存し、それに「いつ、どのファイルを足した・消したか」の記録を付けたものです。この記録があるので、次のことができます。

- 更新・削除・MERGE（#15 で学んだもの）ができる
- 書き込みの途中で失敗しても、中途半端な状態が見えない
- 過去の版（バージョン）を読める（Snowflake のタイムトラベルと同じ考え方）

### 1.2 Databricks の構成（9:30-9:50）

| 構成要素 | 意味 | Snowflake でいうと |
|---|---|---|
| **ワークスペース** | 作業の場所。ノートブック・ファイル・ジョブを置く | アカウント＋Snowsight |
| **ノートブック** | Python と SQL を、セル（小さな区切り）ごとに書いて実行し、結果をその下に表示する | Workspaces の SQL のファイル |
| **カタログ**（Unity Catalog） | データの入れ物と権限の管理。`カタログ.スキーマ.テーブル` の3段 | データベース.スキーマ.テーブル |
| **ボリューム** | カタログの中に置く、ファイル（CSV など）の置き場所 | 内部ステージ |
| **コンピュート** | 計算機。Free Edition では **サーバーレス**（Databricks が自動で用意する）だけ | ウェアハウス |
| **SQL ウェアハウス** | SQL エディタやダッシュボード用の計算機 | ウェアハウス |
| **ジョブ** | ノートブックなどを、決まった時刻に自動で実行する | タスク |

```mermaid
flowchart TB
  C["カタログ workspace"] --> S["スキーマ sample_shoji"]
  S --> V["ボリューム raw_files<br>（CSV を置く）"]
  S --> T1["テーブル customers・products<br>orders・order_items"]
  S --> T2["テーブル monthly_kpi など<br>（加工した結果）"]
```

この研修では、Free Edition に最初から用意されている **`workspace`** というカタログの中に、スキーマ **`sample_shoji`**（#13 の BigQuery のデータセットと同じ名前）を作ります。カタログの名前は、画面の左のメニューの **Catalog** で確認してください（違う名前のときは、この回の SQL と Python の `workspace` をその名前に置き換えます）。

ボリュームのファイルは、次の形のパスで読み書きします。

```text
/Volumes/カタログ/スキーマ/ボリューム/ファイル名
/Volumes/workspace/sample_shoji/raw_files/orders.csv
```

> パスに使える文字は、英数字と `/`・`_`・`-` などの記号だけです。日本語のファイル名やボリューム名は使わないでください。

### 1.3 ハンズオン：Free Edition を始める（9:50-10:10）

!!! handson "ハンズオン：Databricks Free Edition に登録する"
    1. [Databricks Free Edition](https://www.databricks.com/learn/free-edition) を開き、Free Edition に登録するボタンを選ぶ
    2. 登録の方法（メールアドレス、Google アカウント、Microsoft アカウント）を選ぶ。メールアドレスの場合は、届いた確認のコードを入力する
    3. 画面の案内に従って進めると、自分用の **ワークスペース** が作られ、Databricks の画面が開く
    4. ブラウザーのアドレス欄の URL（ワークスペースの URL）をブックマークしておく

登録の画面は変わることがあります。最新の手順は公式の [Sign up for Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) で確認してください。

!!! warning "Free Edition で気をつけること"
    - **会社や顧客の実際のデータは入れない**（商用利用は不可。この研修では、架空のサンプル商事のデータだけを使う）
    - 1日の利用量の上限を超えると、その日は計算機が使えなくなる。大きな処理を何度も繰り返さない
    - しばらく使わないとアカウントが削除されることがある。総合演習で使う予定がある場合は、ときどきログインする

### 1.4 ワークスペースの画面（10:10-10:30）

左のサイドバーに、主に次のメニューがあります（2026-12-09 時点。名前や並びは変わることがあります）。

| メニュー | この回で使うこと |
|---|---|
| **New**（新規） | ノートブックの作成、**Add or upload data**（データの追加・アップロード） |
| **Workspace** | ノートブックやファイルを、フォルダーに整理して置く。自分のフォルダー（Home）がある |
| **Catalog** | カタログ・スキーマ・テーブル・ボリュームを見る（Catalog Explorer） |
| **Jobs & Pipelines** | ジョブを作る・実行の履歴を見る |
| **SQL Editor** | SQL だけを書いて実行する画面（SQL ウェアハウスで動く） |
| **Compute** | 計算機の状態を見る（Free Edition はサーバーレスなので、自分で作る必要はない） |

!!! handson "ハンズオン：画面を確認する"
    1. 左のサイドバーの **Catalog** を選び、カタログの一覧に `workspace` があることを確認する。`workspace` を開き、`default` というスキーマがあることを確認する
    2. 左のサイドバーの **Workspace** を選び、自分のフォルダー（**Home**）を開く
    3. 左のサイドバーの **Compute** を選び、**SQL warehouses** のタブに、最初から用意されている SQL ウェアハウスがあることを確認する（2.3 の画面でのテーブルの作成で使う）

---

## 【10:30-12:00】 セクション2: ノートブック・アップロード・テーブルの作成

### 2.1 ハンズオン：ノートブックを作り、スキーマとボリュームを作る（10:30-10:45）

ノートブックは **セル** の集まりです。セルごとに実行し、結果がセルの下に表示されます。ノートブックの言語（初期値は Python）と違う言語を使うときは、セルの1行目に **マジックコマンド** を書きます。

| セルの1行目 | 意味 |
|---|---|
| （何も書かない） | ノートブックの言語（Python）として実行する |
| `%sql` | このセルは SQL |
| `%md` | このセルは説明の文章（Markdown） |

!!! handson "ハンズオン：ノートブックで SQL を実行する"
    1. 左のサイドバーの **New** → **Notebook** を選ぶ
    2. 上の名前の欄（`Untitled Notebook …`）を選び、`16_setup` に変える
    3. 右上の接続先（コンピュート）が **Serverless** になっていることを確認する（なっていなければ、選んで **Serverless** にする）
    4. 1つ目のセルに、下の SQL を `%sql` から貼り付ける
    5. セルの左の実行ボタン、または **Shift + Enter** で実行する（初回は計算機の準備に少し時間がかかる）
    6. 左のサイドバーの **Catalog** で `workspace` → `sample_shoji` を開き、ボリューム `raw_files` ができていることを確認する

```sql
%sql
-- スキーマ（sample_shoji）と、CSV を置くボリューム（raw_files）を作る
CREATE SCHEMA IF NOT EXISTS workspace.sample_shoji
  COMMENT 'サンプル商事の販売データ（研修用）';

CREATE VOLUME IF NOT EXISTS workspace.sample_shoji.raw_files
  COMMENT 'サンプル商事の CSV を置く場所';

SHOW VOLUMES IN workspace.sample_shoji;
```

> Databricks の SQL では、名前の大文字・小文字は区別されず、**小文字で保存** されます。この回では、名前はすべて小文字で書きます（Snowflake の回とは逆です）。

画面で作ることもできます（**Catalog** でスキーマを選び、**Create** → **Volume**）。最新の手順は公式の [What are Unity Catalog volumes?](https://docs.databricks.com/aws/en/volumes/) から確認してください。

### 2.2 ハンズオン：ファイルをボリュームにアップロードする（10:45-11:00）

サンプルデータの4つの CSV を、パソコンに保存しておきます（#14 で保存したものがあれば、それを使います）。

- `https://techxdevhub.github.io/automation-lessons/assets/data/customers.csv`
- `https://techxdevhub.github.io/automation-lessons/assets/data/products.csv`
- `https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv`
- `https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv`

!!! handson "ハンズオン：4つの CSV をボリュームに置く"
    1. 左のサイドバーの **New** → **Add or upload data** を選ぶ
    2. **Upload files to a volume** を選ぶ
    3. **Files** の欄に、4つの CSV をドラッグ＆ドロップする（または **browse** で選ぶ）
    4. **Destination volume**（置き先）に、`workspace` → `sample_shoji` → `raw_files` を選ぶ（パス `/Volumes/workspace/sample_shoji/raw_files` を貼り付けてもよい）
    5. アップロードを実行する
    6. **Catalog** で `raw_files` を開き、4つのファイルが表示されることを確認する

最新の手順は公式の [Upload files to a Unity Catalog volume](https://docs.databricks.com/aws/en/ingestion/file-upload/upload-to-volume) で確認してください。画面からのアップロードは、1ファイル 5GB までです（確認日時点）。

ノートブックからも、ボリュームの中身を確認できます。`16_setup` に新しいセルを足して実行します（セルの下の **+ Code** などで足せます）。

```sql
%sql
-- ボリュームのファイルの一覧
LIST '/Volumes/workspace/sample_shoji/raw_files/';
```

### 2.3 ハンズオン：画面でファイルからテーブルを作る（11:00-11:15）

まず、画面の操作で **商品（products.csv）** のテーブルを作ります。

!!! handson "ハンズオン：products.csv からテーブルを作る"
    1. 左のサイドバーの **Catalog** で、`workspace` → `sample_shoji` → `raw_files` を開く
    2. `products.csv` を選び、**Create table** を選ぶ（**Create table from volumes** の画面が開く）
    3. **Create new table** になっていることを確認する
    4. **Catalog** に `workspace`、**Schema** に `sample_shoji`、**Table name** に `products` を指定する
    5. プレビューで、1行目の見出しが列名（`product_code` など）になっていること、`unit_price` の型が数値（`bigint` など）になっていることを確認する。違っていれば、画面で列名・型を直す
    6. **Create table** を選ぶ。完了すると、テーブルの詳細が表示される
    7. **Sample Data**（サンプルデータ）のタブで、30行のデータを確認する

この画面のテーブルの作成には、SQL ウェアハウスが使われます。最新の手順は公式の [Create a table from data in a volume](https://docs.databricks.com/aws/en/ingestion/file-upload/upload-data) で確認してください。

### 2.4 SQL でファイルからテーブルを作る（11:15-11:35）

残りの3つは、SQL で作ります。手順を SQL として残しておけば、何度でも同じように作り直せます（#14 の COPY INTO と同じ考え方です）。

**`read_files`** は、ボリュームのファイルを表として読む Databricks の SQL の関数です。

!!! handson "ハンズオン：read_files でテーブルを作る"
    1. ノートブック `16_setup` に新しいセルを足し、下の SQL を貼り付けて実行する
    2. 最後の SELECT の結果で、4つのテーブルの件数を確認する

```sql
%sql
-- 顧客
CREATE OR REPLACE TABLE workspace.sample_shoji.customers AS
SELECT
  CAST(customer_code AS STRING) AS customer_code,
  CAST(customer_name AS STRING) AS customer_name,
  CAST(prefecture    AS STRING) AS prefecture,
  CAST(industry      AS STRING) AS industry
FROM read_files(
  '/Volumes/workspace/sample_shoji/raw_files/customers.csv',
  format => 'csv',
  header => true
);

-- 受注（受注日は日付型にする）
CREATE OR REPLACE TABLE workspace.sample_shoji.orders AS
SELECT
  CAST(order_no      AS STRING) AS order_no,
  CAST(customer_code AS STRING) AS customer_code,
  CAST(order_date    AS DATE)   AS order_date,
  CAST(sales_rep     AS STRING) AS sales_rep
FROM read_files(
  '/Volumes/workspace/sample_shoji/raw_files/orders.csv',
  format => 'csv',
  header => true
);

-- 受注明細（行番号・数量・金額は整数にする）
CREATE OR REPLACE TABLE workspace.sample_shoji.order_items AS
SELECT
  CAST(order_no     AS STRING) AS order_no,
  CAST(line_no      AS INT)    AS line_no,
  CAST(product_code AS STRING) AS product_code,
  CAST(quantity     AS INT)    AS quantity,
  CAST(amount       AS BIGINT) AS amount
FROM read_files(
  '/Volumes/workspace/sample_shoji/raw_files/order_items.csv',
  format => 'csv',
  header => true
);

-- 件数の確認
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM workspace.sample_shoji.customers
UNION ALL SELECT 'products',    COUNT(*) FROM workspace.sample_shoji.products
UNION ALL SELECT 'orders',      COUNT(*) FROM workspace.sample_shoji.orders
UNION ALL SELECT 'order_items', COUNT(*) FROM workspace.sample_shoji.order_items;
```

| table_name | row_count |
|---|---|
| customers | 50 |
| products | 30 |
| orders | 1000 |
| order_items | 2685 |

| 書き方 | 意味 |
|---|---|
| `read_files('パス', format => 'csv', header => true)` | CSV を、1行目を列名として読む。列の型は中身から推測される |
| `CAST(列 AS 型)` | 型を決める。推測に任せず、ここで決めておくと、ファイルの中身が変わっても型が変わらない |
| `CREATE OR REPLACE TABLE … AS SELECT` | SELECT の結果で、テーブルを作り直す（#15 の CTAS と同じ） |

> `read_files` で `SELECT *` とすると、読めなかった値を入れる `_rescued_data` という列が自動で付くことがあります。列を名前で選んでおけば、この列はテーブルに入りません。

!!! note "Databricks の主なデータ型"
    `STRING`（文字列。長さの上限を書かない）、`INT`（整数）、`BIGINT`（大きな整数）、`DECIMAL(p,s)`（小数）、`DATE`（日付）、`TIMESTAMP`（日時）、`BOOLEAN`。Snowflake の `VARCHAR(n)`・`NUMBER(p,s)` と名前が違うので注意します。

### 2.5 SQL での集計とテーブルの履歴（11:35-12:00）

テーブルができたら、#12〜#15 と同じ SQL で集計できます。

```sql
%sql
-- 担当者別の、2026年の受注件数と売上金額
SELECT
  o.sales_rep,
  COUNT(DISTINCT o.order_no) AS order_count,
  SUM(i.amount)              AS amount
FROM workspace.sample_shoji.order_items AS i
  INNER JOIN workspace.sample_shoji.orders AS o ON i.order_no = o.order_no
WHERE YEAR(o.order_date) = 2026
GROUP BY o.sales_rep
ORDER BY amount DESC;
```

| sales_rep | order_count | amount |
|---|---|---|
| 佐藤 | 101 | 4561510 |
| 伊藤 | 92 | 4142210 |
| 渡辺 | 78 | 3701760 |
| 田中 | 80 | 3384690 |
| 高橋 | 73 | 3338230 |
| 鈴木 | 96 | 3265790 |

結果の表の上にある **+**（可視化の追加）から、棒グラフなどをすぐに作ることもできます。

#### Delta Lake の履歴を見る

Delta Lake のテーブルは、変更の記録を持っています。

```sql
%sql
-- テーブルの変更の履歴（version、timestamp、operation などが表示される）
DESCRIBE HISTORY workspace.sample_shoji.orders;
```

```sql
%sql
-- 練習：間違えて全件消してしまった
DELETE FROM workspace.sample_shoji.orders;

-- 消す前の版（DESCRIBE HISTORY で確認した、DELETE の1つ前の version）を読む
SELECT COUNT(*) FROM workspace.sample_shoji.orders VERSION AS OF 0;

-- テーブルを、消す前の版に戻す
RESTORE TABLE workspace.sample_shoji.orders TO VERSION AS OF 0;

SELECT COUNT(*) FROM workspace.sample_shoji.orders;   -- 1000
```

- テーブルを作ったばかりなら、作ったときの版が `0`、DELETE が `1` になります。`DESCRIBE HISTORY` で番号を確かめてから使ってください
- Snowflake のタイムトラベル（#15）と同じように、戻れる期間には限りがあります（古い版のファイルは、一定の期間がたつと片付けられる）

---

## 【13:00-14:30】 セクション3: Python（PySpark）の DataFrame

### 3.1 この回で使う Python の基礎（13:00-13:20）

**PySpark**（パイスパーク）は、Python から Spark を使うための仕組みです。SQL で書けることの多くは PySpark でも書けます。Python で書くと、処理を部品（関数）に分けたり、条件で処理を変えたり、機械学習などのほかの Python の仕組みと組み合わせたりしやすくなります。

この回に必要な Python の書き方だけを説明します。新しいノートブック `16_pyspark` を作り（**New** → **Notebook**、接続先は **Serverless**）、セルに入力して **Shift + Enter** で試してください。

```python
# 「#」から行の終わりまではコメント（説明。実行されない）

# 変数：値に名前を付ける
schema_name = "workspace.sample_shoji"     # 文字列は " か ' で囲む
year = 2026                                 # 数値

# f 文字列：文字列の中に {変数} を埋め込む
table_name = f"{schema_name}.orders"
print(table_name)                           # workspace.sample_shoji.orders

# リスト：値を順番に並べたもの
categories = ["筆記具", "紙製品", "ファイル"]
print(categories[0])                        # 筆記具（0 から数える）
print(len(categories))                      # 3

# 関数を呼ぶ：関数名(引数)。名前付きの引数は 名前=値 で渡す
print(round(1234.567, 1))                   # 1234.6
```

| 書き方 | 意味 |
|---|---|
| `from pyspark.sql import functions as F` | Spark の関数のまとまりを `F` という短い名前で使えるようにする（`F.sum`、`F.col` など） |
| `オブジェクト.メソッド(…)` | オブジェクト（DataFrame など）に用意された処理を呼ぶ |
| `( … )` で囲んで改行 | 長い1つの式を、読みやすいように複数の行に分けて書ける |
| インデント（行頭の空白） | Python では、行頭の空白に意味がある。この回のコードは、例のとおりに字下げする |

### 3.2 DataFrame を読み込む（13:20-13:40）

**DataFrame**（データフレーム）は、Spark で扱う **表** です。テーブルやファイルを DataFrame として読み、加工し、テーブルやファイルに書き出します。

```python
from pyspark.sql import functions as F

SCHEMA = "workspace.sample_shoji"

# テーブルから読む
orders = spark.table(f"{SCHEMA}.orders")
items = spark.table(f"{SCHEMA}.order_items")
products = spark.table(f"{SCHEMA}.products")
customers = spark.table(f"{SCHEMA}.customers")

# 列と型を確認する
orders.printSchema()

# 先頭の5行を表で表示する（Databricks のノートブックの display 関数）
display(orders.limit(5))

# 行数を数える
print(orders.count())     # 1000
```

`printSchema()` の結果は次のようになります。

```text
root
 |-- order_no: string (nullable = true)
 |-- customer_code: string (nullable = true)
 |-- order_date: date (nullable = true)
 |-- sales_rep: string (nullable = true)
```

ボリュームの CSV を、テーブルにせずに直接読むこともできます。

```python
# CSV を直接読む（1行目は見出し、型は中身から推測する）
orders_csv = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv("/Volumes/workspace/sample_shoji/raw_files/orders.csv")
)
orders_csv.printSchema()
```

| `spark` で始まる書き方 | 意味 |
|---|---|
| `spark` | ノートブックに最初から用意されている、Spark を使う入口 |
| `spark.table("名前")` | テーブルを DataFrame として読む |
| `spark.read.option(…).csv("パス")` | ファイルを読む。`option` で読み方を決める（#14 のファイル形式に当たる） |
| `spark.sql("SELECT …")` | SQL の結果を DataFrame として受け取る |

!!! note "処理は「結果が必要になったとき」に動く"
    Spark は、`filter` や `groupBy` を書いただけでは計算しません。`display`・`count`・`show`・テーブルへの書き出しのように **結果が必要になったとき** に、まとめて一番よい順番で計算します（**遅延評価**）。そのため、途中の行でエラーにならなくても、最後の `display` で初めてエラーが出ることがあります。

### 3.3 絞り込み・列の選択・列の追加（13:40-13:55）

```python
# 2026年の受注だけに絞り込む（filter）
orders_2026 = orders.filter(F.year("order_date") == 2026)
print(orders_2026.count())    # 520

# 列を選ぶ（select）、列を追加する（withColumn）
orders_month = (
    orders
    .select("order_no", "customer_code", "order_date", "sales_rep")
    .withColumn("sales_month", F.date_format("order_date", "yyyy-MM"))
)
display(orders_month.limit(5))

# 条件を組み合わせる：& は「かつ」、| は「または」。条件ごとに ( ) で囲む
big_items = items.filter((F.col("amount") >= 50000) & (F.col("quantity") >= 3))
display(big_items)
```

| PySpark | SQL での書き方 |
|---|---|
| `df.filter(F.col("amount") >= 50000)` | `WHERE amount >= 50000` |
| `df.select("a", "b")` | `SELECT a, b` |
| `df.withColumn("m", F.date_format("order_date", "yyyy-MM"))` | `SELECT *, DATE_FORMAT(order_date, 'yyyy-MM') AS m` |
| `F.col("列名")` | 列そのものを表す（比較や計算に使う） |
| `F.year("order_date")` | `YEAR(order_date)` |
| `(条件1) & (条件2)`、`(条件1) | (条件2)` | `条件1 AND 条件2`、`条件1 OR 条件2` |
| `df.orderBy(F.col("amount").desc())` | `ORDER BY amount DESC` |

> Python の `and`・`or` は DataFrame の条件には使えません。`&`・`|` を使い、条件ごとに `( )` で囲みます。囲まないと、計算の順番が変わってエラーになります。

### 3.4 結合と集計（13:55-14:15）

```python
# 結合（join）：明細に受注と顧客を結び付ける
sales = (
    items
    .join(orders, on="order_no", how="inner")
    .join(customers, on="customer_code", how="inner")
)

# 集計（groupBy + agg）：2026年の顧客別の売上の上位5社
top_customers_2026 = (
    sales
    .filter(F.year("order_date") == 2026)
    .groupBy("customer_code", "customer_name")
    .agg(
        F.countDistinct("order_no").alias("order_count"),
        F.sum("amount").alias("amount"),
    )
    .orderBy(F.col("amount").desc())
    .limit(5)
)
display(top_customers_2026)
```

| customer_code | customer_name | order_count | amount |
|---|---|---|---|
| C040 | ふたばストア | 20 | 967460 |
| C036 | さくら坂ストア | 16 | 913970 |
| C005 | そよかぜ物産 | 17 | 856930 |
| C029 | こもれび企画 | 13 | 853310 |
| C013 | たちばな企画 | 12 | 831370 |

| PySpark | SQL での書き方 |
|---|---|
| `a.join(b, on="キー", how="inner")` | `a INNER JOIN b USING (キー)` |
| `how="left"` | `LEFT JOIN` |
| `.groupBy("列")` | `GROUP BY 列` |
| `.agg(F.sum("amount").alias("amount"))` | `SUM(amount) AS amount` |
| `F.countDistinct("order_no")` | `COUNT(DISTINCT order_no)` |

> `on="order_no"` のように列名で結合すると、結合に使った列は結果に1つだけ残ります。両方のテーブルにある同じ名前の列（キー以外）は2つ残るので、結合の前に `select` で必要な列だけにしておくと安全です。

### 3.5 ハンズオン：月別の指標を計算して、テーブルに書き出す（14:15-14:30）

営業部長向けのレポート（#17〜#20）で使う、月別の指標を計算してテーブルに保存します。指標の定義は次のとおりです（#17 で決める指標と同じ定義です）。

| 指標 | 定義 |
|---|---|
| 売上金額（K1） | 受注明細の金額（amount）の合計 |
| 受注件数（K2） | 受注番号の重複を除いた数 |
| 平均受注金額（K3） | 売上金額 ÷ 受注件数 |
| 前年同月比（K4） | 当月の売上金額 ÷ 前年同月の売上金額（比率。1.0 なら前年と同じ） |

!!! handson "ハンズオン：月別の指標のテーブルを作る"
    1. 新しいノートブック `monthly_kpi` を作る（接続先は **Serverless**）。セクション4で、このノートブックをジョブにする
    2. 下のコードを1つのセルに貼り付けて実行する
    3. 最後の `display` の結果で、2026年の各月の値を確認する
    4. **Catalog** で `workspace` → `sample_shoji` に `monthly_kpi` のテーブルができていることを確認する

```python
from pyspark.sql import functions as F

SCHEMA = "workspace.sample_shoji"

orders = spark.table(f"{SCHEMA}.orders")
items = spark.table(f"{SCHEMA}.order_items")

# 月ごとの K1（売上金額）と K2（受注件数）
monthly = (
    items
    .join(orders.select("order_no", "order_date"), on="order_no", how="inner")
    .withColumn("month_start", F.trunc("order_date", "month"))   # その月の1日
    .groupBy("month_start")
    .agg(
        F.sum("amount").alias("sales_amount"),
        F.countDistinct("order_no").alias("order_count"),
    )
)

# 前年同月の売上金額：1年後の月に付け替えて、当月と結合する
previous_year = monthly.select(
    F.add_months("month_start", 12).alias("month_start"),
    F.col("sales_amount").alias("prev_year_sales_amount"),
)

monthly_kpi = (
    monthly
    .join(previous_year, on="month_start", how="left")
    .withColumn("sales_month", F.date_format("month_start", "yyyy-MM"))
    .withColumn("avg_order_amount", F.round(F.col("sales_amount") / F.col("order_count"), 0))
    .withColumn("yoy_ratio", F.round(F.col("sales_amount") / F.col("prev_year_sales_amount"), 3))
    .withColumn("updated_at", F.current_timestamp())
    .select(
        "sales_month",
        "sales_amount",
        "order_count",
        "avg_order_amount",
        "prev_year_sales_amount",
        "yoy_ratio",
        "updated_at",
    )
    .orderBy("sales_month")
)

# テーブルに書き出す（毎回すべて置き換える）
monthly_kpi.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(f"{SCHEMA}.monthly_kpi")

display(spark.table(f"{SCHEMA}.monthly_kpi").filter(F.col("sales_month") >= "2026-01"))
```

2026年の結果（updated_at は省略）：

| sales_month | sales_amount | order_count | avg_order_amount | prev_year_sales_amount | yoy_ratio |
|---|---|---|---|---|---|
| 2026-01 | 2134420 | 51 | 41851 | 1257240 | 1.698 |
| 2026-02 | 1710650 | 45 | 38014 | 1117080 | 1.531 |
| 2026-03 | 2284980 | 47 | 48617 | 1942970 | 1.176 |
| 2026-04 | 2178730 | 51 | 42720 | 1618560 | 1.346 |
| 2026-05 | 2388040 | 52 | 45924 | 1485420 | 1.608 |
| 2026-06 | 2134360 | 50 | 42687 | 1558710 | 1.369 |
| 2026-07 | 2589330 | 63 | 41100 | 1434540 | 1.805 |
| 2026-08 | 2086900 | 49 | 42590 | 1227970 | 1.699 |
| 2026-09 | 2658130 | 55 | 48330 | 2069260 | 1.285 |
| 2026-10 | 2228650 | 57 | 39099 | 3010310 | 0.740 |

- 2025年の月は前年のデータがないので、`prev_year_sales_amount` と `yoy_ratio` は空（null）になります
- テーブル全体は 22行（2025-01〜2026-10）、売上金額の合計は 42,582,940、受注件数の合計は 1,000 です

| 書き出しの方法 | 意味 |
|---|---|
| `.write.mode("overwrite").saveAsTable("名前")` | テーブルを、この結果で **置き換える**（毎回作り直す。#15 の CTAS と同じ考え方） |
| `.write.mode("append").saveAsTable("名前")` | テーブルに **追加する**（同じ処理を2回動かすと、行が二重に入る） |
| `option("overwriteSchema", True)` | 列を増やした・型を変えたときも、置き換えられるようにする |

> `append` で書き出す処理は、2回動かすと行が二重になり、冪等になりません（#15）。定期実行する処理では、`overwrite` で作り直すか、Delta Lake の `MERGE INTO` で差分を反映します。

---

## 【14:30-16:00】 セクション4: ジョブでの定期実行と、データ基盤の比較

### 4.1 ジョブとは（14:30-14:40）

**ジョブ** は、ノートブックなどを決まった時刻に自動で実行する仕組みです（Snowflake のタスクに当たります）。1つのジョブに複数の **タスク**（ノートブックなど）を入れ、順番を決めることもできます。

| 項目 | Databricks のジョブ | Snowflake のタスク（#15） |
|---|---|---|
| 動かすもの | ノートブック（Python・SQL）、SQL、パイプラインなど | SQL の文 |
| 順番 | ジョブの中のタスクの依存関係で決める | `AFTER` でつなぐ |
| スケジュール | 画面で **Scheduled** のトリガーを付ける（間隔、または時刻とタイムゾーン） | `SCHEDULE = 'USING CRON …'` |
| 実行の履歴 | ジョブの **Runs**（実行の一覧） | `TASK_HISTORY`、Run History |
| Free Edition の制限 | 同時に動かせるタスクは5つまで | — |

### 4.2 ハンズオン：ノートブックをジョブにして、スケジュールを付ける（14:40-15:20）

!!! handson "ハンズオン：monthly_kpi を毎朝動かすジョブを作る"
    1. 左のサイドバーの **Jobs & Pipelines** を選ぶ
    2. **Create** → **Job** を選ぶ
    3. 上のジョブの名前を `sample_shoji_monthly_kpi` に変える
    4. タスクの種類で **Notebook** を選ぶ（見当たらないときは **Add another task type** から探す）
    5. **Task name** に `monthly_kpi` と入力し、**Path** で 3.5 で作ったノートブック `monthly_kpi` を選ぶ
    6. 計算機（Compute）の欄があれば、**Serverless** を選ぶ
    7. **Save task** を選ぶ
    8. 右上の **Run now** を選び、1回動かす
    9. ジョブの **Runs** のタブで、実行が **Succeeded**（成功）になることを確認する。実行を選ぶと、ノートブックの各セルの結果が見られる
    10. 右側の **Job details** の **Add trigger** を選ぶ
    11. **Trigger type** で **Scheduled** を選ぶ
    12. **Schedule type** で **Advanced** を選び、「毎日 6:00」、タイムゾーンに **Asia/Tokyo** を設定する（**Show Cron Syntax** で cron の形でも確認できる）
    13. **Save** を選ぶ。Job details に、次に動く予定が表示されることを確認する

最新の手順は、公式の [Configure and edit jobs](https://docs.databricks.com/aws/en/jobs/configure-job) と [Run jobs on a schedule](https://docs.databricks.com/aws/en/jobs/scheduled) で確認してください。

!!! warning "確認が終わったら、スケジュールを止める"
    動作を確認したら、Job details のトリガーの設定で、スケジュールを **一時停止（Pause）** するか、トリガーを削除してください。毎日動かし続けると、Free Edition の1日の利用量を少しずつ使います。
    （一時停止の操作の場所は変わることがあります。見つからない場合は、トリガーを削除してください。）

#### ジョブの設計で考えること

| 項目 | 内容 |
|---|---|
| 冪等にする | `overwrite` で作り直す、または MERGE で反映する。`append` は避ける |
| 失敗の通知 | ジョブの設定で、失敗したときにメールを送れる（**Job notifications**） |
| 再実行 | 失敗した実行は、Runs の画面から再実行できる。冪等なら安全 |
| 時刻 | 元のデータの読み込みが終わる時刻から逆算して決める。夏時間のあるタイムゾーンでは、時刻がずれることがある（日本時間にはない） |

### 4.3 3つのデータ基盤の比較（15:20-16:00）

#13〜#16 で使った3つのデータ基盤を比べます。

| 観点 | BigQuery（#13） | Snowflake（#14・#15） | Databricks（#16） |
|---|---|---|---|
| 提供 | Google Cloud のサービス | Snowflake 社（AWS・Azure・Google Cloud の上で動く） | Databricks 社（AWS・Azure・Google Cloud の上で動く） |
| 考え方 | サーバーレスの DWH | 計算と保存を分けた DWH | データレイクハウス（ストレージのファイルを表として扱う） |
| データの入れ物 | プロジェクト → データセット → テーブル | データベース → スキーマ → テーブル | カタログ → スキーマ → テーブル・ボリューム |
| 計算の単位 | 利用者は意識しない（スロット） | ウェアハウス（サイズを選ぶ） | コンピュート（サーバーレス、または自分で構成）、SQL ウェアハウス |
| 料金の考え方（計算） | 主にクエリが読んだデータの量（オンデマンドの場合） | ウェアハウスが動いた時間 × サイズ（クレジット） | 計算機が動いた量（DBU という単位）。自分で構成する場合はクラウドの計算機の費用も |
| 料金の考え方（保存） | 保存しているデータの量 | 保存しているデータの量 | 自分のクラウドのストレージの費用（Free Edition は用意されたストレージ） |
| 主な言語 | SQL（Python も使える） | SQL（Python なども使える） | Python・SQL（ノートブックが中心） |
| 得意なこと | SQL だけで手軽に大量データを集計。Google のサービス（Data Studio など）との連携 | SQL での DWH の運用。権限・コスト管理・データの共有 | 大量のデータの加工、ファイル（JSON・ログ・画像）の処理、機械学習 |
| 定期実行 | スケジュールされたクエリ | タスク | ジョブ |
| 過去のデータ | タイムトラベル | タイムトラベル | Delta Lake の履歴（`VERSION AS OF`） |
| この研修の無料の環境 | サンドボックス（テーブルは60日で消える） | トライアル（30日 または 無料分まで） | Free Edition（商用利用不可） |

#### 使い分けの考え方

| 状況 | 向いているもの |
|---|---|
| Google Workspace・Google Cloud を使っていて、SQL で集計したい | BigQuery |
| 部署ごとに費用と権限を分け、SQL で DWH を運用したい。ほかの会社とデータを共有したい | Snowflake |
| Python でのデータの加工や機械学習が多い。CSV・JSON などのファイルをそのまま大量に扱う | Databricks |

> 実務では、会社がすでに使っているクラウドや、担当者の得意な言語で決まることが多く、2つ以上を組み合わせることもあります。どれを使う場合も、**レイヤーを分ける（RAW → MART）、冪等な処理にする、件数と合計を突き合わせる** という考え方は同じです。

---

## 【16:00-18:00】 課題

### 課題1: 商品分類別・月別の売上を集計し、テーブルに保存するノートブックを作る（70分）

新しいノートブック `monthly_category_sales` を作り、次の処理を **PySpark** で書いてください。

1. `orders`・`order_items`・`products` を読み込む
2. 商品分類（category）別・月（`yyyy-MM` の形の `sales_month`）別に、受注件数（受注番号の重複を除いた数）・数量・売上金額を集計する
3. 各月の中での **構成比**（その分類の売上金額 ÷ その月の全分類の売上金額。小数第3位まで）を計算する
4. `workspace.sample_shoji.monthly_category_sales` に、毎回置き換える形で保存する
5. 保存したテーブルを SQL のセル（`%sql`）で読み、2026-10 の行を売上金額の大きい順に表示する。また、テーブル全体の行数と売上金額の合計を確認する

<details markdown>
<summary>解答例</summary>

```python
from pyspark.sql import functions as F
from pyspark.sql.window import Window

SCHEMA = "workspace.sample_shoji"

# 1. 読み込み
orders = spark.table(f"{SCHEMA}.orders")
items = spark.table(f"{SCHEMA}.order_items")
products = spark.table(f"{SCHEMA}.products")

# 2. 分類別・月別の集計
monthly_category = (
    items
    .join(orders.select("order_no", "order_date"), on="order_no", how="inner")
    .join(products.select("product_code", "category"), on="product_code", how="inner")
    .withColumn("sales_month", F.date_format("order_date", "yyyy-MM"))
    .groupBy("sales_month", "category")
    .agg(
        F.countDistinct("order_no").alias("order_count"),
        F.sum("quantity").alias("quantity"),
        F.sum("amount").alias("sales_amount"),
    )
)

# 3. 月の中での構成比（ウィンドウ関数：同じ月の行どうしで合計する）
month_window = Window.partitionBy("sales_month")

result = (
    monthly_category
    .withColumn("month_total", F.sum("sales_amount").over(month_window))
    .withColumn("share", F.round(F.col("sales_amount") / F.col("month_total"), 3))
    .withColumn("updated_at", F.current_timestamp())
    .select("sales_month", "category", "order_count", "quantity", "sales_amount", "share", "updated_at")
    .orderBy("sales_month", F.col("sales_amount").desc())
)

# 4. 保存（毎回置き換える）
result.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(f"{SCHEMA}.monthly_category_sales")
```

```sql
%sql
-- 5. 確認
SELECT sales_month, category, order_count, quantity, sales_amount, share
FROM workspace.sample_shoji.monthly_category_sales
WHERE sales_month = '2026-10'
ORDER BY sales_amount DESC;
```

| sales_month | category | order_count | quantity | sales_amount | share |
|---|---|---|---|---|---|
| 2026-10 | 家具 | 16 | 51 | 511480 | 0.230 |
| 2026-10 | 紙製品 | 29 | 946 | 500140 | 0.224 |
| 2026-10 | OA用品 | 23 | 143 | 470100 | 0.211 |
| 2026-10 | 筆記具 | 24 | 737 | 315820 | 0.142 |
| 2026-10 | 事務用品 | 26 | 504 | 290620 | 0.130 |
| 2026-10 | ファイル | 15 | 409 | 140490 | 0.063 |

```sql
%sql
SELECT COUNT(*) AS row_count, SUM(sales_amount) AS total_amount
FROM workspace.sample_shoji.monthly_category_sales;
-- row_count 132（22か月 × 6分類）、total_amount 42582940
```

**確認ポイント**

- [ ] 行数が 132、売上金額の合計が 42,582,940（元の明細の合計と一致）
- [ ] 2026-10 の構成比の合計がほぼ 1（四捨五入のため、ちょうど 1 にならないことがある）
- [ ] もう一度実行しても、行数が 132 のまま（`overwrite` なので二重にならない）
- [ ] #15 の Snowflake の MONTHLY_CATEGORY_SALES（追加データを入れる前）と、2026-10 の値が同じ

**考え方のポイント**：構成比の分母（その月の合計）は、`groupBy` でもう一度集計して結合しても求められますが、**ウィンドウ関数**（#13）の `F.sum(…).over(Window.partitionBy("sales_month"))` を使うと、行をまとめずに「同じ月の合計」を各行に付けられます。

</details>

### 課題2: 3つのデータ基盤の比較表を仕上げる（30分）

4.3 の比較表をもとに、サンプル商事の次の3つの場面について、**どのデータ基盤を使うか** と、その理由を表にまとめてください。

1. 営業部が、Data Studio で毎朝の売上を見たい。社内は Google Workspace を使っている
2. 情報システム部が、部署ごとに使った費用を分けて管理しながら、全社の売上の DWH を運用したい。仕入先とも在庫のデータを共有したい
3. 将来、Web の注文画面のアクセスのログ（JSON、毎日数百万行）と売上を組み合わせて、Python で売れ行きの予測を作りたい

<details markdown>
<summary>解答例</summary>

| 場面 | 選ぶもの | 理由 | 気をつけること |
|---|---|---|---|
| 1. Data Studio で毎朝の売上 | BigQuery | Google のサービスどうしでつなぎやすい。SQL のスケジュールされたクエリで毎朝の集計を作れる | 読んだデータの量で費用がかかるので、Data Studio からは集計済みの小さなテーブル・ビューを読ませる |
| 2. 費用を分けた DWH の運用と共有 | Snowflake | 部署ごとにウェアハウスを分ければ、使った費用が分かれる。ロール・リソースモニターで権限と費用を管理できる。データの共有でコピーせずに渡せる | 共有の相手も Snowflake のアカウントが必要。ウェアハウスの自動停止を短くする |
| 3. ログと売上で予測 | Databricks | JSON のファイルをボリュームに置いたまま、PySpark で大量に加工できる。同じノートブックで Python の機械学習まで行える | 計算機の使用量（DBU）で費用がかかる。ログの加工は Delta Lake のテーブルにして、MERGE で差分を反映する |

**まとめの書き方の例**：「SQL で集計して BI で見る」中心なら BigQuery か Snowflake、「Python での加工や機械学習」が中心なら Databricks。どれを選んでも、RAW → MART のレイヤー、冪等な処理、件数と合計の突き合わせは共通。

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. この回で作ったもの（スキーマ、ボリューム、テーブル、ノートブック、ジョブ）の一覧と、それぞれの役割
2. 同じ集計（例：担当者別の2026年の売上）を、SQL と PySpark の両方で書き、書き方の違いを比べる
3. ジョブのスケジュールを止めたことの確認（止めた方法を書く）

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| データの取り込みの作成 | ファイルをボリューム（実務ではクラウドのストレージ）に置き、`read_files` や `spark.read` で読み込んで Delta Lake のテーブルにする |
| データの加工の作成 | ノートブックで、SQL と PySpark を使い分けて変換処理を書く。結合・集計・ウィンドウ関数 |
| 定期実行の設定 | ノートブックをジョブにして、スケジュールのトリガーを付ける。失敗の通知を設定する |
| 運用保守 | ジョブの Runs で失敗を調べ、セルごとの結果から原因を探す。冪等な処理なら再実行する |
| データの調査 | `DESCRIBE HISTORY` でテーブルがいつ変わったかを調べ、`VERSION AS OF` で過去の状態と比べる |
| 基盤の選定・説明 | BigQuery・Snowflake・Databricks の違い（構成・料金の考え方・得意なこと）を、お客様や社内に説明する |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- Databricks（Unity Catalog のボリューム・Delta Lake）での CSV データの取り込みとテーブル作成（研修）
- Databricks のノートブックでの PySpark（DataFrame の結合・集計・ウィンドウ関数）と SQL による売上データの加工（研修）
- Databricks のジョブによるノートブックの定期実行の設定（研修）
- BigQuery・Snowflake・Databricks の構成・料金の考え方・用途の比較（研修）

---

## 今回のまとめ

### 学習した内容

#### Databricks の仕組み
- データレイクハウス：ストレージのファイルを、Delta Lake で表として扱う
- ワークスペース、ノートブック、カタログ（`カタログ.スキーマ.テーブル`）、ボリューム、コンピュート（サーバーレス）、ジョブ
- Free Edition の条件：無料、商用利用不可、サーバーレスだけ、利用量の上限、長く使わないと削除されることがある

#### データの取り込みと SQL
- **New** → **Add or upload data** → **Upload files to a volume** でボリュームにファイルを置く
- Catalog Explorer の **Create table** で、画面からテーブルを作る
- `read_files` と `CAST` で、SQL からテーブルを作る
- `DESCRIBE HISTORY`、`VERSION AS OF`、`RESTORE TABLE`

#### PySpark
- `spark.table`・`spark.read`、`printSchema`・`display`・`count`
- `filter`・`select`・`withColumn`・`join`・`groupBy` + `agg`・`orderBy`、ウィンドウ関数（`Window.partitionBy`）
- `write.mode("overwrite").saveAsTable`（`append` は冪等でない）
- 遅延評価：結果が必要になったときに計算される

#### ジョブと比較
- **Jobs & Pipelines** → **Create** → **Job**、Notebook のタスク、**Add trigger** → **Scheduled**
- 3つのデータ基盤の構成・料金の考え方・得意なこと

### 重要なポイント

1. **Databricks はファイルと表を同じ場所で扱える** — CSV・JSON はボリュームに、加工した結果は Delta Lake のテーブルに
2. **型は CAST で決める** — 推測に任せると、ファイルが変わったときに型が変わる
3. **PySpark と SQL は同じことができる** — 書きやすいほうを選び、混ぜて使ってよい
4. **書き出しは overwrite か MERGE で、冪等に** — `append` を定期実行すると二重になる
5. **ジョブのスケジュールは、確認したら止める** — Free Edition の利用量を使い続ける

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| `%sql` を書いたのに Python のエラーになる | `%sql` はセルの **1行目** に書く。前に空行やコメントがあると効かない |
| `Path does not exist` のエラー | ボリュームのパスの打ち間違い。`/Volumes/workspace/sample_shoji/raw_files/` を **Catalog** でファイルを選んでコピーする |
| テーブルやスキーマが見つからない | カタログの名前が `workspace` でない、またはスキーマ名の打ち間違い。**Catalog** で名前を確認する |
| `filter` の条件で `and` を使ったらエラー | DataFrame の条件は `&`・`|` を使い、条件ごとに `( )` で囲む |
| 途中の行は動いたのに、最後の `display` でエラー | 遅延評価のため。エラーの原因は前の行にあることが多い。途中で `display` して確かめる |
| 結合したら同じ名前の列が2つできた | キー以外の同じ名前の列が両方にある。結合の前に `select` で列を絞る |
| ジョブを2回動かしたら、テーブルの行が2倍になった | `append` で書き出している。`overwrite` にするか MERGE にする |
| 計算機が使えなくなった | Free Edition の1日の利用量の上限を超えた。翌日まで待つ。大きな処理を繰り返さない |

### 次回の予告

次回（#17）からは、BI ツールの章です。

- データ可視化の基本（目的に合ったグラフの選び方、見やすいグラフの作り方）
- Power BI の構成（データの取り込みと整形、データモデル、メジャー、レポート）
- 営業部長向けの売上レポートの指標（売上金額・受注件数・平均受注金額・前年同月比・商品分類別構成比・顧客別上位10）を設計する

#13〜#16 で作った分析用のテーブル（スタースキーマや月別の指標）が、BI ツールのデータの元になります。
