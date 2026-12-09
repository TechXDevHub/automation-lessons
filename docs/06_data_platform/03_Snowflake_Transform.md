# Snowflake②：変換処理と運用

> **#15** ／ 講義6時間 + 課題2時間
> 前提知識: [Snowflake①：データの読み込みとテーブル設計](02_Snowflake_Loading.md)（#14）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: Snowflake のトライアルアカウント（#14 で登録したもの）。条件は [#14 の冒頭](02_Snowflake_Loading.md) と公式の [Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account) を参照
    - 前回作ったもの: データベース `SAMPLE_SHOJI`（スキーマ `RAW`・`MART`）、ウェアハウス `TRAINING_WH`（XSMALL、自動停止60秒）。`MART` には `DIM_CUSTOMER`・`DIM_PRODUCT`・`DIM_DATE`・`FACT_SALES` がある
    - この回は、タスク（定期実行）を動かします。**回の終わりにタスクを止める** 手順まで必ず行ってください。止め忘れると、無料分が少しずつ減り続けます

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | 変換処理：ビュー、CREATE TABLE AS SELECT、MERGE による差分の反映 | セクション1 |
| **10:30-12:00** | タスクとスケジュール、処理の順番（タスクのつながり）、実行履歴の確認 | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | ロールと権限（ロールの階層、GRANT）、分析担当のロールを作る | セクション3 |
| **14:30-16:00** | コストの管理（自動停止、リソースモニター）、タイムトラベル、データの共有（参考） | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- ビュー・CTAS・MERGE を使い分けて、変換処理を作れる
- 何度実行しても結果が同じになる（再実行できる）MERGE を書ける
- タスクとタスクのつながりで処理を定期実行し、実行履歴を確認できる
- ロールの階層と GRANT を使って、必要な権限だけを持つロールを作れる
- リソースモニター・自動停止・タイムトラベルで、費用と事故に備える方法を説明できる

---

## 【9:00-10:30】 セクション1: 変換処理

### 1.1 変換処理とは（9:00-9:15）

#13 で、データを読み込んでからデータ基盤の中で加工する **ELT** を学びました。#14 では、RAW に読み込んだデータを MART のスタースキーマに組み替えました。このように、**データ基盤の中で SQL を使ってデータを作り変える処理** を、変換処理と呼びます。

変換処理の作り方には、主に3つの方法があります。

| 方法 | 何ができるか | データの保存 | 向いている場面 |
|---|---|---|---|
| **ビュー**（VIEW） | SELECT 文に名前を付けて保存する | しない（見るたびに計算） | よく使う結合・絞り込みを共通にする。データが少ない集計 |
| **CTAS**（CREATE TABLE AS SELECT） | SELECT の結果で、テーブルを丸ごと作る | する | 毎回すべて作り直してよい、小さめの集計 |
| **MERGE** | 新しいデータと既存のテーブルを比べ、ない行は追加・変わった行は更新する | する | 毎日少しずつ増えるデータの反映（差分の反映） |

```mermaid
flowchart LR
  R["RAW<br>（読み込んだまま）"] -->|"MERGE<br>（差分の反映）"| F["MART.FACT_SALES"]
  F -->|"ビュー"| V["MART.V_SALES_DETAIL<br>（結合済みの明細）"]
  F -->|"CTAS<br>（毎回作り直す）"| C["MART.CUSTOMER_SUMMARY"]
  F -->|"MERGE"| M["MART.MONTHLY_CATEGORY_SALES"]
```

この回の SQL は、すべて Workspaces の SQL のファイルで、ロール **SYSADMIN**、ウェアハウス **TRAINING_WH** で実行します（セクション3・4 では別のロールも使います）。

### 1.2 ビュー（9:15-9:35）

分析のたびに「ファクトと3つのディメンションを結合する」SQL を書くのは手間で、結合の書き方が人によって違うと数字が合わなくなります。結合した結果を **ビュー** にしておけば、使う人はビューを1つ読むだけで済みます。

!!! handson "ハンズオン：結合済みの明細のビューを作る"
    1. Workspaces で新しい SQL のファイル `15_views.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を実行する

```sql
-- 15_views.sql：ビューを作る
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- 売上の明細に、日付・顧客・商品の情報を付けたビュー
CREATE OR REPLACE VIEW MART.V_SALES_DETAIL
  COMMENT = '売上の明細（日付・顧客・商品の情報付き）'
AS
SELECT
  F.ORDER_NO,
  F.LINE_NO,
  F.ORDER_DATE,
  D.YEAR,
  D.YEAR_MONTH,
  D.FISCAL_YEAR,
  F.CUSTOMER_CODE,
  C.CUSTOMER_NAME,
  C.PREFECTURE,
  C.INDUSTRY,
  F.PRODUCT_CODE,
  P.PRODUCT_NAME,
  P.CATEGORY,
  F.SALES_REP,
  F.QUANTITY,
  F.UNIT_PRICE,
  F.AMOUNT
FROM MART.FACT_SALES AS F
  INNER JOIN MART.DIM_DATE     AS D ON F.ORDER_DATE = D.DATE_DAY
  INNER JOIN MART.DIM_CUSTOMER AS C ON F.CUSTOMER_CODE = C.CUSTOMER_CODE
  INNER JOIN MART.DIM_PRODUCT  AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE;

-- ビューは、テーブルと同じように SELECT できる
SELECT CATEGORY, COUNT(DISTINCT ORDER_NO) AS ORDER_COUNT, SUM(QUANTITY) AS QUANTITY, SUM(AMOUNT) AS AMOUNT
FROM MART.V_SALES_DETAIL
WHERE YEAR_MONTH = '2026-10'
GROUP BY CATEGORY
ORDER BY AMOUNT DESC;
```

結果は次のとおりです。

| CATEGORY | ORDER_COUNT | QUANTITY | AMOUNT |
|---|---|---|---|
| 家具 | 16 | 51 | 511480 |
| 紙製品 | 29 | 946 | 500140 |
| OA用品 | 23 | 143 | 470100 |
| 筆記具 | 24 | 737 | 315820 |
| 事務用品 | 26 | 504 | 290620 |
| ファイル | 15 | 409 | 140490 |

#### ビューの性質

| 性質 | 説明 |
|---|---|
| データを持たない | 中身は SELECT 文だけ。ビューを読むたびに、元のテーブルから計算する |
| 元のテーブルの変更がすぐ反映される | FACT_SALES に行が増えれば、次に読んだときから増えている |
| 重い集計を何度も読むと、そのたびに計算の費用がかかる | 結果を保存したいときは、テーブル（CTAS・MERGE）にする |
| 権限を分けられる | ビューだけを読めるロールを作れば、元のテーブルの全部の列を見せずに済む（セクション3） |

!!! paid "参考：マテリアライズドビュー"
    Snowflake には、集計の結果を自動で保存しておく **マテリアライズドビュー** があります。Enterprise エディション以上の機能で、保存と自動更新に費用がかかるため、この研修では扱いません。くわしくは公式の [Working with Materialized Views](https://docs.snowflake.com/en/user-guide/views-materialized) を参照してください。

### 1.3 CREATE TABLE AS SELECT（9:35-9:50）

**CTAS** は、SELECT の結果をそのまま新しいテーブルにします。列の型は SELECT の結果から自動で決まります。

```sql
-- 顧客ごとの購入のまとめ（毎回まるごと作り直す）
CREATE OR REPLACE TABLE MART.CUSTOMER_SUMMARY
  COMMENT = '顧客ごとの購入のまとめ（CTAS で毎回作り直す）'
AS
SELECT
  C.CUSTOMER_CODE,
  C.CUSTOMER_NAME,
  C.INDUSTRY,
  COUNT(DISTINCT F.ORDER_NO) AS ORDER_COUNT,
  SUM(F.AMOUNT)              AS AMOUNT,
  MIN(F.ORDER_DATE)          AS FIRST_ORDER_DATE,
  MAX(F.ORDER_DATE)          AS LAST_ORDER_DATE,
  CURRENT_TIMESTAMP()        AS CREATED_AT
FROM MART.DIM_CUSTOMER AS C
  LEFT JOIN MART.FACT_SALES AS F ON C.CUSTOMER_CODE = F.CUSTOMER_CODE
GROUP BY C.CUSTOMER_CODE, C.CUSTOMER_NAME, C.INDUSTRY;

SELECT CUSTOMER_CODE, CUSTOMER_NAME, INDUSTRY, ORDER_COUNT, AMOUNT, FIRST_ORDER_DATE, LAST_ORDER_DATE
FROM MART.CUSTOMER_SUMMARY
ORDER BY AMOUNT DESC
LIMIT 5;
```

| CUSTOMER_CODE | CUSTOMER_NAME | INDUSTRY | ORDER_COUNT | AMOUNT | FIRST_ORDER_DATE | LAST_ORDER_DATE |
|---|---|---|---|---|---|---|
| C040 | ふたばストア | 小売 | 31 | 1517410 | 2025-01-14 | 2026-10-13 |
| C012 | あさひ丘クリニック | 医療 | 33 | 1473150 | 2025-02-20 | 2026-10-30 |
| C005 | そよかぜ物産 | 卸売 | 28 | 1422650 | 2025-01-08 | 2026-10-09 |
| C050 | わかばメディカル | 医療 | 31 | 1397900 | 2025-02-17 | 2026-09-07 |
| C023 | なぎさ商会 | 卸売 | 33 | 1383120 | 2025-01-20 | 2026-10-20 |

| CTAS の良いところ | CTAS の注意点 |
|---|---|
| SQL が短い。毎回作り直すので、間違えても次に作り直せば直る | 毎回 **全部** を計算し直すので、データが多いと時間と費用がかかる |
| 削除された元の行も、作り直せば消える | 作り直している間に読んだ人は、エラーや古いデータを見ることがある |
| — | 型が自動で決まる。型を決めておきたいときは、先に `CREATE TABLE` で列を定義して `INSERT INTO … SELECT` する |

### 1.4 MERGE による差分の反映（9:50-10:30）

毎日、受注システムから「新しい受注」と「直した受注」が届くとします。毎回すべてを作り直す代わりに、**届いた分だけを反映** するのが MERGE です。

```sql
MERGE INTO 反映先のテーブル AS T
USING 新しいデータ AS S
ON T.キー = S.キー                          -- 同じ行かどうかの判断
WHEN MATCHED AND （値が変わっている） THEN
  UPDATE SET …                              -- あれば更新
WHEN NOT MATCHED THEN
  INSERT (…) VALUES (…);                    -- なければ追加
```

```mermaid
flowchart TB
  S["新しいデータ（USING）の1行"] --> Q{"反映先に<br>同じキーの行がある？"}
  Q -->|"ある"| Q2{"値が変わっている？"}
  Q2 -->|"変わっている"| U["UPDATE（更新）"]
  Q2 -->|"同じ"| N["何もしない"]
  Q -->|"ない"| I["INSERT（追加）"]
```

#### 月別・分類別の売上の集計テーブルを MERGE で作る

!!! handson "ハンズオン：集計テーブルを MERGE で更新する"
    1. Workspaces で新しい SQL のファイル `15_merge.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL の (1)〜(3) を実行し、(2) の結果（追加・更新の行数）を確認する
    3. (2) を **もう一度** 実行し、追加も更新も0行になることを確認する

```sql
-- 15_merge.sql：月別・分類別の売上を MERGE で反映する
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- (1) 反映先のテーブル（型を決めて先に作る）
CREATE TABLE IF NOT EXISTS MART.MONTHLY_CATEGORY_SALES (
  SALES_MONTH VARCHAR(7)   NOT NULL,   -- 例：2026-10
  CATEGORY    VARCHAR(20)  NOT NULL,
  ORDER_COUNT NUMBER(9,0)  NOT NULL,
  QUANTITY    NUMBER(12,0) NOT NULL,
  AMOUNT      NUMBER(14,0) NOT NULL,
  UPDATED_AT  TIMESTAMP_LTZ NOT NULL,
  CONSTRAINT PK_MONTHLY_CATEGORY_SALES PRIMARY KEY (SALES_MONTH, CATEGORY)
)
COMMENT = '月別・分類別の売上（MERGE で差分を反映）';

-- (2) ファクトから集計し、ない行は追加・変わった行は更新する
MERGE INTO MART.MONTHLY_CATEGORY_SALES AS T
USING (
  SELECT
    D.YEAR_MONTH               AS SALES_MONTH,
    P.CATEGORY                 AS CATEGORY,
    COUNT(DISTINCT F.ORDER_NO) AS ORDER_COUNT,
    SUM(F.QUANTITY)            AS QUANTITY,
    SUM(F.AMOUNT)              AS AMOUNT
  FROM MART.FACT_SALES AS F
    INNER JOIN MART.DIM_DATE    AS D ON F.ORDER_DATE = D.DATE_DAY
    INNER JOIN MART.DIM_PRODUCT AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE
  GROUP BY D.YEAR_MONTH, P.CATEGORY
) AS S
ON T.SALES_MONTH = S.SALES_MONTH AND T.CATEGORY = S.CATEGORY
WHEN MATCHED AND (
     T.ORDER_COUNT <> S.ORDER_COUNT
  OR T.QUANTITY    <> S.QUANTITY
  OR T.AMOUNT      <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_COUNT = S.ORDER_COUNT,
  T.QUANTITY    = S.QUANTITY,
  T.AMOUNT      = S.AMOUNT,
  T.UPDATED_AT  = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT
  (SALES_MONTH, CATEGORY, ORDER_COUNT, QUANTITY, AMOUNT, UPDATED_AT)
VALUES
  (S.SALES_MONTH, S.CATEGORY, S.ORDER_COUNT, S.QUANTITY, S.AMOUNT, CURRENT_TIMESTAMP());

-- (3) 行数を確認する
SELECT COUNT(*) FROM MART.MONTHLY_CATEGORY_SALES;   -- 132（22か月 × 6分類）
```

MERGE を実行すると、結果に **number of rows inserted**（追加した行数）と **number of rows updated**（更新した行数）が表示されます。

| 実行 | number of rows inserted | number of rows updated | 理由 |
|---|---|---|---|
| 1回目 | 132 | 0 | テーブルが空なので、すべて追加 |
| 2回目 | 0 | 0 | すべての行がすでにあり、値も同じ |

2回目が0行になることが大切です。**何度実行しても同じ結果になる** 処理は、途中で失敗したときに、そのまま **もう一度実行すれば直せます**。この性質を **冪等性**（べきとうせい）と呼び、定期実行する処理の設計で最も大事な考え方です。

> `WHEN MATCHED AND (値が変わっている)` の条件を書かないと、2回目も132行が「更新」され、UPDATED_AT が毎回変わってしまいます。値が変わったときだけ更新すると、「いつ変わったか」が正しく残ります。

#### 新しい受注が届いたときの反映

次に、受注システムから11月の受注と、10月の受注への明細の追加が届いた、という想定で RAW にデータを入れ、FACT_SALES → 集計テーブルの順に MERGE で反映します。

```sql
-- 15_merge.sql（続き）

-- (4) 新しく届いたデータ（本来は COPY INTO で読み込む。ここでは INSERT で代わりに入れる）
INSERT INTO RAW.ORDERS (ORDER_NO, CUSTOMER_CODE, ORDER_DATE, SALES_REP) VALUES
  ('SO202600521', 'C010', '2026-11-02', '佐藤'),
  ('SO202600522', 'C023', '2026-11-02', '鈴木'),
  ('SO202600523', 'C044', '2026-11-04', '高橋');

INSERT INTO RAW.ORDER_ITEMS (ORDER_NO, LINE_NO, PRODUCT_CODE, QUANTITY, AMOUNT) VALUES
  ('SO202600520', 4, 'P017',  2,  1400),   -- 10月30日の受注に明細を追加
  ('SO202600521', 1, 'P007', 10,  5500),
  ('SO202600521', 2, 'P023',  2, 19600),
  ('SO202600522', 1, 'P013', 20,  6600),
  ('SO202600523', 1, 'P027',  1, 18000),
  ('SO202600523', 2, 'P030',  3,  2940);

-- (5) RAW から FACT_SALES へ差分を反映する（キーは 受注番号＋行番号）
MERGE INTO MART.FACT_SALES AS T
USING (
  SELECT
    I.ORDER_NO, I.LINE_NO, O.ORDER_DATE, O.CUSTOMER_CODE, I.PRODUCT_CODE,
    O.SALES_REP, I.QUANTITY, P.UNIT_PRICE, I.AMOUNT
  FROM RAW.ORDER_ITEMS AS I
    INNER JOIN RAW.ORDERS   AS O ON I.ORDER_NO = O.ORDER_NO
    INNER JOIN RAW.PRODUCTS AS P ON I.PRODUCT_CODE = P.PRODUCT_CODE
) AS S
ON T.ORDER_NO = S.ORDER_NO AND T.LINE_NO = S.LINE_NO
WHEN MATCHED AND (
     T.ORDER_DATE    <> S.ORDER_DATE
  OR T.CUSTOMER_CODE <> S.CUSTOMER_CODE
  OR T.PRODUCT_CODE  <> S.PRODUCT_CODE
  OR T.SALES_REP IS DISTINCT FROM S.SALES_REP
  OR T.QUANTITY      <> S.QUANTITY
  OR T.UNIT_PRICE    <> S.UNIT_PRICE
  OR T.AMOUNT        <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_DATE    = S.ORDER_DATE,
  T.CUSTOMER_CODE = S.CUSTOMER_CODE,
  T.PRODUCT_CODE  = S.PRODUCT_CODE,
  T.SALES_REP     = S.SALES_REP,
  T.QUANTITY      = S.QUANTITY,
  T.UNIT_PRICE    = S.UNIT_PRICE,
  T.AMOUNT        = S.AMOUNT
WHEN NOT MATCHED THEN INSERT
  (ORDER_NO, LINE_NO, ORDER_DATE, CUSTOMER_CODE, PRODUCT_CODE, SALES_REP, QUANTITY, UNIT_PRICE, AMOUNT)
VALUES
  (S.ORDER_NO, S.LINE_NO, S.ORDER_DATE, S.CUSTOMER_CODE, S.PRODUCT_CODE, S.SALES_REP, S.QUANTITY, S.UNIT_PRICE, S.AMOUNT);

-- (6) もう一度、(2) の MERGE を実行する（集計テーブルへの反映）

-- (7) 結果を確認する
SELECT COUNT(*), SUM(AMOUNT) FROM MART.FACT_SALES;   -- 2691、42636980
SELECT * FROM MART.MONTHLY_CATEGORY_SALES
WHERE SALES_MONTH >= '2026-10'
ORDER BY SALES_MONTH, AMOUNT DESC;
```

| 実行 | number of rows inserted | number of rows updated |
|---|---|---|
| (5) FACT_SALES への反映 | 6 | 0 |
| (6) 集計テーブルへの反映 | 4 | 1 |

(7) の2つ目の結果（UPDATED_AT は省略）：

| SALES_MONTH | CATEGORY | ORDER_COUNT | QUANTITY | AMOUNT |
|---|---|---|---|---|
| 2026-10 | 家具 | 16 | 51 | 511480 |
| 2026-10 | 紙製品 | 29 | 946 | 500140 |
| 2026-10 | OA用品 | 23 | 143 | 470100 |
| 2026-10 | 筆記具 | 24 | 737 | 315820 |
| 2026-10 | 事務用品 | 26 | 506 | 292020 |
| 2026-10 | ファイル | 15 | 409 | 140490 |
| 2026-11 | 家具 | 1 | 4 | 20940 |
| 2026-11 | OA用品 | 1 | 2 | 19600 |
| 2026-11 | ファイル | 1 | 20 | 6600 |
| 2026-11 | 紙製品 | 1 | 10 | 5500 |

- 2026-10 の **事務用品** だけが更新された（P017 ホッチキスは事務用品。受注 SO202600520 にはもともと事務用品の明細があるので、受注件数は 26 のまま）
- 2026-11 の4行が追加された（11月の受注にない分類の行は作られない）

| 書き方 | 意味 |
|---|---|
| `A IS DISTINCT FROM B` | A と B が違う（どちらかが NULL でも正しく比べられる。`<>` は NULL があると「不明」になり、変化を見逃す） |
| `USING ( SELECT … ) AS S` | 反映するデータを SELECT で作る |

!!! warning "MERGE で気をつけること"
    - **USING のデータに、同じキーの行が2行以上あってはいけない**。同じ行を2回更新しようとしてエラーになるか、どちらの値が入るか決まらない。USING の SELECT は、キーで一意になるように作る（集計なら GROUP BY のキー、明細なら主キー）
    - この MERGE は、**RAW で消えた行を FACT_SALES から消さない**。取り消された受注を反映するには、削除の印（取消フラグ）の列を持つ、MERGE に削除の条件（`WHEN MATCHED AND … THEN DELETE`）を加える、定期的に作り直す、などの方法を設計で決める

---

## 【10:30-12:00】 セクション2: タスクによる定期実行

### 2.1 タスクとは（10:30-10:45）

**タスク** は、SQL を決まった時刻や間隔で自動で実行する Snowflake の機能です。1.4 の MERGE を毎朝自動で動かせば、担当者が SQL を実行しなくても、集計テーブルが最新になります。

| 種類 | 計算に使うもの | 費用 | この研修 |
|---|---|---|---|
| ウェアハウスを使うタスク | 自分で指定したウェアハウス（`WAREHOUSE = TRAINING_WH`） | ウェアハウスが動いた時間（動き出すたびに最低60秒分） | **これを使う** |
| サーバーレスのタスク | Snowflake が自動で用意する計算機（`WAREHOUSE` を書かない） | 実際に使った計算の量 | 参考 |

**スケジュール** の書き方：

| 書き方 | 意味 |
|---|---|
| `SCHEDULE = '60 MINUTES'` | 60分ごと |
| `SCHEDULE = 'USING CRON 0 6 * * * Asia/Tokyo'` | 毎日 6:00（日本時間） |
| `SCHEDULE = 'USING CRON 0 6 * * MON-FRI Asia/Tokyo'` | 平日の 6:00 |

CRON の5つの欄は、左から「分 時 日 月 曜日」です。`*` は「すべて」を表します。

**タスクのつながり**（タスクグラフ）：「FACT_SALES を更新し **終わったら**、集計テーブルを更新する」のように、順番のある処理は、親のタスクにだけスケジュールを付け、子のタスクに `AFTER 親のタスク` と書きます。

```mermaid
flowchart LR
  R["TASK_LOAD_FACT_SALES<br>（親：毎日 6:00）<br>RAW → FACT_SALES"] --> C1["TASK_MONTHLY_CATEGORY_SALES<br>（子：AFTER 親）<br>FACT_SALES → 月別・分類別"]
  R -.->|"課題1で追加"| C2["TASK_DAILY_SALES<br>（子：AFTER 親）<br>FACT_SALES → 日別"]
```

| タスクの決まり | 内容 |
|---|---|
| 作った直後は **止まっている**（suspended） | `ALTER TASK … RESUME` で動かし始める |
| 1回だけ試しに動かせる | `EXECUTE TASK 親のタスク`。親を動かすと、子も順に動く |
| 子のタスクも RESUME が必要 | 子が止まっていると、`EXECUTE TASK` でも子は飛ばされる |
| つながりを変えるときは、**先に親を止める** | 子を追加・作り直すときは、`ALTER TASK 親 SUSPEND` してから行う |
| タスクは **持ち主（オーナー）のロールの権限** で動く | 作ったロール（SYSADMIN）に、タスクを動かす権限が必要 |

### 2.2 ハンズオン：タスクを作る（10:45-11:15）

タスクを動かすには、アカウント全体の権限 **EXECUTE TASK** が必要です。これは ACCOUNTADMIN が SYSADMIN に与えます。

!!! handson "ハンズオン：親と子のタスクを作る"
    1. Workspaces で新しい SQL のファイル `15_tasks.sql` を作り、ウェアハウスを **TRAINING_WH** にする（ロールは SQL の中の `USE ROLE` で切り替える。ファイルのロールの選択は **ACCOUNTADMIN** にしておく）
    2. 下の SQL を上から順に実行する
    3. `SHOW TASKS` の結果で、2つのタスクの `state` が `suspended`（止まっている）であること、子の `predecessors` に親の名前があることを確認する

```sql
-- 15_tasks.sql：タスクを作る
-- (1) SYSADMIN にタスクを動かす権限を与える（ACCOUNTADMIN で1回だけ行う）
USE ROLE ACCOUNTADMIN;
GRANT EXECUTE TASK ON ACCOUNT TO ROLE SYSADMIN;

-- (2) ここからは SYSADMIN で作る
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- 親のタスク：毎日 6:00（日本時間）に、RAW から FACT_SALES へ差分を反映する
CREATE OR REPLACE TASK MART.TASK_LOAD_FACT_SALES
  WAREHOUSE = TRAINING_WH
  SCHEDULE = 'USING CRON 0 6 * * * Asia/Tokyo'
  COMMENT = 'RAW の受注・受注明細を FACT_SALES に反映する（毎日 6:00）'
AS
MERGE INTO SAMPLE_SHOJI.MART.FACT_SALES AS T
USING (
  SELECT
    I.ORDER_NO, I.LINE_NO, O.ORDER_DATE, O.CUSTOMER_CODE, I.PRODUCT_CODE,
    O.SALES_REP, I.QUANTITY, P.UNIT_PRICE, I.AMOUNT
  FROM SAMPLE_SHOJI.RAW.ORDER_ITEMS AS I
    INNER JOIN SAMPLE_SHOJI.RAW.ORDERS   AS O ON I.ORDER_NO = O.ORDER_NO
    INNER JOIN SAMPLE_SHOJI.RAW.PRODUCTS AS P ON I.PRODUCT_CODE = P.PRODUCT_CODE
) AS S
ON T.ORDER_NO = S.ORDER_NO AND T.LINE_NO = S.LINE_NO
WHEN MATCHED AND (
     T.ORDER_DATE    <> S.ORDER_DATE
  OR T.CUSTOMER_CODE <> S.CUSTOMER_CODE
  OR T.PRODUCT_CODE  <> S.PRODUCT_CODE
  OR T.SALES_REP IS DISTINCT FROM S.SALES_REP
  OR T.QUANTITY      <> S.QUANTITY
  OR T.UNIT_PRICE    <> S.UNIT_PRICE
  OR T.AMOUNT        <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_DATE    = S.ORDER_DATE,
  T.CUSTOMER_CODE = S.CUSTOMER_CODE,
  T.PRODUCT_CODE  = S.PRODUCT_CODE,
  T.SALES_REP     = S.SALES_REP,
  T.QUANTITY      = S.QUANTITY,
  T.UNIT_PRICE    = S.UNIT_PRICE,
  T.AMOUNT        = S.AMOUNT
WHEN NOT MATCHED THEN INSERT
  (ORDER_NO, LINE_NO, ORDER_DATE, CUSTOMER_CODE, PRODUCT_CODE, SALES_REP, QUANTITY, UNIT_PRICE, AMOUNT)
VALUES
  (S.ORDER_NO, S.LINE_NO, S.ORDER_DATE, S.CUSTOMER_CODE, S.PRODUCT_CODE, S.SALES_REP, S.QUANTITY, S.UNIT_PRICE, S.AMOUNT);

-- 子のタスク：親が終わったら、月別・分類別の集計テーブルを更新する
CREATE OR REPLACE TASK MART.TASK_MONTHLY_CATEGORY_SALES
  WAREHOUSE = TRAINING_WH
  COMMENT = 'FACT_SALES から月別・分類別の売上を反映する'
  AFTER MART.TASK_LOAD_FACT_SALES
AS
MERGE INTO SAMPLE_SHOJI.MART.MONTHLY_CATEGORY_SALES AS T
USING (
  SELECT
    D.YEAR_MONTH               AS SALES_MONTH,
    P.CATEGORY                 AS CATEGORY,
    COUNT(DISTINCT F.ORDER_NO) AS ORDER_COUNT,
    SUM(F.QUANTITY)            AS QUANTITY,
    SUM(F.AMOUNT)              AS AMOUNT
  FROM SAMPLE_SHOJI.MART.FACT_SALES AS F
    INNER JOIN SAMPLE_SHOJI.MART.DIM_DATE    AS D ON F.ORDER_DATE = D.DATE_DAY
    INNER JOIN SAMPLE_SHOJI.MART.DIM_PRODUCT AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE
  GROUP BY D.YEAR_MONTH, P.CATEGORY
) AS S
ON T.SALES_MONTH = S.SALES_MONTH AND T.CATEGORY = S.CATEGORY
WHEN MATCHED AND (
     T.ORDER_COUNT <> S.ORDER_COUNT
  OR T.QUANTITY    <> S.QUANTITY
  OR T.AMOUNT      <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_COUNT = S.ORDER_COUNT,
  T.QUANTITY    = S.QUANTITY,
  T.AMOUNT      = S.AMOUNT,
  T.UPDATED_AT  = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT
  (SALES_MONTH, CATEGORY, ORDER_COUNT, QUANTITY, AMOUNT, UPDATED_AT)
VALUES
  (S.SALES_MONTH, S.CATEGORY, S.ORDER_COUNT, S.QUANTITY, S.AMOUNT, CURRENT_TIMESTAMP());

SHOW TASKS IN SCHEMA SAMPLE_SHOJI.MART;
```

> タスクの中の SQL では、`SAMPLE_SHOJI.MART.FACT_SALES` のように **データベース名から書きます**。タスクは、作ったときの `USE SCHEMA` を覚えていないことがあるため、名前を省略すると「テーブルが見つからない」エラーになることがあります。

### 2.3 ハンズオン：試しに動かして、履歴を見る（11:15-11:40）

RAW の明細を1行直して（数量の訂正）、タスクで反映されることを確かめます。

!!! handson "ハンズオン：タスクを1回動かし、実行履歴を確認する"
    1. `15_tasks.sql` に続けて、下の (3)〜(5) を実行する
    2. (5) の結果で、2つのタスクの `STATE` が `SUCCEEDED` になるまで、少し待ってから何回か実行し直す（親 → 子の順に動くので、1分ほどかかることがある）
    3. (6) で、FACT_SALES と集計テーブルに訂正が反映されたことを確認する
    4. 左のメニューの **Transformation** » **Tasks** を開き、タスクの実行が一覧に表示されることを確認する（個々の実行を見るには、表示の切り替えで **Task Runs** を選ぶ）
    5. 左のメニューの **Catalog** » **Explorer** で `SAMPLE_SHOJI` → `MART` → **Tasks** → `TASK_LOAD_FACT_SALES` を開き、**Graph**（つながりの図）と **Run History**（実行履歴）のタブを見る

```sql
-- (3) RAW の明細を訂正する（SO202600520 の4行目：数量 2 → 3）
UPDATE SAMPLE_SHOJI.RAW.ORDER_ITEMS
SET QUANTITY = 3, AMOUNT = 2100
WHERE ORDER_NO = 'SO202600520' AND LINE_NO = 4;

-- (4) 子のタスクを動く状態にしてから、親を1回だけ実行する
--     （EXECUTE TASK は、止まっている子のタスクを飛ばすため）
ALTER TASK SAMPLE_SHOJI.MART.TASK_MONTHLY_CATEGORY_SALES RESUME;
EXECUTE TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES;

-- (5) 直近1時間のタスクの実行履歴
SELECT NAME, STATE, SCHEDULED_TIME, COMPLETED_TIME, ERROR_MESSAGE
FROM TABLE(SAMPLE_SHOJI.INFORMATION_SCHEMA.TASK_HISTORY(
  SCHEDULED_TIME_RANGE_START => DATEADD(HOUR, -1, CURRENT_TIMESTAMP())
))
ORDER BY SCHEDULED_TIME DESC;

-- (6) 反映の確認
SELECT ORDER_NO, LINE_NO, QUANTITY, AMOUNT
FROM SAMPLE_SHOJI.MART.FACT_SALES
WHERE ORDER_NO = 'SO202600520' AND LINE_NO = 4;          -- 3、2100

SELECT * FROM SAMPLE_SHOJI.MART.MONTHLY_CATEGORY_SALES
WHERE SALES_MONTH = '2026-10' AND CATEGORY = '事務用品';  -- 26、507、292720
```

| タスクの状態（STATE） | 意味 |
|---|---|
| `SCHEDULED` | 次に動く予定（まだ動いていない） |
| `EXECUTING` | 実行中 |
| `SUCCEEDED` | 成功 |
| `FAILED` | 失敗。`ERROR_MESSAGE` に理由が入る |
| `SKIPPED` | 飛ばされた（前の実行がまだ終わっていない、子が止まっていた など） |
| `CANCELLED` | 取り消された |

画面での見方は、公式の [Viewing tasks and task graphs in Snowsight](https://docs.snowflake.com/en/user-guide/ui-snowsight-tasks) で確認してください。画面の実行履歴は、直近7日分です。

#### 失敗したときの調べ方

1. `TASK_HISTORY` の `ERROR_MESSAGE` を見る
2. 履歴の `QUERY_ID` を、**Monitoring** の **Query History**（クエリの履歴）で探し、どの SQL がどこで失敗したかを見る
3. 原因を直したら、`EXECUTE TASK` でもう一度動かす。MERGE は冪等なので、**途中まで反映されていても、そのまま再実行してよい**

よくある失敗の原因：

| エラーの内容 | 原因 | 直し方 |
|---|---|---|
| `Cannot execute task, EXECUTE TASK privilege must be granted to owner role` | 持ち主のロールに EXECUTE TASK の権限がない | 2.2 の (1) を実行する |
| `Object ... does not exist or not authorized` | タスクの中のテーブル名が省略されている、またはロールに権限がない | `データベース.スキーマ.テーブル` で書く |
| `Duplicate row detected during DML action` | MERGE の USING に、同じキーの行が2行以上ある | USING の SELECT をキーで一意にする |

### 2.4 スケジュールで動かす・止める（11:40-12:00）

試しの実行が成功したら、スケジュールで動かし始めます。親のタスクを RESUME すると、次の 6:00 から毎日動きます。

```sql
-- 子 → 親の順に RESUME する（子はすでに RESUME 済み）
ALTER TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES RESUME;

-- state が started になっていることを確認する
SHOW TASKS IN SCHEMA SAMPLE_SHOJI.MART;

-- 次に動く予定を確認する（STATE が SCHEDULED の行の SCHEDULED_TIME）
SELECT NAME, STATE, SCHEDULED_TIME
FROM TABLE(SAMPLE_SHOJI.INFORMATION_SCHEMA.TASK_HISTORY(
  SCHEDULED_TIME_RANGE_START => DATEADD(HOUR, -1, CURRENT_TIMESTAMP())
))
WHERE STATE = 'SCHEDULED';
```

| 操作 | SQL |
|---|---|
| つながっているタスクを、まとめて動く状態にする | `SELECT SYSTEM$TASK_DEPENDENTS_ENABLE('SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES');` |
| 定期実行を止める（親を止めれば、つながり全体が動かなくなる） | `ALTER TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES SUSPEND;` |
| スケジュールを変える（先に親を止める） | `ALTER TASK … SUSPEND;` → `ALTER TASK … SET SCHEDULE = 'USING CRON 0 7 * * * Asia/Tokyo';` → `ALTER TASK … RESUME;` |

!!! warning "研修が終わったら、タスクを止める"
    毎日 6:00 に TRAINING_WH が動き、そのたびに最低60秒分のクレジットを使います。課題で動作を確認したら、**この回の最後に親のタスクを SUSPEND** してください。

---

## 【13:00-14:30】 セクション3: ロールと権限

### 3.1 ロールによる権限の考え方（13:00-13:25）

Snowflake では、権限は **ロール** に与え、ロールを **ユーザー** に与えます（ユーザーに直接権限を与えることはしません）。

```mermaid
flowchart LR
  P1["権限<br>SELECT（MART のテーブル）"] --> R["ロール<br>ANALYST_ROLE"]
  P2["権限<br>USAGE（TRAINING_WH）"] --> R
  R --> U1["ユーザー<br>分析担当 A"]
  R --> U2["ユーザー<br>分析担当 B"]
```

人が入れ替わっても、ロールを付け替えるだけで済みます。「分析担当」「データの読み込み担当」のように、**仕事の役割ごとにロールを作る** のが基本です。

#### システムのロールの階層

ロールは、別のロールに与えることができます。与えられた側のロールは、与えたロールの権限をすべて **引き継ぎます**。

```mermaid
flowchart TB
  AA["ACCOUNTADMIN<br>アカウントの管理"]
  SA["SECURITYADMIN<br>権限の管理（GRANT）"]
  UA["USERADMIN<br>ユーザー・ロールの作成"]
  SY["SYSADMIN<br>ウェアハウス・データベースの作成"]
  AN["ANALYST_ROLE<br>（この回で作る）"]
  PU["PUBLIC<br>全員"]
  AA --> SA
  AA --> SY
  SA --> UA
  SY --> AN
  UA --> PU
  AN --> PU
```

（矢印は「上のロールが、下のロールの権限を引き継ぐ」ことを表します。）

| ロール | 主な役割 |
|---|---|
| ACCOUNTADMIN | アカウント全体の管理。請求、リソースモニターなど。使う人を最小限にする |
| SECURITYADMIN | すべてのオブジェクトの権限を GRANT・REVOKE できる |
| USERADMIN | ユーザーとロールを作る |
| SYSADMIN | ウェアハウス・データベースなどを作る。**自分で作ったロールは SYSADMIN の下につなぐ** のが推奨 |
| PUBLIC | すべてのユーザーが持つ |

自分で作ったロールを SYSADMIN の下につなぐと、SYSADMIN がそのロールで作られたものも管理できます。つながないと、そのロールで作ったテーブルを SYSADMIN が見られない、ということが起きます。

#### 主な権限

| 権限 | 対象 | 意味 |
|---|---|---|
| `USAGE` | ウェアハウス | そのウェアハウスで SQL を実行できる |
| `OPERATE` | ウェアハウス | 止める・動かす |
| `USAGE` | データベース、スキーマ | 中に入れる（中のテーブルを読むには、これが必要） |
| `SELECT` | テーブル、ビュー | 読む |
| `INSERT` / `UPDATE` / `DELETE` | テーブル | 書き込む |
| `CREATE TABLE` / `CREATE VIEW` | スキーマ | その中にテーブル・ビューを作る |
| `OWNERSHIP` | すべて | 持ち主。作ったロールが持つ |

テーブルを読むには、**ウェアハウスの USAGE、データベースの USAGE、スキーマの USAGE、テーブルの SELECT** がすべて必要です。どれか1つでも欠けると、「存在しないか、権限がない」というエラーになります。

### 3.2 ハンズオン：分析担当のロールを作る（13:25-14:05）

分析担当は、**MART のテーブルとビューを読むだけ** で、RAW は見られない、書き込みもできない、というロールを作ります。必要な権限だけを与えることを、**最小権限の原則** と呼びます。

!!! handson "ハンズオン：ANALYST_ROLE を作り、権限を確かめる"
    1. Workspaces で新しい SQL のファイル `15_roles.sql` を作り、ウェアハウスを **TRAINING_WH**、ファイルのロールの選択を **ACCOUNTADMIN** にする
    2. `SELECT CURRENT_USER();` を実行し、自分のユーザー名を確認する
    3. 下の SQL の `ここに自分のユーザー名` を、2. で確認したユーザー名に書き換えてから、上から順に実行する
    4. (5) の確認の SQL を1文ずつ実行し、読めるもの・読めないものを確かめる

```sql
-- 15_roles.sql：分析担当のロールを作る

-- (1) ロールを作る（ロールの作成は USERADMIN の仕事）
USE ROLE USERADMIN;
CREATE ROLE IF NOT EXISTS ANALYST_ROLE
  COMMENT = '分析担当：MART を読むだけ';

-- (2) ロールの階層につなぐ・自分に与える
GRANT ROLE ANALYST_ROLE TO ROLE SYSADMIN;
GRANT ROLE ANALYST_ROLE TO USER ここに自分のユーザー名;

-- (3) 権限を与える（権限の管理は SECURITYADMIN の仕事）
USE ROLE SECURITYADMIN;
GRANT USAGE ON WAREHOUSE TRAINING_WH TO ROLE ANALYST_ROLE;
GRANT USAGE ON DATABASE SAMPLE_SHOJI TO ROLE ANALYST_ROLE;
GRANT USAGE ON SCHEMA SAMPLE_SHOJI.MART TO ROLE ANALYST_ROLE;
GRANT SELECT ON ALL TABLES IN SCHEMA SAMPLE_SHOJI.MART TO ROLE ANALYST_ROLE;
GRANT SELECT ON ALL VIEWS IN SCHEMA SAMPLE_SHOJI.MART TO ROLE ANALYST_ROLE;

-- (4) これから MART に作られるテーブル・ビューも、自動で読めるようにする（将来の権限）
GRANT SELECT ON FUTURE TABLES IN SCHEMA SAMPLE_SHOJI.MART TO ROLE ANALYST_ROLE;
GRANT SELECT ON FUTURE VIEWS IN SCHEMA SAMPLE_SHOJI.MART TO ROLE ANALYST_ROLE;

-- 与えた権限の一覧
SHOW GRANTS TO ROLE ANALYST_ROLE;

-- (5) 分析担当のロールで確かめる
USE ROLE ANALYST_ROLE;
USE WAREHOUSE TRAINING_WH;

-- 読める（結果が返る）
SELECT SALES_MONTH, CATEGORY, AMOUNT
FROM SAMPLE_SHOJI.MART.MONTHLY_CATEGORY_SALES
WHERE SALES_MONTH = '2026-11'
ORDER BY AMOUNT DESC;

-- 読めない（RAW のスキーマの USAGE がない）→ エラーになる
SELECT COUNT(*) FROM SAMPLE_SHOJI.RAW.ORDERS;

-- 書き込めない（INSERT の権限がない）→ エラーになる
DELETE FROM SAMPLE_SHOJI.MART.MONTHLY_CATEGORY_SALES WHERE SALES_MONTH = '2026-11';
```

(5) の結果：

| SQL | 結果 |
|---|---|
| MONTHLY_CATEGORY_SALES の SELECT | 2026-11 の4行（家具 20940、OA用品 19600、ファイル 6600、紙製品 5500）が返る |
| RAW.ORDERS の SELECT | `Schema 'SAMPLE_SHOJI.RAW' does not exist or not authorized.` のようなエラー |
| DELETE | 権限が足りない、という意味のエラー（`Insufficient privileges to operate on table …` など） |

> 権限がないとき、Snowflake は「存在しないか、権限がない（does not exist or not authorized）」と表示します。**存在を知られること自体を防ぐ** ためです。このエラーが出たら、名前の間違いと権限の不足の両方を疑ってください。

!!! note "将来の権限（FUTURE GRANTS）"
    `GRANT SELECT ON ALL TABLES` は、**今あるテーブル** にだけ効きます。あとで作ったテーブルは、もう一度 GRANT しないと読めません。
    `ON FUTURE TABLES` を一緒に与えておくと、これから作られるテーブルにも自動で権限が付きます。課題1で作る DAILY_SALES も、これで分析担当が読めるようになります。
    ただし、`CREATE OR REPLACE` で作り直したテーブルにも将来の権限は付きますが、作り直す前に個別に与えていた権限は消えるので注意します。

### 3.3 権限の設計（14:05-14:30）

実務では、ロールと権限を表にまとめてから作ります。

| ロール | 使う人 | ウェアハウス | RAW | MART |
|---|---|---|---|---|
| LOADER_ROLE | データの読み込みの処理 | LOAD_WH の USAGE | 読み書き | — |
| TRANSFORM_ROLE | 変換処理（タスクの持ち主） | TRANSFORM_WH の USAGE | 読む | 読み書き、テーブルの作成 |
| ANALYST_ROLE | 分析担当 | BI_WH の USAGE | — | 読む |
| BI_ROLE | BI ツールの接続用ユーザー | BI_WH の USAGE | — | 読む（ビューだけ） |

| 設計のポイント | 理由 |
|---|---|
| 役割ごとにウェアハウスを分ける | 誰がどれだけ使ったか（費用）がわかる。重い処理が分析を遅くしない |
| ACCOUNTADMIN を普段使わない | 間違えたときの影響が大きい。持ち主が ACCOUNTADMIN になったものは、ほかのロールで扱いにくい |
| 自分で作ったロールは SYSADMIN の下につなぐ | 管理者が全体を見られるようにする |
| 個人の名前ではなく、役割の名前でロールを作る | 人の異動のときに、ロールを付け替えるだけで済む |

```sql
-- 参考：権限を取り消す（REVOKE）
-- USE ROLE SECURITYADMIN;
-- REVOKE SELECT ON ALL TABLES IN SCHEMA SAMPLE_SHOJI.MART FROM ROLE ANALYST_ROLE;

-- あるテーブルに、誰がどんな権限を持っているか
USE ROLE SECURITYADMIN;
SHOW GRANTS ON TABLE SAMPLE_SHOJI.MART.MONTHLY_CATEGORY_SALES;
```

---

## 【14:30-16:00】 セクション4: コストの管理とタイムトラベル

### 4.1 コストのかかるところ（14:30-14:45）

| 費用 | かかるとき | 抑える方法 |
|---|---|---|
| ウェアハウス | 動いている時間 × サイズ（動き出すたびに最低60秒分） | 小さいサイズ、短い自動停止、使わない時間のタスクを止める |
| サーバーレスの機能 | サーバーレスのタスク、AI の機能など、Snowflake が自動で計算機を用意する機能 | 使う機能と回数を絞る |
| ストレージ | 保存しているデータの量（タイムトラベルで残している過去のデータも含む） | 不要なテーブルを消す、一時的なテーブルは TRANSIENT にする |
| クラウドサービス層 | SQL の解析など | 通常はほとんどかからない |

ウェアハウスの使った量は、SQL でも確認できます（ACCOUNTADMIN が必要。数時間の遅れがあります）。

```sql
USE ROLE ACCOUNTADMIN;
SELECT
  WAREHOUSE_NAME,
  DATE_TRUNC('DAY', START_TIME) AS USAGE_DATE,
  SUM(CREDITS_USED)             AS CREDITS
FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
WHERE START_TIME >= DATEADD(DAY, -7, CURRENT_TIMESTAMP())
GROUP BY WAREHOUSE_NAME, USAGE_DATE
ORDER BY USAGE_DATE, WAREHOUSE_NAME;
```

画面では、左のメニューの **Admin** » **Cost management** で確認できます。

### 4.2 ハンズオン：リソースモニターを作る（14:45-15:10）

**リソースモニター** は、ウェアハウスが使ったクレジットを数え、決めた量に近づいたら **通知** したり、ウェアハウスを **止めたり** する仕組みです。作れるのは **ACCOUNTADMIN** だけです。

公式の [Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account) の「トライアルで使えない機能」には、リソースモニターは挙がっていません（2026-12-09 時点）。作れない場合は、画面の表示に従ってください。

| 設定 | 意味 |
|---|---|
| `CREDIT_QUOTA` | 期間ごとに使ってよいクレジットの量 |
| `FREQUENCY` | 数え直す間隔（`DAILY`・`WEEKLY`・`MONTHLY` など） |
| `START_TIMESTAMP` | 数え始める日時（`IMMEDIATELY` はすぐ） |
| `TRIGGERS ON n PERCENT DO NOTIFY` | n% に達したら通知する |
| `… DO SUSPEND` | n% に達したら、**実行中のクエリが終わってから** ウェアハウスを止める |
| `… DO SUSPEND_IMMEDIATE` | n% に達したら、**実行中のクエリを取り消して** すぐに止める |

!!! handson "ハンズオン：TRAINING_WH にリソースモニターを付ける"
    1. Workspaces で新しい SQL のファイル `15_cost.sql` を作り、ロールを **ACCOUNTADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を実行する
    3. 左のメニューの **Admin** » **Cost management** を開き、**Resource Monitors** に `TRAINING_RM` が表示されることを確認する

```sql
-- 15_cost.sql：リソースモニターを作り、TRAINING_WH に付ける
USE ROLE ACCOUNTADMIN;

CREATE OR REPLACE RESOURCE MONITOR TRAINING_RM
  WITH CREDIT_QUOTA = 10
  FREQUENCY = MONTHLY
  START_TIMESTAMP = IMMEDIATELY
  TRIGGERS
    ON 80 PERCENT DO NOTIFY
    ON 100 PERCENT DO SUSPEND
    ON 110 PERCENT DO SUSPEND_IMMEDIATE;

ALTER WAREHOUSE TRAINING_WH SET RESOURCE_MONITOR = TRAINING_RM;

-- 確認（credit_quota、used_credits、remaining_credits が表示される）
SHOW RESOURCE MONITORS;
SHOW WAREHOUSES LIKE 'TRAINING_WH';   -- resource_monitor の列が TRAINING_RM
```

- 1か月に10クレジット（XSMALL なら約10時間分）を超えそうになったら通知し、超えたら止まる設定です
- リソースモニターは、**ウェアハウスにだけ** 効きます。サーバーレスのタスクや AI の機能などの使った量は止められません
- 通知のメールを受け取るには、プロフィールでメールアドレスの確認（verify）が済んでいる必要があります
- 画面からも作れます（**Admin** » **Cost management** » **Resource Monitors** » **+ Resource Monitor**）。最新の手順は公式の [Working with resource monitors](https://docs.snowflake.com/en/user-guide/resource-monitors) で確認してください

!!! note "止まったウェアハウスを動かすには"
    リソースモニターで止まったウェアハウスは、クレジットの量を増やすか、次の期間（この例では翌月）になるまで、動き出しません。実務では、止まると業務に影響が出るウェアハウス（毎朝の集計など）は、通知だけにして、担当者が判断する設定にすることもあります。

### 4.3 ハンズオン：タイムトラベルで元に戻す（15:10-15:45）

**タイムトラベル** は、テーブルの **過去の状態** を読んだり、消したテーブルを戻したりできる機能です。間違えて消した・更新したデータを取り戻せます。

| 項目 | 内容 |
|---|---|
| 戻れる期間 | 初期値は **1日**。Standard エディションは最大1日、Enterprise エディション以上は最大90日まで延ばせる（延ばすとストレージの費用が増える） |
| 過去を読む | `AT (OFFSET => -秒数)`、`AT (TIMESTAMP => 日時)`、`BEFORE (STATEMENT => 'クエリ ID')` |
| 消したテーブルを戻す | `UNDROP TABLE テーブル名` |
| 過去の状態を別のテーブルにする | `CREATE TABLE 新しい名前 CLONE 元の名前 AT (…)` |

!!! handson "ハンズオン：間違えて消した行を、タイムトラベルで戻す"
    1. Workspaces で新しい SQL のファイル `15_timetravel.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の (1)〜(3) を1文ずつ実行する。(3) の結果の **クエリ ID**（`01b2c3d4-…` のような文字列）を控える
    3. (4) の `ここに控えたクエリ ID` を書き換えて、(4)〜(6) を実行する

```sql
-- 15_timetravel.sql：間違えて消した行を戻す
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- (1) 今の行数（136）
SELECT COUNT(*) FROM MART.MONTHLY_CATEGORY_SALES;

-- (2) 間違えて 2026-10 の行を消してしまった
DELETE FROM MART.MONTHLY_CATEGORY_SALES WHERE SALES_MONTH = '2026-10';

-- (3) 直前に実行したクエリ（DELETE）の ID を表示する
SELECT LAST_QUERY_ID();

-- (4) DELETE を実行する前の状態を読む（136 になる）
SELECT COUNT(*)
FROM MART.MONTHLY_CATEGORY_SALES BEFORE (STATEMENT => 'ここに控えたクエリ ID');

-- (5) 消した行だけを、DELETE の前の状態から戻す
INSERT INTO MART.MONTHLY_CATEGORY_SALES
SELECT *
FROM MART.MONTHLY_CATEGORY_SALES BEFORE (STATEMENT => 'ここに控えたクエリ ID')
WHERE SALES_MONTH = '2026-10';

-- (6) 戻ったことを確認する（136）
SELECT COUNT(*) FROM MART.MONTHLY_CATEGORY_SALES;
```

> (3) で `LAST_QUERY_ID()` の結果が DELETE のものでなかった場合（別の SQL を間に実行した場合など）は、左のメニューの **Monitoring** の **Query History** で DELETE の行を探し、そのクエリ ID を使います。

次に、テーブルを丸ごと消して戻します。練習用に、**クローン**（コピー）を作ってから消します。

```sql
-- (7) 練習用のコピーを作る（クローン：作った時点ではデータを複製しないので、すぐにでき、ストレージの費用もかからない）
CREATE OR REPLACE TABLE MART.DIM_PRODUCT_WORK CLONE MART.DIM_PRODUCT;

-- (8) 消す
DROP TABLE MART.DIM_PRODUCT_WORK;
SELECT COUNT(*) FROM MART.DIM_PRODUCT_WORK;   -- エラー（テーブルがない）

-- (9) 戻す
UNDROP TABLE MART.DIM_PRODUCT_WORK;
SELECT COUNT(*) FROM MART.DIM_PRODUCT_WORK;   -- 30

-- (10) 5分前の状態のテーブルを、別の名前で作る（5分以内に作ったテーブルなどでは、エラーになることがある）
CREATE OR REPLACE TABLE MART.MONTHLY_CATEGORY_SALES_5MIN_AGO
  CLONE MART.MONTHLY_CATEGORY_SALES AT (OFFSET => -60 * 5);

-- (11) 練習用のテーブルを片付ける
DROP TABLE IF EXISTS MART.DIM_PRODUCT_WORK;
DROP TABLE IF EXISTS MART.MONTHLY_CATEGORY_SALES_5MIN_AGO;
```

!!! warning "タイムトラベルはバックアップの代わりではない"
    戻れるのは決められた期間（初期値1日）の中だけです。`CREATE OR REPLACE TABLE` で作り直したテーブルの前の状態も、同じ期間の中でしか戻せません。
    期間を過ぎたデータは、さらに7日間 **Fail-safe**（フェイルセーフ）という領域に残りますが、これは Snowflake のサポートが障害のときに使うもので、利用者が自分で戻すことはできません。

### 4.4 データの共有（参考）（15:45-16:00）

Snowflake には、データを **コピーせずに** 別の Snowflake アカウントと共有する仕組みがあります。

| 仕組み | 内容 | 使われる場面 |
|---|---|---|
| **Secure Data Sharing**（データの共有） | 自分のアカウントのテーブル・ビューを、相手のアカウントから読めるようにする。データはコピーされず、相手は自分のウェアハウスで読む | グループ会社や仕入先と、在庫・売上のデータを共有する |
| **Snowflake Marketplace** | 外部の会社が公開しているデータ（気象、人口、経済の統計など）を、自分のアカウントに取り込まずに使う | 売上と天気の関係を分析する |

!!! note "参考：データの共有"
    データの共有は、相手も Snowflake のアカウントを持っている必要があり、この研修では扱いません。仕組みは公式の [About Secure Data Sharing](https://docs.snowflake.com/en/user-guide/data-sharing-intro) で確認できます。

!!! handson "ハンズオン：この回の後片付け"
    1. 課題1が終わったら、`ALTER TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES SUSPEND;` を実行して、タスクを止める
    2. `SHOW TASKS IN SCHEMA SAMPLE_SHOJI.MART;` で、親のタスクの `state` が `suspended` になっていることを確認する
    3. データベースとウェアハウスは、トライアルの期間内であれば総合演習（#22）でも使えるので、削除しない

---

## 【16:00-18:00】 課題

### 課題1: 日別の売上集計テーブルを MERGE で更新し、タスクで定期実行する（70分）

次の条件で、日別の売上集計テーブルと、それを更新するタスクを作ってください。

1. テーブル `MART.DAILY_SALES`（列：`SALES_DATE`、`ORDER_COUNT`、`QUANTITY`、`AMOUNT`、`UPDATED_AT`。1行＝1日。売上のない日は行を作らない）
2. FACT_SALES から日別に集計して反映する MERGE を書き、**手で1回実行** する。何行追加されるか確認する
3. 2. の MERGE を本体にした子のタスク `MART.TASK_DAILY_SALES` を、`TASK_LOAD_FACT_SALES` の後に動くように追加する（親を止めてから追加し、最後に動く状態に戻す）
4. 下のデータを RAW に追加し、親のタスクを `EXECUTE TASK` で1回動かす。3つのタスクの結果と、DAILY_SALES の 2026-11-04・2026-11-05 の行を確認する
5. 確認が終わったら、親のタスクを止める

```sql
-- 課題1で追加するデータ
INSERT INTO SAMPLE_SHOJI.RAW.ORDERS (ORDER_NO, CUSTOMER_CODE, ORDER_DATE, SALES_REP) VALUES
  ('SO202600524', 'C031', '2026-11-05', '伊藤');

INSERT INTO SAMPLE_SHOJI.RAW.ORDER_ITEMS (ORDER_NO, LINE_NO, PRODUCT_CODE, QUANTITY, AMOUNT) VALUES
  ('SO202600524', 1, 'P010', 30, 6600),   -- 11月5日の新しい受注
  ('SO202600523', 3, 'P020',  5, 1900);   -- 11月4日の受注に明細を追加
```

<details markdown>
<summary>解答例</summary>

```sql
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- 1. テーブル
CREATE TABLE IF NOT EXISTS MART.DAILY_SALES (
  SALES_DATE  DATE          NOT NULL,
  ORDER_COUNT NUMBER(9,0)   NOT NULL,
  QUANTITY    NUMBER(12,0)  NOT NULL,
  AMOUNT      NUMBER(14,0)  NOT NULL,
  UPDATED_AT  TIMESTAMP_LTZ NOT NULL,
  CONSTRAINT PK_DAILY_SALES PRIMARY KEY (SALES_DATE)
)
COMMENT = '日別の売上（MERGE で差分を反映）';

-- 2. 手で1回実行する MERGE（タスクの本体と同じ）
MERGE INTO SAMPLE_SHOJI.MART.DAILY_SALES AS T
USING (
  SELECT
    ORDER_DATE               AS SALES_DATE,
    COUNT(DISTINCT ORDER_NO) AS ORDER_COUNT,
    SUM(QUANTITY)            AS QUANTITY,
    SUM(AMOUNT)              AS AMOUNT
  FROM SAMPLE_SHOJI.MART.FACT_SALES
  GROUP BY ORDER_DATE
) AS S
ON T.SALES_DATE = S.SALES_DATE
WHEN MATCHED AND (
     T.ORDER_COUNT <> S.ORDER_COUNT
  OR T.QUANTITY    <> S.QUANTITY
  OR T.AMOUNT      <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_COUNT = S.ORDER_COUNT,
  T.QUANTITY    = S.QUANTITY,
  T.AMOUNT      = S.AMOUNT,
  T.UPDATED_AT  = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT
  (SALES_DATE, ORDER_COUNT, QUANTITY, AMOUNT, UPDATED_AT)
VALUES
  (S.SALES_DATE, S.ORDER_COUNT, S.QUANTITY, S.AMOUNT, CURRENT_TIMESTAMP());
-- → number of rows inserted: 423、number of rows updated: 0

-- 3. 子のタスクを追加する（先に親を止める）
ALTER TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES SUSPEND;

CREATE OR REPLACE TASK MART.TASK_DAILY_SALES
  WAREHOUSE = TRAINING_WH
  COMMENT = 'FACT_SALES から日別の売上を反映する'
  AFTER MART.TASK_LOAD_FACT_SALES
AS
MERGE INTO SAMPLE_SHOJI.MART.DAILY_SALES AS T
USING (
  SELECT
    ORDER_DATE               AS SALES_DATE,
    COUNT(DISTINCT ORDER_NO) AS ORDER_COUNT,
    SUM(QUANTITY)            AS QUANTITY,
    SUM(AMOUNT)              AS AMOUNT
  FROM SAMPLE_SHOJI.MART.FACT_SALES
  GROUP BY ORDER_DATE
) AS S
ON T.SALES_DATE = S.SALES_DATE
WHEN MATCHED AND (
     T.ORDER_COUNT <> S.ORDER_COUNT
  OR T.QUANTITY    <> S.QUANTITY
  OR T.AMOUNT      <> S.AMOUNT
) THEN UPDATE SET
  T.ORDER_COUNT = S.ORDER_COUNT,
  T.QUANTITY    = S.QUANTITY,
  T.AMOUNT      = S.AMOUNT,
  T.UPDATED_AT  = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT
  (SALES_DATE, ORDER_COUNT, QUANTITY, AMOUNT, UPDATED_AT)
VALUES
  (S.SALES_DATE, S.ORDER_COUNT, S.QUANTITY, S.AMOUNT, CURRENT_TIMESTAMP());

-- つながっている子をまとめて動く状態にする（親も動く状態になる）
SELECT SYSTEM$TASK_DEPENDENTS_ENABLE('SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES');
SHOW TASKS IN SCHEMA SAMPLE_SHOJI.MART;   -- 3つとも started

-- 4. データを追加して、親を1回動かす
INSERT INTO SAMPLE_SHOJI.RAW.ORDERS (ORDER_NO, CUSTOMER_CODE, ORDER_DATE, SALES_REP) VALUES
  ('SO202600524', 'C031', '2026-11-05', '伊藤');

INSERT INTO SAMPLE_SHOJI.RAW.ORDER_ITEMS (ORDER_NO, LINE_NO, PRODUCT_CODE, QUANTITY, AMOUNT) VALUES
  ('SO202600524', 1, 'P010', 30, 6600),
  ('SO202600523', 3, 'P020',  5, 1900);

EXECUTE TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES;

-- 実行履歴（3つとも SUCCEEDED になるまで、少し待って実行し直す）
SELECT NAME, STATE, SCHEDULED_TIME, COMPLETED_TIME, ERROR_MESSAGE
FROM TABLE(SAMPLE_SHOJI.INFORMATION_SCHEMA.TASK_HISTORY(
  SCHEDULED_TIME_RANGE_START => DATEADD(HOUR, -1, CURRENT_TIMESTAMP())
))
ORDER BY SCHEDULED_TIME DESC;

-- 結果の確認
SELECT * FROM SAMPLE_SHOJI.MART.DAILY_SALES
WHERE SALES_DATE >= '2026-11-01'
ORDER BY SALES_DATE;

SELECT COUNT(*), SUM(AMOUNT) FROM SAMPLE_SHOJI.MART.DAILY_SALES;   -- 424、42646180

-- 5. 止める
ALTER TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES SUSPEND;
```

DAILY_SALES の11月の行（UPDATED_AT は省略）：

| SALES_DATE | ORDER_COUNT | QUANTITY | AMOUNT | 変化 |
|---|---|---|---|---|
| 2026-11-02 | 2 | 32 | 31700 | 変わらない |
| 2026-11-04 | 1 | 9 | 22840 | 更新（明細の追加で 4 → 9、20940 → 22840） |
| 2026-11-05 | 1 | 30 | 6600 | 追加 |

各タスクで反映された行数（タスクの中の MERGE の結果。Query History で確認できる）：

| タスク | 追加 | 更新 |
|---|---|---|
| TASK_LOAD_FACT_SALES（FACT_SALES） | 2 | 0 |
| TASK_MONTHLY_CATEGORY_SALES（月別・分類別） | 1（2026-11 の事務用品） | 1（2026-11 の紙製品） |
| TASK_DAILY_SALES（日別） | 1（2026-11-05） | 1（2026-11-04） |

**確認ポイント**

- [ ] 2. の MERGE をもう一度実行すると、追加・更新とも0行になる（冪等になっている）
- [ ] 子のタスクを追加する前に親を止めている（止めずに作ると、エラーになる）
- [ ] DAILY_SALES の金額の合計（42,646,180）が、FACT_SALES の金額の合計と一致する
- [ ] 最後に親のタスクを止めている

</details>

### 課題2: 処理の設計書を書く（30分）

課題1で作った処理（3つのタスク）について、運用する人に渡す **処理の設計書** を書いてください。次の項目を入れます。

1. 処理の目的
2. 入力（読むテーブル）と出力（書くテーブル）
3. 実行のタイミングと順番
4. 失敗したときの確認方法と、再実行の方法
5. 注意点（反映できないこと、権限、費用）

<details markdown>
<summary>解答例</summary>

**処理名：売上の集計テーブルの日次更新**

**1. 目的**

受注システムから RAW に読み込まれた受注・受注明細を、分析用の売上のファクトと集計テーブルに毎朝反映し、分析担当と BI ツールが前日までの売上を見られるようにする。

**2. 入力と出力**

| タスク | 入力 | 出力 | 方法 |
|---|---|---|---|
| TASK_LOAD_FACT_SALES | RAW.ORDERS、RAW.ORDER_ITEMS、RAW.PRODUCTS | MART.FACT_SALES | MERGE（キー：受注番号＋行番号） |
| TASK_MONTHLY_CATEGORY_SALES | MART.FACT_SALES、MART.DIM_DATE、MART.DIM_PRODUCT | MART.MONTHLY_CATEGORY_SALES | MERGE（キー：年月＋分類） |
| TASK_DAILY_SALES | MART.FACT_SALES | MART.DAILY_SALES | MERGE（キー：日付） |

**3. 実行のタイミングと順番**

```mermaid
flowchart LR
  A["RAW への読み込み<br>（5:30 までに完了）"] --> B["TASK_LOAD_FACT_SALES<br>毎日 6:00（日本時間）"]
  B --> C["TASK_MONTHLY_CATEGORY_SALES"]
  B --> D["TASK_DAILY_SALES"]
```

- 親は CRON `0 6 * * * Asia/Tokyo`。2つの子は親の成功後に動く（子どうしの順番は決まっていない）
- 実行するウェアハウス：TRAINING_WH（XSMALL）。タスクの持ち主：SYSADMIN

**4. 失敗したときの確認と再実行**

| 手順 | 内容 |
|---|---|
| 確認 | `INFORMATION_SCHEMA.TASK_HISTORY` で STATE が FAILED のタスクと ERROR_MESSAGE を見る。画面は Transformation » Tasks、または Catalog » Explorer のタスクの Run History |
| 原因の調査 | QUERY_ID を Monitoring の Query History で開き、失敗した SQL を確認する |
| 再実行 | 原因を直してから `EXECUTE TASK SAMPLE_SHOJI.MART.TASK_LOAD_FACT_SALES;`。すべて MERGE で冪等なので、途中まで反映されていても、親からそのまま再実行してよい |
| 再実行後の確認 | FACT_SALES と DAILY_SALES の金額の合計が一致すること |

**5. 注意点**

- RAW から削除された行は FACT_SALES から削除されない（取消の反映は別途検討）
- 商品の単価は、反映した時点の RAW.PRODUCTS の値が入る。単価が変わった後に昔の明細が直されると、単価の列だけ新しい値になる
- DIM_DATE は 2026-12-31 まで。2027年のデータが入る前に延ばす（延ばさないと、月別・分類別の集計から 2027 年の行が落ちる）
- 子のタスクを追加・変更するときは、先に親を SUSPEND し、最後に `SYSTEM$TASK_DEPENDENTS_ENABLE` で戻す
- 持ち主のロール（SYSADMIN）に EXECUTE TASK の権限が必要
- 毎日 TRAINING_WH が最低60秒動く。TRAINING_WH はリソースモニター TRAINING_RM（月10クレジット）で上限を管理している

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. ビュー・CTAS・MERGE を、「データを保存するか」「どんな場面で使うか」で比べる
2. 「冪等」とはどういうことか、課題1の処理を例に説明する
3. ANALYST_ROLE に与えた権限を一覧にし、それぞれがないと何が起きるかを書く

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 変換処理の新規作成 | RAW → MART の変換を、ビュー・CTAS・MERGE を使い分けて作る。差分の反映は MERGE で、キーと「変わったかどうか」の条件を設計する |
| 定期実行の設定 | タスクとタスクのつながりで、毎朝の集計を自動にする。読み込みの完了時刻から逆算して時刻を決める |
| 運用保守 | 失敗したタスクを TASK_HISTORY と Query History で調べ、直して再実行する。冪等に作ってあれば再実行は安全 |
| 権限の管理 | 部署・役割ごとのロールを設計し、GRANT・将来の権限で必要な分だけ与える。異動のときにロールを付け替える |
| コストの管理 | ウェアハウスの使った量を確認し、サイズ・自動停止・リソースモニターを見直す |
| 障害の対応 | 間違えた更新・削除を、タイムトラベルで調べて元に戻す |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- Snowflake の MERGE を用いた差分反映（冪等な変換処理）の実装（研修）
- Snowflake のタスク・タスクグラフによる日次集計処理の定期実行と、実行履歴による監視（研修）
- Snowflake のロール設計（ロールの階層、GRANT、将来の権限）による最小権限のアクセス制御（研修）
- リソースモニター・ウェアハウスの自動停止によるコストの管理、タイムトラベルによるデータの復旧（研修）
- データ共有（Secure Data Sharing）の仕組みの理解（座学で学習）

---

## 今回のまとめ

### 学習した内容

#### 変換処理
- ビュー（データを持たない。共通の結合に使う）、CTAS（毎回作り直す）、MERGE（差分を反映する）
- MERGE の `WHEN MATCHED AND (変わった) THEN UPDATE`、`WHEN NOT MATCHED THEN INSERT`、`IS DISTINCT FROM`
- 冪等：何度実行しても結果が同じ。再実行で直せる

#### タスク
- `CREATE TASK … WAREHOUSE … SCHEDULE 'USING CRON …'`、子のタスクは `AFTER`
- `EXECUTE TASK` で試しに実行、`RESUME`・`SUSPEND`、`SYSTEM$TASK_DEPENDENTS_ENABLE`
- `TASK_HISTORY`、画面の **Transformation** » **Tasks** と Run History
- 持ち主のロールに `EXECUTE TASK` の権限が必要

#### ロールと権限
- 権限はロールに、ロールはユーザーに与える。ロールの階層で権限を引き継ぐ
- USERADMIN でロールを作り、SECURITYADMIN で GRANT する。作ったロールは SYSADMIN の下につなぐ
- テーブルを読むには、ウェアハウス・データベース・スキーマの USAGE とテーブルの SELECT が必要。将来の権限

#### コストと復旧
- ウェアハウス・サーバーレスの機能・ストレージの費用
- リソースモニター（ACCOUNTADMIN が作る。ウェアハウスにだけ効く）
- タイムトラベル（`AT`・`BEFORE`・`UNDROP`・`CLONE`）、Fail-safe、データの共有（参考）

### 重要なポイント

1. **定期実行する処理は冪等に作る** — 失敗したら、そのまま再実行すれば直る
2. **MERGE の USING は、キーで一意にする** — 同じキーが2行あると、エラーや不定の結果になる
3. **タスクは止まった状態で作られる** — 子も含めて RESUME し、つながりを変えるときは親を止める
4. **権限は役割ごとのロールに、必要な分だけ** — ACCOUNTADMIN を普段使わない
5. **費用は「止め忘れ」から増える** — 自動停止、リソースモニター、使わないタスクの SUSPEND

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| MERGE を2回実行したら、2回目も全部「更新」になった | `WHEN MATCHED` に「値が変わったとき」の条件がない。条件を付けると、2回目は0行になる |
| MERGE で `Duplicate row detected` のエラー | USING のデータに同じキーの行がある。GROUP BY や主キーで一意にする |
| タスクを作ったのに動かない | 作った直後は suspended。`ALTER TASK … RESUME` する |
| `EXECUTE TASK` で親は動いたが、子が動かない | 子のタスクが suspended。子を RESUME するか、`SYSTEM$TASK_DEPENDENTS_ENABLE` を使う |
| 子のタスクを追加しようとしたらエラー | 親が動いている。先に親を SUSPEND する |
| `EXECUTE TASK privilege must be granted to owner role` | ACCOUNTADMIN で `GRANT EXECUTE TASK ON ACCOUNT TO ROLE SYSADMIN;` |
| 分析担当のロールで、新しく作ったテーブルが見えない | `ON ALL TABLES` は今あるテーブルだけ。`ON FUTURE TABLES` も与える |
| ロールを切り替えたのに、画面の読み込みで権限エラー | Workspaces のファイルのロールの選択と、左下のユーザーメニューのロールは別。画面の操作はユーザーメニューのロールで行われる |
| タイムトラベルで戻れない | 戻れる期間（初期値1日）を過ぎている。大事なデータは期間内に CLONE しておく |

### 次回の予告

次回（#16）は、もう1つの代表的なデータ基盤 **Databricks** を学びます。

- Databricks の仕組み（データレイクハウス）と、Free Edition の開始
- ノートブックで、ファイルのアップロード・テーブルの作成・SQL での集計
- Python（PySpark）の DataFrame での読み込み・絞り込み・結合・集計・書き出し
- ジョブでの定期実行と、BigQuery・Snowflake・Databricks の比較

今回のタスクと MERGE の考え方は、Databricks のジョブや Delta Lake の MERGE でもそのまま使えます。
