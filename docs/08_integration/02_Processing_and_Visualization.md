# 総合演習②：データの加工と可視化

> **#22** ／ 講義6時間 + 課題2時間
> 前提知識: [総合演習①：設計とデータの収集](01_Design_and_Collection.md)（#21）

!!! env "使用する環境（確認日：2026-12-09）"
    - 加工：**BigQuery サンドボックス**（[公式の説明](https://docs.cloud.google.com/bigquery/docs/sandbox)）または **Snowflake トライアル**（[無料トライアル](https://signup.snowflake.com/)）のどちらか
    - 可視化：**Data Studio（旧 Looker Studio）**（[Data Studio](https://datastudio.google.com/)）または **Tableau Public**（[Tableau Public](https://public.tableau.com/)）のどちらか
    - 突き合わせ：`sqlite3`（Mac は最初から入っている）または #12 で入れた DB Browser for SQLite
    - 条件と注意は #21 の冒頭を参照してください。特に、BigQuery サンドボックスではデータを書き換える SQL（INSERT・UPDATE・DELETE・MERGE）が使えないこと、Snowflake トライアルの残りの日数に注意します
    - 組み合わせの目安：BigQuery → Data Studio（直接つなぐ）、BigQuery または Snowflake → Tableau Public（集計結果を CSV に書き出してつなぐ）。Snowflake → Data Studio は、CSV をファイルのアップロードでつなぎます
    - Data Studio から BigQuery に直接つなぐには、公式の説明では請求先アカウント（課金の設定）のあるプロジェクトが必要とされています。サンドボックスのプロジェクトでつながらない場合は、3.2 の「つながらない場合」の方法（クエリの結果を Google スプレッドシートに保存する、または CSV をアップロードする）を使います

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | 🖐 データの読み込み（テーブル定義、商品マスタ、収集した CSV） | セクション1 |
| **10:30-12:00** | 🖐 SQL での変換（重複の除去・MERGE）と、集計用のビュー | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | 🖐 ダッシュボードの作成（Data Studio または Tableau Public） | セクション3 |
| **14:30-16:00** | 🖐 元のデータとの数値の突き合わせ、重複して読み込んだときのテスト | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- 収集した CSV を、テーブル定義を決めてデータ基盤に読み込める
- 同じ明細を何度読み込んでも数値が二重にならない変換（作り直し、または MERGE）を書ける
- 営業部長の指標（K1〜K6）を計算する集計用のビューを作れる
- ダッシュボードを作り、元のデータとの数値の突き合わせで正しさを確かめられる
- テストの結果を、期待値・実際の値・判定の形で記録できる

---

## 【9:00-10:30】 セクション1: データの読み込み

### 1.1 今回の流れと、どちらの手順を使うか（9:00-9:10）

#21 で決めたテーブルの設計（#21 の 2.4）のとおりに作ります。

```mermaid
flowchart LR
  F["売上明細_*.csv<br>（#21 の出力）"] -->|"1.2 / 1.3"| RAW["生データ"]
  P["products.csv"] -->|"1.2 / 1.3"| PRD["商品マスタ"]
  RAW -->|"2.2 / 2.3<br>重複の除去"| DET["明細"]
  DET -->|"2.4"| V["集計用のビュー"]
  PRD -->|"2.4"| V
  V -->|"3.x"| DB["ダッシュボード"]
  V -->|"4.x"| T["突き合わせ"]
```

| 選んだデータ基盤 | 読む所 |
|---|---|
| BigQuery | 1.2 → 2.1 → 2.2 → 2.4（BigQuery 版） |
| Snowflake | 1.3 → 2.1 → 2.3 → 2.4（Snowflake 版） |

始める前に、#21 の課題1（T-07）で、2025年1月〜2026年10月のすべての月の CSV がそろっていることを確かめてください。`sample_shoji_weekly` フォルダーの `processed.csv` に、22か月すべての行があれば大丈夫です。

### 1.2 BigQuery：テーブルを作り、CSV を読み込む（9:10-9:50）

#### テーブルを作る

BigQuery の **SQL ワークスペース**（#13 で SQL を実行した画面）で、次の SQL を実行します。データセット `sample_shoji` は #13 で作ったものを使います。まだない場合は、最初の文で作られます。

```sql
-- データセット（#13 で作ったもの。なければ #13 と同じ東京リージョンに作る）
CREATE SCHEMA IF NOT EXISTS sample_shoji
  OPTIONS (location = 'asia-northeast1');

-- 生データ：UiPath が出力した CSV を、そのまま追記していくテーブル
CREATE TABLE IF NOT EXISTS sample_shoji.raw_sales_detail (
  order_no      STRING,    -- 受注番号
  line_no       INT64,     -- 行番号
  order_date    DATE,      -- 受注日
  customer_code STRING,    -- 顧客コード
  customer_name STRING,    -- 顧客名
  product_code  STRING,    -- 商品コード
  product_name  STRING,    -- 商品名
  quantity      INT64,     -- 数量
  amount        INT64,     -- 金額
  target_month  STRING,    -- 取得の対象にした月（UiPath が追加）
  collected_at  DATETIME   -- 取得を始めた日時（UiPath が追加）
);

-- 商品マスタ：商品分類を引くために使う
CREATE TABLE IF NOT EXISTS sample_shoji.products (
  product_code STRING,     -- 商品コード
  product_name STRING,     -- 商品名
  category     STRING,     -- 商品分類
  unit_price   INT64       -- 単価
);
```

- `CREATE TABLE IF NOT EXISTS` は、同じ名前のテーブルがすでにあれば何もしません。#13 で `sample_shoji.products` を同じ列で作ってあるので、そのまま使えます（下の「商品マスタを読み込む」は、#13 のテーブルがない人だけ行います）
- #13 のテーブル（`orders`・`order_items`）とビュー（`v_order_details` など）は、サンプルデータの CSV をそのまま読み込んだものです。総合演習では、**ロボットが画面から集めたデータ** を使うので、別のテーブル（`raw_sales_detail`・`sales_detail`）と別の名前のビュー（`mart_…`）を作ります。名前が重ならないので、#13 のものはそのまま残しておいてかまいません。突き合わせ（セクション4）では、#13 のビューの値と比べることもできます
- 生データの列は、#21 で決めた CSV の11列と同じ順番・同じ意味にします
- 金額は `INT64`（整数）にします。金額を小数（`FLOAT64`）にすると、合計したときに端数の誤差が出ることがあります

#### 商品マスタを読み込む（#13 の products がない人だけ）

!!! handson "ハンズオン：商品マスタを読み込む（BigQuery）"
    1. サンプルデータの [products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv) をパソコンに保存する
    2. BigQuery の画面で、左の **エクスプローラ** からプロジェクト → データセット `sample_shoji` を選び、**テーブルを作成**（Create table）を押す
    3. **テーブルの作成元** に **アップロード** を選び、`products.csv` を選ぶ。ファイル形式は **CSV**
    4. **テーブル** に `products` と入力する
    5. **スキーマ** は **テキストとして編集** をオンにして、`product_code:STRING,product_name:STRING,category:STRING,unit_price:INTEGER` を入れる
    6. **詳細オプション** で、**スキップするヘッダー行** を `1`、**書き込み設定** を **テーブルを上書きする** にする
    7. **テーブルを作成** を押し、ジョブが成功したら、`SELECT COUNT(*) FROM sample_shoji.products` が **30** になることを確かめる

> 画面の項目の名前は、表示の言語や更新で変わることがあります。見つからないときは、公式の [データの一括読み込み](https://docs.cloud.google.com/bigquery/docs/batch-loading-data) の「ローカル ファイルから読み込む」の手順で確認してください。

#### 収集した CSV を読み込む

!!! handson "ハンズオン：収集した CSV を生データに追記する（BigQuery）"
    1. データセット `sample_shoji` を選び、**テーブルを作成** を押す
    2. **テーブルの作成元** に **アップロード**、ファイルに `sales_detail_2025-01_….csv` を選ぶ。ファイル形式は **CSV**
    3. **テーブル** に `raw_sales_detail` と入力する
    4. **スキーマ** は **テキストとして編集** をオンにして、下のスキーマの文字列を入れる
    5. **詳細オプション** で、**スキップするヘッダー行** を `1`、**書き込み設定** を **テーブルに追加する**（Append to table）にする
    6. **テーブルを作成** を押す。ジョブが成功したことを確かめる
    7. 2〜6 を、`sample_shoji_weekly` フォルダーのすべての `売上明細_*.csv` について繰り返す（#21 で取り直した月は、ファイルが2つ以上あります。すべて読み込んでかまいません。`processed.csv` は読み込まない）

スキーマの文字列（1行で入れる）：

```text
order_no:STRING,line_no:INTEGER,order_date:DATE,customer_code:STRING,customer_name:STRING,product_code:STRING,product_name:STRING,quantity:INTEGER,amount:INTEGER,target_month:STRING,collected_at:DATETIME
```

> **書き込み設定を必ず確かめる**：**テーブルを上書きする** を選ぶと、それまでに読み込んだ月が消えます。生データは「追記するだけ」と決めたので、毎回 **テーブルに追加する** を選びます。

> **ファイルが多いとき（Mac）**：BigQuery の画面からは、1回に1つのファイルしか読み込めません。初回のように22か月分を読み込むときは、ターミナルで1つのファイルにまとめてから読み込むこともできます（列名の行は最初の1つだけ残します）。
>
> ```bash
> cd ~/Documents/sample_shoji_weekly
> { head -n 1 "$(ls 売上明細_*.csv | head -n 1)"; awk 'FNR > 1' 売上明細_*.csv; } > all_sales_detail.csv
> ```
>
> `awk 'FNR > 1'` は、各ファイルの2行目以降だけを出力します。できた `all_sales_detail.csv` を、上の手順で1回だけ読み込みます。

読み込みが終わったら、件数を確かめます。

```sql
SELECT target_month, COUNT(*) AS row_count, COUNT(DISTINCT collected_at) AS collect_count
FROM sample_shoji.raw_sales_detail
GROUP BY target_month
ORDER BY target_month;
```

#21 の課題1のテスト（T-01〜T-08）を1回ずつ行い、できたファイルをすべて読み込んだ場合、22か月が表示され、2025-10・2026-09 の collect_count が 2、2026-10 が 3 になります。生データの合計は **3,314行**（2,685行 ＋ T-03 で取り直した3か月の 473行 ＋ T-08 で取り直した 2026-10 の 156行）です。

### 1.3 Snowflake：ステージ、テーブル、COPY INTO（9:50-10:30）

#### データベース・スキーマ・テーブルを作る

Snowsight の **ワークシート** で、#14 と同じロールを使って、次の SQL を実行します。

```sql
-- ウェアハウス（#14 で作ったもの。なければ作る。1分使わなければ止まる）
CREATE WAREHOUSE IF NOT EXISTS TRAINING_WH
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;
USE WAREHOUSE TRAINING_WH;

-- データベースとスキーマ
CREATE DATABASE IF NOT EXISTS SAMPLE_SHOJI;
-- 総合演習用のスキーマ（#14・#15 の RAW・MART とは分ける）
CREATE SCHEMA IF NOT EXISTS SAMPLE_SHOJI.WEEKLY;

-- CSV のファイル形式（1行目は列名なので飛ばす。値が " で囲まれていてもよい）
CREATE FILE FORMAT IF NOT EXISTS SAMPLE_SHOJI.WEEKLY.CSV_HEADER
  TYPE = CSV
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  ENCODING = 'UTF8'
  EMPTY_FIELD_AS_NULL = TRUE;

-- ファイルを置くステージ（内部ステージ）
CREATE STAGE IF NOT EXISTS SAMPLE_SHOJI.WEEKLY.SALES_STAGE
  FILE_FORMAT = SAMPLE_SHOJI.WEEKLY.CSV_HEADER;

-- 生データ：CSV の11列 ＋ 読み込んだファイル名 ＋ 読み込んだ日時
CREATE TABLE IF NOT EXISTS SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW (
  ORDER_NO      VARCHAR(20),     -- 受注番号
  LINE_NO       NUMBER(5,0),     -- 行番号
  ORDER_DATE    DATE,            -- 受注日
  CUSTOMER_CODE VARCHAR(10),     -- 顧客コード
  CUSTOMER_NAME VARCHAR(100),    -- 顧客名
  PRODUCT_CODE  VARCHAR(10),     -- 商品コード
  PRODUCT_NAME  VARCHAR(100),    -- 商品名
  QUANTITY      NUMBER(10,0),    -- 数量
  AMOUNT        NUMBER(12,0),    -- 金額
  TARGET_MONTH  VARCHAR(7),      -- 取得の対象にした月
  COLLECTED_AT  TIMESTAMP_NTZ,   -- 取得を始めた日時
  SOURCE_FILE   VARCHAR(300),    -- 読み込んだファイル名（ステージ上のパス）
  LOADED_AT     TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP()  -- 読み込んだ日時
);

-- 商品マスタ
CREATE TABLE IF NOT EXISTS SAMPLE_SHOJI.WEEKLY.PRODUCTS (
  PRODUCT_CODE VARCHAR(10),
  PRODUCT_NAME VARCHAR(100),
  CATEGORY     VARCHAR(20),
  UNIT_PRICE   NUMBER(10,0)
);
```

- #14・#15 で作った `RAW`・`MART` のテーブル（`MART.FACT_SALES` など）には、#15 の追加データが入っています。総合演習のデータと混ざらないように、新しいスキーマ `WEEKLY` に作ります。ウェアハウス `TRAINING_WH` は #14 のものを使います
- 生データには、BigQuery 版にはない **SOURCE_FILE**（どのファイルから読み込んだか）と **LOADED_AT**（いつ読み込んだか）を持たせます。Snowflake の COPY INTO では、読み込むファイルの名前を `METADATA$FILENAME` で取り出せるからです
- `LOADED_AT` は `DEFAULT CURRENT_TIMESTAMP()` で、読み込んだときの日時が自動で入ります

#### ファイルをステージに置く

!!! handson "ハンズオン：CSV をステージにアップロードする（Snowflake）"
    1. Snowsight の左のメニューから **Ingestion**（取り込み）→ **Add Data**（データの追加）を開き、**Load files into a Stage**（ステージにファイルを読み込む）を選ぶ
    2. `sample_shoji_weekly` フォルダーの `売上明細_*.csv` をすべて選ぶ（複数のファイルを一度に選べる。`processed.csv` は選ばない）
    3. データベース `SAMPLE_SHOJI`、スキーマ `WEEKLY`、ステージ `SALES_STAGE` を選び、パスに `sales` と入力して **Upload** を押す
    4. 同じ手順で、[products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv) をパス `master` にアップロードする
    5. ワークシートで `LIST @SAMPLE_SHOJI.WEEKLY.SALES_STAGE;` を実行し、`sales/売上明細_…csv` と `master/products.csv` が並んでいることを確かめる

> メニューの名前と場所は、Snowsight の更新で変わることがあります。最新の手順は公式の [Snowsight でステージにファイルを置く](https://docs.snowflake.com/en/user-guide/data-load-local-file-system-stage-ui) を確認してください。

#### COPY INTO で読み込む

```sql
USE WAREHOUSE TRAINING_WH;

-- 商品マスタ（すでに30件入っている場合は実行しない）
COPY INTO SAMPLE_SHOJI.WEEKLY.PRODUCTS
  FROM @SAMPLE_SHOJI.WEEKLY.SALES_STAGE/master/products.csv
  FILE_FORMAT = (FORMAT_NAME = 'SAMPLE_SHOJI.WEEKLY.CSV_HEADER');

-- 収集した明細（ステージの sales/ の下の 売上明細_*.csv をすべて）
COPY INTO SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW
  (ORDER_NO, LINE_NO, ORDER_DATE, CUSTOMER_CODE, CUSTOMER_NAME,
   PRODUCT_CODE, PRODUCT_NAME, QUANTITY, AMOUNT, TARGET_MONTH, COLLECTED_AT, SOURCE_FILE)
FROM (
  SELECT $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, METADATA$FILENAME
  FROM @SAMPLE_SHOJI.WEEKLY.SALES_STAGE/sales/
)
PATTERN = '.*売上明細_.*[.]csv'
FILE_FORMAT = (FORMAT_NAME = 'SAMPLE_SHOJI.WEEKLY.CSV_HEADER');
```

| 書き方 | 意味 |
|---|---|
| `$1`〜`$11` | CSV の1列目〜11列目。列の **順番** で対応させるので、#21 で列の順番を決めたことが効いてくる |
| `METADATA$FILENAME` | 読み込んでいるファイルの、ステージ上のパス（例：`sales/売上明細_2026-10_20261207_080512.csv`） |
| `PATTERN` | 読み込むファイルの名前の条件（正規表現）。`products.csv` などを間違って読み込まない |
| 列の一覧に `LOADED_AT` がない | 書いていない列には、既定値（`CURRENT_TIMESTAMP()`）が入る |

結果の一覧に、ファイルごとの `status`（`LOADED`）と `rows_loaded` が表示されます。

> **同じ COPY INTO をもう一度実行するとどうなるか**：Snowflake は、どのファイルをどのテーブルに読み込んだかを一定期間覚えていて、**読み込み済みのファイルは自動で飛ばします**（結果に「Copy executed with 0 files processed.」と出ます）。毎週、新しいファイルをステージに置いて同じ COPY INTO を実行すれば、新しいファイルだけが読み込まれます。これが、重複への1つ目の守りです。ただし、名前を変えて同じ中身のファイルを置いた場合や、`FORCE = TRUE` を付けた場合は、もう一度読み込まれます。そのため、2つ目の守りとして変換（2.3）でも重複を除きます。

読み込みの結果を確かめます。

```sql
SELECT TARGET_MONTH, COUNT(*) AS ROW_COUNT, COUNT(DISTINCT COLLECTED_AT) AS COLLECT_COUNT
FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW
GROUP BY TARGET_MONTH
ORDER BY TARGET_MONTH;
```

1.2 と同じく、#21 の課題1のテスト（T-01〜T-08）を1回ずつ行った場合、生データの合計は **3,314行** で、2025-10・2026-09 の COLLECT_COUNT が 2、2026-10 が 3 になります。

公式の参考：[COPY INTO（テーブルへの読み込み）](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table)

---

## 【10:30-12:00】 セクション2: SQL での変換と、集計用のビュー

### 2.1 重複をどう除くか（10:30-10:45）

生データには、同じ明細が何度も入っています。原因は2つあります。

| 原因 | 例 |
|---|---|
| 同じ月を何度も取得する（設計どおり） | 当月は毎週取得するので、10月1日の明細は、10月の毎週の取得に含まれる |
| 同じファイルを2回読み込む（作業の誤り） | BigQuery で、同じファイルを2回 **テーブルに追加する** で読み込んだ |

明細を一意に決める列（**キー**）は、**受注番号＋行番号** です。キーが同じ行が複数あれば、そのうち1行だけを残します。残す行の決め方と、変換の方法を決めます。

| 決めること | 決めた内容 | 理由 |
|---|---|---|
| どの取得を使うか | 月ごとに、**一番新しい取得**（collected_at が最大）の行だけを使う | 新しい取得のほうが新しい状態。前の週にあって今週の取得にない明細（取り消された受注）も、自然に消える |
| 同じ取得の中で重複したら | どれか1行を残す（中身は同じ） | 同じファイルを2回読み込んだ場合 |
| 変換の方法（BigQuery） | 生データから **毎回作り直す**（CREATE OR REPLACE TABLE … AS SELECT） | サンドボックスでは MERGE が使えない。データ量が小さいので、作り直しても速い |
| 変換の方法（Snowflake） | **MERGE** で、新しい行は追加、変わった行は更新する。そのあと、最新の取得にない行を削除する | データが増えても、変わった所だけを反映できる（#15） |

```mermaid
flowchart LR
  subgraph S1["生データ（2026-10 の例）"]
    A1["12/07 取得<br>156行"]
    A2["12/14 取得<br>156行"]
    A3["12/14 取得<br>（2回目の読み込み）<br>156行"]
  end
  A1 -.->|"古い取得なので使わない"| X["除外"]
  A2 -->|"最新の取得"| B["受注番号＋行番号で<br>1行にする"]
  A3 -->|"最新の取得"| B
  B --> C["明細<br>156行"]
```

> **作り直し と MERGE の違い**：どちらも結果は同じになります。作り直しは「毎回すべてを計算し直す」ので、単純で間違いにくい代わりに、データが大きくなると時間と料金がかかります。MERGE は「変わった所だけ」を反映するので、大きなデータに向いていますが、SQL が複雑になります。

### 2.2 BigQuery 版：重複を除いた明細を作り直す（10:45-11:10）

```sql
CREATE OR REPLACE TABLE sample_shoji.sales_detail AS
WITH latest_run AS (
  -- 月ごとの、一番新しい取得の日時
  SELECT target_month, MAX(collected_at) AS last_collected_at
  FROM sample_shoji.raw_sales_detail
  GROUP BY target_month
),
latest_rows AS (
  -- 一番新しい取得の行だけ
  SELECT r.*
  FROM sample_shoji.raw_sales_detail AS r
  JOIN latest_run AS l
    ON r.target_month = l.target_month
   AND r.collected_at = l.last_collected_at
),
numbered AS (
  -- 受注番号＋行番号ごとに 1, 2, 3 … と番号を付ける
  SELECT
    *,
    ROW_NUMBER() OVER (PARTITION BY order_no, line_no ORDER BY collected_at DESC) AS rn
  FROM latest_rows
)
SELECT
  order_no, line_no, order_date, customer_code, customer_name,
  product_code, product_name, quantity, amount, target_month, collected_at
FROM numbered
WHERE rn = 1;
```

| 部分 | 意味 |
|---|---|
| `CREATE OR REPLACE TABLE … AS SELECT` | SELECT の結果で、テーブルを作り直す（同じ名前のテーブルがあれば置き換える）。データを書き換える SQL（DML）ではなく、テーブルを作る SQL（DDL）なので、サンドボックスでも使える |
| `WITH … AS ( … )` | 途中の結果に名前を付ける（CTE。#13） |
| `latest_run` | 月ごとに、collected_at の最大値を求める |
| `latest_rows` | 生データのうち、`latest_run` と月・日時が一致する行だけを残す |
| `ROW_NUMBER() OVER (PARTITION BY order_no, line_no …)` | 受注番号＋行番号が同じ行のグループの中で、1から番号を付ける（#13 のウィンドウ関数） |
| `WHERE rn = 1` | グループの中の1行目だけを残す |

実行したら、件数を確かめます。

```sql
SELECT COUNT(*) AS row_count, SUM(amount) AS sales_amount
FROM sample_shoji.sales_detail;
```

**期待値：row_count ＝ 2,685、sales_amount ＝ 42,582,940**（サンプルデータの order_items.csv の行数・金額の合計と同じ）

> **毎週の運用**：新しい CSV を **テーブルに追加する** で読み込んだら、このSQL をもう一度実行します。何回実行しても結果は同じです（**べき等**。#8）。
>
> **サンドボックスの期限**：テーブルは作ってから60日で消えます。生データが消えると作り直せないので、`sample_shoji_weekly` フォルダーの CSV は消さずに残しておきます（#23 の運用設計で扱います）。

### 2.3 Snowflake 版：MERGE で明細に反映する（11:10-11:35）

#### 明細のテーブルを作る

```sql
CREATE TABLE IF NOT EXISTS SAMPLE_SHOJI.WEEKLY.SALES_DETAIL (
  ORDER_NO      VARCHAR(20)  NOT NULL,
  LINE_NO       NUMBER(5,0)  NOT NULL,
  ORDER_DATE    DATE,
  CUSTOMER_CODE VARCHAR(10),
  CUSTOMER_NAME VARCHAR(100),
  PRODUCT_CODE  VARCHAR(10),
  PRODUCT_NAME  VARCHAR(100),
  QUANTITY      NUMBER(10,0),
  AMOUNT        NUMBER(12,0),
  TARGET_MONTH  VARCHAR(7),
  COLLECTED_AT  TIMESTAMP_NTZ,
  UPDATED_AT    TIMESTAMP_LTZ,
  CONSTRAINT PK_SALES_DETAIL PRIMARY KEY (ORDER_NO, LINE_NO)
);
```

> **Snowflake の主キーは、重複を止めてくれません。** `PRIMARY KEY` は「この列で一意になるはず」という説明（BI ツールなどが参照する情報）として記録されるだけで、`NOT NULL` 以外の制約は、データを入れるときに確かめられません。重複を防ぐのは、次の MERGE の書き方です。

#### MERGE と、最新の取得にない行の削除

```sql
USE WAREHOUSE TRAINING_WH;

-- ① 最新の取得の行を、明細に反映する
MERGE INTO SAMPLE_SHOJI.WEEKLY.SALES_DETAIL AS t
USING (
  WITH latest_run AS (
    SELECT TARGET_MONTH, MAX(COLLECTED_AT) AS LAST_COLLECTED_AT
    FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW
    GROUP BY TARGET_MONTH
  )
  SELECT r.*
  FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW AS r
  JOIN latest_run AS l
    ON r.TARGET_MONTH = l.TARGET_MONTH
   AND r.COLLECTED_AT = l.LAST_COLLECTED_AT
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY r.ORDER_NO, r.LINE_NO
    ORDER BY r.COLLECTED_AT DESC, r.LOADED_AT DESC
  ) = 1
) AS s
ON t.ORDER_NO = s.ORDER_NO
AND t.LINE_NO = s.LINE_NO
WHEN MATCHED AND s.COLLECTED_AT > t.COLLECTED_AT THEN UPDATE SET
  t.ORDER_DATE    = s.ORDER_DATE,
  t.CUSTOMER_CODE = s.CUSTOMER_CODE,
  t.CUSTOMER_NAME = s.CUSTOMER_NAME,
  t.PRODUCT_CODE  = s.PRODUCT_CODE,
  t.PRODUCT_NAME  = s.PRODUCT_NAME,
  t.QUANTITY      = s.QUANTITY,
  t.AMOUNT        = s.AMOUNT,
  t.TARGET_MONTH  = s.TARGET_MONTH,
  t.COLLECTED_AT  = s.COLLECTED_AT,
  t.UPDATED_AT    = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT (
  ORDER_NO, LINE_NO, ORDER_DATE, CUSTOMER_CODE, CUSTOMER_NAME,
  PRODUCT_CODE, PRODUCT_NAME, QUANTITY, AMOUNT, TARGET_MONTH, COLLECTED_AT, UPDATED_AT
) VALUES (
  s.ORDER_NO, s.LINE_NO, s.ORDER_DATE, s.CUSTOMER_CODE, s.CUSTOMER_NAME,
  s.PRODUCT_CODE, s.PRODUCT_NAME, s.QUANTITY, s.AMOUNT, s.TARGET_MONTH, s.COLLECTED_AT, CURRENT_TIMESTAMP()
);

-- ② 最新の取得に含まれなかった行（取り消された明細）を削除する
DELETE FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL AS t
USING (
  SELECT TARGET_MONTH, MAX(COLLECTED_AT) AS LAST_COLLECTED_AT
  FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_RAW
  GROUP BY TARGET_MONTH
) AS l
WHERE t.TARGET_MONTH = l.TARGET_MONTH
  AND t.COLLECTED_AT < l.LAST_COLLECTED_AT;
```

| 部分 | 意味 |
|---|---|
| `USING ( … ) AS s` | 反映する元のデータ。最新の取得の行を、キーごとに1行にしたもの |
| `QUALIFY ROW_NUMBER() … = 1` | ウィンドウ関数の結果で絞り込む Snowflake の書き方。BigQuery 版の `numbered` と `WHERE rn = 1` と同じ意味 |
| `ON t.ORDER_NO = s.ORDER_NO AND t.LINE_NO = s.LINE_NO` | キーで、明細と元のデータを対応させる |
| `WHEN MATCHED AND s.COLLECTED_AT > t.COLLECTED_AT` | すでにある明細で、元のデータのほうが新しい取得なら更新する。同じ取得なら何もしない（もう一度実行しても変わらない） |
| `WHEN NOT MATCHED` | まだない明細は追加する |
| ② の DELETE | ① のあと、最新の取得にあった明細は COLLECTED_AT が最新になっている。それより古いまま残っている明細は、最新の取得になかった（取り消された）ものなので削除する |

> **USING の中で重複を除くのはなぜか**：元のデータに同じキーの行が2つあると、1つの明細を2回更新しようとして、MERGE がエラーになるか、どちらの値が入るか決まらなくなります。MERGE の元のデータは、**キーごとに1行** にしておくのが決まりです。

実行したら、件数を確かめます。

```sql
SELECT COUNT(*) AS ROW_COUNT, SUM(AMOUNT) AS SALES_AMOUNT
FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL;
```

**期待値：ROW_COUNT ＝ 2,685、SALES_AMOUNT ＝ 42,582,940**。①と②をもう一度実行しても、MERGE の結果は「挿入 0、更新 0」、DELETE は「0行」になります。

公式の参考：[MERGE](https://docs.snowflake.com/en/sql-reference/sql/merge)

### 2.4 集計用のビュー（11:35-12:00）

営業部長の指標（#21 の K1〜K6）を計算するビューを作ります。BI ツールは、このビューだけを見ます。

| ビュー | 粒度 | 指標 |
|---|---|---|
| BI 用の明細 | 明細1行 | 明細 ＋ 売上月 ＋ 商品分類（ダッシュボードで自由に集計するため） |
| 月別 | 月 | K1 売上金額、K2 受注件数、K3 平均受注金額、K4 前年同月比 |
| 商品分類別 | 月 × 商品分類 | K5 構成比 |
| 顧客別上位10 | 月 × 顧客 | K6 |

#### BigQuery 版

```sql
-- BI 用の明細：売上月と商品分類を付ける
CREATE OR REPLACE VIEW sample_shoji.mart_sales_detail AS
SELECT
  s.order_no,
  s.line_no,
  s.order_date,
  DATE_TRUNC(s.order_date, MONTH) AS sales_month,
  s.customer_code,
  s.customer_name,
  s.product_code,
  s.product_name,
  COALESCE(p.category, '（未登録）') AS category,
  s.quantity,
  s.amount
FROM sample_shoji.sales_detail AS s
LEFT JOIN sample_shoji.products AS p
  ON p.product_code = s.product_code;

-- 月別：K1〜K4
CREATE OR REPLACE VIEW sample_shoji.mart_monthly_sales AS
WITH monthly AS (
  SELECT
    DATE_TRUNC(order_date, MONTH) AS sales_month,
    SUM(amount) AS sales_amount,
    COUNT(DISTINCT order_no) AS order_count
  FROM sample_shoji.sales_detail
  GROUP BY sales_month
)
SELECT
  m.sales_month,
  m.sales_amount,
  m.order_count,
  ROUND(SAFE_DIVIDE(m.sales_amount, m.order_count), 0) AS avg_order_amount,
  p.sales_amount AS prev_year_sales_amount,
  ROUND(SAFE_DIVIDE(m.sales_amount, p.sales_amount) * 100, 1) AS yoy_pct
FROM monthly AS m
LEFT JOIN monthly AS p
  ON p.sales_month = DATE_SUB(m.sales_month, INTERVAL 1 YEAR);

-- 商品分類別：K5
CREATE OR REPLACE VIEW sample_shoji.mart_category_monthly AS
WITH by_category AS (
  SELECT sales_month, category, SUM(amount) AS sales_amount
  FROM sample_shoji.mart_sales_detail
  GROUP BY sales_month, category
)
SELECT
  sales_month,
  category,
  sales_amount,
  ROUND(sales_amount * 100 / SUM(sales_amount) OVER (PARTITION BY sales_month), 1) AS share_pct
FROM by_category;

-- 顧客別上位10：K6
CREATE OR REPLACE VIEW sample_shoji.mart_customer_top10 AS
WITH by_customer AS (
  SELECT
    sales_month,
    customer_code,
    customer_name,
    SUM(amount) AS sales_amount,
    COUNT(DISTINCT order_no) AS order_count
  FROM sample_shoji.mart_sales_detail
  GROUP BY sales_month, customer_code, customer_name
),
ranked AS (
  SELECT
    *,
    RANK() OVER (PARTITION BY sales_month ORDER BY sales_amount DESC) AS sales_rank
  FROM by_customer
)
SELECT sales_month, sales_rank, customer_code, customer_name, sales_amount, order_count
FROM ranked
WHERE sales_rank <= 10;
```

#### Snowflake 版

```sql
USE WAREHOUSE TRAINING_WH;

-- BI 用の明細
CREATE OR REPLACE VIEW SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_BI AS
SELECT
  s.ORDER_NO,
  s.LINE_NO,
  s.ORDER_DATE,
  DATE_TRUNC('MONTH', s.ORDER_DATE) AS SALES_MONTH,
  s.CUSTOMER_CODE,
  s.CUSTOMER_NAME,
  s.PRODUCT_CODE,
  s.PRODUCT_NAME,
  COALESCE(p.CATEGORY, '（未登録）') AS CATEGORY,
  s.QUANTITY,
  s.AMOUNT
FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL AS s
LEFT JOIN SAMPLE_SHOJI.WEEKLY.PRODUCTS AS p
  ON p.PRODUCT_CODE = s.PRODUCT_CODE;

-- 月別：K1〜K4
CREATE OR REPLACE VIEW SAMPLE_SHOJI.WEEKLY.MONTHLY_SALES AS
WITH monthly AS (
  SELECT
    DATE_TRUNC('MONTH', ORDER_DATE) AS SALES_MONTH,
    SUM(AMOUNT) AS SALES_AMOUNT,
    COUNT(DISTINCT ORDER_NO) AS ORDER_COUNT
  FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL
  GROUP BY SALES_MONTH
)
SELECT
  m.SALES_MONTH,
  m.SALES_AMOUNT,
  m.ORDER_COUNT,
  ROUND(m.SALES_AMOUNT / NULLIF(m.ORDER_COUNT, 0), 0) AS AVG_ORDER_AMOUNT,
  p.SALES_AMOUNT AS PREV_YEAR_SALES_AMOUNT,
  ROUND(m.SALES_AMOUNT / NULLIF(p.SALES_AMOUNT, 0) * 100, 1) AS YOY_PCT
FROM monthly AS m
LEFT JOIN monthly AS p
  ON p.SALES_MONTH = DATEADD(YEAR, -1, m.SALES_MONTH);

-- 商品分類別：K5
CREATE OR REPLACE VIEW SAMPLE_SHOJI.WEEKLY.CATEGORY_MONTHLY AS
WITH by_category AS (
  SELECT SALES_MONTH, CATEGORY, SUM(AMOUNT) AS SALES_AMOUNT
  FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_BI
  GROUP BY SALES_MONTH, CATEGORY
)
SELECT
  SALES_MONTH,
  CATEGORY,
  SALES_AMOUNT,
  ROUND(SALES_AMOUNT * 100 / SUM(SALES_AMOUNT) OVER (PARTITION BY SALES_MONTH), 1) AS SHARE_PCT
FROM by_category;

-- 顧客別上位10：K6
CREATE OR REPLACE VIEW SAMPLE_SHOJI.WEEKLY.CUSTOMER_TOP10 AS
WITH by_customer AS (
  SELECT
    SALES_MONTH,
    CUSTOMER_CODE,
    CUSTOMER_NAME,
    SUM(AMOUNT) AS SALES_AMOUNT,
    COUNT(DISTINCT ORDER_NO) AS ORDER_COUNT
  FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_BI
  GROUP BY SALES_MONTH, CUSTOMER_CODE, CUSTOMER_NAME
)
SELECT
  SALES_MONTH,
  RANK() OVER (PARTITION BY SALES_MONTH ORDER BY SALES_AMOUNT DESC) AS SALES_RANK,
  CUSTOMER_CODE,
  CUSTOMER_NAME,
  SALES_AMOUNT,
  ORDER_COUNT
FROM by_customer
QUALIFY SALES_RANK <= 10;
```

2つの版の違い：

| 内容 | BigQuery | Snowflake |
|---|---|---|
| 月の初日にそろえる | `DATE_TRUNC(order_date, MONTH)` | `DATE_TRUNC('MONTH', ORDER_DATE)` |
| 1年前の月 | `DATE_SUB(月, INTERVAL 1 YEAR)` | `DATEADD(YEAR, -1, 月)` |
| 0 で割るのを避ける | `SAFE_DIVIDE(a, b)`（b が 0 なら NULL） | `a / NULLIF(b, 0)`（b が 0 なら NULL） |
| ウィンドウ関数の結果での絞り込み | サブクエリ（CTE）にして WHERE | `QUALIFY` |

> **前年同月がない月**：2025年の月は前年（2024年）のデータがないので、`LEFT JOIN` で前年の値が NULL になり、前年同月比も NULL になります。`JOIN`（内部結合）にすると、2025年の月そのものが消えてしまいます。
>
> **受注件数は合計できない**：月別の受注件数は `COUNT(DISTINCT order_no)` です。顧客別の受注件数を足しても、月の受注件数にはなりません（1つの受注は1つの顧客なので今回は一致しますが、商品分類別の受注件数を足すと、複数の分類を含む受注が二重に数えられます）。BI ツールで「受注件数の合計」を作るときに間違いやすい所です。

ビューを作ったら、2026年10月の値を見ます（BigQuery の例。Snowflake は名前を読み替えます）。

```sql
SELECT * FROM sample_shoji.mart_monthly_sales
WHERE sales_month = DATE '2026-10-01';
```

**期待値**（突き合わせはセクション4で行います）：

| sales_month | sales_amount | order_count | avg_order_amount | prev_year_sales_amount | yoy_pct |
|---|---|---|---|---|---|
| 2026-10-01 | 2,228,650 | 57 | 39,099 | 3,010,310 | 74.0 |

---

## 【13:00-14:30】 セクション3: ダッシュボードの作成

### 3.1 画面の設計（13:00-13:15）

#17 のレポート設計書の考え方で、1画面の配置を決めます。営業部長が最初に見る所（左上）に、一番大事な数値を置きます。

```text
┌──────────────────────────────────────────────────────────┐
│ サンプル商事 売上ダッシュボード          対象月：[2026年10月 ▼] │
├─────────────┬─────────────┬─────────────┬─────────────┤
│ 売上金額    │ 受注件数    │ 平均受注金額 │ 前年同月比   │
│ 2,228,650   │ 57          │ 39,099      │ 74.0%       │
├─────────────┴─────────────┼─────────────┴─────────────┤
│ 月別の売上金額（棒）と     │ 商品分類別の構成比          │
│ 前年同月比（折れ線）       │ （横棒、または100%積み上げ）│
│ 2025-01〜2026-10          │                             │
├───────────────────────────┴─────────────────────────────┤
│ 顧客別 上位10（横棒、順位・顧客名・売上金額・受注件数）       │
└──────────────────────────────────────────────────────────┘
```

| No | 部品 | 使うビュー | 対象月で絞り込むか |
|---|---|---|---|
| D1 | スコアカード4つ（K1〜K4） | 月別 | する |
| D2 | 月別の推移 | 月別 | しない（全期間を表示） |
| D3 | 商品分類別の構成比（K5） | BI 用の明細、または商品分類別 | する |
| D4 | 顧客別上位10（K6） | BI 用の明細、または顧客別上位10 | する |

> **前年同月比が 74.0% の月を、どう見せるか**：2026年10月は、前年の10月（3,010,310円）が特に大きかったため、前年同月比が100%を下回っています。D2 で前年同月比の推移を一緒に見せると、「10月だけが下がった」ことがわかります。数値を1つだけ見せると誤解を招くことがあるのは、#17 で学んだとおりです。

### 3.2 Data Studio で作る（13:15-14:30。BigQuery を選んだ人）

!!! handson "ハンズオン：Data Studio でダッシュボードを作る"
    1. Data Studio で **空のレポート** を作り、データの追加で **BigQuery** を選ぶ。プロジェクト → データセット `sample_shoji` → `mart_monthly_sales` を選んで追加する（つなぎ方は #20 と同じ）
    2. 同じ手順で `mart_sales_detail` もデータソースとして追加する
    3. ページの上に **期間設定**（期間のコントロール）を置き、期間を **固定** で 2026年10月1日〜2026年10月31日 にする
    4. **スコアカード** を4つ置く。データソースは `mart_monthly_sales`、期間ディメンションは `sales_month`、指標はそれぞれ `sales_amount`（合計）、`order_count`（合計）、`avg_order_amount`（合計）、`yoy_pct`（合計）にする（期間で1か月分の1行に絞られるので、「合計」でもその月の値がそのまま出る）
    5. 4つのスコアカードの名前を「売上金額」「受注件数」「平均受注金額」「前年同月比（%）」に変える
    6. **組み合わせグラフ** を置き、データソースは `mart_monthly_sales`、ディメンションは `sales_month`（年月の形）、指標は `sales_amount`（棒）と `yoy_pct`（折れ線、右の軸）にする。このグラフの **期間** は、グラフの設定で 2025年1月1日〜2026年10月31日 の **固定** にする（ページの期間設定の影響を受けないようにする方法は、#20 で使ったグループ化、またはグラフごとの期間の設定を使う）
    7. **横棒グラフ** を置き、データソースは `mart_sales_detail`、期間ディメンションは `sales_month`、ディメンションは `category`、指標は `amount`（合計）。指標の **比較計算** で **全体に対する割合** を選ぶと構成比になる
    8. **表** を置き、データソースは `mart_sales_detail`、期間ディメンションは `sales_month`、ディメンションは `customer_name`、指標は `amount`（合計）と `order_no`（集計方法：**カウント（個別）**）、並べ替えは `amount` の降順、表示する行数を 10 にする
    9. 期間を 2026年9月 に変えて、数値が変わることを確かめ、10月に戻す
    10. レポートの名前を「サンプル商事 売上ダッシュボード」にする

- 項目の名前やメニューの場所は変わることがあります。最新の操作は [Data Studio のヘルプ](https://docs.cloud.google.com/data-studio/welcome?hl=ja) と #20 で確認してください

!!! handson "つながらない場合：クエリの結果を Google スプレッドシートに保存してつなぐ"
    1. BigQuery の SQL ワークスペースで `SELECT * FROM sample_shoji.mart_monthly_sales ORDER BY sales_month` を実行する
    2. 結果の **結果を保存**（Save results）から **Google スプレッドシート** を選ぶ。新しいスプレッドシートが自分の Google ドライブに作られる
    3. スプレッドシートの名前を `mart_monthly_sales` に変える
    4. 同じ手順で、`SELECT * FROM sample_shoji.mart_sales_detail ORDER BY order_date, order_no, line_no` の結果を `mart_sales_detail` として保存する
    5. Data Studio のデータの追加で **Google スプレッドシート** を選び、2つのスプレッドシートを追加する
    6. データソースの項目の設定で、`sales_month` と `order_date` の型が **日付** になっていることを確かめる（テキストになっていたら日付に変える）
    7. あとは上の手順3〜10と同じ

- スプレッドシートの代わりに、3.3 の手順で書き出した CSV を、Data Studio のデータの追加の **ファイルのアップロード** で追加してもかまいません
- この方法では、データ基盤のビューを直しても、ダッシュボードは自動では変わりません。毎週、結果を保存し直す（スプレッドシートを置き換える）手順が必要です（#23 の運用手順書に入れます）
- 手順8の受注件数は、`order_no` を **カウント（個別）** にします。**カウント** にすると明細の行数になり、K2 の定義と違ってしまいます
- Snowflake を選んだ人が Data Studio を使う場合は、3.3 の「CSV に書き出す」でできたファイルを、データソースの **ファイルのアップロード** で追加します

### 3.3 Tableau Public で作る（13:15-14:30。どちらのデータ基盤でも）

Tableau Public（アプリは #18 で入れた **Tableau Desktop Public Edition**）には、2.4 のビューの結果を CSV に書き出してつなぎます。#18 のワークブック `サンプル商事_売上分析` はサンプルデータの CSV を直接つないで計算フィールドで指標を求めましたが、ここでは **データ基盤のビューで計算済みの値** を使うので、新しいワークブックを作ります。シートの作り方は、#18 の課題で作った「月別売上」「前年同月比」「分類別構成比」「顧客別上位10」と同じです。

!!! handson "ハンズオン：ビューの結果を CSV に書き出す"
    1. BigQuery の場合：SQL ワークスペースで `SELECT * FROM sample_shoji.mart_sales_detail ORDER BY order_date, order_no, line_no` を実行し、結果の **結果を保存**（Save results）から **CSV（ローカル ファイル）** を選んで保存する。ファイル名は `mart_sales_detail.csv` にする
    2. Snowflake の場合：ワークシートで `SELECT * FROM SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_BI ORDER BY ORDER_DATE, ORDER_NO, LINE_NO;` を実行し、結果の右上の **ダウンロード** から CSV を選んで保存する。ファイル名は `mart_sales_detail.csv` にする
    3. 同じ手順で、月別のビュー（`mart_monthly_sales` ／ `WEEKLY.MONTHLY_SALES`）を `ORDER BY` 売上月 で実行し、`mart_monthly_sales.csv` として保存する
    4. 保存した CSV をテキストエディタで開き、行数を確かめる（`mart_sales_detail.csv` は列名の行を除いて 2,685行、`mart_monthly_sales.csv` は 22行）

!!! handson "ハンズオン：Tableau Public でダッシュボードを作る"
    1. Tableau Desktop Public Edition を開き、**テキストファイル** で `mart_monthly_sales.csv` につなぐ。データソースのタブの名前を `月別` にする
    2. データの追加で `mart_sales_detail.csv` にもつなぎ、名前を `明細` にする（2つは別のデータソースにする。結合しない）
    3. シート「KPI」：`月別` から `sales_month` を **フィルター** に入れ、2026年10月だけを選ぶ。`sales_amount`・`order_count`・`avg_order_amount`・`yoy_pct` を **メジャーネーム／メジャーバリュー** で並べ、テキストの表にする
    4. シート「月別推移」：`月別` の `sales_month`（月の単位、連続）を列、`sales_amount` と `yoy_pct` を行に入れ、**二重軸** にして、`sales_amount` を棒、`yoy_pct` を折れ線にする
    5. シート「分類構成比」：`明細` の `category` を行、`amount` の合計を列に入れる。`amount` の **簡易表計算** で **合計に対する割合** を選ぶ。`sales_month` のフィルターで2026年10月を選ぶ
    6. シート「顧客上位10」：`明細` の `customer_name` を行、`amount` の合計を列に入れ、降順に並べ替える。`customer_name` をフィルターに入れ、**上位** タブで `amount` の合計の上位10を選ぶ。`sales_month` のフィルターで2026年10月を選ぶ。受注件数として、`order_no` の **カウント（個別）** をラベルに入れる
    7. ダッシュボードを作り、3.1 の配置に4つのシートを並べる
    8. 「KPI」シートの `sales_month` のフィルターを、**関連するデータソースを使用するすべての項目** に適用する。2つのデータソースは `sales_month` という同じ名前の列で関連づけられ、対象月を1か所で変えられるようになる（関連づかない場合は、**データ** メニューの **リレーションシップの編集** で `sales_month` どうしを対応させる）
    9. 対象月を2026年9月に変えて数値が変わることを確かめ、10月に戻す
    10. ワークブックの名前を `サンプル商事_総合演習` にして、Tableau Public に保存する（インターネットに公開されることを確かめてから保存する）

- メニューの名前は、Tableau のバージョンで変わることがあります。くわしい操作は #18・#19 と [Tableau Public のヘルプ](https://help.tableau.com/current/pro/desktop/ja-jp/default.htm) を確認してください
- `yoy_pct` は、すでに「%」の値（74.0）になっているので、Tableau の書式で「パーセント」にすると 7,400% と表示されます。数値の書式で小数点以下1けた、末尾に「%」を付ける形にします
- #18 の計算フィールド「前年同月比」は、表計算で前年の値を参照して求めました。ここではビューの `yoy_pct` をそのまま使うので、表計算は不要です。どちらも定義は「当月の売上金額 ÷ 前年同月の売上金額」（比率。増減率ではない）で、値は一致します（2026年10月は 74.0%）
- 毎週の更新では、CSV を書き出し直して同じ名前で上書きし、Tableau Desktop Public Edition でデータを更新してから保存し直します（#23 の運用設計で手順にします）

---

## 【14:30-16:00】 セクション4: 元のデータとの数値の突き合わせ

### 4.1 テストの観点（14:30-14:45）

ダッシュボードが「それらしい数値」を出していても、正しいとは限りません。**元のデータと数値を突き合わせて** 確かめます。

| 観点 | 比べるもの | なぜ必要か |
|---|---|---|
| 件数 | 画面の「全○件」 ＝ CSV の行数 ＝ 明細の行数 | 取りこぼし・二重の取り込みを見つける |
| 金額 | CSV の金額の合計 ＝ 明細の金額の合計 ＝ ダッシュボードの売上金額 | 型の変換・結合・集計の誤りを見つける |
| 一意性 | 明細の受注番号＋行番号に重複がない | 重複の除去が効いているか |
| 結合 | 商品マスタにない商品コードがない | 結合で行が消えたり、分類が空になったりしていないか |
| 定義 | 受注件数は受注番号の数、平均受注金額は四捨五入 | 指標の定義どおりに計算しているか |
| 再実行 | 同じファイルを2回読み込んでも、明細とダッシュボードの数値が変わらない | 重複への守りが効いているか |

```mermaid
flowchart LR
  W["画面<br>全156件"] ---|"#21 で確認"| C["CSV<br>156行・2,228,650"]
  C ---|"4.2 sqlite3"| X["期待値"]
  X ---|"4.3 SQL"| D["データ基盤<br>明細・ビュー"]
  D ---|"4.5 目で見る"| B["ダッシュボード"]
```

> **期待値は、作ったものとは別の方法で計算します。** データ基盤の SQL の結果を、同じデータ基盤の別の SQL で確かめても、同じ思い込みで間違っていれば気づけません。ここでは、#21 で出力した CSV を、別の道具（sqlite3）で集計して期待値にします。

### 4.2 元の CSV から期待値を計算する（14:45-15:05）

`sqlite3` は、SQLite（#12）をターミナルで使う道具です。Mac には最初から入っています。Windows の人は、#12 の DB Browser for SQLite で、同じ SQL を実行してください（CSV は **ファイル** → **インポート** → **CSV ファイルからテーブルへ** で読み込み、1行目を列名として扱う設定にします）。

!!! handson "ハンズオン：2026年10月の CSV の件数と合計を求める"
    1. ターミナルを開き、`cd ~/Documents/sample_shoji_weekly` で出力フォルダーに移る
    2. `ls 売上明細_2026-10_*.csv` で、2026年10月のファイル名を確かめる（取り直した場合は複数ある。どれでもよい）
    3. `sqlite3 check.db` で、確認用のデータベースを作って開く
    4. 下の SQL のファイル名を、手順2で確かめた名前に直して、1行ずつ貼り付けて実行する
    5. 結果が期待値と一致することを確かめ、`.quit` で終わる

```sql
CREATE TABLE collected (
  order_no TEXT, line_no INTEGER, order_date TEXT,
  customer_code TEXT, customer_name TEXT,
  product_code TEXT, product_name TEXT,
  quantity INTEGER, amount INTEGER,
  target_month TEXT, collected_at TEXT
);
.import --csv --skip 1 売上明細_2026-10_20261207_080512.csv collected
SELECT COUNT(*) AS row_count, COUNT(DISTINCT order_no) AS order_count, SUM(amount) AS sales_amount
FROM collected;
```

| 書き方 | 意味 |
|---|---|
| `.import --csv --skip 1 ファイル テーブル` | CSV をテーブルに読み込む。`--skip 1` で1行目（列名）を飛ばす。列名が日本語でも英語でも同じように読める |
| `.` で始まる行 | SQL ではなく、sqlite3 の命令。最後に `;` を付けない |

期待値：

| row_count | order_count | sales_amount |
|---|---|---|
| 156 | 57 | 2228650 |

すべての月の期待値を一度に求めるときは、ターミナルで次のように実行します（`check_all.db` を新しく作ります）。各月の **一番新しいファイル** だけを読み込むので、データ基盤の重複の除去とは別の方法で計算したことになります。

```bash
cd ~/Documents/sample_shoji_weekly
rm -f check_all.db
sqlite3 check_all.db "CREATE TABLE collected (order_no TEXT, line_no INTEGER, order_date TEXT, customer_code TEXT, customer_name TEXT, product_code TEXT, product_name TEXT, quantity INTEGER, amount INTEGER, target_month TEXT, collected_at TEXT);"
for m in $(ls 売上明細_*.csv | cut -d_ -f2 | sort -u); do
  f=$(ls 売上明細_${m}_*.csv | sort | tail -n 1)
  sqlite3 check_all.db ".import --csv --skip 1 $f collected"
done
sqlite3 -header -column check_all.db "SELECT target_month, COUNT(*) AS row_count, COUNT(DISTINCT order_no) AS order_count, SUM(amount) AS sales_amount FROM collected GROUP BY target_month ORDER BY target_month; SELECT COUNT(*) AS row_count, SUM(amount) AS sales_amount FROM collected;"
```

| 部分 | 意味 |
|---|---|
| `cut -d_ -f2` | ファイル名を `_` で区切った2つ目（`2026-10` などの月）を取り出す |
| `sort -u` | 並べて、同じものを1つにする（月の一覧になる） |
| `ls … \| sort \| tail -n 1` | その月のファイルを名前の順に並べ、最後（一番新しい日時）の1つを選ぶ |

期待値（サンプルデータの orders.csv・order_items.csv から計算した値と同じです）：

| 月 | 行数 | 受注件数 | 売上金額 | 月 | 行数 | 受注件数 | 売上金額 |
|---|---|---|---|---|---|---|---|
| 2025-01 | 76 | 31 | 1,257,240 | 2025-12 | 127 | 50 | 2,064,330 |
| 2025-02 | 80 | 30 | 1,117,080 | 2026-01 | 140 | 51 | 2,134,420 |
| 2025-03 | 135 | 52 | 1,942,970 | 2026-02 | 124 | 45 | 1,710,650 |
| 2025-04 | 117 | 40 | 1,618,560 | 2026-03 | 127 | 47 | 2,284,980 |
| 2025-05 | 98 | 32 | 1,485,420 | 2026-04 | 142 | 51 | 2,178,730 |
| 2025-06 | 88 | 33 | 1,558,710 | 2026-05 | 135 | 52 | 2,388,040 |
| 2025-07 | 91 | 36 | 1,434,540 | 2026-06 | 136 | 50 | 2,134,360 |
| 2025-08 | 85 | 31 | 1,227,970 | 2026-07 | 164 | 63 | 2,589,330 |
| 2025-09 | 123 | 44 | 2,069,260 | 2026-08 | 125 | 49 | 2,086,900 |
| 2025-10 | 169 | 64 | 3,010,310 | 2026-09 | 148 | 55 | 2,658,130 |
| 2025-11 | 99 | 37 | 1,402,360 | 2026-10 | 156 | 57 | 2,228,650 |

全体：**2,685行、受注 1,000件、42,582,940円**（平均受注金額 42,583円）。2026年1〜10月：**受注 520件、22,394,190円**（平均受注金額 43,066円）。これらは #17 の設計書・#18 のワークブックの値とも一致します

### 4.3 データ基盤で確かめる SQL（15:05-15:30）

次の SQL を実行し、結果を期待値と比べます（BigQuery の書き方。Snowflake は、表の右の列のとおりに名前を読み替えます）。

| BigQuery | Snowflake |
|---|---|
| `sample_shoji.sales_detail` | `SAMPLE_SHOJI.WEEKLY.SALES_DETAIL` |
| `sample_shoji.mart_sales_detail` | `SAMPLE_SHOJI.WEEKLY.SALES_DETAIL_BI` |
| `sample_shoji.mart_monthly_sales` | `SAMPLE_SHOJI.WEEKLY.MONTHLY_SALES` |
| `sample_shoji.mart_category_monthly` | `SAMPLE_SHOJI.WEEKLY.CATEGORY_MONTHLY` |
| `sample_shoji.mart_customer_top10` | `SAMPLE_SHOJI.WEEKLY.CUSTOMER_TOP10` |
| `DATE '2026-10-01'` | `'2026-10-01'::DATE` |

```sql
-- TC-01 月ごとの件数と金額（4.2 の表と比べる）
SELECT
  FORMAT_DATE('%Y-%m', order_date) AS sales_month,
  COUNT(*) AS row_count,
  COUNT(DISTINCT order_no) AS order_count,
  SUM(amount) AS sales_amount
FROM sample_shoji.sales_detail
GROUP BY sales_month
ORDER BY sales_month;
```

Snowflake では、1行目の `FORMAT_DATE('%Y-%m', order_date)` を `TO_CHAR(ORDER_DATE, 'YYYY-MM')` にします。

#13 のビュー `v_order_details`（サンプルデータの CSV をそのまま読み込んだもの）とも比べられます。ロボットが画面から集めたデータと、元の CSV のデータが同じであることを、データ基盤の中で確かめる方法です（BigQuery のみ）。

```sql
-- TC-01b ロボットが集めた明細と、#13 の v_order_details の比較（0行なら合格）
SELECT
  COALESCE(a.sales_month, b.sales_month) AS sales_month,
  a.row_count AS collected_rows, b.row_count AS source_rows,
  a.sales_amount AS collected_amount, b.sales_amount AS source_amount
FROM (
  SELECT FORMAT_DATE('%Y-%m', order_date) AS sales_month, COUNT(*) AS row_count, SUM(amount) AS sales_amount
  FROM sample_shoji.sales_detail GROUP BY sales_month
) AS a
FULL OUTER JOIN (
  SELECT FORMAT_DATE('%Y-%m', order_date) AS sales_month, COUNT(*) AS row_count, SUM(amount) AS sales_amount
  FROM sample_shoji.v_order_details GROUP BY sales_month
) AS b
  ON a.sales_month = b.sales_month
WHERE a.row_count IS DISTINCT FROM b.row_count
   OR a.sales_amount IS DISTINCT FROM b.sales_amount;
```

- `FULL OUTER JOIN` は、どちらか一方にしかない月も残す結合です。片方にしかない月があれば、もう片方の値が NULL になり、結果に出てきます
- `IS DISTINCT FROM` は、NULL どうしも含めて「違う」を判定する比べ方です（`<>` は NULL があると判定できない）
- #13 のビューがサンドボックスの期限（60日）で消えている場合は、この確認は飛ばして 4.2 の期待値と比べます

```sql
-- TC-02 キーの重複がないこと（0行なら合格）
SELECT order_no, line_no, COUNT(*) AS cnt
FROM sample_shoji.sales_detail
GROUP BY order_no, line_no
HAVING COUNT(*) > 1;

-- TC-03 商品マスタにない商品コードがないこと（0行なら合格）
SELECT DISTINCT product_code, product_name
FROM sample_shoji.mart_sales_detail
WHERE category = '（未登録）';

-- TC-04 BI 用の明細で行が増えていないこと（2,685 なら合格。商品マスタに同じ商品コードが2行あると増える）
SELECT COUNT(*) AS row_count, SUM(amount) AS sales_amount
FROM sample_shoji.mart_sales_detail;

-- TC-05 2026年10月の K1〜K4
SELECT *
FROM sample_shoji.mart_monthly_sales
WHERE sales_month = DATE '2026-10-01';

-- TC-06 2026年10月の K5（構成比の合計が 100 前後になること）
SELECT category, sales_amount, share_pct
FROM sample_shoji.mart_category_monthly
WHERE sales_month = DATE '2026-10-01'
ORDER BY sales_amount DESC;

-- TC-07 2026年10月の K6
SELECT sales_rank, customer_code, customer_name, sales_amount, order_count
FROM sample_shoji.mart_customer_top10
WHERE sales_month = DATE '2026-10-01'
ORDER BY sales_rank;
```

期待値（サンプルデータから sqlite3 で計算した値）：

**TC-05**

| 売上金額 | 受注件数 | 平均受注金額 | 前年同月の売上金額 | 前年同月比 |
|---|---|---|---|---|
| 2,228,650 | 57 | 39,099 | 3,010,310 | 74.0 |

**TC-06**

| 商品分類 | 売上金額 | 構成比 |
|---|---|---|
| 家具 | 511,480 | 23.0 |
| 紙製品 | 500,140 | 22.4 |
| OA用品 | 470,100 | 21.1 |
| 筆記具 | 315,820 | 14.2 |
| 事務用品 | 290,620 | 13.0 |
| ファイル | 140,490 | 6.3 |

構成比の合計は 100.0 です（四捨五入しているので、月によっては 99.9 や 100.1 になることがあります）。

**TC-07**

| 順位 | 顧客コード | 顧客名 | 売上金額 | 受注件数 |
|---|---|---|---|---|
| 1 | C036 | さくら坂ストア | 279,950 | 6 |
| 2 | C011 | さくら坂スクール | 210,060 | 3 |
| 3 | C040 | ふたばストア | 179,660 | 2 |
| 4 | C024 | なでしこ文具店 | 146,900 | 2 |
| 5 | C013 | たちばな企画 | 133,300 | 2 |
| 6 | C028 | もみじ谷ストア | 126,480 | 2 |
| 7 | C004 | こもれび学園 | 118,220 | 4 |
| 8 | C023 | なぎさ商会 | 98,840 | 4 |
| 9 | C044 | しらかばメディカル | 87,050 | 2 |
| 10 | C032 | かえでメディカル | 76,890 | 3 |

（11位は C031 やまびこスクール 76,240円。2026年10月に購入のあった顧客は29社）

2026年の各月の前年同月比（D2 の折れ線の確認に使う）：

| 月 | 2026-01 | 2026-02 | 2026-03 | 2026-04 | 2026-05 | 2026-06 | 2026-07 | 2026-08 | 2026-09 | 2026-10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 前年同月比（%） | 169.8 | 153.1 | 117.6 | 134.6 | 160.8 | 136.9 | 180.5 | 169.9 | 128.5 | 74.0 |

### 4.4 重複して読み込んだときのテスト（15:30-15:45）

設計（#21 の E-08）どおり、同じファイルを2回読み込んでも数値が変わらないことを確かめます。

!!! handson "ハンズオン：同じファイルをもう一度読み込む"
    1. テストの前に、生データの件数を記録する（1.2 または 1.3 の確認の SQL。#21 の課題1のテストを1回ずつ行った場合は 3,314行）
    2. BigQuery の場合：2026年10月の一番新しいファイルを、1.2 の手順で **テーブルに追加する** でもう一度読み込む
    3. Snowflake の場合：同じ COPY INTO の最後の行を `FILE_FORMAT = (FORMAT_NAME = 'SAMPLE_SHOJI.WEEKLY.CSV_HEADER') FORCE = TRUE;` に変え、`PATTERN` を `'.*売上明細_2026-10_.*[.]csv'` にして実行する（読み込み済みのファイルを、わざともう一度読み込む）
    4. 生データの件数を確かめる
    5. 変換（BigQuery は 2.2、Snowflake は 2.3 の①②）を実行する
    6. TC-01 と TC-05 をもう一度実行し、結果が変わらないことを確かめる
    7. ダッシュボードを開き直し（Data Studio は **データを更新**。スプレッドシートや CSV でつないだ人は、結果を保存し直してから更新）、数値が変わらないことを確かめる

期待値：

| 確かめるもの | 期待値 |
|---|---|
| 手順4 の生データの件数 | BigQuery：3,314 ＋ 156 ＝ **3,470行**。Snowflake：FORCE で読み込んだ 2026-10 のファイルの行数だけ増える（ファイルが3つなら 3,314 ＋ 468 ＝ **3,782行**） |
| 手順6 の明細 | 変わらない（2,685行、42,582,940円。2026-10 は 156行、2,228,650円） |
| 手順6 の TC-05 | 変わらない |

> **わざと重複を作ってテストする**のは、実務でもよく行います。「重複しても大丈夫なはず」という設計は、重複を実際に起こしてみないと確かめられません。テストが終わっても、生データの重複はそのままでかまいません（変換で除かれるので、結果に影響しません）。

### 4.5 ダッシュボードの数値の確認と記録（15:45-16:00）

ダッシュボードの数値を目で見て、4.3 の期待値と比べます。比べた結果は、次の形で記録します（課題1で仕上げます）。

| No | 確かめるもの | 期待値 | 実際の値 | 判定 | 証跡 |
|---|---|---|---|---|---|
| TC-01 | 月ごとの件数と金額（22か月） | 4.2 の表 | | | SQL の結果の画面の写し |
| TC-05 | D1 の4つのスコアカード（2026年10月） | 2,228,650 ／ 57 ／ 39,099 ／ 74.0% | | | ダッシュボードの画面の写し |

---

## 【16:00-18:00】 課題

### 課題1: ダッシュボードの仕上げとテスト結果の記録（80分）

**1. ダッシュボードを仕上げる（40分）**

- 3.1 の画面の設計のとおりに、4つの部品（D1〜D4）がそろっているか確かめる
- 見出し、数値の書式（3けたごとの `,`、前年同月比の `%`）、色の数を整える（#19 の見やすさの観点）
- 対象月を2026年9月に変えたときの値を確かめる

**2. テスト結果を記録する（40分）**

4.1〜4.5 のテストを、次の表にまとめてください。

| No | 観点 | 確かめるもの | 期待値 | 実際の値 | 判定（合格／不合格） | 証跡 | 不合格のときの原因と対応 |
|---|---|---|---|---|---|---|---|
| TC-01 | 件数・金額 | | | | | | |

<details markdown>
<summary>解答例</summary>

**テスト結果の記録（例）**

| No | 観点 | 確かめるもの | 期待値 | 実際の値 | 判定 | 証跡 | 不合格のときの原因と対応 |
|---|---|---|---|---|---|---|---|
| TC-01 | 件数・金額 | 月ごとの行数・受注件数・売上金額 | 4.2 の表（全体 2,685行・42,582,940円） | 一致 | 合格 | tc01.png | — |
| TC-02 | 一意性 | 受注番号＋行番号の重複 | 0行 | 0行 | 合格 | tc02.png | — |
| TC-03 | 結合 | 商品マスタにない商品コード | 0行 | 0行 | 合格 | tc03.png | — |
| TC-04 | 結合 | BI 用の明細の行数 | 2,685行 | 2,685行 | 合格 | tc04.png | — |
| TC-05 | 定義 | 2026年10月の K1〜K4 | 2,228,650 ／ 57 ／ 39,099 ／ 74.0 | 一致 | 合格 | tc05.png | — |
| TC-06 | 定義 | 2026年10月の K5 | 4.3 の表 | 一致 | 合格 | tc06.png | — |
| TC-07 | 定義 | 2026年10月の K6 | 4.3 の表 | 一致 | 合格 | tc07.png | — |
| TC-08 | 再実行 | 同じファイルを2回読み込んだあとの明細と TC-05 | 変わらない | 変わらない（生データは 3,470行に増加） | 合格 | tc08.png | — |
| TC-09 | ダッシュボード | D1 の4つの数値（2026年10月） | TC-05 と同じ | 受注件数が 156 | 不合格→合格 | tc09.png | `order_no` の集計方法が **カウント** だった。**カウント（個別）** に直して 57 になった |
| TC-10 | ダッシュボード | D1 の4つの数値（2026年9月） | 2,658,130 ／ 55 ／ 48,330 ／ 128.5 | 一致 | 合格 | tc10.png | — |
| TC-11 | ダッシュボード | D3 の家具の構成比（2026年9月） | 30.0% | 30.0% | 合格 | tc11.png | — |

TC-10・TC-11 の期待値（2026年9月）：売上金額 2,658,130、受注件数 55、平均受注金額 48,330（48,329.6 を四捨五入）、前年同月比 128.5（前年 2,069,260）。商品分類別は、家具 797,560（30.0%）、OA用品 590,700（22.2%）、紙製品 450,410（16.9%）、筆記具 344,130（12.9%）、事務用品 318,280（12.0%）、ファイル 157,050（5.9%）。

**確認ポイント**

- [ ] 期待値を、データ基盤の SQL とは別の方法（sqlite3、サンプルデータ）で求めたか
- [ ] 「一致」だけでなく、実際の値または証跡を残したか
- [ ] 不合格になったものを消さずに、原因と対応を書いたか（直したあとに合格になった記録も大事）
- [ ] ダッシュボードの数値も、SQL の結果とは別に確かめたか

</details>

### 課題2: 振り返り（40分）

次の3つを書いてください。

1. BigQuery の「作り直し」と Snowflake の「MERGE」のうち、自分が使ったほうの方法について、データが100倍（月に約15,000行）になったら何が困るか
2. テストで不合格になったもの（なければ、なりそうだったもの）と、その原因
3. ダッシュボードを営業部長に初めて見せるとき、口頭で補足しておくべきこと（数値の定義、更新のタイミング、前年同月比の見方など）

<details markdown>
<summary>1 の解答例</summary>

| 方法 | データが100倍になったときに困ること | 対応の例 |
|---|---|---|
| 作り直し（BigQuery） | 毎回、生データ全体を読むので、処理するデータ量（料金）と時間が増える。生データには重複も含まれるので、明細より大きい | 当月と前月だけを作り直し、それより前の月は確定済みとして別のテーブルに残す。パーティション（#13、参考）で、読む範囲を月で絞る |
| MERGE（Snowflake） | 元のデータ（USING の中）で毎回、生データ全体から最新の取得を探すので、そこが重くなる | USING の中を「まだ反映していない取得」（LOADED_AT が前回の実行より新しいもの）に絞る。ストリーム（変更の記録）を使う方法もある（#15 の発展） |

</details>

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 新規の開発（データ基盤） | 生データ・明細・集計のレイヤーを分け、テーブル定義と変換の SQL を書く。キーを決めて重複を除く |
| 新規の開発（BI） | 指標の定義どおりに計算したビューを用意し、BI ツールではビューを並べるだけにする |
| テスト | 期待値を別の方法で求め、件数・金額・一意性・結合・定義・再実行の観点で突き合わせる |
| 運用保守 | 「ダッシュボードの数値がおかしい」という問い合わせに、画面 → CSV → 生データ → 明細 → ビュー → BI の順に、どこで値が変わったかを調べる |
| データの調査 | 生データに残した collected_at・ファイル名から、いつの取得で入った値かを調べる |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添え、座学だけの内容は「座学で学習」と書いてください。

- RPA で収集した CSV を BigQuery（または Snowflake）に読み込むテーブル定義と、重複を除く変換の SQL（ROW_NUMBER による作り直し／MERGE と DELETE による差分の反映）を作成（研修）
- 売上金額・受注件数・平均受注金額・前年同月比・商品分類別構成比・顧客別上位10を計算する集計用のビューを作成し、Data Studio（または Tableau Public）でダッシュボードを作成（研修）
- 元の CSV を sqlite3 で集計した期待値との突き合わせ、重複して読み込んだ場合のテストを含むテスト11項目を実施・記録（研修での演習）

---

## 今回のまとめ

### 学習した内容

#### 読み込み編
- テーブル定義（列の型、金額は整数）と、CSV の列の順番で対応させる読み込み
- BigQuery：画面からのアップロードと、書き込み設定（テーブルに追加する）
- Snowflake：ファイル形式、ステージ、COPY INTO、METADATA$FILENAME、読み込み済みのファイルの自動スキップ

#### 変換編
- キー（受注番号＋行番号）と、月ごとの最新の取得を使う重複の除去
- 作り直し（CREATE OR REPLACE TABLE … AS SELECT）と MERGE ＋ DELETE
- 指標の定義どおりの集計用のビュー（前年同月は LEFT JOIN、受注件数は COUNT DISTINCT）

#### 可視化・テスト編
- 1画面の設計と、ビューを使ったダッシュボード
- 別の方法で求めた期待値との突き合わせ、わざと重複を作るテスト、テスト結果の記録

### 重要なポイント

1. **生データは消さずに追記し、加工は別のテーブル・ビューで行う** — 何度でも作り直せる
2. **キーを決め、重複を除くのは変換の役目** — 読み込みの誤りがあっても、結果は二重にならない
3. **指標の計算はデータ基盤のビューに集める** — BI ツールごとに計算が違う、を防ぐ
4. **期待値は別の方法で求める** — 同じ SQL で確かめても、同じ間違いには気づけない
5. **重複が起きても大丈夫なことは、重複を起こして確かめる**

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| BigQuery で MERGE や DELETE を実行したらエラーになった | サンドボックスでは使えない。作り直し（CREATE OR REPLACE TABLE … AS SELECT）を使う |
| BigQuery の読み込みで、前に読み込んだ月が消えた | 書き込み設定が **テーブルを上書きする** になっていた。CSV を読み込み直して、**テーブルに追加する** で入れ直す |
| Snowflake の COPY INTO で「0 files processed」と出る | 読み込み済みのファイルは飛ばされる（正常）。新しいファイルをステージに置いたか、パスと PATTERN が合っているかを確かめる |
| 日付の列の読み込みでエラーになる | CSV の日付が `2026-10-01` の形か、テキストエディタで確かめる。表計算ソフトで保存すると `2026/10/1` に変わることがある |
| 受注件数が明細の行数（156）になる | 受注番号を **個別の数**（COUNT DISTINCT、カウント（個別））で数える |
| 前年同月比が 7,400% と表示される | ビューの値はすでに % の数（74.0）。BI ツールの書式で、さらに 100 倍しない |
| 2025年の前年同月比が空になる | 2024年のデータがないため（正しい動き） |

### 次回の予告

次回（#23）は、総合演習の最後の回です。

- 運用手順書：毎週の実行と確認、障害時の切り分け、データの修正、権限と期限の管理
- 発表の準備と成果発表（デモ）
- スキルシートの書き方（研修と実務、座学とハンズオンの区別）

今回のテスト結果の記録（課題1）と、#21 の動作確認の記録は、発表で使います。手元に残しておいてください。
