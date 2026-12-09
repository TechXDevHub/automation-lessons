# Snowflake①：データの読み込みとテーブル設計

> **#14** ／ 講義6時間 + 課題2時間
> 前提知識: [データ基盤の全体像と BigQuery](01_Data_Platform_and_BigQuery.md)（#13）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: **Snowflake のトライアルアカウント**（Snowflake を試すための無料のアカウント）
    - 公式の登録ページ: [Snowflake の無料トライアル](https://signup.snowflake.com/)
    - 公式の説明: [Trial accounts（トライアルアカウント）](https://docs.snowflake.com/en/user-guide/admin-trial-account)
    - 条件:
        - **登録した日から30日間、または無料の利用分（公式の案内では $400 分）を使い切るまで**。どちらか早いほうで終わる
        - 登録に必要なのはメールアドレスだけ。**クレジットカードは不要**
        - 期間が終わるとアカウントは停止され、ログインはできても、ウェアハウスを動かす・データを読み込む・クエリを実行することはできなくなる。残った無料分は消える
        - AI の機能など一部の機能は、クレジットカードを登録しないと使えない（この回と次の回では使わない）
    - 期限があるため、**この回の前日に登録** してください（早すぎると、#15 や総合演習の前に切れてしまいます）
    - クレジットカードは登録しないでください。登録すると、無料分を超えた分や期間後の利用が請求の対象になります
    - 条件は変わることがあります。登録する前に、公式ページで最新の内容を確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | Snowflake の仕組み、トライアルの開始、Snowsight の画面、ウェアハウスのサイズと自動停止 | セクション1 |
| **10:30-12:00** | データベース・スキーマ・テーブルの作成、画面からの読み込み、ステージ、ファイル形式、COPY INTO | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | 分析用のテーブル設計：スタースキーマ、ファクトとディメンション、粒度 | セクション3 |
| **14:30-16:00** | サンプルデータをスタースキーマに組み替える | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- Snowflake の構成（アカウント・ウェアハウス・データベース・スキーマ・テーブル）と、計算と保存が分かれている仕組みを説明できる
- ウェアハウスのサイズと自動停止を設定し、費用がかかる仕組みを説明できる
- 画面からのアップロードと、ステージ＋ファイル形式＋COPY INTO の2つの方法で、CSV を読み込める
- 分析用のテーブル設計（スタースキーマ、ファクトとディメンション、粒度）を説明できる
- 読み込んだデータを、SQL でスタースキーマのテーブルに組み替えられる

---

## 【9:00-10:30】 セクション1: Snowflake の仕組みとトライアルの開始

### 1.1 Snowflake とは（9:00-9:20）

**Snowflake**（スノーフレーク）は、クラウドで動くデータウェアハウス（DWH）のサービスです。#13 の BigQuery と同じく、大量のデータを SQL で集計するための仕組みで、サーバーの準備やバックアップをサービスの側が行います。

Snowflake は、AWS・Microsoft Azure・Google Cloud のどれかの上で動きます。アカウントを作るときに、どのクラウドの、どの地域（リージョン）で動かすかを選びます。どれを選んでも、使える SQL や画面はほぼ同じです。

#13 の BigQuery と比べると、次のようになります。

| 項目 | BigQuery（#13） | Snowflake（この回） |
|---|---|---|
| データの入れ物 | プロジェクト → データセット → テーブル | アカウント → データベース → スキーマ → テーブル |
| 計算する仕組み | 利用者は意識しない（サービスが自動で割り当てる） | **ウェアハウス** を自分で作り、大きさを選ぶ |
| 料金のかかり方（計算） | 主にクエリが読んだデータの量 | ウェアハウスが **動いていた時間** × 大きさ |
| 料金のかかり方（保存） | 保存しているデータの量 | 保存しているデータの量 |
| 画面 | Google Cloud コンソールの BigQuery Studio | **Snowsight**（スノーサイト） |

一番大きな違いは、**計算に使う「ウェアハウス」を自分で用意する** ことです。ここを理解すると、Snowflake の使い方と費用の考え方がわかります。

### 1.2 計算と保存が分かれている仕組み（9:20-9:40）

Snowflake の中は、大きく3つの層に分かれています。

```mermaid
flowchart TB
  subgraph S1["クラウドサービス層"]
    C1["ログイン・権限の確認"]
    C2["SQL の解析と実行計画"]
    C3["メタデータ<br>（どのファイルにどのデータがあるか）"]
  end
  subgraph S2["計算の層（ウェアハウス）"]
    W1["TRAINING_WH<br>（研修用・XSMALL）"]
    W2["BI_WH<br>（BI ツール用）"]
    W3["LOAD_WH<br>（データの読み込み用）"]
  end
  subgraph S3["保存の層（ストレージ）"]
    D1["データベース・テーブルのデータ<br>（圧縮して列ごとに保存）"]
  end
  S1 --> S2
  W1 --> D1
  W2 --> D1
  W3 --> D1
```

| 層 | 役割 | 費用 |
|---|---|---|
| クラウドサービス層 | ログイン、SQL の解析、どのデータを読めばよいかの判断 | 通常はほとんどかからない |
| 計算の層（ウェアハウス） | SQL を実際に実行する計算機のまとまり | **動いている時間だけ** かかる |
| 保存の層（ストレージ） | テーブルのデータを保存する | 保存している量に応じてかかる |

**計算と保存が分かれている** と、次のことができます。

- 同じテーブルを、複数のウェアハウスから同時に読める（データの読み込みと BI ツールの集計が、お互いの邪魔をしない）
- 使わないときはウェアハウスを止めて、計算の費用を0にできる（データは消えない）
- 重い処理のときだけ、大きいウェアハウスに切り替えられる

業務システムのデータベース（#12 の SQLite や、社内の受注システムのデータベース）は、1台のサーバーが計算と保存の両方を担当するのが普通です。Snowflake は「データは1か所に置き、計算機は必要なときに必要な数だけ動かす」という考え方です。

#### ウェアハウスのサイズと費用

ウェアハウスの大きさは **XSMALL**（エクストラスモール）から始まり、1段階大きくなるごとに計算の力と費用が2倍になります。

| サイズ | 1時間あたりのクレジット | 向いている使い方 |
|---|---|---|
| XSMALL | 1 | 研修、少量のデータの集計（この教材はすべてこれで足りる） |
| SMALL | 2 | 小さめの部署の BI |
| MEDIUM | 4 | 数千万行以上の集計 |
| LARGE | 8 | 大量のデータの変換処理 |

- **クレジット** は、Snowflake の計算の量の単位です。1クレジットの金額は、エディションやリージョンによって変わります
- 料金は **秒単位** で計算されますが、ウェアハウスが動き出すたびに **最低60秒分** はかかります
- 最新の数字は、公式の [Overview of warehouses](https://docs.snowflake.com/en/user-guide/warehouses-overview) で確認してください

#### 自動停止と自動再開

| 設定 | 意味 | この研修での値 |
|---|---|---|
| **AUTO_SUSPEND**（自動停止） | クエリが何も来ない状態が続いたら、この秒数で止まる | **60秒** |
| **AUTO_RESUME**（自動再開） | 止まっているときにクエリが来たら、自動で動き出す | **有効** |

自動停止を長くしすぎると、何もしていないのに費用がかかり続けます。研修では **60秒** にしておけば、無料分を大きく減らすことはありません。

> **ポイント**：Snowflake で費用を抑える基本は「小さいサイズ」「短い自動停止」の2つです。#15 では、使いすぎを止める **リソースモニター** を学びます。

### 1.3 ハンズオン：トライアルを始める（9:40-10:00）

!!! handson "ハンズオン：Snowflake のトライアルに登録する"
    1. [Snowflake の無料トライアル](https://signup.snowflake.com/) を開く
    2. 名前・メールアドレス・会社名などを入力する（会社名や役職は、研修用であることがわかる内容でよい）
    3. 次の3つを選ぶ
        - **エディション**：Standard または Enterprise（この回と #15 で使う機能は、どちらでも使える。Enterprise の機能の一部は、無料分を多く使う）
        - **クラウド**：AWS・Microsoft Azure・Google Cloud のどれでもよい（迷ったら AWS）
        - **リージョン**：日本の地域（例：AWS の Asia Pacific (Tokyo)）を選ぶと、画面の反応が速い
    4. 登録を進めると、確認のメールが届く。メールのリンクを開き、ユーザー名とパスワードを決める
    5. ログインすると、Snowsight（Snowflake の画面）が表示される
    6. 届いたメールに書かれている **アカウントの URL** と、決めた **ユーザー名** を控えておく（次回もこの URL からログインする）

!!! warning "パスワードと多要素認証"
    パスワードはメモ帳や教材のファイルに書かず、パスワード管理の仕組み（ブラウザーの保存機能など）で管理してください。
    ログインのときに多要素認証（MFA）の設定を求められたら、画面の案内に従って設定します。最新の手順は公式の [Multi-factor authentication](https://docs.snowflake.com/en/user-guide/security-mfa) で確認してください。

登録の画面の項目や順番は変わることがあります。迷ったら、公式の [Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account) を確認してください。

### 1.4 Snowsight の画面（10:00-10:15）

**Snowsight** は、ブラウザーで使う Snowflake の画面です。左側のナビゲーションメニューから、主に次の場所を使います（2026-12-09 時点の公式ドキュメントの名前）。

| メニュー | この研修で使うこと |
|---|---|
| **Projects** » **Workspaces** | SQL のファイルを作って、SQL を実行する（この回の作業の中心） |
| **Ingestion** » **Add Data** | CSV のファイルを画面から読み込む、ステージにファイルを置く |
| **Catalog** » **Explorer** | データベース・スキーマ・テーブル・ステージの中身を見る |
| **Transformation** » **Tasks** | タスク（定期実行）の状態と履歴を見る（#15） |
| **Admin** » **Cost management** | 使ったクレジットとリソースモニターを見る（#15） |
| 左下のユーザー名（ユーザーメニュー） | **ロールの切り替え**、プロフィール、サインアウト |

画面の構成は、公式の [Snowsight quick tour](https://docs.snowflake.com/en/user-guide/ui-snowsight-quick-tour) で確認できます。メニューの名前はよく変わるので、見つからないときは公式ページを確認してください。

#### ロールとは（ここでは最低限）

Snowflake では、操作の権限は **ロール**（役割）に付いています。ユーザーは、いくつかのロールを持ち、そのうち1つを選んで使います。トライアルのアカウントを作った人は、次のロールを持っています。

| ロール | 役割 | この研修での使い方 |
|---|---|---|
| **ACCOUNTADMIN** | アカウント全体の管理者。何でもできる | 必要なときだけ使う（#15 のリソースモニターなど） |
| **SYSADMIN** | ウェアハウス・データベース・テーブルなどを作る | **この回の作業はすべてこのロールで行う** |
| SECURITYADMIN、USERADMIN | ユーザー・ロール・権限の管理 | #15 で使う |
| PUBLIC | 全員が持つ最小限のロール | — |

何でもできる ACCOUNTADMIN で普段の作業をすると、作ったものの持ち主（オーナー）が ACCOUNTADMIN になり、ほかの人が使えなくなるなどの問題が起きます。**データベースやテーブルは SYSADMIN で作る** のが基本です。くわしくは #15 で学びます。

### 1.5 ハンズオン：SQL のファイルを作り、ウェアハウスを作る（10:15-10:30）

!!! handson "ハンズオン：Workspaces で SQL のファイルを作る"
    1. 左のメニューで **Projects** » **Workspaces** を選ぶ
    2. **My Workspace** の **+ Add New** を選び、**SQL File** を選ぶ
    3. ファイルの名前を `14_setup.sql` にする
    4. エディタの上にあるロールの選択で **SYSADMIN** を選ぶ（ウェアハウスの選択は、まだ最初からあるものでよい）
    5. 下の SQL を貼り付ける
    6. 1つの文の中にカーソルを置き、**Command + Return**（Windows は **Ctrl + Enter**）で実行する。結果は下の **Results** に表示される
    7. 上から順に、1文ずつ実行する

```sql
-- 14_setup.sql：研修用のウェアハウスとデータベースを作る
USE ROLE SYSADMIN;

-- 研修用のウェアハウス（XSMALL、60秒で自動停止、クエリが来たら自動で再開）
CREATE WAREHOUSE IF NOT EXISTS TRAINING_WH
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE
  COMMENT = '研修用のウェアハウス';

USE WAREHOUSE TRAINING_WH;

-- 作ったウェアハウスの設定を確認する
SHOW WAREHOUSES LIKE 'TRAINING_WH';

-- 今どのロール・ウェアハウスを使っているかを確認する
SELECT CURRENT_ROLE(), CURRENT_WAREHOUSE(), CURRENT_USER();
```

| 書き方 | 意味 |
|---|---|
| `USE ROLE SYSADMIN;` | このあとの文を SYSADMIN のロールで実行する |
| `CREATE WAREHOUSE IF NOT EXISTS` | まだなければウェアハウスを作る（あればそのまま） |
| `INITIALLY_SUSPENDED = TRUE` | 作った直後は止めておく（使うときに自動で動き出す） |
| `USE WAREHOUSE TRAINING_WH;` | このあとの SQL を TRAINING_WH で実行する |
| `SHOW WAREHOUSES` | ウェアハウスの一覧と設定を表示する。`size` が `X-Small`、`auto_suspend` が `60` になっていることを確認する |

実行できたら、エディタの上のウェアハウスの選択も **TRAINING_WH** に切り替えておきます。

!!! note "Workspaces のロールの選択"
    SQL のファイルのロールの選択は、**そのファイルの中の SQL にだけ** 効きます。画面から CSV を読み込むときなど、ほかの画面では、左下のユーザーメニューで選んでいるロール（主となるロール）が使われます。2.2 で切り替え方を説明します。

> 大文字と小文字：Snowflake では、`"` で囲まない名前は **大文字に変換** されます。`training_wh` と書いても `TRAINING_WH` になります。この教材では、名前はすべて大文字で書きます。`"` で囲んで小文字の名前を作ると、その後もずっと `"` で囲んで書かなければならないので、使わないでください。

---

## 【10:30-12:00】 セクション2: データベース・テーブルの作成と、データの読み込み

### 2.1 データベース・スキーマ・テーブルを作る（10:30-10:50）

Snowflake のデータは、次のような入れ物に入ります。

```mermaid
flowchart LR
  A["アカウント"] --> DB["データベース<br>SAMPLE_SHOJI"]
  DB --> S1["スキーマ RAW<br>（読み込んだまま）"]
  DB --> S2["スキーマ MART<br>（分析用・スタースキーマ）"]
  S1 --> T1["CUSTOMERS"]
  S1 --> T2["PRODUCTS"]
  S1 --> T3["ORDERS"]
  S1 --> T4["ORDER_ITEMS"]
  S1 --> ST["ステージ CSV_STAGE<br>ファイル形式 CSV_FORMAT"]
  S2 --> M1["DIM_CUSTOMER など<br>（セクション4で作る）"]
```

| 入れ物 | 意味 | この研修での名前 |
|---|---|---|
| データベース | いちばん大きな入れ物。業務やシステムごとに分けることが多い | `SAMPLE_SHOJI` |
| スキーマ | データベースの中の区切り。データの加工の段階や用途で分ける | `RAW`（読み込んだまま）、`MART`（分析用） |
| テーブル | 行と列でデータを持つ | `RAW.ORDERS` など |

#13 で学んだ **レイヤーの分け方**（生データ → 整形 → 集計）を、スキーマで表しています。**RAW には CSV をそのままの形で入れ、加工は MART で行う** と決めておくと、加工を間違えても RAW から作り直せます。

!!! handson "ハンズオン：データベース・スキーマ・テーブルを作る"
    1. Workspaces で新しい SQL のファイル `14_raw_tables.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を貼り付け、**上から順にすべて実行** する（ファイル全体を選んでから Command + Return を押すと、まとめて実行できる）
    3. 左のメニューの **Catalog** » **Explorer** で `SAMPLE_SHOJI` → `RAW` → **Tables** を開き、4つのテーブルができていることを確認する

```sql
-- 14_raw_tables.sql：データベース・スキーマ・RAW のテーブルを作る
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;

CREATE DATABASE IF NOT EXISTS SAMPLE_SHOJI
  COMMENT = 'サンプル商事の販売データ（研修用）';

CREATE SCHEMA IF NOT EXISTS SAMPLE_SHOJI.RAW
  COMMENT = 'CSV を読み込んだままのデータ';

CREATE SCHEMA IF NOT EXISTS SAMPLE_SHOJI.MART
  COMMENT = '分析用のテーブル（スタースキーマ）';

USE SCHEMA SAMPLE_SHOJI.RAW;

-- 顧客（customers.csv と同じ列）
CREATE OR REPLACE TABLE RAW.CUSTOMERS (
  CUSTOMER_CODE VARCHAR(10)  NOT NULL,
  CUSTOMER_NAME VARCHAR(100) NOT NULL,
  PREFECTURE    VARCHAR(10),
  INDUSTRY      VARCHAR(20)
);

-- 商品（products.csv と同じ列）
CREATE OR REPLACE TABLE RAW.PRODUCTS (
  PRODUCT_CODE VARCHAR(10)  NOT NULL,
  PRODUCT_NAME VARCHAR(100) NOT NULL,
  CATEGORY     VARCHAR(20),
  UNIT_PRICE   NUMBER(9,0)
);

-- 受注（orders.csv と同じ列）
CREATE OR REPLACE TABLE RAW.ORDERS (
  ORDER_NO      VARCHAR(11) NOT NULL,
  CUSTOMER_CODE VARCHAR(10) NOT NULL,
  ORDER_DATE    DATE        NOT NULL,
  SALES_REP     VARCHAR(20)
);

-- 受注明細（order_items.csv と同じ列）
CREATE OR REPLACE TABLE RAW.ORDER_ITEMS (
  ORDER_NO     VARCHAR(11) NOT NULL,
  LINE_NO      NUMBER(3,0) NOT NULL,
  PRODUCT_CODE VARCHAR(10) NOT NULL,
  QUANTITY     NUMBER(9,0) NOT NULL,
  AMOUNT       NUMBER(12,0) NOT NULL
);

SHOW TABLES IN SCHEMA SAMPLE_SHOJI.RAW;
```

#### Snowflake の主なデータ型

| 型 | 意味 | 例 |
|---|---|---|
| `VARCHAR(n)` | 文字列。`n` は **文字数** の上限（省略すると非常に大きな上限になる） | 顧客コード、商品名 |
| `NUMBER(p,s)` | 数値。`p` は全体の桁数、`s` は小数点以下の桁数 | `NUMBER(9,0)` は整数9桁まで |
| `DATE` | 日付 | 受注日 |
| `TIMESTAMP_NTZ` / `TIMESTAMP_LTZ` | 日時（タイムゾーンなし／利用者のタイムゾーンで表示） | 更新日時 |
| `BOOLEAN` | TRUE / FALSE | 週末かどうか |
| `VARIANT` | JSON などの形の決まっていないデータ | API から取ったデータ |

> `CREATE OR REPLACE TABLE` は、同じ名前のテーブルがあれば **消して作り直します**。中のデータも消えるので、データを入れたあとのテーブルに対して実行しないよう注意してください。

### 2.2 画面から CSV を読み込む（10:50-11:10）

少ないファイルを一度だけ読み込むなら、Snowsight の画面からアップロードするのが手軽です。まず、サンプルデータの CSV をパソコンに保存します。

!!! handson "ハンズオン：サンプルデータをダウンロードする"
    1. 次の4つの URL を開き、ブラウザーの保存（Mac は **Command + S**、Windows は **Ctrl + S**）で、ファイル名を変えずに保存する
        - `https://techxdevhub.github.io/automation-lessons/assets/data/customers.csv`
        - `https://techxdevhub.github.io/automation-lessons/assets/data/products.csv`
        - `https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv`
        - `https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv`
    2. 保存したファイルの名前が `.csv` で終わっていること（`.csv.txt` になっていないこと）を確認する

次に、画面のアップロードで **顧客（customers.csv）** と **商品（products.csv）** を読み込みます。画面の読み込みでは、左下のユーザーメニューで選んでいるロールが使われるので、先にロールを切り替えます。

!!! handson "ハンズオン：画面から既存のテーブルに CSV を読み込む"
    1. 左下のユーザー名を選び、表示されている今のロールを選んで、**SYSADMIN** に切り替える
    2. 左のメニューで **Ingestion** » **Add Data** を選ぶ
    3. **Load data into a Table** を選ぶ
    4. `customers.csv` をドラッグ＆ドロップする（または **Browse** で選ぶ）
    5. 読み込み先として、データベース `SAMPLE_SHOJI`、スキーマ `RAW`、テーブル `CUSTOMERS` を選ぶ。ウェアハウスを選ぶ欄があれば `TRAINING_WH` を選ぶ
    6. **Next** を選ぶと、列の対応を確認する画面（Edit Schema）が表示される
    7. ファイルの形式の設定で、**1行目が見出し（ヘッダー）として扱われる** ことを確認する。見出しの行がデータとして読み込まれる設定になっていたら、見出しを飛ばす設定に変える
    8. ファイルの列（`customer_code` など）と、テーブルの列（`CUSTOMER_CODE` など）が正しく対応していることを確認する（名前で対応付ける設定は、大文字と小文字を区別しないのが初期値）
    9. **Load** を選ぶ。読み込まれた行数（50行）が表示される
    10. 同じ手順で、`products.csv` を `RAW.PRODUCTS` に読み込む（30行）

画面の項目の名前や並びは変わることがあります。最新の手順は公式の [Load data using the web interface](https://docs.snowflake.com/en/user-guide/data-load-web-ui) で確認してください。

読み込めたら、Workspaces の SQL のファイルで確認します。

```sql
SELECT COUNT(*) FROM SAMPLE_SHOJI.RAW.CUSTOMERS;   -- 50
SELECT COUNT(*) FROM SAMPLE_SHOJI.RAW.PRODUCTS;    -- 30
SELECT * FROM SAMPLE_SHOJI.RAW.PRODUCTS ORDER BY PRODUCT_CODE LIMIT 5;
```

!!! note "テーブルを画面で新しく作る方法もある"
    テーブルがまだないときは、左のメニューの **Create**（+ のアイコン）» **Table** » **From File** で、CSV からテーブルを作りながら読み込めます。列の型はファイルの中身から推測されるので、推測された型（受注日が `DATE` になっているか、コードが数値になっていないか など）を必ず確認します。
    この研修では、型を自分で決めるために、先に SQL でテーブルを作る方法にしています。

#### 画面のアップロードの向き・不向き

| 向いている | 向いていない |
|---|---|
| 一度だけ読み込む少ないファイル | 毎日届くファイルの読み込み（手作業になる） |
| 中身を見ながら列の対応を確認したいとき | 読み込みの手順を記録して、誰でも同じように再実行したいとき |
| 1ファイル 250MB 以下（公式の上限、確認日時点） | 大きなファイル、大量のファイル |

毎日の読み込みのように **同じ手順を繰り返す** ときは、次に学ぶ **ステージ＋COPY INTO** を使い、手順を SQL として残します。

### 2.3 ステージとファイル形式（11:10-11:30）

**ステージ** は、テーブルに読み込む前のファイルを置いておく場所です。

```mermaid
flowchart LR
  F["パソコンの CSV<br>orders.csv<br>order_items.csv"] -->|"画面でアップロード"| ST["ステージ<br>RAW.CSV_STAGE"]
  ST -->|"COPY INTO<br>（ファイル形式 CSV_FORMAT で読む）"| T["テーブル<br>RAW.ORDERS<br>RAW.ORDER_ITEMS"]
```

| 種類 | ファイルの置き場所 | 使う場面 |
|---|---|---|
| **内部ステージ**（Snowflake が管理） | Snowflake の中 | パソコンからアップロードしたファイル（この研修） |
| 外部ステージ | Amazon S3・Azure Blob Storage・Google Cloud Storage など | 別のシステムがクラウドのストレージに置いたファイルを読む（実務で多い） |

**ファイル形式**（FILE FORMAT）は、「ファイルをどう読むか」の設定に名前を付けたものです。区切り文字、見出しの行数、文字コード、日付の書き方などを1か所で決めておくと、いくつものテーブルの読み込みで使い回せます。

!!! handson "ハンズオン：ファイル形式とステージを作る"
    1. Workspaces で新しい SQL のファイル `14_stage.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を実行する

```sql
-- 14_stage.sql：ファイル形式とステージを作る
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.RAW;

-- CSV の読み方を決める
CREATE OR REPLACE FILE FORMAT RAW.CSV_FORMAT
  TYPE = CSV
  FIELD_DELIMITER = ','
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  ENCODING = 'UTF8'
  EMPTY_FIELD_AS_NULL = TRUE
  DATE_FORMAT = 'YYYY-MM-DD'
  COMMENT = 'サンプル商事の CSV（UTF-8、1行目は見出し）';

-- ファイルを置く内部ステージ（読み込むときの初期のファイル形式も決めておく）
CREATE OR REPLACE STAGE RAW.CSV_STAGE
  FILE_FORMAT = RAW.CSV_FORMAT
  DIRECTORY = (ENABLE = TRUE)
  COMMENT = '研修用の CSV を置く内部ステージ';

SHOW FILE FORMATS IN SCHEMA SAMPLE_SHOJI.RAW;
SHOW STAGES IN SCHEMA SAMPLE_SHOJI.RAW;
```

| 設定 | 意味 |
|---|---|
| `TYPE = CSV` | CSV として読む |
| `FIELD_DELIMITER = ','` | 列の区切りはカンマ |
| `SKIP_HEADER = 1` | 先頭の1行（見出し）を読み飛ばす |
| `FIELD_OPTIONALLY_ENCLOSED_BY = '"'` | 値が `"` で囲まれていてもよい（値の中にカンマがあるときに必要） |
| `ENCODING = 'UTF8'` | 文字コードは UTF-8 |
| `EMPTY_FIELD_AS_NULL = TRUE` | 空の値は NULL として読む |
| `DATE_FORMAT = 'YYYY-MM-DD'` | 日付は「年-月-日」の形 |
| `DIRECTORY = (ENABLE = TRUE)` | ステージに置いたファイルの一覧を、画面で見られるようにする（ディレクトリテーブル） |

> 文字コードに注意：Windows の Excel で「CSV（コンマ区切り）」として保存したファイルは、文字コードが Shift_JIS になっていることがあります。そのまま読むと日本語が文字化けします。実務では、ファイルを作る側と文字コードを取り決めるか、ファイル形式の `ENCODING` を合わせます。

次に、ステージにファイルを置きます。ここでは、Snowsight の画面からアップロードします。

!!! handson "ハンズオン：画面からステージにファイルを置く"
    1. 左下のユーザーメニューのロールが **SYSADMIN** になっていることを確認する
    2. 左のメニューで **Ingestion** » **Add Data** を選ぶ
    3. **Load files into a Stage** を選ぶ
    4. `orders.csv` と `order_items.csv` の2つを選ぶ（まとめて選べる）
    5. データベース `SAMPLE_SHOJI`、スキーマ `RAW`、ステージ `CSV_STAGE` を選ぶ。ステージの中のパス（フォルダー）は空のままでよい
    6. **Upload** を選ぶ
    7. Workspaces の SQL のファイルに戻り、`LIST @SAMPLE_SHOJI.RAW.CSV_STAGE;` を実行して、2つのファイルが表示されることを確認する
    8. （任意）左のメニューの **Catalog** » **Explorer** で `SAMPLE_SHOJI` → `RAW` → **Stages** → `CSV_STAGE` を開くと、ファイルの一覧を画面で見られる。ディレクトリテーブルの更新を求められたら、ウェアハウスに `TRAINING_WH` を選ぶ

最新の手順は、公式の [Staging files using Snowsight](https://docs.snowflake.com/en/user-guide/data-load-local-file-system-stage-ui) で確認してください。パソコンのコマンドから置く方法（Snowflake CLI や `PUT` コマンド）もありますが、この研修では使いません。

ステージに置いたファイルは、テーブルに読み込む前に、SQL で中身をのぞけます。

```sql
-- ステージのファイルの一覧（name、size、md5、last_modified が表示される）
LIST @SAMPLE_SHOJI.RAW.CSV_STAGE;

-- ステージのファイルの中身を、読み込む前に確認する（$1 は1列目、$2 は2列目…）
SELECT $1 AS ORDER_NO, $2 AS CUSTOMER_CODE, $3 AS ORDER_DATE, $4 AS SALES_REP
FROM @SAMPLE_SHOJI.RAW.CSV_STAGE/orders.csv
  (FILE_FORMAT => 'SAMPLE_SHOJI.RAW.CSV_FORMAT')
LIMIT 5;
```

結果の先頭は次のようになります。

| ORDER_NO | CUSTOMER_CODE | ORDER_DATE | SALES_REP |
|---|---|---|---|
| SO202500001 | C011 | 2025-01-02 | 伊藤 |
| SO202500002 | C015 | 2025-01-03 | 高橋 |
| SO202500003 | C017 | 2025-01-03 | 伊藤 |

### 2.4 COPY INTO でテーブルに読み込む（11:30-12:00）

**COPY INTO** は、ステージのファイルをテーブルに読み込む SQL の文です。

```sql
COPY INTO 読み込み先のテーブル
  FROM @ステージ
  FILES = ('ファイル名')
  FILE_FORMAT = (FORMAT_NAME = 'ファイル形式')
  ON_ERROR = 'エラーのときの動き';
```

まず、**読み込まずに確認だけ** します。`VALIDATION_MODE = 'RETURN_ERRORS'` を付けると、データは入れずに、エラーになる行だけを返します。

!!! handson "ハンズオン：COPY INTO で受注と受注明細を読み込む"
    1. Workspaces で新しい SQL のファイル `14_copy.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を、上から1文ずつ実行し、それぞれの結果を確認する

```sql
-- 14_copy.sql：ステージのファイルをテーブルに読み込む
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.RAW;

-- (1) 確認だけ（データは入らない）。結果が0行なら、エラーになる行はない
COPY INTO RAW.ORDERS
  FROM @RAW.CSV_STAGE
  FILES = ('orders.csv')
  FILE_FORMAT = (FORMAT_NAME = 'RAW.CSV_FORMAT')
  VALIDATION_MODE = 'RETURN_ERRORS';

-- (2) 受注を読み込む。1件でもエラーがあれば、全体を取り消す
COPY INTO RAW.ORDERS
  FROM @RAW.CSV_STAGE
  FILES = ('orders.csv')
  FILE_FORMAT = (FORMAT_NAME = 'RAW.CSV_FORMAT')
  ON_ERROR = 'ABORT_STATEMENT';

-- (3) 受注明細を読み込む
COPY INTO RAW.ORDER_ITEMS
  FROM @RAW.CSV_STAGE
  FILES = ('order_items.csv')
  FILE_FORMAT = (FORMAT_NAME = 'RAW.CSV_FORMAT')
  ON_ERROR = 'ABORT_STATEMENT';

-- (4) 件数を確認する
SELECT 'CUSTOMERS' AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM RAW.CUSTOMERS
UNION ALL SELECT 'PRODUCTS', COUNT(*) FROM RAW.PRODUCTS
UNION ALL SELECT 'ORDERS', COUNT(*) FROM RAW.ORDERS
UNION ALL SELECT 'ORDER_ITEMS', COUNT(*) FROM RAW.ORDER_ITEMS;
```

(2) の結果には、ファイルごとに1行、次のような列が表示されます。

| 列 | 意味 | (2) の値 |
|---|---|---|
| `file` | 読み込んだファイル | `csv_stage/orders.csv` のような形 |
| `status` | 結果 | `LOADED` |
| `rows_parsed` | 読んだ行数 | 1000 |
| `rows_loaded` | テーブルに入った行数 | 1000 |
| `errors_seen` | エラーの行数 | 0 |
| `first_error` | 最初のエラーの内容 | （空） |

(4) の結果は次のとおりです。

| TABLE_NAME | ROW_COUNT |
|---|---|
| CUSTOMERS | 50 |
| PRODUCTS | 30 |
| ORDERS | 1000 |
| ORDER_ITEMS | 2685 |

#### 同じファイルを2回読み込むとどうなるか

(2) をもう一度実行してみてください。今度は、ファイルが読み込まれず、**0件のファイルを処理した** という意味の結果になります（`status` が `LOADED` の行が出ない）。

Snowflake は、COPY INTO で読み込んだファイルを **読み込みの記録（ロードメタデータ）** として覚えていて、同じファイルを二重に読み込まないようにしています。この記録は **64日間** 残ります。

| やりたいこと | 方法 | 注意 |
|---|---|---|
| 同じファイルを、わざともう一度読み込む | `FORCE = TRUE` を付ける | テーブルに同じ行が **二重に入る**。先に `TRUNCATE TABLE` で空にしてから行う |
| 読み込んだファイルをステージから消す | `REMOVE @RAW.CSV_STAGE/orders.csv;`、または COPY INTO に `PURGE = TRUE` を付ける | 消したファイルは戻せない。読み込みの記録は残る |
| 読み込みの履歴を見る | 下の `COPY_HISTORY` | 画面では **Monitoring** の **Copy History** でも見られる |

```sql
-- 直近1時間の、受注テーブルへの読み込みの履歴
SELECT FILE_NAME, STATUS, ROW_COUNT, ROW_PARSED, FIRST_ERROR_MESSAGE, LAST_LOAD_TIME
FROM TABLE(SAMPLE_SHOJI.INFORMATION_SCHEMA.COPY_HISTORY(
  TABLE_NAME => 'SAMPLE_SHOJI.RAW.ORDERS',
  START_TIME => DATEADD(HOUR, -1, CURRENT_TIMESTAMP())
));
```

#### エラーのときの動き（ON_ERROR）

| 値 | 動き | 使う場面 |
|---|---|---|
| `'ABORT_STATEMENT'` | 1件でもエラーがあれば、何も読み込まない | 会計・売上など、欠けると困るデータ（この研修） |
| `'CONTINUE'` | エラーの行だけ飛ばして、残りを読み込む | ログなど、多少欠けてもよいデータ |
| `'SKIP_FILE'` | エラーがあったファイルは丸ごと飛ばす | ファイルが多数あり、悪いファイルだけ後で調べたいとき |

> 実務の考え方：売上のデータで `CONTINUE` を使うと、エラーの行が黙って抜け落ち、集計が合わなくなります。**まず `VALIDATION_MODE` で確認し、本番は `ABORT_STATEMENT`** にして、エラーがあればファイルを直してから読み込み直すのが安全です。

---

## 【13:00-14:30】 セクション3: 分析用のテーブル設計

### 3.1 業務用のテーブルと分析用のテーブル（13:00-13:20）

RAW のテーブルは、受注システムのデータベースと同じ形をしています。この形は **正規化**（同じ情報を1か所にだけ持つ）されていて、受注を登録・更新するのに向いています。

一方、分析では「2026年の家具の売上を、顧客の業種別・月別に見たい」のような質問に、何度も答えます。そのたびに4つのテーブルを結合するのは大変で、SQL を書く人によって結合の仕方がばらばらになり、数字が合わない原因になります。

| 観点 | 業務用（正規化された形） | 分析用（スタースキーマ） |
|---|---|---|
| 目的 | 1件ずつ登録・更新する | たくさんの行をまとめて集計する |
| テーブルの数 | 多い（細かく分ける） | 少ない（ファクト＋ディメンション） |
| 結合 | 多い | 少ない（ファクトから各ディメンションへの1段だけ） |
| 同じ値の重複 | 避ける | ある程度は許す（分類名などをディメンションに持つ） |
| 使う人 | 業務システム | 分析担当、BI ツール（#17〜#20） |

### 3.2 スタースキーマ：ファクトとディメンション（13:20-13:50）

**スタースキーマ** は、分析用のテーブルの代表的な形です。真ん中に **ファクト**、周りに **ディメンション** を置き、図にすると星のような形になります。

```mermaid
flowchart TB
  F["FACT_SALES<br>（売上のファクト）<br>数量・単価・金額"]
  D1["DIM_DATE<br>（日付）<br>年・月・四半期・曜日・年度"]
  D2["DIM_CUSTOMER<br>（顧客）<br>顧客名・都道府県・業種"]
  D3["DIM_PRODUCT<br>（商品）<br>商品名・分類・単価"]
  D1 --- F
  D2 --- F
  D3 --- F
```

| 種類 | 持つもの | 例 | 行の増え方 |
|---|---|---|---|
| **ファクト**（事実） | 業務で起きた出来事と、その **数値**（足し算できるもの） | 売上の明細1行ごとの数量・金額 | 毎日どんどん増える |
| **ディメンション**（切り口） | 集計するときの **切り口**（分類・名前・属性） | 顧客の業種、商品の分類、日付の月 | あまり増えない |

分析の質問を、ファクトとディメンションに分けて考えます。

| 分析の質問 | 集計する数値（ファクト） | 切り口（ディメンション） |
|---|---|---|
| 月別の売上 | 金額 | 日付（年月） |
| 商品分類別の売上の数量 | 数量 | 商品（分類） |
| 業種別・年度別の売上 | 金額 | 顧客（業種）、日付（年度） |
| 担当者別の受注件数 | 受注の件数 | 担当者 |

#### 担当者はどこに置くか

受注の担当者（sales_rep）は、名前の文字列しかありません。担当者に部署などの属性がないので、この研修では **ファクトに列として持たせます**。受注番号（order_no）も同じように、ディメンションを作らずファクトに持たせます。このように、ファクトに直接持たせる切り口を **退化ディメンション** と呼びます。担当者に所属や入社年などの属性が増えたら、担当者のディメンション（DIM_SALES_REP）を作ります。

#### 日付のディメンションを作る理由

受注日（DATE）があれば、`YEAR()` や `MONTH()` で年や月は取り出せます。それでも日付のディメンションを作るのは、次の理由です。

- **年度**（サンプル商事は4月始まり）、四半期、曜日、祝日 などを、全員が同じ定義で使える
- 売上がなかった日も行として持つので、「売上0の日」も表に出せる
- BI ツール（#17〜#20）で、日付の階層（年 → 四半期 → 月 → 日）を作りやすい

#### キー（結合に使う列）

| 用語 | 意味 | この研修 |
|---|---|---|
| 業務キー（ナチュラルキー） | 業務システムで使っているコード | 顧客コード、商品コードをそのままキーにする |
| 代理キー（サロゲートキー） | 分析用に振り直した連番 | 参考：顧客名の変更の履歴を持つ場合などに使う |

> **Snowflake の主キー・外部キーは、チェックされません**（`NOT NULL` だけはチェックされます）。主キーを書いても、同じキーの行が二重に入ることを防げません。設計の意図を表す「説明書き」として書き、重複のチェックは SQL で自分で行います（4.4 で行います）。

### 3.3 粒度を決める（13:50-14:10）

**粒度**（りゅうど）は、「ファクトの **1行が何を表すか**」です。スタースキーマの設計で、最初に、最も大事に決めることです。

| 粒度の候補 | 1行の意味 | 行数 | できる分析 | できない分析 |
|---|---|---|---|---|
| **受注明細の1行**（この研修） | ある受注の、ある商品の行 | 2,685 | 商品別・分類別・顧客別・日別、すべて | — |
| 受注の1件 | 1回の受注 | 1,000 | 顧客別・担当者別・日別の受注金額 | **商品別・分類別**（1件の受注に複数の商品が入るため） |
| 日別・商品別の合計 | ある日の、ある商品の合計 | 2,685 より少ない | 日別・商品別 | **顧客別**、受注件数 |

**迷ったら、いちばん細かい粒度（元のデータの明細の1行）にする** のが基本です。細かい粒度からは、あとでいくらでもまとめられますが、まとめたデータから細かいデータには戻せません。

粒度を決めたら、**1つのファクトに、粒度の違う数値を混ぜない** ことが大事です。例えば、受注明細の粒度のファクトに「受注全体の送料」を持たせると、明細の行数だけ送料が繰り返され、合計すると送料が何倍にもなってしまいます。

### 3.4 設計書に書く（14:10-14:30）

テーブル設計書には、最低限、次のことを書きます。

**ファクト：MART.FACT_SALES（売上）**

| 項目 | 内容 |
|---|---|
| 粒度 | 受注明細の1行（受注番号＋行番号で1行） |
| 元のデータ | RAW.ORDER_ITEMS（受注明細）に RAW.ORDERS（受注）と RAW.PRODUCTS（商品）を結合 |
| 主キー（チェックされない） | ORDER_NO, LINE_NO |
| 更新の方法 | この回は全件を作り直す。#15 で差分の反映（MERGE）にする |

| 列 | 型 | 意味 | 元の列 | 種類 |
|---|---|---|---|---|
| ORDER_NO | VARCHAR(11) | 受注番号 | ORDER_ITEMS.ORDER_NO | 退化ディメンション |
| LINE_NO | NUMBER(3,0) | 行番号 | ORDER_ITEMS.LINE_NO | 退化ディメンション |
| ORDER_DATE | DATE | 受注日 | ORDERS.ORDER_DATE | DIM_DATE への外部キー |
| CUSTOMER_CODE | VARCHAR(10) | 顧客コード | ORDERS.CUSTOMER_CODE | DIM_CUSTOMER への外部キー |
| PRODUCT_CODE | VARCHAR(10) | 商品コード | ORDER_ITEMS.PRODUCT_CODE | DIM_PRODUCT への外部キー |
| SALES_REP | VARCHAR(20) | 担当者 | ORDERS.SALES_REP | 退化ディメンション |
| QUANTITY | NUMBER(9,0) | 数量 | ORDER_ITEMS.QUANTITY | 数値（足せる） |
| UNIT_PRICE | NUMBER(9,0) | 単価（読み込んだ時点の商品の単価） | PRODUCTS.UNIT_PRICE | 数値（足せない） |
| AMOUNT | NUMBER(12,0) | 金額 | ORDER_ITEMS.AMOUNT | 数値（足せる） |

**ディメンション**

| テーブル | 1行の意味 | キー | 主な列 |
|---|---|---|---|
| MART.DIM_CUSTOMER | 顧客1社 | CUSTOMER_CODE | CUSTOMER_NAME, PREFECTURE, INDUSTRY |
| MART.DIM_PRODUCT | 商品1つ | PRODUCT_CODE | PRODUCT_NAME, CATEGORY, UNIT_PRICE |
| MART.DIM_DATE | 1日 | DATE_DAY | YEAR, QUARTER, MONTH, YEAR_MONTH, FISCAL_YEAR, DAY_OF_WEEK, DAY_NAME_JA, IS_WEEKEND |

!!! note "数値の「足せる」「足せない」"
    数量や金額は、どの切り口で足しても意味があります（**足せる** 数値）。単価は、足しても意味がありません（平均なら意味がある）。設計書に書いておくと、BI ツールで集計の方法を決めるとき（#17）に迷いません。

---

## 【14:30-16:00】 セクション4: サンプルデータをスタースキーマに組み替える

### 4.1 ディメンションを作る（14:30-15:00）

!!! handson "ハンズオン：顧客と商品のディメンションを作る"
    1. Workspaces で新しい SQL のファイル `14_mart.sql` を作り、ロールを **SYSADMIN**、ウェアハウスを **TRAINING_WH** にする
    2. 下の SQL を実行する（4.2・4.3 の SQL も、このファイルに続けて書く）

```sql
-- 14_mart.sql：スタースキーマを作る（その1：顧客と商品）
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.MART;

-- 顧客のディメンション
CREATE OR REPLACE TABLE MART.DIM_CUSTOMER (
  CUSTOMER_CODE VARCHAR(10)  NOT NULL,
  CUSTOMER_NAME VARCHAR(100) NOT NULL,
  PREFECTURE    VARCHAR(10),
  INDUSTRY      VARCHAR(20),
  CONSTRAINT PK_DIM_CUSTOMER PRIMARY KEY (CUSTOMER_CODE)
)
COMMENT = '顧客のディメンション（1行＝顧客1社）';

INSERT INTO MART.DIM_CUSTOMER (CUSTOMER_CODE, CUSTOMER_NAME, PREFECTURE, INDUSTRY)
SELECT CUSTOMER_CODE, CUSTOMER_NAME, PREFECTURE, INDUSTRY
FROM RAW.CUSTOMERS;

-- 商品のディメンション
CREATE OR REPLACE TABLE MART.DIM_PRODUCT (
  PRODUCT_CODE VARCHAR(10)  NOT NULL,
  PRODUCT_NAME VARCHAR(100) NOT NULL,
  CATEGORY     VARCHAR(20)  NOT NULL,
  UNIT_PRICE   NUMBER(9,0)  NOT NULL,
  CONSTRAINT PK_DIM_PRODUCT PRIMARY KEY (PRODUCT_CODE)
)
COMMENT = '商品のディメンション（1行＝商品1つ）';

INSERT INTO MART.DIM_PRODUCT (PRODUCT_CODE, PRODUCT_NAME, CATEGORY, UNIT_PRICE)
SELECT PRODUCT_CODE, PRODUCT_NAME, CATEGORY, UNIT_PRICE
FROM RAW.PRODUCTS;

SELECT COUNT(*) FROM MART.DIM_CUSTOMER;   -- 50
SELECT COUNT(*) FROM MART.DIM_PRODUCT;    -- 30
```

ここでは RAW の列をそのまま写しただけですが、実務のディメンションでは、次のような整形をここで行います。

| 整形の例 | SQL の例 |
|---|---|
| 前後の空白を取る | `TRIM(CUSTOMER_NAME)` |
| 空の業種を「未設定」にする | `COALESCE(INDUSTRY, '未設定')` |
| 都道府県から地方を作る | `CASE WHEN PREFECTURE IN ('東京都', '神奈川県', '埼玉県', '千葉県') THEN '首都圏' ELSE 'その他' END` |

### 4.2 日付のディメンションを作る（15:00-15:15）

日付のディメンションは、元のデータがないので **SQL で日付を生成** します。2025年1月1日から2026年12月31日までの730日分を作ります。

```sql
-- 14_mart.sql（その2：日付のディメンション）
CREATE OR REPLACE TABLE MART.DIM_DATE (
  DATE_DAY     DATE        NOT NULL,
  YEAR         NUMBER(4,0) NOT NULL,
  QUARTER      NUMBER(1,0) NOT NULL,
  MONTH        NUMBER(2,0) NOT NULL,
  YEAR_MONTH   VARCHAR(7)  NOT NULL,
  FISCAL_YEAR  NUMBER(4,0) NOT NULL,
  DAY_OF_WEEK  NUMBER(1,0) NOT NULL,
  DAY_NAME_JA  VARCHAR(1)  NOT NULL,
  IS_WEEKEND   BOOLEAN     NOT NULL,
  CONSTRAINT PK_DIM_DATE PRIMARY KEY (DATE_DAY)
)
COMMENT = '日付のディメンション（1行＝1日。年度は4月始まり）';

INSERT INTO MART.DIM_DATE
SELECT
  DATE_DAY,
  YEAR(DATE_DAY)                                   AS YEAR,
  QUARTER(DATE_DAY)                                AS QUARTER,
  MONTH(DATE_DAY)                                  AS MONTH,
  TO_CHAR(DATE_DAY, 'YYYY-MM')                     AS YEAR_MONTH,
  IFF(MONTH(DATE_DAY) >= 4, YEAR(DATE_DAY), YEAR(DATE_DAY) - 1) AS FISCAL_YEAR,
  DAYOFWEEKISO(DATE_DAY)                           AS DAY_OF_WEEK,
  DECODE(DAYOFWEEKISO(DATE_DAY), 1, '月', 2, '火', 3, '水', 4, '木', 5, '金', 6, '土', 7, '日') AS DAY_NAME_JA,
  DAYOFWEEKISO(DATE_DAY) IN (6, 7)                 AS IS_WEEKEND
FROM (
  SELECT DATEADD(DAY, ROW_NUMBER() OVER (ORDER BY SEQ4()) - 1, '2025-01-01'::DATE) AS DATE_DAY
  FROM TABLE(GENERATOR(ROWCOUNT => 730))
);

SELECT COUNT(*), MIN(DATE_DAY), MAX(DATE_DAY) FROM MART.DIM_DATE;   -- 730、2025-01-01、2026-12-31
SELECT * FROM MART.DIM_DATE WHERE DATE_DAY BETWEEN '2026-03-30' AND '2026-04-02' ORDER BY DATE_DAY;
```

| 書き方 | 意味 |
|---|---|
| `TABLE(GENERATOR(ROWCOUNT => 730))` | 730行の空の行を作る（Snowflake の関数） |
| `ROW_NUMBER() OVER (ORDER BY SEQ4()) - 1` | 0, 1, 2, … の連番を作る（#13 のウィンドウ関数。`SEQ4()` だけだと番号が飛ぶことがあるので、`ROW_NUMBER()` で振り直す） |
| `DATEADD(DAY, n, '2025-01-01'::DATE)` | 2025-01-01 の n 日後。`::DATE` は日付型への変換 |
| `IFF(条件, 真のとき, 偽のとき)` | 条件で値を切り替える（`CASE` の短い書き方） |
| `DAYOFWEEKISO(日付)` | 曜日の番号（月曜=1 … 日曜=7） |
| `DECODE(値, 1, '月', 2, '火', …)` | 値に応じて置き換える |

2つ目の SELECT の結果で、年度が切り替わることを確認します。

| DATE_DAY | YEAR | QUARTER | MONTH | YEAR_MONTH | FISCAL_YEAR | DAY_OF_WEEK | DAY_NAME_JA | IS_WEEKEND |
|---|---|---|---|---|---|---|---|---|
| 2026-03-30 | 2026 | 1 | 3 | 2026-03 | 2025 | 1 | 月 | FALSE |
| 2026-03-31 | 2026 | 1 | 3 | 2026-03 | 2025 | 2 | 火 | FALSE |
| 2026-04-01 | 2026 | 2 | 4 | 2026-04 | 2026 | 3 | 水 | FALSE |
| 2026-04-02 | 2026 | 2 | 4 | 2026-04 | 2026 | 4 | 木 | FALSE |

> 日付のディメンションは、ファクトの日付の範囲をすべて含む必要があります。2027年のデータが入る前に、範囲を延ばして作り直します（実務では、10年分などを先に作っておくことが多いです）。

### 4.3 ファクトを作る（15:15-15:35）

```sql
-- 14_mart.sql（その3：売上のファクト）
CREATE OR REPLACE TABLE MART.FACT_SALES (
  ORDER_NO      VARCHAR(11)  NOT NULL,
  LINE_NO       NUMBER(3,0)  NOT NULL,
  ORDER_DATE    DATE         NOT NULL,
  CUSTOMER_CODE VARCHAR(10)  NOT NULL,
  PRODUCT_CODE  VARCHAR(10)  NOT NULL,
  SALES_REP     VARCHAR(20),
  QUANTITY      NUMBER(9,0)  NOT NULL,
  UNIT_PRICE    NUMBER(9,0)  NOT NULL,
  AMOUNT        NUMBER(12,0) NOT NULL,
  CONSTRAINT PK_FACT_SALES PRIMARY KEY (ORDER_NO, LINE_NO),
  CONSTRAINT FK_FACT_SALES_DATE     FOREIGN KEY (ORDER_DATE)    REFERENCES MART.DIM_DATE (DATE_DAY),
  CONSTRAINT FK_FACT_SALES_CUSTOMER FOREIGN KEY (CUSTOMER_CODE) REFERENCES MART.DIM_CUSTOMER (CUSTOMER_CODE),
  CONSTRAINT FK_FACT_SALES_PRODUCT  FOREIGN KEY (PRODUCT_CODE)  REFERENCES MART.DIM_PRODUCT (PRODUCT_CODE)
)
COMMENT = '売上のファクト（1行＝受注明細の1行）';

INSERT INTO MART.FACT_SALES
  (ORDER_NO, LINE_NO, ORDER_DATE, CUSTOMER_CODE, PRODUCT_CODE, SALES_REP, QUANTITY, UNIT_PRICE, AMOUNT)
SELECT
  I.ORDER_NO,
  I.LINE_NO,
  O.ORDER_DATE,
  O.CUSTOMER_CODE,
  I.PRODUCT_CODE,
  O.SALES_REP,
  I.QUANTITY,
  P.UNIT_PRICE,
  I.AMOUNT
FROM RAW.ORDER_ITEMS AS I
  INNER JOIN RAW.ORDERS   AS O ON I.ORDER_NO = O.ORDER_NO
  INNER JOIN RAW.PRODUCTS AS P ON I.PRODUCT_CODE = P.PRODUCT_CODE;

SELECT COUNT(*), SUM(QUANTITY), SUM(AMOUNT) FROM MART.FACT_SALES;
```

最後の SELECT の結果は、**2,685行、数量の合計 53,532、金額の合計 42,582,940** です。

!!! warning "内部結合で行が消えていないか"
    `INNER JOIN` は、結合の相手が見つからない行を **黙って落とします**。例えば、受注明細に商品マスタにない商品コードがあると、その行はファクトに入りません。
    ファクトを作ったら、**元の明細の行数と、ファクトの行数が同じか** を必ず確かめます（今回はどちらも 2,685 行）。

### 4.4 確認のクエリ（15:35-15:50）

スタースキーマを作ったら、**数字が合っているか** と **キーが正しいか** を確認します。

```sql
-- (1) 元のデータとファクトの合計が一致するか（両方 42582940 になる）
SELECT
  (SELECT SUM(AMOUNT) FROM RAW.ORDER_ITEMS) AS RAW_AMOUNT,
  (SELECT SUM(AMOUNT) FROM MART.FACT_SALES) AS FACT_AMOUNT;

-- (2) 主キーの重複がないか（0行なら問題なし。Snowflake は主キーをチェックしないため、自分で確かめる）
SELECT ORDER_NO, LINE_NO, COUNT(*) AS CNT
FROM MART.FACT_SALES
GROUP BY ORDER_NO, LINE_NO
HAVING COUNT(*) > 1;

-- (3) ディメンションにないキーを持つ行がないか（3つとも 0 になる）
SELECT
  COUNT_IF(D.DATE_DAY IS NULL)      AS NO_DATE,
  COUNT_IF(C.CUSTOMER_CODE IS NULL) AS NO_CUSTOMER,
  COUNT_IF(P.PRODUCT_CODE IS NULL)  AS NO_PRODUCT
FROM MART.FACT_SALES AS F
  LEFT JOIN MART.DIM_DATE     AS D ON F.ORDER_DATE = D.DATE_DAY
  LEFT JOIN MART.DIM_CUSTOMER AS C ON F.CUSTOMER_CODE = C.CUSTOMER_CODE
  LEFT JOIN MART.DIM_PRODUCT  AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE;

-- (4) 金額 = 数量 × 単価 になっているか（0 になる）
SELECT COUNT(*) FROM MART.FACT_SALES WHERE AMOUNT <> QUANTITY * UNIT_PRICE;
```

確認ができたら、スタースキーマを使って分析します。**結合はファクトから各ディメンションへの1段だけ** で済むことに注目してください。

```sql
-- 商品分類別・年別の売上
SELECT
  P.CATEGORY,
  SUM(IFF(D.YEAR = 2025, F.AMOUNT, 0)) AS AMOUNT_2025,
  SUM(IFF(D.YEAR = 2026, F.AMOUNT, 0)) AS AMOUNT_2026,
  SUM(F.AMOUNT)                        AS AMOUNT_TOTAL
FROM MART.FACT_SALES AS F
  INNER JOIN MART.DIM_PRODUCT AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE
  INNER JOIN MART.DIM_DATE    AS D ON F.ORDER_DATE = D.DATE_DAY
GROUP BY P.CATEGORY
ORDER BY AMOUNT_TOTAL DESC;
```

| CATEGORY | AMOUNT_2025 | AMOUNT_2026 | AMOUNT_TOTAL |
|---|---|---|---|
| 家具 | 5732660 | 6161560 | 11894220 |
| OA用品 | 4631800 | 4751500 | 9383300 |
| 紙製品 | 2811120 | 3710980 | 6522100 |
| 事務用品 | 3222920 | 3087820 | 6310740 |
| 筆記具 | 2515910 | 3153020 | 5668930 |
| ファイル | 1274340 | 1529310 | 2803650 |

> 2026年のデータは10月まで（10か月分）なので、2025年（12か月分）とそのまま比べると、2026年が小さく見えます。期間をそろえて比べるには、日付のディメンションの `MONTH` で `D.MONTH <= 10` のように絞ります。

```sql
-- 顧客の業種別の売上と受注件数
SELECT
  C.INDUSTRY,
  COUNT(DISTINCT F.ORDER_NO) AS ORDER_COUNT,
  SUM(F.AMOUNT)              AS AMOUNT
FROM MART.FACT_SALES AS F
  INNER JOIN MART.DIM_CUSTOMER AS C ON F.CUSTOMER_CODE = C.CUSTOMER_CODE
GROUP BY C.INDUSTRY
ORDER BY AMOUNT DESC;
```

| INDUSTRY | ORDER_COUNT | AMOUNT |
|---|---|---|
| 小売 | 243 | 10795160 |
| 医療 | 184 | 8027420 |
| 教育 | 192 | 7698880 |
| 卸売 | 162 | 6881770 |
| サービス | 108 | 4942570 |
| 製造 | 111 | 4237140 |

### 4.5 費用の確認と後片付け（15:50-16:00）

作業が終わったら、ウェアハウスが止まっていることと、使った量を確認します。

```sql
-- ウェアハウスの状態（state が SUSPENDED なら止まっている）
SHOW WAREHOUSES LIKE 'TRAINING_WH';

-- すぐに止めたいとき（60秒待たずに止める）
ALTER WAREHOUSE TRAINING_WH SUSPEND;
```

- 左のメニューの **Admin** » **Cost management** で、使ったクレジットを確認できます（集計に数時間の遅れがあることがあります）
- トライアルの残りの無料分は、Snowsight の左のメニューの下のほうに表示されます
- この回で作ったテーブルは、#15 でそのまま使います。**削除しないでください**

!!! note "すでに止まっているウェアハウスに SUSPEND を実行すると"
    止まっているウェアハウスに `ALTER WAREHOUSE ... SUSPEND` を実行すると、「すでに止まっている」という意味のエラーになります。害はありません。

---

## 【16:00-18:00】 課題

### 課題1: 返品データを加えたスタースキーマのテーブル設計書を書く（50分）

サンプル商事では、顧客からの返品を、次の形の CSV（`returns.csv`）で受け取っています。**返品のファクト** を加えたスタースキーマのテーブル設計書を書いてください。

```text
return_no,order_no,line_no,return_date,quantity,reason
RT2026001,SO202600455,3,2026-10-02,5,破損
RT2026002,SO202600470,2,2026-10-09,1,初期不良
RT2026003,SO202600480,4,2026-10-14,2,誤発注
RT2026004,SO202600490,2,2026-10-20,1,初期不良
RT2026005,SO202600510,1,2026-10-28,2,誤発注
RT2026006,SO202600515,1,2026-11-02,6,破損
```

| 列 | 意味 |
|---|---|
| return_no | 返品番号（1行に1つ） |
| order_no、line_no | 返品された受注明細（受注番号と行番号） |
| return_date | 返品を受け付けた日 |
| quantity | 返品の数量 |
| reason | 返品の理由 |

設計書に書くこと：

1. RAW のテーブル（`RAW.RETURNS`）の列と型
2. ファクト（`MART.FACT_RETURNS`）の **粒度**、主キー、列（型・意味・元の列・種類）。返品の金額の求め方も書く
3. どのディメンションとつなぐか（日付はどの日付でつなぐか）
4. 売上のファクトに返品を混ぜずに、**別のファクトにする理由**

<details markdown>
<summary>解答例</summary>

**1. RAW.RETURNS**

| 列 | 型 | 意味 |
|---|---|---|
| RETURN_NO | VARCHAR(9) NOT NULL | 返品番号 |
| ORDER_NO | VARCHAR(11) NOT NULL | 受注番号 |
| LINE_NO | NUMBER(3,0) NOT NULL | 行番号 |
| RETURN_DATE | DATE NOT NULL | 返品日 |
| QUANTITY | NUMBER(9,0) NOT NULL | 返品の数量 |
| REASON | VARCHAR(20) | 返品の理由 |

**2. MART.FACT_RETURNS**

| 項目 | 内容 |
|---|---|
| 粒度 | 返品の1行（返品番号で1行） |
| 元のデータ | RAW.RETURNS に MART.FACT_SALES を受注番号＋行番号で結合 |
| 主キー（チェックされない） | RETURN_NO |

| 列 | 型 | 意味 | 元の列 | 種類 |
|---|---|---|---|---|
| RETURN_NO | VARCHAR(9) | 返品番号 | RETURNS.RETURN_NO | 退化ディメンション |
| RETURN_DATE | DATE | 返品日 | RETURNS.RETURN_DATE | DIM_DATE への外部キー |
| ORDER_NO | VARCHAR(11) | 元の受注番号 | RETURNS.ORDER_NO | 退化ディメンション（FACT_SALES との対応） |
| LINE_NO | NUMBER(3,0) | 元の行番号 | RETURNS.LINE_NO | 退化ディメンション |
| CUSTOMER_CODE | VARCHAR(10) | 顧客コード | FACT_SALES.CUSTOMER_CODE | DIM_CUSTOMER への外部キー |
| PRODUCT_CODE | VARCHAR(10) | 商品コード | FACT_SALES.PRODUCT_CODE | DIM_PRODUCT への外部キー |
| REASON | VARCHAR(20) | 返品の理由 | RETURNS.REASON | 退化ディメンション |
| QUANTITY | NUMBER(9,0) | 返品の数量 | RETURNS.QUANTITY | 数値（足せる） |
| UNIT_PRICE | NUMBER(9,0) | 売ったときの単価 | FACT_SALES.UNIT_PRICE | 数値（足せない） |
| RETURN_AMOUNT | NUMBER(12,0) | 返品の金額（＝返品の数量 × 売ったときの単価） | 計算 | 数値（足せる） |

**3. ディメンションとのつながり**

- 日付：**返品日**（RETURN_DATE）で DIM_DATE とつなぐ。「10月の返品」は、10月に受け付けた返品を指すのが自然なため。元の受注日で分析したいときは、FACT_SALES と受注番号＋行番号で結合する
- 顧客・商品：元の売上の行から顧客コード・商品コードを引き継ぎ、DIM_CUSTOMER・DIM_PRODUCT とつなぐ（売上と同じディメンションを共有する）

```mermaid
flowchart TB
  FS["FACT_SALES<br>（売上）"]
  FR["FACT_RETURNS<br>（返品）"]
  D1["DIM_DATE"]
  D2["DIM_CUSTOMER"]
  D3["DIM_PRODUCT"]
  D1 --- FS
  D2 --- FS
  D3 --- FS
  D1 ---|"返品日"| FR
  D2 --- FR
  D3 --- FR
```

**4. 別のファクトにする理由**

- 粒度が違う：売上は「受注明細の1行」、返品は「返品の1行」。1つの明細に返品が複数回あることもある
- 日付の意味が違う：売上は受注日、返品は返品日。同じ列に混ぜると、月別の集計の意味があいまいになる
- 売上のファクトに返品の列を足すと、返品のない明細の行は空になり、返品が2回あると明細を2行にしなければならず、売上が二重に数えられる
- 2つのファクトが **同じディメンションを共有** していれば、「月別・分類別の売上と返品」を並べて比べられる（このように共有されるディメンションを、共通のディメンションと呼ぶ）

</details>

### 課題2: 設計したテーブルを作り、データを読み込む（50分）

課題1の設計に従って、次のことを行ってください。

1. 上の `returns.csv` の中身を、テキストエディタ（Mac のテキストエディットは、先に **フォーマット → 標準テキストにする** を選ぶ）で、文字コード **UTF-8** のファイルとして保存する
2. `RAW.RETURNS` を作り、ステージ `RAW.CSV_STAGE` に画面からファイルを置いて、**COPY INTO** で読み込む（先に `VALIDATION_MODE` で確認する）
3. `MART.FACT_RETURNS` を作り、データを入れる
4. 次の2つを求める
    - 返品の金額の合計
    - 2026年10月の、商品分類別の「売上」「返品」「差し引き（売上 − 返品）」（返品は返品日が10月のもの）

<details markdown>
<summary>解答例</summary>

```sql
USE ROLE SYSADMIN;
USE WAREHOUSE TRAINING_WH;
USE SCHEMA SAMPLE_SHOJI.RAW;

-- 1. RAW のテーブル
CREATE OR REPLACE TABLE RAW.RETURNS (
  RETURN_NO   VARCHAR(9)  NOT NULL,
  ORDER_NO    VARCHAR(11) NOT NULL,
  LINE_NO     NUMBER(3,0) NOT NULL,
  RETURN_DATE DATE        NOT NULL,
  QUANTITY    NUMBER(9,0) NOT NULL,
  REASON      VARCHAR(20)
);

-- （ここで、画面の Ingestion » Add Data » Load files into a Stage から
--   returns.csv を RAW.CSV_STAGE に置く）
LIST @RAW.CSV_STAGE;

-- 2. 確認してから読み込む
COPY INTO RAW.RETURNS
  FROM @RAW.CSV_STAGE
  FILES = ('returns.csv')
  FILE_FORMAT = (FORMAT_NAME = 'RAW.CSV_FORMAT')
  VALIDATION_MODE = 'RETURN_ERRORS';

COPY INTO RAW.RETURNS
  FROM @RAW.CSV_STAGE
  FILES = ('returns.csv')
  FILE_FORMAT = (FORMAT_NAME = 'RAW.CSV_FORMAT')
  ON_ERROR = 'ABORT_STATEMENT';

SELECT COUNT(*) FROM RAW.RETURNS;   -- 6

-- 3. 返品のファクト
USE SCHEMA SAMPLE_SHOJI.MART;

CREATE OR REPLACE TABLE MART.FACT_RETURNS (
  RETURN_NO     VARCHAR(9)   NOT NULL,
  RETURN_DATE   DATE         NOT NULL,
  ORDER_NO      VARCHAR(11)  NOT NULL,
  LINE_NO       NUMBER(3,0)  NOT NULL,
  CUSTOMER_CODE VARCHAR(10)  NOT NULL,
  PRODUCT_CODE  VARCHAR(10)  NOT NULL,
  REASON        VARCHAR(20),
  QUANTITY      NUMBER(9,0)  NOT NULL,
  UNIT_PRICE    NUMBER(9,0)  NOT NULL,
  RETURN_AMOUNT NUMBER(12,0) NOT NULL,
  CONSTRAINT PK_FACT_RETURNS PRIMARY KEY (RETURN_NO),
  CONSTRAINT FK_FACT_RETURNS_DATE     FOREIGN KEY (RETURN_DATE)   REFERENCES MART.DIM_DATE (DATE_DAY),
  CONSTRAINT FK_FACT_RETURNS_CUSTOMER FOREIGN KEY (CUSTOMER_CODE) REFERENCES MART.DIM_CUSTOMER (CUSTOMER_CODE),
  CONSTRAINT FK_FACT_RETURNS_PRODUCT  FOREIGN KEY (PRODUCT_CODE)  REFERENCES MART.DIM_PRODUCT (PRODUCT_CODE)
)
COMMENT = '返品のファクト（1行＝返品の1行）';

INSERT INTO MART.FACT_RETURNS
SELECT
  R.RETURN_NO,
  R.RETURN_DATE,
  R.ORDER_NO,
  R.LINE_NO,
  S.CUSTOMER_CODE,
  S.PRODUCT_CODE,
  R.REASON,
  R.QUANTITY,
  S.UNIT_PRICE,
  R.QUANTITY * S.UNIT_PRICE AS RETURN_AMOUNT
FROM RAW.RETURNS AS R
  INNER JOIN MART.FACT_SALES AS S
    ON R.ORDER_NO = S.ORDER_NO AND R.LINE_NO = S.LINE_NO;

-- 行数が RAW と同じか（6）
SELECT COUNT(*) FROM MART.FACT_RETURNS;

-- 4-1. 返品の金額の合計
SELECT SUM(RETURN_AMOUNT) FROM MART.FACT_RETURNS;   -- 15880

-- 4-2. 2026年10月の分類別の売上・返品・差し引き
WITH SALES AS (
  SELECT P.CATEGORY, SUM(F.AMOUNT) AS SALES_AMOUNT
  FROM MART.FACT_SALES AS F
    INNER JOIN MART.DIM_PRODUCT AS P ON F.PRODUCT_CODE = P.PRODUCT_CODE
    INNER JOIN MART.DIM_DATE    AS D ON F.ORDER_DATE = D.DATE_DAY
  WHERE D.YEAR_MONTH = '2026-10'
  GROUP BY P.CATEGORY
),
RETURNS_10 AS (
  SELECT P.CATEGORY, SUM(R.RETURN_AMOUNT) AS RETURN_AMOUNT
  FROM MART.FACT_RETURNS AS R
    INNER JOIN MART.DIM_PRODUCT AS P ON R.PRODUCT_CODE = P.PRODUCT_CODE
    INNER JOIN MART.DIM_DATE    AS D ON R.RETURN_DATE = D.DATE_DAY
  WHERE D.YEAR_MONTH = '2026-10'
  GROUP BY P.CATEGORY
)
SELECT
  S.CATEGORY,
  S.SALES_AMOUNT,
  COALESCE(R.RETURN_AMOUNT, 0)                  AS RETURN_AMOUNT,
  S.SALES_AMOUNT - COALESCE(R.RETURN_AMOUNT, 0) AS NET_AMOUNT
FROM SALES AS S
  LEFT JOIN RETURNS_10 AS R ON S.CATEGORY = R.CATEGORY
ORDER BY NET_AMOUNT DESC;
```

4-2 の結果：

| CATEGORY | SALES_AMOUNT | RETURN_AMOUNT | NET_AMOUNT |
|---|---|---|---|
| 家具 | 511480 | 0 | 511480 |
| 紙製品 | 500140 | 6600 | 493540 |
| OA用品 | 470100 | 2200 | 467900 |
| 筆記具 | 315820 | 0 | 315820 |
| 事務用品 | 290620 | 5400 | 285220 |
| ファイル | 140490 | 0 | 140490 |

合計は、売上 2,228,650、返品 14,200、差し引き 2,214,450 です。RT2026006（返品日 2026-11-02）は10月に入らないので、返品の合計 15,880 との差 1,680 は11月の返品です。

**確認ポイント**

- [ ] 売上と返品を **それぞれ集計してから** 結合している（ファクトどうしを先に結合して集計すると、1つの明細に返品が複数あるときに売上が二重に数えられる）
- [ ] 返品がない分類も 0 として表示されている（`LEFT JOIN` と `COALESCE`）
- [ ] RAW.RETURNS と FACT_RETURNS の行数が同じ（6行）

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. この回で作ったもの（ウェアハウス、データベース、スキーマ、ファイル形式、ステージ、テーブル）を一覧にし、それぞれの役割を1行で書く
2. 画面からのアップロードと、ステージ＋COPY INTO を、「向いている場面」で比べる
3. FACT_SALES の粒度を「受注の1件」にしていたら、何が困るか

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| データ基盤の新規構築 | データベース・スキーマ（RAW／MART などの層）・ウェアハウスの構成を決め、名前の付け方をそろえる |
| データの取り込みの作成 | 業務システムが出力した CSV をステージに置き、ファイル形式と COPY INTO で読み込む。外部ステージ（クラウドのストレージ）を使うことが多い |
| 分析用のテーブルの設計 | 分析の質問から、ファクトの粒度とディメンションを決め、テーブル設計書を書く |
| テスト | 元のデータとファクトの件数・合計の一致、キーの重複、ディメンションにないキーを SQL で確かめる |
| 運用保守 | 読み込みのエラー（文字コード、列の数の違い、日付の形の違い）を COPY_HISTORY で調べる。ウェアハウスのサイズと自動停止を見直して費用を抑える |
| データの調査 | 「集計が合わない」という問い合わせで、二重の読み込みや内部結合で落ちた行がないかを調べる |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- Snowflake でのデータベース・スキーマ・ウェアハウスの構築（サイズ・自動停止の設定）（研修）
- Snowflake の内部ステージ・ファイル形式・COPY INTO を用いた CSV データの読み込み（研修）
- スタースキーマ（ファクト・ディメンション）による分析用テーブルの設計と、SQL によるデータの組み替え（研修）
- 件数・合計の突き合わせ、キーの重複・参照の確認による、データの検証（研修）

---

## 今回のまとめ

### 学習した内容

#### Snowflake の仕組み
- 計算（ウェアハウス）と保存（ストレージ）が分かれている。ウェアハウスは動いている時間だけ費用がかかる
- ウェアハウスのサイズ（XSMALL から2倍ずつ）、自動停止（AUTO_SUSPEND）と自動再開（AUTO_RESUME）
- アカウント → データベース → スキーマ → テーブル の入れ物。ロール（SYSADMIN など）で権限を持つ

#### データの読み込み
- 画面からのアップロード（**Ingestion** » **Add Data** » **Load data into a Table**）
- ファイル形式（FILE FORMAT）、内部ステージ（STAGE）、画面からステージにファイルを置く（**Load files into a Stage**）
- `LIST` と `$1, $2` でステージのファイルを確認、`COPY INTO` で読み込み、`VALIDATION_MODE` と `ON_ERROR`
- 読み込みの記録（64日間）による二重読み込みの防止、`COPY_HISTORY`

#### テーブル設計
- スタースキーマ：ファクト（数値）とディメンション（切り口）
- 粒度：ファクトの1行が何を表すか。迷ったら最も細かい粒度
- 退化ディメンション、日付のディメンション、足せる数値と足せない数値
- Snowflake の主キー・外部キーはチェックされない。SQL で確かめる

### 重要なポイント

1. **ウェアハウスは小さく、自動停止は短く** — 研修は XSMALL・60秒で足りる
2. **RAW はそのまま、加工は MART で** — 間違えても RAW から作り直せる
3. **繰り返す読み込みは COPY INTO で SQL に残す** — 同じ手順を誰でも再実行できる
4. **最初に粒度を決める** — 粒度の違う数値を1つのファクトに混ぜない
5. **作ったら必ず突き合わせる** — 件数・合計・キーの重複・ディメンションにないキー

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| `No active warehouse selected` のようなエラーが出る | ウェアハウスを選んでいない。`USE WAREHOUSE TRAINING_WH;` を実行するか、ファイルの上のウェアハウスの選択を変える |
| `Object does not exist or not authorized` と出る | 名前の間違いか、ロールが違う（作ったロールとは別のロールで見ている）。ロールを SYSADMIN にし、`データベース.スキーマ.テーブル` の形で書く |
| 画面の読み込みで、見出しの行がデータとして入った | 見出しを飛ばす設定になっていない。`TRUNCATE TABLE` で空にして、設定を直して読み込み直す |
| COPY INTO を2回実行したのに、件数が増えない | 正しい動き。読み込み済みのファイルは記録されていて、二重に読み込まれない |
| `FORCE = TRUE` で読み込んだら、件数が2倍になった | 先に `TRUNCATE TABLE` で空にしてから読み込み直す |
| 日本語が文字化けする | ファイルの文字コードが UTF-8 でない。ファイルを UTF-8 で保存し直すか、ファイル形式の `ENCODING` を合わせる |
| 主キーを付けたのに、重複した行が入った | Snowflake の主キーはチェックされない。`GROUP BY … HAVING COUNT(*) > 1` で自分で確かめる |
| ファクトの行数が元の明細より少ない | `INNER JOIN` で相手が見つからない行が落ちている。`LEFT JOIN` で相手が NULL の行を探す |

### 次回の予告

次回（#15）は、今回作ったスタースキーマを使って、Snowflake での **変換処理と運用** を学びます。

- ビュー、CREATE TABLE AS SELECT（CTAS）、MERGE による差分の反映
- タスクによる定期実行と、処理の順番（タスクのつながり）、実行履歴の確認
- ロールと権限：分析担当のロールを作り、MART だけを読めるようにする
- コストの管理（リソースモニター）、タイムトラベル（過去のデータに戻す）

今回作ったデータベース `SAMPLE_SHOJI`（RAW・MART）とウェアハウス `TRAINING_WH` をそのまま使うので、**削除しないでください**。
