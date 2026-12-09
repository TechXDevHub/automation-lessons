# データ基盤の全体像と BigQuery

> **#13** ／ 講義6時間 + 課題2時間
> 前提知識: [SQL](../05_sql/01_SQL.md)（#12）

!!! env "使用する環境（確認日：2026-12-09）"
    この章（#13〜#16）では、3つのデータ基盤の無料の環境を使います。#14 以降の環境は、それぞれの回の前日に用意してください。

    | 回 | 環境 | 公式ページ | 主な制限 |
    |---|---|---|---|
    | #13 | BigQuery サンドボックス | [BigQuery サンドボックスを使ってみる](https://docs.cloud.google.com/bigquery/docs/sandbox) | テーブル・ビューは60日で自動的に消える。DML などは使えない（下記） |
    | #14・#15 | Snowflake の無料トライアル | [Snowflake 無料トライアル](https://signup.snowflake.com/) | 30日、または無料分を使い切ると終わる |
    | #16 | Databricks Free Edition | [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) | 個人の学習用（商用での利用は対象外。条件は公式ページで確認） |

    **今回使う BigQuery サンドボックスの条件**

    - 必要なもの: **Google アカウント** だけ。クレジットカードの登録や、請求先アカウント（お金を払うための設定）の作成は不要
    - 保存できる量: **10 GiB**（あとでデータを消しても、使える量は戻らない）
    - クエリで処理できる量: **月に 1 TiB**（無料枠と同じ）
    - 期限: テーブル・ビュー・パーティションは、作ってから **60日** で自動的に消える。総合演習（#21〜#23）まで60日を超える場合は、もう一度読み込む
    - 使えない機能（公式ページの例）: ストリーミング（データを1行ずつ流し込む）、**DML（INSERT・UPDATE・DELETE などのデータを変える文）**、継続的クエリ、BigQuery Data Transfer Service（定期的なデータの取り込み）、有料のエディションの機能。使おうとすると `billingNotEnabled` のエラーになる
    - 使える機能: CSV の読み込み、SELECT のクエリ、**ビューの作成**（ビューも60日で消える）、公開データセットの利用
    - 会社の Google アカウント（Google Workspace）では、管理者の設定でプロジェクトを作れないことがあります。その場合は個人の Google アカウントを使ってください
    - 条件は変わることがあります。受講前に公式ページで最新の内容を確認してください

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | データ基盤の全体像、主な製品、レイヤーの分け方（生データ→整形→集計） | セクション1 |
| **10:30-12:00** | BigQuery サンドボックスの開始、プロジェクト・データセット・テーブル、CSV の読み込み、スキーマ | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | BigQuery での SQL、処理するデータの量と料金の考え方、パーティション（参考）、公開データセット | セクション3 |
| **14:30-16:00** | ウィンドウ関数（ROW_NUMBER・RANK・累計・移動平均・前月比）、WITH 句（CTE） | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- DWH・データレイク・データマート、ETL と ELT の違いを説明できる
- 業務システムのデータベースと分析用のデータ基盤の違い（行指向と列指向、料金の仕組み）を説明できる
- BigQuery のサンドボックスで、データセットを作り、スキーマを指定して CSV を読み込める
- クエリが処理するデータの量を確かめ、少なくする書き方ができる
- ウィンドウ関数と WITH 句（CTE）を使って、順位・累計・前月比などを求められる

---

## 【9:00-10:30】 セクション1: データ基盤の全体像

### 1.1 なぜデータ基盤が必要か（9:00-9:20）

#12 では、SQLite の1つのファイルに4つのテーブルを入れて集計しました。実際の会社では、データはいろいろなところに分かれています。

| データ | 置き場所（サンプル商事の例） |
|---|---|
| 受注・受注明細 | 販売管理システムのデータベース |
| 顧客 | 営業支援のクラウドサービス（CRM） |
| 予算 | 経理部の Excel |
| Web サイトのアクセス | アクセス解析のサービス |
| 売上の月次の一覧 | RPA が業務システムの画面から取り出した CSV（#7） |

「顧客の業種別に、予算と実績を比べたい」と思っても、データが別々の場所にあると、毎月だれかが手作業で集めて Excel でつなげることになります。また、業務システムのデータベースで重い集計を実行すると、**受注の登録などの業務の処理が遅くなる** おそれがあります。

そこで、分析に使うデータを **1か所に集めて、分析しやすい形にしておく仕組み** を作ります。これが **データ基盤** です。

```mermaid
flowchart LR
  subgraph S1["データの発生元"]
    A1["販売管理システム"]
    A2["CRM"]
    A3["Excel・CSV"]
  end
  subgraph S2["データ基盤"]
    B1["生データ<br>（そのまま保存）"]
    B2["整形したデータ<br>（型・名前をそろえる）"]
    B3["集計したデータ<br>（目的ごと）"]
  end
  subgraph S3["使う人・使うツール"]
    C1["BI ツール<br>（#17〜#20）"]
    C2["分析担当者の SQL"]
    C3["業務の自動化<br>（RPA など）"]
  end
  A1 --> B1
  A2 --> B1
  A3 --> B1
  B1 --> B2 --> B3
  B3 --> C1
  B2 --> C2
  B3 --> C3
```

### 1.2 DWH・データレイク・データマート（9:20-9:40）

| 用語 | 意味 | 入れるもの |
|---|---|---|
| **DWH**（データウェアハウス） | 分析のために、整理したデータを表の形でためておくデータベース | 受注・顧客などの表データ。SQL で集計する |
| **データレイク** | どんな形のデータでも、そのままの形で安く大量にためておく場所 | CSV、JSON、ログ、画像など。まず置いておき、使うときに加工する |
| **データマート** | 特定の部門や目的のために、DWH から切り出した小さな集計データ | 「営業部向けの月別売上」「経理部向けの請求の集計」 |
| **レイクハウス** | データレイクの上で、DWH のように表として扱えるようにした仕組み | #16 の Databricks がこの考え方 |

### 1.3 業務システムのデータベースと分析用のデータ基盤の違い（9:40-10:00）

| 観点 | 業務システムのデータベース（例：販売管理） | 分析用のデータ基盤（例：BigQuery） |
|---|---|---|
| 主な処理 | 1件ずつの登録・更新（受注を1件登録する） | 大量の行をまとめて読む集計（2年分の売上を月別に） |
| データの持ち方 | **行指向**：1行分のデータをまとめて保存 | **列指向**：1列分のデータをまとめて保存 |
| 得意なこと | 1件を探す・書き換える（インデックスを使う） | 少ない列を、大量の行について集計する |
| 料金の考え方 | サーバーの大きさと台数で決まることが多い | **保存した量** と **処理した量（または計算に使った時間）** で決まることが多い |
| データの新しさ | 今の状態（最新） | 数分〜1日ごとに取り込む。履歴をためる |

**行指向と列指向** の違いを、受注のテーブルで考えます。

```mermaid
flowchart TB
  subgraph R["行指向：行ごとにまとめて保存"]
    R1["SO202500001, C011, 2025-01-02, 伊藤"]
    R2["SO202500002, C015, 2025-01-03, 高橋"]
    R3["SO202500003, C017, 2025-01-03, 伊藤"]
  end
  subgraph C["列指向：列ごとにまとめて保存"]
    C1["order_no: SO202500001, SO202500002, SO202500003"]
    C2["customer_code: C011, C015, C017"]
    C3["order_date: 2025-01-02, 2025-01-03, 2025-01-03"]
    C4["sales_rep: 伊藤, 高橋, 伊藤"]
  end
```

「担当者ごとの受注件数」を数えるとき、行指向では各行のすべての列を読む必要があります。列指向では **sales_rep の列だけを読めば済みます**。同じ値が並ぶので圧縮もしやすくなります。そのため、BigQuery のような列指向のデータ基盤では、**SELECT に書いた列の分だけ** データを読みます。これが 3.2 の料金の考え方につながります。

### 1.4 ETL と ELT、レイヤーの分け方（10:00-10:20）

データを発生元から集めて使える形にする処理には、2つの順番があります。

| 方式 | 順番 | 特徴 |
|---|---|---|
| **ETL** | Extract（取り出す）→ **Transform（加工する）** → Load（読み込む） | データ基盤に入れる前に、専用のツールやプログラムで加工する。以前からの方式 |
| **ELT** | Extract → Load → **Transform** | まずそのまま読み込み、**データ基盤の中で SQL で加工する**。データ基盤の計算能力が高くなったため、今はこちらが多い |

ELT では、データ基盤の中を **レイヤー**（層）に分けて管理するのが一般的です。

| レイヤー | 呼び方の例 | 中身 | サンプル商事の例 |
|---|---|---|---|
| 生データ | raw、ブロンズ | 発生元のデータをそのままの形で保存。直さない | CSV を読み込んだ customers・orders などのテーブル |
| 整形 | staging、シルバー | 型・名前をそろえ、テーブルをつなげ、間違いを除いたもの | 受注・明細・顧客・商品をつなげた `v_order_details` |
| 集計 | mart、ゴールド | 目的ごとに集計したもの。BI ツールはここにつなぐ | 月別売上の `v_monthly_sales`、顧客ごとのまとめ `v_customer_summary` |

生データを直さずに残しておくと、加工の手順に間違いが見つかったときに、**生データから作り直せます**。今回は、この3つのレイヤーを BigQuery のテーブルとビューで作ります。

### 1.5 主なデータ基盤の製品（10:20-10:30）

| 製品 | 提供会社 | 特徴 | この研修 |
|---|---|---|---|
| BigQuery | Google Cloud | サーバーの準備がいらない。処理したデータの量で料金が決まる方式がある | #13 |
| Snowflake | Snowflake | 保存と計算が分かれている。計算用の「ウェアハウス」の大きさと動いた時間で料金が決まる | #14・#15 |
| Databricks | Databricks | データレイクの上で、SQL と Python（Spark）の両方で処理する | #16 |
| Amazon Redshift | Amazon Web Services | AWS のサービスと組み合わせて使う DWH | 紹介のみ |
| Microsoft Fabric | Microsoft | Power BI などと一体になったデータ分析の基盤 | 紹介のみ |

どの製品も、**SQL で集計する** という点は共通です。#12 の SQL がそのまま基礎になります。

---

## 【10:30-12:00】 セクション2: BigQuery にデータを読み込む

### 2.1 BigQuery の構成（10:30-10:40）

| 単位 | 意味 | 今回 |
|---|---|---|
| **プロジェクト** | Google Cloud の使い方をまとめる一番大きな単位。料金や権限はプロジェクトごと | サンドボックスで1つ作る |
| **データセット** | テーブルやビューを入れるフォルダのようなもの。**保存する場所（リージョン）** を決める | `sample_shoji` |
| **テーブル** | データの入った表 | `customers`、`products`、`orders`、`order_items` |
| **ビュー** | 保存した SELECT（#12 と同じ） | `v_order_details` など |

SQL の中では、テーブルを `プロジェクトID.データセット.テーブル` の形で書きます。今開いているプロジェクトのテーブルなら、プロジェクト ID を省略して `sample_shoji.orders` と書けます。

BigQuery を操作する画面を **BigQuery Studio** と呼びます。

| 画面の部分 | 使い方 |
|---|---|
| 左の **エクスプローラ**（Explorer） | プロジェクト・データセット・テーブルの一覧。テーブルを選ぶと、右にスキーマや中身が出る |
| 右の作業エリア | クエリのエディタ、テーブルの詳細（スキーマ・詳細・プレビュー）をタブで開く |
| クエリのエディタの上 | **実行**（Run）のボタンと、「このクエリを実行すると ○○ が処理されます」という処理量の見積もり |
| エディタの下 | クエリの結果。**結果を保存**（Save results）で CSV やスプレッドシートに書き出せる |

> 画面は日本語で表示されますが、ボタンの名前は変わることがあります。この教材では、日本語の名前のあとに（）で英語の名前を書きます。見つからないときは、公式の手順のページで最新の画面を確認してください。

### 2.2 ハンズオン: サンドボックスの開始とデータセットの作成（10:40-11:00）

!!! handson "ハンズオン：サンドボックスの開始"
    1. ブラウザで [BigQuery Studio](https://console.cloud.google.com/bigquery) を開き、Google アカウントでログインする
    2. 初めての場合は、国を選び、利用規約に同意して **同意して続行**（Agree and continue）をクリックする
    3. **プロジェクトを作成**（Create project）をクリックする
    4. **プロジェクト名** に `shoji-training` などの名前を入れる。**組織** は「組織なし」（No organization）のままにし、**作成**（Create）をクリックする
    5. 画面の上にプロジェクト名が表示され、「サンドボックス」であることの表示が出ていることを確認する
    6. プロジェクト名の下に小さく表示される **プロジェクト ID**（例：`shoji-training-123456`）を控えておく（世界で1つの名前なので、プロジェクト名に数字が付くことがある）

最新の手順は [BigQuery サンドボックスを使ってみる](https://docs.cloud.google.com/bigquery/docs/sandbox) で確認してください。

!!! handson "ハンズオン：データセットの作成"
    1. 左の **エクスプローラ** で、自分のプロジェクトを開く
    2. プロジェクトの **︙**（アクションを表示）から、または **データセット**（Datasets）を開いて、**データセットを作成**（Create dataset）をクリックする
    3. 次のように入力する
        - **データセット ID**：`sample_shoji`（使える文字は英字・数字・`_`。`-` や空白は使えない。大文字と小文字は区別される）
        - **ロケーションタイプ**：**リージョン**（Region）を選び、`asia-northeast1（東京）` を選ぶ
        - そのほかは変えない（サンドボックスでは、テーブルの有効期限が自動で60日になる）
    4. **データセットを作成** をクリックする
    5. エクスプローラに `sample_shoji` が表示されることを確認する

> **ロケーションはあとから変えられません。** また、1つのクエリの中で、違うロケーションのデータセットのテーブルを一緒に使うことはできません。チームで使うときは、最初にロケーションをそろえます。

### 2.3 スキーマとデータ型（11:00-11:15）

**スキーマ** は、テーブルの列名・データ型・必須かどうかの定義です。BigQuery の主なデータ型は次のとおりです。SQLite と違い、**日付の型（DATE）があります**。

| BigQuery の型 | 入れるもの | #12 の SQLite では |
|---|---|---|
| `STRING` | 文字列 | TEXT |
| `INT64` | 整数 | INTEGER |
| `NUMERIC` | 小数（金額の計算など、誤差を出したくないもの） | — |
| `FLOAT64` | 小数（誤差が出ることがある） | REAL |
| `DATE` | 日付（`YYYY-MM-DD`） | TEXT で代用 |
| `TIMESTAMP`、`DATETIME` | 日時 | TEXT で代用 |
| `BOOL` | 真偽（true / false） | INTEGER の 0・1 で代用 |

| モード | 意味 |
|---|---|
| `REQUIRED` | 必須（#12 の NOT NULL） |
| `NULLABLE` | 空でもよい（省略したときはこちら） |

> BigQuery の主キーや外部キーは「情報として登録できるが、**重複や存在しない値を止めない**」ものです（NOT ENFORCED）。データの正しさは、読み込む前の確認や、確認のクエリで守ります。

#### 自動検出（Auto detect）に任せない理由

CSV の読み込みには、列名とデータ型を自動で決める **自動検出** があります。BigQuery は、**1行目がすべて文字列で、2行目以降に数値や日付が入っている** ときに、1行目を列名と判断します。ところが customers.csv は、**すべての列が文字列** です。この場合は1行目を列名と判断できず、列名が `string_field_0` のようになり、1行目の「customer_code, customer_name, …」がデータとして入ってしまいます。

そこで今回は、**スキーマを自分で書き、1行目（列名の行）を読み飛ばす** 方法で読み込みます。実務でも、毎回同じ形で読み込むテーブルは、スキーマを決めておくのが基本です。

### 2.4 ハンズオン: CSV の読み込み（11:15-12:00）

#### 手順1：CSV をダウンロードする

#12 でダウンロードした4つの CSV を使います。手元にない場合は、次のリンクを右クリックして **名前を付けてリンク先を保存** でダウンロードしてください。

- [customers.csv](https://techxdevhub.github.io/automation-lessons/assets/data/customers.csv)
- [products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv)
- [orders.csv](https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv)
- [order_items.csv](https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv)

#### 手順2：テーブルを作って読み込む

!!! handson "ハンズオン：CSV からテーブルを作る（customers）"
    1. エクスプローラで `sample_shoji` を選び、**テーブルを作成**（Create table）をクリックする
    2. **ソース**（Source）を次のようにする
        - **テーブルの作成元**（Create table from）：**アップロード**（Upload）
        - **ファイルを選択**（Select file）：**参照**（Browse）から `customers.csv` を選ぶ
        - **ファイル形式**（File format）：**CSV**
    3. **送信先**（Destination）を次のようにする
        - **データセット**：`sample_shoji`
        - **テーブル**：`customers`（CSV のファイル名と同じにする）
        - **テーブルタイプ**：ネイティブ テーブル（Native table）のまま
    4. **スキーマ**（Schema）で **テキストとして編集**（Edit as text）をオンにし、下の customers のスキーマ（JSON）を貼り付ける。**自動検出** にはチェックを入れない
    5. **詳細オプション**（Advanced options）を開き、**スキップするヘッダー行**（Header rows to skip）に `1` を入れる
    6. **テーブルを作成**（Create table）をクリックする
    7. 読み込みが終わったら、エクスプローラで `customers` を選び、**スキーマ** のタブで列名とデータ型を、**プレビュー**（Preview）のタブで中身を確認する

同じ手順で、products・orders・order_items も読み込みます。スキーマは次のとおりです。

**customers**

```json
[
  {"name": "customer_code", "type": "STRING", "mode": "REQUIRED"},
  {"name": "customer_name", "type": "STRING", "mode": "REQUIRED"},
  {"name": "prefecture",    "type": "STRING", "mode": "NULLABLE"},
  {"name": "industry",      "type": "STRING", "mode": "NULLABLE"}
]
```

**products**

```json
[
  {"name": "product_code", "type": "STRING", "mode": "REQUIRED"},
  {"name": "product_name", "type": "STRING", "mode": "REQUIRED"},
  {"name": "category",     "type": "STRING", "mode": "NULLABLE"},
  {"name": "unit_price",   "type": "INT64",  "mode": "NULLABLE"}
]
```

**orders**

```json
[
  {"name": "order_no",      "type": "STRING", "mode": "REQUIRED"},
  {"name": "customer_code", "type": "STRING", "mode": "REQUIRED"},
  {"name": "order_date",    "type": "DATE",   "mode": "REQUIRED"},
  {"name": "sales_rep",     "type": "STRING", "mode": "NULLABLE"}
]
```

**order_items**

```json
[
  {"name": "order_no",     "type": "STRING", "mode": "REQUIRED"},
  {"name": "line_no",      "type": "INT64",  "mode": "REQUIRED"},
  {"name": "product_code", "type": "STRING", "mode": "REQUIRED"},
  {"name": "quantity",     "type": "INT64",  "mode": "REQUIRED"},
  {"name": "amount",       "type": "INT64",  "mode": "REQUIRED"}
]
```

> **読み込みをやり直すとき**：同じテーブルにもう一度読み込むと、初期の設定では **行が追加されて二重になります**。やり直すときは、**詳細オプション** の **書き込み設定**（Write preference）で **テーブルを上書きする**（Overwrite table）を選ぶか、テーブルを削除してから読み込みます。

うまくいかないときは、次を確かめます。

| エラーや症状 | 原因と対処 |
|---|---|
| `Could not parse 'order_date' as INT64` のように、型が合わないエラー | スキーマの列の順番が CSV と違う。CSV の列の順番どおりに書く |
| `Could not parse 'customer_code' as …` のように、1行目でエラー | **スキップするヘッダー行** が 0 のまま。1 にする |
| 列名が `string_field_0` のような名前になった | 自動検出で読み込んでいる。テーブルを削除して、スキーマを指定して読み込み直す |
| 日本語が文字化けする | CSV の文字コードが UTF-8 でない（今回の CSV は UTF-8）。Excel で開いて保存し直した CSV は、文字コードが変わっていることがあるので、ダウンロードした元のファイルを使う |

最新の手順は [ローカル ファイルからデータを読み込む](https://docs.cloud.google.com/bigquery/docs/batch-loading-data) で確認してください（コンソールからアップロードできるファイルは 100 MB まで。それより大きいファイルは Cloud Storage に置いてから読み込みます）。

#### 手順3：件数を確かめる

**クエリを作成**（エディタの **+**、または **SQL クエリ**）で新しいエディタを開き、次のクエリを実行します。#12 と同じ SQL です。

```sql
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM sample_shoji.customers
UNION ALL
SELECT 'products', COUNT(*) FROM sample_shoji.products
UNION ALL
SELECT 'orders', COUNT(*) FROM sample_shoji.orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM sample_shoji.order_items;
```

customers 50、products 30、orders 1000、order_items 2685 になれば成功です（結果の行の順番は変わることがあります）。

---

## 【13:00-14:30】 セクション3: BigQuery での SQL

### 3.1 SQLite との違い（13:00-13:30）

BigQuery の SQL は **GoogleSQL** と呼ばれます。SELECT・JOIN・GROUP BY・HAVING・サブクエリの書き方は #12 とほとんど同じです。違いは主に関数の名前です。

| やりたいこと | SQLite（#12） | BigQuery（GoogleSQL） |
|---|---|---|
| 年月の文字列にする | `substr(order_date, 1, 7)`、`strftime('%Y-%m', order_date)` | `FORMAT_DATE('%Y-%m', order_date)` |
| 月初の日付にする | `date(order_date, 'start of month')` | `DATE_TRUNC(order_date, MONTH)` |
| 年を取り出す | `strftime('%Y', order_date)` | `EXTRACT(YEAR FROM order_date)`（数値で返る） |
| 日付の足し算 | `date(order_date, '+30 days')` | `DATE_ADD(order_date, INTERVAL 30 DAY)` |
| 日数の差 | `julianday(a) - julianday(b)` | `DATE_DIFF(a, b, DAY)` |
| 日付の値を書く | `'2026-10-01'`（文字列） | `DATE '2026-10-01'`（文字列のままでも、DATE の列と比べるときは変換される） |
| 文字列をつなげる | `a \|\| b` | `CONCAT(a, b)`（`\|\|` も使える） |
| 割り算 | `7 / 2` は 3（整数どうしは切り捨て） | `7 / 2` は 3.5（いつも小数で返る）。0 で割ってもエラーにしないときは `SAFE_DIVIDE(a, b)` |
| テーブル名 | `orders` | `sample_shoji.orders`（プロジェクト ID から書くときは `` `プロジェクトID.sample_shoji.orders` `` のようにバッククォートで囲む） |
| GROUP BY にない列を SELECT に書く | エラーにならない（値が決まらない） | エラーになる |

```sql
-- 2026年の月別の受注件数と売上（#12 の 2.4 を BigQuery で）
SELECT
  FORMAT_DATE('%Y-%m', o.order_date) AS order_month,
  COUNT(DISTINCT o.order_no) AS order_count,
  SUM(i.amount) AS sales_amount
FROM sample_shoji.orders AS o
INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
WHERE o.order_date >= DATE '2026-01-01'
GROUP BY order_month
ORDER BY order_month;
```

結果は #12 と同じく10行で、2026-01 は 51件・2,134,420 円、2026-10 は 57件・2,228,650 円です。BigQuery では、GROUP BY に SELECT で付けた名前（`order_month`）を書けます。

#### ハンズオン：整形のレイヤーのビューを作る

1.4 の「整形」のレイヤーとして、4つのテーブルをつなげたビューを作ります。#12 の `v_order_details` と同じ内容です。

```sql
CREATE OR REPLACE VIEW sample_shoji.v_order_details AS
SELECT
  o.order_no,
  i.line_no,
  o.order_date,
  DATE_TRUNC(o.order_date, MONTH) AS order_month,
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
FROM sample_shoji.orders AS o
INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
INNER JOIN sample_shoji.customers AS c ON o.customer_code = c.customer_code
INNER JOIN sample_shoji.products AS p ON i.product_code = p.product_code;
```

!!! handson "ハンズオン：ビューの作成と確認"
    1. 上の SQL をエディタに貼り付けて **実行** する
    2. エクスプローラの `sample_shoji` に `v_order_details` が表示されることを確認する
    3. `SELECT COUNT(*) FROM sample_shoji.v_order_details;` を実行し、2685 になることを確認する
    4. `SELECT category, SUM(amount) AS sales_amount FROM sample_shoji.v_order_details GROUP BY category ORDER BY sales_amount DESC;` を実行し、家具 11,894,220 円が1行目になることを確認する

- `CREATE OR REPLACE VIEW` は、「なければ作り、あれば置き換える」という意味。ビューを直すときに、消してから作り直す手間がない
- ビューを作る文（CREATE VIEW）は DDL（データの入れ物を定義する文）で、サンドボックスでも使える。使えないのは、データを変える DML（INSERT・UPDATE・DELETE など）
- `order_month` は、文字列ではなく **DATE 型の月初の日付**（2026-10-01 など）にしている。BI ツールで「日付」として扱えるようにするため

### 3.2 処理するデータの量と料金の考え方（13:30-14:00）

BigQuery の料金には、**保存の料金** と **クエリの料金** があります。クエリの料金には、**処理したデータの量で決まる方式**（オンデマンド）と、**あらかじめ確保した計算の能力で決まる方式** があります。サンドボックスでは、オンデマンドの無料枠（月に 1 TiB）の範囲で使います。最新の料金は [BigQuery の料金](https://cloud.google.com/bigquery/pricing) で確認してください。

オンデマンドでは、**クエリが読んだ列のデータの量** で料金が決まります。1.3 の列指向のとおり、読む列が少ないほど処理する量は少なくなります。

!!! handson "ハンズオン：処理するデータの量を確かめる"
    1. エディタに次のクエリを書く（まだ実行しない）

        ```sql
        SELECT * FROM sample_shoji.orders;
        ```

    2. エディタの右上（または上）に「このクエリを実行すると ○○ KB が処理されます」と表示されることを確認する
    3. クエリを次のように書き換え、表示される量が減ることを確認する

        ```sql
        SELECT order_no, order_date FROM sample_shoji.orders;
        ```

    4. さらに `LIMIT 10` を付けて、表示される量が **変わらない** ことを確認する

        ```sql
        SELECT order_no, order_date FROM sample_shoji.orders LIMIT 10;
        ```

BigQuery のデータの大きさは、STRING は「2バイト + 文字の UTF-8 でのバイト数」、INT64 と DATE は 8バイトとして数えます。orders の場合は次のとおりです（画面の表示は KB 単位に丸められます）。

| 列 | 計算 | 量 |
|---|---|---|
| order_no | (2 + 11) バイト × 1,000行 | 13,000 バイト |
| customer_code | (2 + 4) バイト × 1,000行 | 6,000 バイト |
| order_date | 8 バイト × 1,000行 | 8,000 バイト |
| sales_rep | (2 + 6) バイト × 1,000行（漢字2文字は UTF-8 で 6バイト） | 8,000 バイト |
| 合計（`SELECT *`） | | 35,000 バイト |
| order_no と order_date だけ | | 21,000 バイト |

| 処理する量を減らす書き方 | 理由 |
|---|---|
| `SELECT *` を使わず、必要な列だけを書く | 列指向なので、書いた列だけを読む |
| `LIMIT` では減らない | LIMIT は、読んだあとで結果を絞るだけ（クラスタ化していないテーブルの場合） |
| 中身を見るだけなら、テーブルの **プレビュー** を使う | プレビューは、クエリの料金がかからない |
| 実行する前に、処理する量の見積もりを見る | 見積もりは実行しなくても表示される |
| パーティションで、読む範囲を日付で絞る（3.3） | 必要な期間だけを読む |

今回のデータは小さいので、無料枠（月に 1 TiB）を超える心配はありません。ただし、オンデマンドの料金では、小さなテーブルでも1つのテーブルにつき最低限の量（公式の料金ページでは 10 MB）を処理したものとして数えます。実務で何 TB もあるテーブルに `SELECT *` を実行すると、1回で大きな料金になることがあります。**実行する前に見積もりを見る** 習慣をつけてください。

> 処理の量の考え方は、[コストを抑えるためのベストプラクティス](https://docs.cloud.google.com/bigquery/docs/best-practices-costs) にまとめられています。BI ツールから BigQuery につなぐと、グラフを表示するたびにクエリが実行されます。#20 の Data Studio でも、この考え方を使います。

### 3.3 パーティション（参考）（14:00-14:10）

**パーティション** は、テーブルを日付などで区切って保存する仕組みです。受注日でパーティションを分けたテーブルに `WHERE order_date >= DATE '2026-10-01'` と書くと、2026年10月以降の区画だけを読むので、処理する量が減ります。

```sql
-- 参考：受注日でパーティションを分けたテーブルを作る SQL（サンドボックスでは実行しない）
CREATE TABLE sample_shoji.orders_partitioned
PARTITION BY order_date
AS
SELECT * FROM sample_shoji.orders;
```

!!! note "サンドボックスでパーティションを試さない理由"
    サンドボックスでは、**パーティションも60日で期限切れ** になります。期限は区画の日付から数えるため、2025年〜2026年10月の古い日付の区画は、作ってすぐに期限切れで消えてしまいます。ここでは考え方だけを押さえ、くわしくは [パーティション分割テーブルの概要](https://docs.cloud.google.com/bigquery/docs/partitioned-tables) を参照してください。

### 3.4 ハンズオン: 公開データセット（14:10-14:30）

BigQuery には、Google などが公開している **公開データセット** があり、だれでもクエリを実行できます（処理した量は、自分の無料枠から引かれます）。保存の料金は公開している側が払うので、大きなデータでも保存の量は使いません。

!!! handson "ハンズオン：公開データセットを見る"
    1. エクスプローラの **データを追加**（Add data）または検索欄から、`bigquery-public-data` を探して表示する（スターを付けると、エクスプローラにいつも表示される）
    2. `bigquery-public-data` の中の `usa_names` データセットの `usa_1910_current` テーブルを開き、**スキーマ** と **詳細**（Details）のタブで、列と行数・大きさを確認する
    3. **プレビュー** のタブで、中身を見る（料金はかからない）
    4. 次のクエリをエディタに書き、**実行する前に処理する量の見積もりを確認してから** 実行する

```sql
-- アメリカで2000年以降に生まれた人の名前の、多い順の上位10件
SELECT
  name,
  SUM(number) AS total
FROM `bigquery-public-data.usa_names.usa_1910_current`
WHERE year >= 2000
GROUP BY name
ORDER BY total DESC
LIMIT 10;
```

- ほかのプロジェクトのテーブルは、`` `プロジェクトID.データセット.テーブル` `` とバッククォートで囲んで書く（プロジェクト ID に `-` が入っているため）
- 公開データセットの多くは US のロケーションにあります。`sample_shoji`（東京）のテーブルと、1つのクエリの中で一緒に使うことはできません
- 公開データセットの一覧と説明は [BigQuery 一般公開データセット](https://docs.cloud.google.com/bigquery/public-data) を参照してください

---

## 【14:30-16:00】 セクション4: ウィンドウ関数と WITH 句

### 4.1 WITH 句（CTE）（14:30-14:45）

#12 の 3.1 で、「受注ごとに合計してから、担当者ごとに平均する」という2段階の集計を、FROM の中のサブクエリで書きました。**WITH 句** を使うと、途中の結果に名前を付けて、上から順番に書けます。WITH 句で作る一時的な表を **CTE**（Common Table Expression）と呼びます。

```sql
WITH order_amounts AS (
  -- 段階1：受注ごとの金額
  SELECT
    o.order_no,
    o.sales_rep,
    SUM(i.amount) AS order_amount
  FROM sample_shoji.orders AS o
  INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, o.sales_rep
)
-- 段階2：担当者ごとの平均
SELECT
  sales_rep,
  COUNT(*) AS order_count,
  ROUND(AVG(order_amount)) AS avg_order_amount
FROM order_amounts
GROUP BY sales_rep
ORDER BY avg_order_amount DESC;
```

結果は #12 と同じで、1行目は 渡辺 139件・46660.0、最後は 鈴木 209件・38187.0 です。

| サブクエリ（FROM の中） | WITH 句（CTE） |
|---|---|
| 内側から外側へ読む | **上から下へ** 読める |
| 同じ途中の結果を2回使うと、2回書くことになる | 名前で何度でも使える |
| 段階が増えると、カッコが深くなる | `WITH a AS (…), b AS (…), c AS (…)` と並べられる |

複数の CTE は、`,` で区切って並べます。あとの CTE から、前の CTE を使えます。実務の集計の SQL は、**「CTE で段階ごとに分ける」→「最後の SELECT で仕上げる」** という形で書くことが多く、読みやすく直しやすくなります。

### 4.2 ウィンドウ関数の考え方（14:45-15:00）

GROUP BY は、グループを **1行にまとめて** しまいます。**ウィンドウ関数** は、**行をまとめずに**、各行に「グループの中での順位」「そこまでの累計」「1つ前の行の値」などを付け足します。

```sql
関数名() OVER (
  PARTITION BY グループにする列   -- 省略すると全体で1つのグループ
  ORDER BY 並べる列               -- 順位・累計・前の行 を決める順番
)
```

| 関数 | 意味 |
|---|---|
| `ROW_NUMBER()` | グループの中の連番（1, 2, 3, …）。同じ値でも違う番号 |
| `RANK()` | 順位。同じ値は同じ順位で、次の順位は飛ぶ（1, 2, 2, 4） |
| `DENSE_RANK()` | 順位。同じ値は同じ順位で、次の順位は飛ばない（1, 2, 2, 3） |
| `SUM(列) OVER (…)` | 累計（ORDER BY があるとき）や、グループの合計 |
| `AVG(列) OVER (… ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` | 移動平均（2つ前の行から今の行まで、の3行の平均） |
| `LAG(列, n)` | n 行前の値（n を省略すると1行前） |
| `LEAD(列, n)` | n 行後の値 |

Excel にたとえると、`ROW_NUMBER` は「並べ替えてから連番を振る」、累計は「`=SUM($B$2:B2)` を下にコピーする」、`LAG` は「1つ上のセルを参照する」操作です。

> ウィンドウ関数は、SQLite（3.25 以降。#12 の DB Browser に入っている SQLite も対応）や、Snowflake・Databricks でも同じ書き方で使えます。

### 4.3 ハンズオン: ROW_NUMBER と RANK（15:00-15:25）

#### ROW_NUMBER：顧客ごとの何回目の受注か

```sql
SELECT
  customer_code,
  order_no,
  order_date,
  ROW_NUMBER() OVER (
    PARTITION BY customer_code
    ORDER BY order_date, order_no
  ) AS order_seq
FROM sample_shoji.orders
WHERE customer_code = 'C001'
ORDER BY order_seq
LIMIT 5;
```

| customer_code | order_no | order_date | order_seq |
|---|---|---|---|
| C001 | SO202500017 | 2025-01-21 | 1 |
| C001 | SO202500022 | 2025-01-24 | 2 |
| C001 | SO202500052 | 2025-02-19 | 3 |
| C001 | SO202500059 | 2025-02-27 | 4 |
| C001 | SO202500080 | 2025-03-18 | 5 |

`ORDER BY` に order_no も入れているのは、同じ日に2件の受注があったときに、番号の振り方を1つに決めるためです。

#### グループごとの「最初の1件」を取り出す

ウィンドウ関数の結果は、同じ SELECT の WHERE では使えません（WHERE は SELECT より先に処理されるため。#12 の 2.5）。CTE で番号を振ってから、外側で絞ります。

```sql
-- 各顧客の初回の受注
WITH numbered AS (
  SELECT
    customer_code,
    order_no,
    order_date,
    ROW_NUMBER() OVER (
      PARTITION BY customer_code
      ORDER BY order_date, order_no
    ) AS order_seq
  FROM sample_shoji.orders
)
SELECT
  customer_code,
  order_no AS first_order_no,
  order_date AS first_order_date
FROM numbered
WHERE order_seq = 1
ORDER BY customer_code
LIMIT 5;
```

| customer_code | first_order_no | first_order_date |
|---|---|---|
| C001 | SO202500017 | 2025-01-21 |
| C002 | SO202500061 | 2025-02-28 |
| C003 | SO202500362 | 2025-10-16 |
| C004 | SO202500029 | 2025-01-29 |
| C005 | SO202500005 | 2025-01-08 |

LIMIT を外すと50行（顧客の数）になります。この「グループごとに番号を振り、1番だけを残す」形は、**重複したデータから最新の1件だけを残す** ときにもよく使います（例：同じ顧客コードの行が複数あるとき、更新日が一番新しい行を残す）。

#### RANK：分類の中での商品の順位

```sql
WITH product_sales AS (
  SELECT
    category,
    product_name,
    SUM(amount) AS sales_amount
  FROM sample_shoji.v_order_details
  WHERE order_date BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
  GROUP BY category, product_name
)
SELECT
  category,
  product_name,
  sales_amount,
  RANK() OVER (
    PARTITION BY category
    ORDER BY sales_amount DESC
  ) AS rank_in_category
FROM product_sales
ORDER BY category, rank_in_category;
```

結果は30行（商品の数）です。先頭の2つの分類は次のとおりです。

| category | product_name | sales_amount | rank_in_category |
|---|---|---|---|
| OA用品 | トナーカートリッジ 黒 | 2371600 | 1 |
| OA用品 | インクカートリッジ 4色 | 1312200 | 2 |
| OA用品 | マウス 無線 | 574200 | 3 |
| OA用品 | USBメモリ 64GB | 493500 | 4 |
| ファイル | リングファイル A4 | 678720 | 1 |
| ファイル | クリアファイル A4 10枚 | 409860 | 2 |
| ファイル | ドキュメントボックス | 331200 | 3 |
| ファイル | フラットファイル A4 | 109530 | 4 |

`PARTITION BY category` で、分類が変わると順位が1からやり直しになります。外側に `WHERE rank_in_category = 1` を足すと、分類ごとの1位（家具は 収納キャビネット 2,568,000 円、紙製品は 封筒 長形3号 100枚 1,253,600 円 など）だけが残ります。

### 4.4 ハンズオン: 累計・移動平均・前月比（15:25-16:00）

月別の売上を CTE で作り、ウィンドウ関数で累計・移動平均・前月比・前年同月を付けます。

```sql
WITH monthly_sales AS (
  SELECT
    DATE_TRUNC(o.order_date, MONTH) AS order_month,
    SUM(i.amount) AS sales_amount
  FROM sample_shoji.orders AS o
  INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
  GROUP BY order_month
)
SELECT
  order_month,
  sales_amount,
  -- 年ごとの累計（年が変わると0からやり直し）
  SUM(sales_amount) OVER (
    PARTITION BY EXTRACT(YEAR FROM order_month)
    ORDER BY order_month
  ) AS cumulative_in_year,
  -- 3か月の移動平均（2か月前〜今月）
  ROUND(AVG(sales_amount) OVER (
    ORDER BY order_month
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
  )) AS moving_avg_3m,
  -- 前月の売上と前月比（%）
  LAG(sales_amount) OVER (ORDER BY order_month) AS prev_month_amount,
  ROUND(SAFE_DIVIDE(
    sales_amount * 100,
    LAG(sales_amount) OVER (ORDER BY order_month)
  ), 1) AS mom_percent,
  -- 12か月前（前年同月）の売上
  LAG(sales_amount, 12) OVER (ORDER BY order_month) AS same_month_last_year
FROM monthly_sales
ORDER BY order_month;
```

結果は22行（2025年1月〜2026年10月）です。

| order_month | sales_amount | cumulative_in_year | moving_avg_3m | prev_month_amount | mom_percent | same_month_last_year |
|---|---|---|---|---|---|---|
| 2025-01-01 | 1257240 | 1257240 | 1257240.0 | null | null | null |
| 2025-02-01 | 1117080 | 2374320 | 1187160.0 | 1257240 | 88.9 | null |
| 2025-03-01 | 1942970 | 4317290 | 1439097.0 | 1117080 | 173.9 | null |
| … | … | … | … | … | … | … |
| 2025-12-01 | 2064330 | 20188750 | 2159000.0 | 1402360 | 147.2 | null |
| 2026-01-01 | 2134420 | 2134420 | 1867037.0 | 2064330 | 103.4 | 1257240 |
| 2026-02-01 | 1710650 | 3845070 | 1969800.0 | 2134420 | 80.1 | 1117080 |
| … | … | … | … | … | … | … |
| 2026-09-01 | 2658130 | 20165540 | 2444787.0 | 2086900 | 127.4 | 2069260 |
| 2026-10-01 | 2228650 | 22394190 | 2324560.0 | 2658130 | 83.8 | 3010310 |

読み取れること：

- 2025年の年間売上は 20,188,750 円。2026年は10月までで 22,394,190 円となり、すでに前年の1年分を超えている
- 2026年10月は前月比 83.8%、前年同月（3,010,310 円）も下回る。ただし 2025年10月が特に大きかった月なので、移動平均（2,324,560 円）で見ると大きな落ち込みではない
- 最初の行は前の月がないので、`LAG` の結果は **NULL** になる。`SAFE_DIVIDE` は、0 や NULL で割るときにエラーにせず NULL を返す

!!! warning "LAG(…, 12) で前年同月になる条件"
    `LAG(sales_amount, 12)` は「12行前」の値です。**すべての月に行がある** ときだけ、12か月前の月と一致します。売上がない月があると行が抜けて、ずれてしまいます。実務では、月の一覧（カレンダーのテーブル）と LEFT JOIN して、売上がない月も0の行として作ってから使います。

> SQLite（3.25 以降）では、`DATE_TRUNC(order_date, MONTH)` を `date(order_date, 'start of month')`、`EXTRACT(YEAR FROM …)` を `strftime('%Y', …)`、`SAFE_DIVIDE(a, b)` を `a * 1.0 / b` に置き換えると、同じ結果になります。#12 の `sample_shoji.db` でも試せます。

---

## 【16:00-18:00】 課題

### 課題1: 顧客の購入状況を求め、顧客を分類する（60分）

BigQuery で、顧客ごとに次の項目を求めるクエリを書いてください。基準日は **2026-10-31**（データの最後の月の末日）とします。

| 列 | 内容 |
|---|---|
| customer_code、customer_name、prefecture、industry | 顧客の情報 |
| order_count | 購入回数（受注の件数） |
| first_order_date | 初回の購入日 |
| last_order_date | 最終の購入日 |
| days_since_last_order | 最終の購入日から基準日までの日数 |
| sales_amount | 売上金額の合計 |
| avg_order_amount | 受注1件あたりの平均金額（整数に四捨五入） |
| customer_segment | 顧客の分類（下の表） |

顧客の分類は、**上から順に** 当てはめます。

| 順番 | 分類 | 条件 |
|---|---|---|
| 1 | 休眠 | 最終の購入日から基準日まで **90日より多く** 空いている |
| 2 | 新規 | 初回の購入日が **2025-10-01 以降** |
| 3 | 優良 | 売上金額の合計が **100万円以上** |
| 4 | 通常 | 上のどれにも当てはまらない |

条件：

- WITH 句を使い、「受注ごとの金額」→「顧客ごとのまとめ」→「顧客の情報と分類を付ける」の段階に分ける
- 結果は売上金額の大きい順に並べる
- 最後に、分類ごとの顧客数と売上金額の合計を求めるクエリも書く

<details markdown>
<summary>解答例</summary>

```sql
-- 顧客ごとの購入状況と分類（基準日 2026-10-31）
WITH order_amounts AS (
  -- 段階1：受注ごとの金額
  SELECT
    o.order_no,
    o.customer_code,
    o.order_date,
    SUM(i.amount) AS order_amount
  FROM sample_shoji.orders AS o
  INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, o.customer_code, o.order_date
),
customer_orders AS (
  -- 段階2：顧客ごとのまとめ
  SELECT
    customer_code,
    COUNT(*) AS order_count,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    SUM(order_amount) AS sales_amount,
    ROUND(AVG(order_amount)) AS avg_order_amount
  FROM order_amounts
  GROUP BY customer_code
)
-- 段階3：顧客の情報と分類を付ける
SELECT
  c.customer_code,
  c.customer_name,
  c.prefecture,
  c.industry,
  s.order_count,
  s.first_order_date,
  s.last_order_date,
  DATE_DIFF(DATE '2026-10-31', s.last_order_date, DAY) AS days_since_last_order,
  s.sales_amount,
  s.avg_order_amount,
  CASE
    WHEN DATE_DIFF(DATE '2026-10-31', s.last_order_date, DAY) > 90 THEN '休眠'
    WHEN s.first_order_date >= DATE '2025-10-01' THEN '新規'
    WHEN s.sales_amount >= 1000000 THEN '優良'
    ELSE '通常'
  END AS customer_segment
FROM sample_shoji.customers AS c
INNER JOIN customer_orders AS s ON c.customer_code = s.customer_code
ORDER BY s.sales_amount DESC;
```

結果は50行です。先頭の5行は次のとおりです（prefecture・industry・avg_order_amount の列は省略）。

| customer_code | customer_name | order_count | first_order_date | last_order_date | days_since_last_order | sales_amount | customer_segment |
|---|---|---|---|---|---|---|---|
| C040 | ふたばストア | 31 | 2025-01-14 | 2026-10-13 | 18 | 1517410 | 優良 |
| C012 | あさひ丘クリニック | 33 | 2025-02-20 | 2026-10-30 | 1 | 1473150 | 優良 |
| C005 | そよかぜ物産 | 28 | 2025-01-08 | 2026-10-09 | 22 | 1422650 | 優良 |
| C050 | わかばメディカル | 31 | 2025-02-17 | 2026-09-07 | 54 | 1397900 | 優良 |
| C023 | なぎさ商会 | 33 | 2025-01-20 | 2026-10-20 | 11 | 1383120 | 優良 |

分類ごとの集計は、上のクエリの最後の SELECT を CTE にして集計します。

```sql
WITH order_amounts AS (
  SELECT
    o.order_no,
    o.customer_code,
    o.order_date,
    SUM(i.amount) AS order_amount
  FROM sample_shoji.orders AS o
  INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, o.customer_code, o.order_date
),
customer_orders AS (
  SELECT
    customer_code,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    SUM(order_amount) AS sales_amount
  FROM order_amounts
  GROUP BY customer_code
),
segmented AS (
  SELECT
    customer_code,
    sales_amount,
    CASE
      WHEN DATE_DIFF(DATE '2026-10-31', last_order_date, DAY) > 90 THEN '休眠'
      WHEN first_order_date >= DATE '2025-10-01' THEN '新規'
      WHEN sales_amount >= 1000000 THEN '優良'
      ELSE '通常'
    END AS customer_segment
  FROM customer_orders
)
SELECT
  customer_segment,
  COUNT(*) AS customer_count,
  SUM(sales_amount) AS sales_amount
FROM segmented
GROUP BY customer_segment
ORDER BY sales_amount DESC;
```

| customer_segment | customer_count | sales_amount |
|---|---|---|
| 優良 | 19 | 23983260 |
| 通常 | 26 | 16956580 |
| 休眠 | 4 | 1188210 |
| 新規 | 1 | 454890 |

- 休眠の4社は C015（最終の購入 2026-01-14、290日）、C047（2026-03-12）、C002（2026-04-23）、C037（2026-05-13）
- 新規の1社は C003 もみじ谷クリニック（初回 2025-10-16）
- 4つの分類の合計は 50社・42,582,940 円で、全体と一致する

**考え方のポイント**

- `CASE` は上から順に判定するので、**条件の順番が分類の優先順位** になる。たとえば、C015 は売上が少なくても多くても「休眠」になる
- 基準日を `CURRENT_DATE()`（今日）にすると、実行する日によって結果が変わる。分析の結果を人に渡すときは、基準日を決めて書く
- 今回のデータでは全顧客に受注があるので INNER JOIN にしたが、受注のない顧客も出したいときは `LEFT JOIN` にして、受注のない顧客を「未購入」に分類する

**確認ポイント**

- [ ] 購入回数を、明細の行数ではなく受注の件数で数えたか
- [ ] 平均金額を、受注ごとに合計してから平均したか
- [ ] 分類ごとの合計が、50社・42,582,940 円になったか

</details>

### 課題2: 分析用のビューを2つ作る（40分）

1.4 の「集計」のレイヤーとして、#20 の Data Studio で使うビューを2つ作ります。**ビューの名前と列名は、#20 でこのまま使うので、変えないでください。**

**① `sample_shoji.v_monthly_sales`（月別・分類別・担当者別の売上）**

| 列 | 型 | 内容 |
|---|---|---|
| order_month | DATE | 受注月（月初の日付。2026-10-01 など） |
| category | STRING | 商品の分類 |
| sales_rep | STRING | 担当者 |
| line_count | INT64 | 明細の行数 |
| quantity | INT64 | 数量の合計 |
| sales_amount | INT64 | 売上金額の合計 |

**② `sample_shoji.v_customer_summary`（顧客ごとのまとめ）**

課題1の結果の列（customer_code、customer_name、prefecture、industry、order_count、first_order_date、last_order_date、days_since_last_order、sales_amount、avg_order_amount、customer_segment）をそのまま持つビュー。

条件：

- `CREATE OR REPLACE VIEW` で作る
- ①は、3.1 で作った `v_order_details` をもとにする（整形のレイヤーの上に、集計のレイヤーを作る）
- ビューの中には `ORDER BY` を書かない（並べ替えは使う側で行う）
- 作ったら、次の2つを確かめる
    - ①の行数と、sales_amount の合計
    - ①で、2026年10月の分類別の売上

<details markdown>
<summary>解答例</summary>

**① v_monthly_sales**

```sql
CREATE OR REPLACE VIEW sample_shoji.v_monthly_sales AS
SELECT
  order_month,
  category,
  sales_rep,
  COUNT(*) AS line_count,
  SUM(quantity) AS quantity,
  SUM(amount) AS sales_amount
FROM sample_shoji.v_order_details
GROUP BY order_month, category, sales_rep;
```

**② v_customer_summary**

```sql
CREATE OR REPLACE VIEW sample_shoji.v_customer_summary AS
WITH order_amounts AS (
  SELECT
    o.order_no,
    o.customer_code,
    o.order_date,
    SUM(i.amount) AS order_amount
  FROM sample_shoji.orders AS o
  INNER JOIN sample_shoji.order_items AS i ON o.order_no = i.order_no
  GROUP BY o.order_no, o.customer_code, o.order_date
),
customer_orders AS (
  SELECT
    customer_code,
    COUNT(*) AS order_count,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    SUM(order_amount) AS sales_amount,
    ROUND(AVG(order_amount)) AS avg_order_amount
  FROM order_amounts
  GROUP BY customer_code
)
SELECT
  c.customer_code,
  c.customer_name,
  c.prefecture,
  c.industry,
  s.order_count,
  s.first_order_date,
  s.last_order_date,
  DATE_DIFF(DATE '2026-10-31', s.last_order_date, DAY) AS days_since_last_order,
  s.sales_amount,
  s.avg_order_amount,
  CASE
    WHEN DATE_DIFF(DATE '2026-10-31', s.last_order_date, DAY) > 90 THEN '休眠'
    WHEN s.first_order_date >= DATE '2025-10-01' THEN '新規'
    WHEN s.sales_amount >= 1000000 THEN '優良'
    ELSE '通常'
  END AS customer_segment
FROM sample_shoji.customers AS c
INNER JOIN customer_orders AS s ON c.customer_code = s.customer_code;
```

`avg_order_amount` は、`ROUND(AVG(…))` の結果なので FLOAT64 になります。

**確認のクエリ**

```sql
-- ① の行数と合計
SELECT COUNT(*) AS row_count, SUM(sales_amount) AS total_amount
FROM sample_shoji.v_monthly_sales;
```

| row_count | total_amount |
|---|---|
| 740 | 42582940 |

```sql
-- ① で 2026年10月の分類別の売上
SELECT category, SUM(sales_amount) AS sales_amount
FROM sample_shoji.v_monthly_sales
WHERE order_month = DATE '2026-10-01'
GROUP BY category
ORDER BY sales_amount DESC;
```

| category | sales_amount |
|---|---|
| 家具 | 511480 |
| 紙製品 | 500140 |
| OA用品 | 470100 |
| 筆記具 | 315820 |
| 事務用品 | 290620 |
| ファイル | 140490 |

6つの分類の合計は 2,228,650 円で、4.4 の 2026年10月の売上と一致します。②は `SELECT COUNT(*) FROM sample_shoji.v_customer_summary;` が 50 になれば正しくできています。

**考え方のポイント**

- ①には **受注の件数を入れていない**。受注1件に複数の分類の商品が入るので、分類別・担当者別に数えた受注件数を足すと、同じ受注を2回以上数えてしまう。BI ツールでは、ビューの数値を自由に足し合わせるので、**足してよい数値（数量・金額・明細の行数）だけを入れる** のが安全
- 月を DATE 型（月初の日付）にしておくと、BI ツールで「年」「四半期」「月」に切り替えられる
- ②の基準日を固定しているのは、課題1と同じ理由。実務では、基準日を `CURRENT_DATE()` にして「毎日の時点の分類」にすることもある
- サンドボックスでは、ビューも作ってから60日で消える。消えたときは、この SQL をもう一度実行すれば作り直せる（**ビューを作った SQL は、ファイルに保存しておく**）

**確認ポイント**

- [ ] ビューの名前と列名が、指定のとおりになっているか（#20 で使う）
- [ ] ①の合計が 42,582,940 円になったか
- [ ] ビューの中に ORDER BY を書いていないか

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 今回作ったテーブルとビューを、1.4 の3つのレイヤー（生データ・整形・集計）に分けて表にする
2. #12 の SQLite と BigQuery で、書き方が違ったところ（関数、日付、割り算 など）
3. 「処理するデータの量を減らす書き方」を3つ

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| データ基盤の構築 | 発生元のデータを読み込み、生データ・整形・集計のレイヤーを、テーブルとビューで作る。スキーマを決めて読み込む |
| データの調査 | 「BI の数字が業務システムと合わない」という問い合わせで、レイヤーごとに件数・合計を比べ、どこでずれたかを調べる |
| 集計・レポートの作成 | 順位・累計・前月比・前年同月比は、ウィンドウ関数で求める。BI ツール向けのビューを作る |
| データの整備 | ROW_NUMBER で重複した行から最新の1件を残す。型のそろっていない列を整える |
| 運用保守 | 処理するデータの量とコストを見積もり、`SELECT *` や不要な全件の読み込みを見直す。テーブルの期限や権限を管理する |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- データ基盤の構成（DWH・データレイク・データマート、ETL / ELT、レイヤーの設計）の理解（研修）
- BigQuery でのデータセットの作成、スキーマを指定した CSV の読み込み、ビューの作成（研修）
- GoogleSQL のウィンドウ関数（ROW_NUMBER・RANK・LAG・移動平均・累計）と WITH 句（CTE）を用いた売上分析・顧客の分類（研修）
- BigQuery の処理量の見積もりと、処理量を抑えるクエリの書き方の理解（研修）

---

## 今回のまとめ

### 学習した内容

#### データ基盤の全体像
- データ基盤が必要な理由（データが分かれている、業務システムに負荷をかけない）
- DWH・データレイク・データマート・レイクハウス
- 行指向と列指向、料金の考え方
- ETL と ELT、レイヤー（生データ → 整形 → 集計）

#### BigQuery
- サンドボックスの条件（10 GiB、月に 1 TiB、60日で期限切れ、DML は使えない）
- プロジェクト・データセット・テーブル・ビュー、ロケーション
- スキーマ（データ型・モード）を指定した CSV の読み込みと、自動検出の注意点
- GoogleSQL と SQLite の違い、処理量の見積もり、パーティション、公開データセット

#### SQL
- WITH 句（CTE）で段階ごとに書く
- ウィンドウ関数（ROW_NUMBER・RANK・累計・移動平均・LAG）

### 重要なポイント

1. **分析用のデータ基盤は列指向** — 読んだ列の量で処理量（料金）が決まる。`SELECT *` を避け、実行前に見積もりを見る
2. **生データは直さずに残す** — 整形・集計はビューや別のテーブルで行い、間違いがあれば作り直せるようにする
3. **スキーマは自分で決めて読み込む** — 自動検出に任せると、列名や型が意図と違うことがある
4. **ウィンドウ関数は行をまとめない** — GROUP BY と違い、各行に順位・累計・前の行の値を付け足す
5. **BI ツールに渡すビューは、足してよい数値だけにする** — 受注件数のように足すと重複する数値に注意する

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| 列名が `string_field_0` のような名前になった | 自動検出で、1行目が列名と判断されなかった。スキーマを指定し、ヘッダー行を1つ読み飛ばす |
| 読み込みをやり直したら件数が2倍になった | 初期の設定は追加。**テーブルを上書きする** を選ぶか、テーブルを消してから読み込む |
| `Not found: Dataset …` | データセット名の打ち間違い、またはプロジェクトが違う。エクスプローラの名前と比べる |
| `billingNotEnabled` のエラー | サンドボックスで使えない機能（INSERT・UPDATE・DELETE など）を使った。この章では SELECT とビューで進める |
| ウィンドウ関数の結果で WHERE できない | WHERE は SELECT より先に処理される。CTE で計算してから、外側で絞る |
| `LIMIT` を付けたのに処理量が減らない | LIMIT は読んだ後に絞るだけ。列を減らすか、パーティションで絞る |
| 60日たってテーブルがなくなった | サンドボックスの期限。CSV とビューの SQL を残しておき、読み込み直す |
| `SELECT list expression references column … which is neither grouped nor aggregated` | GROUP BY に書いていない列を SELECT に書いている。GROUP BY に足すか、集計関数で囲む |

### 次回の予告

次回（#14）は、**Snowflake** を使います。

- Snowflake の仕組み：保存と計算が分かれている、ウェアハウス（計算の単位）の大きさと自動停止
- 無料トライアルの開始と、Snowsight（画面）の使い方
- データベース・スキーマ・テーブルの作成、ステージとファイル形式、COPY INTO でのデータの読み込み
- 分析用のテーブル設計（スタースキーマ、ファクトとディメンション、粒度）

今回の「列指向」「処理した量と料金」「レイヤーの分け方」を、Snowflake ではどう考えるかを比べながら進めます。
