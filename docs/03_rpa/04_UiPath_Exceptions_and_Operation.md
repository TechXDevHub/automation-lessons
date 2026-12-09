# UiPath③：例外処理と運用

> **#8** ／ 講義6時間 + 課題2時間
> 前提知識: [UiPath②：Web 画面とデータの処理](03_UiPath_Web_and_Data.md)（#7）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: #6・#7 と同じ（UiPath Automation Cloud の Community プランの Studio Web。実行は手元のパソコンで、Mac は UiPath Assistant、Windows は UiPath Robot。Chrome または Safari と UiPath のブラウザー拡張機能）。サーバーレスの実行は使わない。準備は [#6](02_UiPath_Basics.md) を参照
    - 使うワークフロー: #7 で作った `L07_SalesCollector`（練習用ページから売上明細を取得して CSV に保存する）を複製し、`L08_SalesCollector` として作り直す
    - 練習用ページ: [サンプル商事 売上明細照会](https://techxdevhub.github.io/automation-lessons/practice/sales/index.html)
    - Orchestrator のスケジュール実行・キュー・REFramework は、この回では仕組みの説明（参考）にとどめます。Community プランで使える範囲は変わることがあるため、試す場合は公式ページで最新の条件を確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | 🖐 例外の種類（システム例外・業務例外）、Try Catch、Retry Scope、ログの出し方 | セクション1 |
| **10:30-12:00** | 再実行できる設計：処理の単位、処理済みの記録、設定ファイルと認証情報の分離。REFramework の考え方（参考） | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | 🖐 #7 のワークフローに、例外処理・設定ファイル・処理済みの記録を追加する | セクション3 |
| **14:30-16:00** | 運用：スケジュール実行とキュー（参考）、監視、障害時の切り分け、画面の変更への対応、変更管理 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- システム例外と業務例外の違いを説明し、それぞれに合った対応（再試行・記録して次へ・止める）を決められる
- Try Catch・Throw・Retry Scope・Log Message を使って、止まりにくいワークフローを作れる
- 処理済みの記録を使って、途中で止まっても再実行で同じ結果になる（べき等な）ワークフローを作れる
- 設定値と認証情報をワークフローから分ける理由と方法を説明できる
- ロボットを本番で動かすための運用（スケジュール、監視、障害時の切り分け、変更管理）を説明できる

---

## 【9:00-10:30】 セクション1: 例外処理の基本

### 1.1 止まるロボットの困りごと（9:00-9:15）

#7 の課題1では、22か月・62ページを1回で取得しました。このワークフローを毎朝自動で動かすとします。次のようなことが起きると、どうなるでしょうか。

| 起きること | #7 のワークフローの動き | 困ること |
|---|---|---|
| 練習用ページの表示が一時的に遅い | タイムアウトの例外で止まる | もう一度動かせば取れたはずなのに、取れていない |
| 指定した月のページがない（月の指定の間違い） | 例外で止まる | ほかの月は取れたはずなのに、1つも保存されていない |
| 15か月目で止まった | それまでに取得したデータは消える | 最初からやり直すと、また数分かかる |
| 止まった理由 | 実行の画面に一瞬出るだけ | 次の日に担当者が見ても、何が起きたかわからない |

ロボットを本番で使うには、次の3つが必要です。

1. **エラーの種類に応じて、対応を変える**（もう一度試す・記録して次へ進む・止めて知らせる）
2. **途中で止まっても、続きから再実行できる**
3. **何が起きたかを、あとから調べられる**（ログ）

### 1.2 例外の種類：システム例外と業務例外（9:15-9:35）

プログラムの実行中に起きる「想定どおりに進めない状態」を **例外**（Exception）と呼びます。RPA では、例外を次の2種類に分けて考えます。

| | システム例外 | 業務例外 |
|---|---|---|
| 意味 | 画面・ネットワーク・ファイルなど、**仕組みの側** の問題 | データや入力の内容が、**業務のルール** に合わない |
| 例（練習用ページ） | ページの表示が遅い、表の `id` が変わって見つからない、ネットワークが切れた、出力のフォルダーに書き込めない、画面の件数と取得した行数が合わない（取り方の不具合の疑い） | 指定した月の形が正しくない（`2026/10`）、指定した月のページがない（`2026-11`）、商品マスタにない商品コードがある |
| もう一度試すと | 直ることがある（一時的な問題の場合） | **何度試しても同じ** |
| 対応 | 決まった回数だけ再試行する。だめなら止めて、担当者（システムの担当）に知らせる | 再試行しない。記録して、次のデータに進む。業務の担当者に知らせる |
| UiPath での型 | `System.Exception` など | `BusinessRuleException` |

```mermaid
flowchart TD
  A["例外が起きた"] --> B{"業務のルールに<br>合わないデータか"}
  B -- "はい（業務例外）" --> C["再試行しない<br>記録して次のデータへ"]
  C --> D["業務の担当者に知らせる<br>（データを直してもらう）"]
  B -- "いいえ（システム例外）" --> E{"再試行の回数が<br>残っているか"}
  E -- "残っている" --> F["少し待って再試行"]
  E -- "残っていない" --> G["そのデータを失敗として記録"]
  G --> H["システムの担当者に知らせる<br>（画面・環境を調べる）"]
```

!!! note "「ページがない月」は業務例外か、システム例外か"
    `2026-11` のページがないのは、「まだその月のデータがない」という **業務上の理由** です。何度試しても同じなので、業務例外として扱います。一方、練習用ページそのものが表示されないのは、ネットワークやサイトの問題（システム例外）かもしれません。**同じ「見つからない」でも、何が見つからないかで種類が変わる** ので、ワークフローの中で確かめる順番を工夫します（3.3 で作ります）。

### 1.3 Try Catch と Throw（9:35-10:00）

**Try Catch** は、例外が起きたときの処理を決めるアクティビティです。3つの部分でできています。

| 部分 | 中に置くもの | 動くとき |
|---|---|---|
| **Try** | 例外が起きるかもしれない処理 | 最初に動く |
| **Catches** | 例外の型ごとの処理。型は複数指定できる。上から順に、合う型のものが1つだけ動く | Try の中で例外が起きたとき |
| **Finally** | 必ず行う後片付け | Try（と Catches）が終わったあと |

```text
Try Catch
├─ Try
│   └─ （月の取得の処理）
├─ Catches
│   ├─ BusinessRuleException → Log Message [Warn] "業務例外：" & exception.Message
│   └─ Exception             → Log Message [Error] "システム例外：" & exception.Message
└─ Finally
    └─ Log Message [Info] "月の処理を終了：" & targetMonth
```

- Catches では、**細かい型を上、広い型（`Exception`）を下** に置きます。`Exception` はすべての例外に合うので、上に置くと業務例外もそこで受け止められてしまいます
- Catches の中では、起きた例外を `exception`（既定の名前）で使えます

| 式 | 内容 |
|---|---|
| `exception.Message` | 例外のメッセージ |
| `exception.GetType().Name` | 例外の型の名前 |
| `exception.Source` | 例外が起きた場所（アクティビティの名前など） |

**Throw** は、自分で例外を起こすアクティビティです。業務のルールに合わないと判断したときに使います。

```vb
' 業務例外を起こす
New BusinessRuleException("対象月の形が正しくない：" & targetMonth)
' システム例外を起こす
New Exception("売上明細の表が表示されない：" & targetMonth)
```

**Rethrow** は、Catches の中で受け止めた例外を、そのまま外側に投げ直すアクティビティです。「ログだけ書いて、止めるのは外側に任せる」ときに使います。

!!! tip "#6 の「形式が違う引数」を Try Catch で受け止める"
    #6 では、引数 `in_TargetDate` に `"2026/10/02"` を渡すと、日付に変換する Assign で止まりました。その Assign を **Try** に入れ、**Catches** の `Exception` で **Log Message**（Warn）と **Throw**（`New BusinessRuleException("対象日の形式が正しくない（yyyy-MM-dd で書く）：" & in_TargetDate)`）を置くと、「入力の間違い」という業務例外として扱えます。外から受け取る値は、使う前に確かめて、業務例外に変えるのが基本です。

!!! warning "例外を受け止めて何もしない、はいちばん危険"
    Catches の中を空にすると、エラーが起きても何も記録されず、ロボットは成功したように終わります。翌日に「データが入っていない」と言われても、原因がわかりません。**受け止めたら、必ずログに書く**、そして「次へ進む」「止める」のどちらかを決めます。

アクティビティの **Continue on error**（エラーでも続ける）を `True` にした場合も、例外は Try Catch で受け止められなくなります（公式の [Try Catch](https://docs.uipath.com/activities/other/latest/workflow/try-catch) の説明）。使う場面を限ってください。

### 1.4 Retry Scope：一時的な失敗をもう一度試す（10:00-10:15）

**Retry Scope** は、中の処理で例外が起きたとき、決まった回数まで繰り返すアクティビティです。

| 部分・プロパティ | 内容 |
|---|---|
| **ActivityBody**（本体） | 繰り返す処理 |
| **Condition**（条件） | 本体のあとで確かめる条件。条件に合わなければ、もう一度試す（空でもよい） |
| **Number of attempts** | 最初の1回を含めた、試す回数の合計。`1` なら再試行しない |
| **Retry Interval** | 再試行までの待ち時間 |
| **Stop retrying on business exception** | `True` にすると、業務例外が起きたらすぐにやめる（再試行しない） |

```mermaid
sequenceDiagram
  participant R as Retry Scope
  participant B as 本体（ページを開いて表を確かめる）
  R->>B: 1回目
  B-->>R: 例外（表示が遅くてタイムアウト）
  Note over R: Retry Interval だけ待つ
  R->>B: 2回目
  B-->>R: 例外
  Note over R: Retry Interval だけ待つ
  R->>B: 3回目
  B-->>R: 成功 → 次の処理へ
  Note over R: 3回とも失敗なら、最後の例外を外側に投げる
```

再試行に向くもの・向かないものがあります。

| 処理 | 再試行 | 理由 |
|---|---|---|
| ページを開いて、表が表示されたかを確かめる | 向く | 一時的な遅れなら、もう一度で成功する |
| 表を読み取る | 向く | 読み取るだけなので、何度行っても結果は同じ |
| 「登録」ボタンを押す（データを作る操作） | **注意** | 1回目が実は成功していると、二重に登録される。押す前に「まだ登録されていないか」を確かめる |
| 業務例外（月の形が正しくない） | 向かない | 何度試しても同じ。**Stop retrying on business exception** を `True` にする |

### 1.5 ログ：あとから調べられるようにする（10:15-10:30）

**Log Message** は、実行の記録（ログ）を書くアクティビティです。書いたログは、Studio Web の実行結果の出力に表示され、Orchestrator から実行したときは Orchestrator の **Logs** のページでも見られます（公式の [Log Message](https://docs.uipath.com/activities/other/latest/workflow/log-message)）。

| ログのレベル | 使う場面 | 練習用ページの例 |
|---|---|---|
| **Trace** | 細かい動き（開発中の確認） | `3ページ目を抽出` |
| **Info** | 正常な処理の区切り | `2026-10：156 行を保存` |
| **Warn** | 業務例外・注意が必要なこと | `業務例外：対象月が一覧にない：2026-11` |
| **Error** | システム例外 | `システム例外：売上明細の表が表示されない：2026-10` |
| **Fatal** | ロボット全体が続けられない | `設定ファイルが読めない` |

よいログの書き方：

- **何の処理か・どのデータか・結果** を1行に入れる（`2026-10：156 行を保存` のように）
- 開始と終了、件数を必ず書く。「何件のうち何件が成功したか」を最後に書く
- **パスワードや個人情報を書かない**。ログは多くの人が見られる場所に残る

!!! handson "ハンズオン：例外を起こして、Try Catch で受け止める"
    1. #7 の `L07_SalesCollector` を複製し、名前を `L08_SalesCollector` にして開く（#7 のものは元のまま残す）
    2. 引数 `in_TargetMonth` の既定値を `"2026-11"`（練習用ページにない月）にして実行する。**Select Item** で止まり、例外のメッセージが出ることを確かめる。メッセージと例外の型を記録する
    3. **Use Application/Browser** の中の **Select Item** を、**Try Catch** の **Try** に入れる
    4. **Catches** に `Exception` の型を追加し、中に **Log Message**（レベル **Warn**、メッセージ `"対象月が一覧にない：" & targetMonth & "（" & exception.Message & "）"`）と **Throw**（`New BusinessRuleException("対象月が一覧にない：" & targetMonth)`）を置く
    5. もう一度実行する。ログに Warn の行が出たあと、`BusinessRuleException` で止まることを確かめる
    6. `in_TargetMonth` を `"2026-10"` に戻して実行し、これまでどおり CSV ができることを確かめる

!!! note "`BusinessRuleException` が見つからないと言われた場合"
    `BusinessRuleException` は UiPath の型です。式の入力で型が見つからないと表示された場合は、`UiPath.Core.BusinessRuleException` のように名前空間を付けて書いてみてください。最新の型の名前は、公式の [Throw](https://docs.uipath.com/activities/other/latest/workflow/throw) のページから関連の説明をたどって確認します。

---

## 【10:30-12:00】 セクション2: 再実行できる設計

### 2.1 処理の単位を決める（10:30-10:45）

途中で止まっても続きから再開できるようにするには、まず **処理の単位** を決めます。処理の単位は、「ここまで終われば、1つ分の仕事が完了した」と言える区切りです。

| 単位の候補 | よいところ | 困るところ |
|---|---|---|
| 全期間（22か月）をまとめて1つ | 作りが簡単 | 1か月でも失敗すると、全部やり直し |
| **1か月** | 月ごとに CSV を作れば、終わった月を飛ばせる。月の件数で突き合わせられる | 月の中のページで止まると、その月は最初から |
| 1ページ | 細かく再開できる | ページの区切りは画面の都合で変わる（1ページの行数が変わると記録が使えなくなる） |

この回では **1か月を処理の単位** にします。月ごとに次の流れで処理します。

```mermaid
flowchart TD
  A["対象月の一覧を読む<br>（設定ファイル）"] --> B["処理済みの記録を読む"]
  B --> C{"次の月があるか"}
  C -- "ない" --> Z["結果をまとめてログに書く"]
  C -- "ある" --> D{"処理済みか"}
  D -- "はい" --> E["飛ばす（ログに書く）"] --> C
  D -- "いいえ" --> F["月の処理<br>（取得・突き合わせ・CSV に保存）"]
  F --> G{"成功したか"}
  G -- "成功" --> H["処理済みとして記録"] --> C
  G -- "業務例外" --> I["Warn のログ・失敗の一覧に追加"] --> C
  G -- "システム例外" --> J["Error のログ・失敗の一覧に追加"] --> C
```

### 2.2 処理済みの記録とべき等（10:45-11:10）

**べき等**（冪等）とは、「同じ処理を何回行っても、結果が同じになる」性質です。再実行できるロボットは、べき等に作ります。

| 作り方 | 2回実行すると | べき等か |
|---|---|---|
| 全月の明細を1つの CSV に **追記** していく | 同じ月の明細が2回入る | いいえ |
| 月ごとに `売上明細_2026-10.csv` のような **別のファイルに上書き** で保存する | 同じ中身のファイルが上書きされるだけ | はい |
| 処理済みの月を記録し、記録にある月は **飛ばす** | 2回目は何もしない | はい（しかも速い） |

処理済みの記録は、次のような CSV（`processed.csv`）にします。

```text
month,rows,amount,finished_at
2026-08,125,2086900,2026-12-09 09:15:02
2026-09,148,2658130,2026-12-09 09:15:31
```

**記録する順番が大切です。**

```mermaid
sequenceDiagram
  participant R as ロボット
  participant F as 月の CSV
  participant P as processed.csv
  R->>R: 2026-10 を取得・突き合わせ
  R->>F: 売上明細_2026-10.csv を保存（上書き）
  R->>P: 「2026-10 は処理済み」を1行追記
  Note over R,P: CSV の保存の前に記録すると、<br>保存に失敗したときに<br>「処理済みなのにファイルがない」状態になる
```

- **データを保存してから、処理済みを記録する**。逆にすると、保存に失敗した月が「処理済み」になり、再実行で飛ばされてしまう
- 保存のあと、記録の前に止まった場合は、再実行でその月をもう一度処理する。上書きで保存しているので、結果は同じ（べき等）

!!! note "#5 の設計書の E7 との違い"
    #5 の設計書では、「出力先に同じ月のファイルがあれば処理しない」（E7）としていました。これも処理済みの確かめ方の1つですが、**保存の途中で止まって、中身が途中までのファイルが残った** 場合に、その月を「処理済み」と見誤ります。処理済みの記録を、保存が終わったあとに別に書く方法なら、この見誤りが起きません。

!!! tip "もう一度取り直したいとき"
    `processed.csv` から、その月の行を消せば、次の実行で取り直されます。運用手順書には「取り直す方法」として、この操作を書いておきます。

### 2.3 設定ファイル：変わる値をワークフローの外に出す（11:10-11:25）

#7 のワークフローには、URL・保存先のフォルダー・対象月などの値を、変数の初期値として書き込んでいました。これらの値を変えるたびにワークフローを直して公開し直すのは、手間がかかり、間違いのもとです。

変わる可能性のある値は、**設定ファイル** に出します。

**設定ファイル：`config.csv`**

```text
name,value
BaseUrl,https://techxdevhub.github.io/automation-lessons/practice/sales/
OutputFolder,/Users/ここに自分のユーザー名/Documents/uipath_sales
TargetMonths,2026-08;2026-09;2026-10
RetryCount,3
MaxPages,10
```

| 名前 | 内容 | 変わる場面 |
|---|---|---|
| `BaseUrl` | 練習用ページの場所 | テスト用と本番用で、サイトが違う |
| `OutputFolder` | CSV の保存先（Windows なら `C:\Users\ここに自分のユーザー名\Documents\uipath_sales` の形） | 動かすパソコンが変わる |
| `TargetMonths` | 取得する月（`;` 区切り）。空にすると、実行した日の前月（#7 と同じ `Today.AddMonths(-1)`） | 毎月、対象の月が変わる |
| `RetryCount` | 再試行の回数（最初の1回を含む） | サイトが不安定な時期だけ増やす |
| `MaxPages` | 1か月で読むページ数の上限（終わらない繰り返しを防ぐ） | 1か月の件数が大きく増えたとき |

| 設定ファイルに出すもの | ワークフローに残すもの |
|---|---|
| URL、フォルダー、ファイル名、対象の期間、回数・待ち時間 | 処理の手順、業務のルール（件数の突き合わせなど） |

!!! warning "設定ファイルにも、パスワードは書かない"
    設定ファイルは、ワークフローと一緒に共有されたり、バックアップされたりします。パスワードや API キーを書くと、多くの人の目に触れます。認証情報は次の 2.4 の方法で分けます。

### 2.4 認証情報の分離（11:25-11:40）

ログインが必要な画面を操作するロボットは、利用者 ID とパスワードを使います。これらを **ワークフローにも設定ファイルにも書かず**、専用の保管場所に置きます。

| 保管場所 | 内容 |
|---|---|
| **Orchestrator の Assets（Credential の型）** | Orchestrator に利用者名とパスワードを暗号化して保存する。ワークフローでは **Get Credential**（Get Orchestrator Credential）で取り出す |
| Windows の資格情報マネージャーなど、OS の保管場所 | パソコンごとに保存する。Orchestrator を使わない場合 |
| 外部の保管庫（クレデンシャル ストア） | 会社で決めた保管庫と Orchestrator を連携する |

```mermaid
sequenceDiagram
  participant W as ワークフロー
  participant O as Orchestrator の Assets
  participant S as ログインの画面
  W->>O: Get Credential（名前：SalesSite_Login）
  O-->>W: 利用者名（String）とパスワード（SecureString）
  W->>S: 利用者名を入力
  W->>S: パスワードを安全な入力で入力（画面やログに出さない）
  Note over W: パスワードは SecureString のまま扱い、<br>ログにも変数の表示にも出さない
```

- パスワードは **SecureString**（中身を簡単に表示できない文字列の型）で受け取り、そのまま入力のアクティビティに渡す
- アクティビティの **Private** をオンにすると、変数の値が詳細なログに出なくなる
- パスワードを変えたときは、Orchestrator の Assets を変えるだけでよい。ワークフローは直さない
- ロボット用のアカウントは、人のアカウントと分け、必要な権限だけを与える（#5 で学習）

練習用ページにはログインがないので、この回では認証情報を使いません。Assets の種類と使い方は、公式の [About Assets](https://docs.uipath.com/orchestrator/automation-cloud/latest/user-guide/about-assets) で確認してください。

### 2.5 REFramework の考え方（参考）（11:40-12:00）

UiPath には、ここまでの考え方（処理の単位、再試行、業務例外とシステム例外、設定ファイル、ログ）をまとめたプロジェクトのひな形があります。**REFramework**（Robotic Enterprise Framework）と呼ばれ、Studio（デスクトップ版）のテンプレートとして提供されています（公式の [Robotic Enterprise Framework](https://docs.uipath.com/studio/standalone/latest/user-guide/robotic-enterprise-framework)）。この回では、仕組みだけを説明します。

REFramework は、ロボットの動きを4つの **状態** に分けています。

```mermaid
flowchart TD
  I["Initialization（初期化）<br>設定ファイルを読む<br>アプリを開く"] -->|"成功"| G["Get Transaction Data<br>（次のデータを取る）"]
  I -->|"システム例外"| E["End Process（終了）<br>アプリを閉じる"]
  G -->|"データがある"| P["Process Transaction<br>（1件を処理する）"]
  G -->|"データがない"| E
  P -->|"成功"| G
  P -->|"業務例外<br>（記録して次へ）"| G
  P -->|"システム例外<br>（アプリを開き直して再試行）"| I
```

| REFramework の言葉 | 意味 | この回のワークフローでは |
|---|---|---|
| Transaction（トランザクション） | 処理の単位の1件 | 1か月 |
| Config（設定ファイル） | Excel のファイル（`Config.xlsx`）に設定・定数・Assets の名前を書く | `config.csv` |
| Get Transaction Data | 次の1件を取り出す。キュー（4.2）から取ることが多い | `TargetMonths` から次の月を取る |
| Process Transaction | 1件を処理する | 月の取得・突き合わせ・CSV に保存 |
| BusinessRuleException | 業務例外。再試行せずに次の1件へ | 月の形が正しくない、ページがない、件数が合わない |
| System Exception | システム例外。アプリを閉じて開き直し、決まった回数まで再試行 | 表が表示されない、ページが開けない |
| MaxRetryNumber | システム例外のときの再試行の回数 | `RetryCount` |

REFramework を使うと、多くのロボットが同じ作りになるので、ほかの人が作ったロボットでも読みやすくなります。実務で UiPath のロボットを保守するときに、REFramework で作られたプロジェクトに出会うことがよくあります。**状態の流れと、業務例外・システム例外の扱いの違い** を覚えておくと、読むときに役立ちます。

---

## 【13:00-14:30】 セクション3: #7 のワークフローを作り直す

### 3.1 作るワークフローの全体（13:00-13:10）

#7 の `L07_SalesCollector` を複製した `L08_SalesCollector` を、次のように作り直します。

| 追加すること | 理由 |
|---|---|
| 設定ファイル（`config.csv`）を読む | 対象月や保存先を、ワークフローを直さずに変えられる |
| 処理済みの記録（`processed.csv`）を読み、処理済みの月を飛ばす | 途中で止まっても、続きから再開できる |
| 月ごとの Try Catch | 1か月の失敗で、ほかの月を止めない |
| 月の形の確認、一覧にない月の確認 | 業務例外として扱う |
| ページを開く処理の Retry Scope | 一時的な遅れで止まらない |
| ページ数の上限 | 「次へ」の判定の間違いで、終わらなくなるのを防ぐ |
| 最後の結果のまとめ。システム例外があれば、最後に失敗として終わる | 実行の結果（成功・失敗）で、担当者が異常に気づける |

#5 の設計書の例外（E1〜E8）は、作り直したワークフローで次のように扱います。

| No | 例外 | 種類 | この回のワークフローでの扱い |
|---|---|---|---|
| E1 | 照会の画面が開けない | システム | Retry Scope で `RetryCount` 回まで試す。だめならその月を失敗にして、最後にジョブを失敗で終える |
| E2 | 対象月がドロップダウンにない | 業務 | Select Item の失敗を BusinessRuleException に変える。Warn のログ |
| E3 | 対象月の明細が0件 | 業務 | 練習用ページには0件の月がないので、この回は作らない（作るなら `expectedCount = 0` で BusinessRuleException） |
| E4 | 表の列の並びが変わった | システム | この回は作らない（作るなら、`dtMonth.Columns(0).ColumnName` などで見出しを確かめて Exception） |
| E5 | 取得した行数が画面の件数と合わない | システム | Exception。CSV は保存しない |
| E6 | 商品マスタにない商品コードがある | 業務 | #7 の `CheckSales` で Warn のログを出す（この回のワークフローには含めない） |
| E7 | 同じ月をもう一度処理しようとした | 業務 | 処理済みの記録（`processed.csv`）にあれば、Info のログを出して飛ばす |
| E8 | 出力先のフォルダーがない・書き込めない | システム | フォルダーは Create Folder で作る。書き込めなければ Write CSV の例外がシステム例外としてその月の失敗になる |

#5 の設計書は「1回の実行で1か月」でしたが、この回は「1回の実行で複数の月」を扱うため、E2 などで **その月だけを失敗にして、次の月に進む** ように変えています。

### 3.2 変数と引数（13:10-13:20）

設定ファイルの場所は、**引数**（ワークフローの外から渡す値。#6 で学習）にします。Orchestrator から実行するときに、実行ごとに変えられます。

| 名前 | 種類 | 型 | 初期値 |
|---|---|---|---|
| `in_ConfigPath` | 引数（入力） | String | `"/Users/ここに自分のユーザー名/Documents/uipath_sales/config.csv"` |
| `config` | 変数 | Dictionary(Of String, String) | `New Dictionary(Of String, String)` |
| `dtConfig` | 変数 | DataTable | （なし） |
| `monthList` | 変数 | String[]（文字列の配列） | （なし） |
| `processedPath` | 変数 | String | （なし） |
| `processedText` | 変数 | String | `""` |
| `targetMonth` | 変数 | String | （なし） |
| `monthLabel` | 変数 | String | （なし） |
| `summaryText` | 変数 | String | （なし） |
| `expectedCount` | 変数 | Int32 | `0` |
| `pageNo` | 変数 | Int32 | `0` |
| `hasNext` | 変数 | Boolean | `True` |
| `dtPage` / `dtMonth` | 変数 | DataTable | （なし） |
| `monthAmount` | 変数 | Int64 | `0` |
| `successCount` / `skipCount` / `businessErrorCount` / `systemErrorCount` | 変数 | Int32 | `0` |
| `failedMonths` | 変数 | String | `""` |

`config` は **Dictionary**（名前と値の組を覚えておく型）です。`config("BaseUrl")` のように、名前で値を取り出せます。

### 3.3 ワークフローの構造（13:20-13:40）

完成したワークフローの構造は次のとおりです。長いので、3つの部分に分けて示します。

**(1) 初期化：設定ファイルと処理済みの記録を読む**

```text
Main
├─ Log Message [Info]  "開始：設定ファイル " & in_ConfigPath
├─ Read CSV  [in_ConfigPath] [Has headers: オン] → dtConfig
├─ For Each Row in Data Table  [dtConfig]
│   └─ Assign  config(CurrentRow("name").ToString) = CurrentRow("value").ToString
├─ If  [条件: config("TargetMonths").Trim() = ""]
│   ├─ Then:  Assign  monthList = {Today.AddMonths(-1).ToString("yyyy-MM")}
│   └─ Else:  Assign  monthList = config("TargetMonths").Split(";"c)
├─ Assign  processedPath = System.IO.Path.Combine(config("OutputFolder"), "processed.csv")
├─ Create Folder  config("OutputFolder")
├─ Path Exists  [processedPath] [File] → processedExists
├─ If  [条件: processedExists]
│   ├─ Then:  Read Text File  [processedPath] → processedText
│   └─ Else:  Write Text File  [processedPath] [Text: "month,rows,amount,finished_at" & Environment.NewLine]
└─ Log Message [Info]  "対象月：" & String.Join(", ", monthList) & "（" & monthList.Length.ToString & " か月）"
```

- `Split(";"c)` は、文字列を `;` で区切って配列にします。`";"c` の `c` は「1文字」という意味です
- `processedExists`（Boolean）の変数も作ります
- 設定ファイルが読めないと、何もできません。ここで起きた例外は受け止めずに、そのまま止めます（Fatal の扱い）

**(2) 月ごとの処理**

```text
Main（続き）
├─ Use Application/Browser  [Work in scope: 練習用ページのタブ]
│   └─ For Each  [item in monthList]（item は String）
│       ├─ Assign  targetMonth = item.Trim()
│       └─ If  [条件: processedText.Contains(targetMonth & ",")]
│           ├─ Then:
│           │   ├─ Log Message [Info]  "処理済みのため飛ばす：" & targetMonth
│           │   └─ Assign  skipCount = skipCount + 1
│           └─ Else:
│               └─ Try Catch
│                   ├─ Try:  （下の「月の処理」）
│                   ├─ Catches:
│                   │   ├─ BusinessRuleException:
│                   │   │   ├─ Log Message [Warn]  "業務例外：" & targetMonth & "：" & exception.Message
│                   │   │   ├─ Assign  businessErrorCount = businessErrorCount + 1
│                   │   │   └─ Assign  failedMonths = failedMonths & targetMonth & "（業務） "
│                   │   └─ Exception:
│                   │       ├─ Log Message [Error]  "システム例外：" & targetMonth & "：" & exception.GetType().Name & "：" & exception.Message
│                   │       ├─ Assign  systemErrorCount = systemErrorCount + 1
│                   │       └─ Assign  failedMonths = failedMonths & targetMonth & "（システム） "
│                   └─ Finally:  （なし）
```

**月の処理（Try の中）**

```text
月の処理
├─ If  [条件: Not System.Text.RegularExpressions.Regex.IsMatch(targetMonth, "^\d{4}-(0[1-9]|1[0-2])$")]
│   └─ Then:  Throw  New BusinessRuleException("対象月の形が正しくない（yyyy-MM で書く）：" & targetMonth)
├─ Assign  monthLabel = Date.ParseExact(targetMonth, "yyyy-MM", System.Globalization.CultureInfo.InvariantCulture).ToString("yyyy年M月")
├─ Retry Scope  [Number of attempts: CInt(config("RetryCount"))] [Retry Interval: 00:00:05] [Stop retrying on business exception: True]
│   └─ ActivityBody:
│       ├─ Go To URL  config("BaseUrl") & "index.html"
│       └─ Check App State  [対象月 id='month'] [Element to appear] [Timeout: 10]
│           └─ Target does not appear:  Throw  New Exception("月の選択画面が表示されない")
├─ Try Catch
│   ├─ Try:  Select Item  [対象月 id='month'] [Item to select: monthLabel]
│   └─ Catches:  Exception:  Throw  New BusinessRuleException("対象月が一覧にない：" & targetMonth)
├─ Click  [表示 id='show']
├─ Check App State  [表 id='sales'] [Element to appear] [Timeout: 10]
│   └─ Target does not appear:  Throw  New Exception("売上明細の表が見つからない（画面が変わった可能性）：" & targetMonth)
├─ Get Text  [件数 id='summary'] → summaryText
├─ Assign  expectedCount = CInt(System.Text.RegularExpressions.Regex.Match(summaryText, "全(\d+)件").Groups(1).Value)
├─ Assign  dtMonth = New DataTable()
├─ Assign  pageNo = 0
├─ Assign  hasNext = True
├─ While  [条件: hasNext]
│   ├─ Assign  pageNo = pageNo + 1
│   ├─ If  [条件: pageNo > CInt(config("MaxPages"))]
│   │   └─ Then:  Throw  New Exception("ページ数が上限（" & config("MaxPages") & "）を超えた。「次へ」の判定を確認する：" & targetMonth)
│   ├─ Extract Table Data  [表 id='sales'] [Limit extraction to: No Limit] → dtPage
│   ├─ Merge Data Table  [Source: dtPage] [Destination: dtMonth]
│   ├─ Log Message [Trace]  targetMonth & "：" & pageNo.ToString & "ページ目 " & dtPage.Rows.Count.ToString & " 行"
│   └─ Check App State  [次へ id='next'] [Element to appear] [Timeout: 3]
│       ├─ Target appears:          Click  [次へ id='next'] [Wait for page load: Complete]
│       └─ Target does not appear:  Assign  hasNext = False
├─ If  [条件: dtMonth.Rows.Count <> expectedCount]
│   └─ Then:  Throw  New Exception("件数が合わない：画面 " & expectedCount.ToString & " 件、取得 " & dtMonth.Rows.Count.ToString & " 件")
├─ Assign  monthAmount = 0
├─ For Each Row in Data Table  [dtMonth]
│   └─ Assign  monthAmount = monthAmount + CLng(CurrentRow("金額").ToString)
├─ Write CSV  [dtMonth] [System.IO.Path.Combine(config("OutputFolder"), "売上明細_" & targetMonth & ".csv")] [Include headers: オン]
├─ Append Line  [processedPath] [Text: targetMonth & "," & dtMonth.Rows.Count.ToString & "," & monthAmount.ToString & "," & Now.ToString("yyyy-MM-dd HH:mm:ss")]
├─ Assign  processedText = processedText & targetMonth & "," & Environment.NewLine
├─ Assign  successCount = successCount + 1
└─ Log Message [Info]  targetMonth & "：" & dtMonth.Rows.Count.ToString & " 行、" & monthAmount.ToString("#,##0") & " 円を保存"
```

**(3) 終了：結果をまとめる**

```text
Main（続き）
├─ Log Message [Info]  "終了：成功 " & successCount.ToString & "、飛ばした " & skipCount.ToString & "、業務例外 " & businessErrorCount.ToString & "、システム例外 " & systemErrorCount.ToString & " / 対象 " & monthList.Length.ToString & " か月"
├─ If  [条件: failedMonths <> ""]
│   └─ Then:  Log Message [Warn]  "失敗した月：" & failedMonths
└─ If  [条件: systemErrorCount > 0]
    └─ Then:  Throw  New Exception("システム例外が " & systemErrorCount.ToString & " か月で起きた。ログを確認する")
```

#### 作りの考え方

| 作り | 理由 |
|---|---|
| 月の形の確認を、画面を操作する前に行う | 画面を開く前に気づける業務例外は、先に確かめる |
| ページを開く処理だけを Retry Scope に入れる | 再試行して意味があるのは、一時的な遅れの部分。**Select Item は入れない**（ない月は何度選んでも選べない） |
| Select Item の失敗を、業務例外に変えて投げ直す | 直前の Check App State で「月の選択画面は表示されている」ことを確かめているので、ここで失敗するのは「月が一覧にない」ため（1.2 の注を参照） |
| 件数が合わないときはシステム例外（CSV は保存しない） | #5 の設計書の E5 のとおり。原因の多くは「次へ」の判定や待ち合わせの不具合（ロボットの側の問題）なので、保守の担当者が必ず気づく側に倒す |
| 月ごとの Try Catch の外に、Use Application/Browser を置く | 月ごとにブラウザーを開き直さない。ブラウザーそのものが落ちた場合の再起動は、REFramework では初期化からやり直す作りになっている |
| システム例外があれば、最後に例外で終わる | Orchestrator で動かしたとき、ジョブが「失敗」と表示され、監視で気づける。業務例外だけなら、ロボットは正しく仕事をした（データの問題）ので成功で終わる |

### 3.4 ハンズオン：作り直す（13:40-14:20）

!!! handson "ハンズオン：設定ファイルと処理済みの記録を加える"
    1. `OutputFolder` に使うフォルダー（例：`/Users/ここに自分のユーザー名/Documents/uipath_sales`）に、2.3 の内容で `config.csv` を作る（テキストエディタで作り、文字コードは UTF-8 で保存する。`OutputFolder` の行は自分のフォルダーに直す）
    2. Studio Web で `L08_SalesCollector` を開き、3.2 の表のとおりに引数と変数を作る。#7 で使っていた `baseUrl`・`outputFolder` の変数と `in_TargetMonth` の引数は使わなくなるので、最後に削除する
    3. 3.3 の (1) 初期化の部分を、ワークフローの最初に作る
    4. 3.3 の (2) のとおりに、**For Each**・**If**・**Try Catch** を作る。**Catches** には **BusinessRuleException** を先に、**Exception** を後に追加する
    5. 月の処理（Try の中）を作る。#7 で作った Select Item・Click・Check App State・Get Text・While の部分は、Try の中に移して使い回す
    6. **Retry Scope** を置き、**Number of attempts** に `CInt(config("RetryCount"))`、**Retry Interval** に5秒、**Stop retrying on business exception** に `True` を設定する
    7. 3.3 の (3) 終了の部分を、**Use Application/Browser** の外（下）に作る
    8. 各 **Log Message** のレベルを、構造の `[ ]` のとおりに設定する

### 3.5 ハンズオン：動きを確かめる（14:20-14:30）

!!! handson "ハンズオン：正常な実行と再実行"
    1. 実行する。ログに `2026-08：125 行、2,086,900 円を保存`、`2026-09：148 行、2,658,130 円を保存`、`2026-10：156 行、2,228,650 円を保存` と `終了：成功 3、飛ばした 0、業務例外 0、システム例外 0 / 対象 3 か月` が出ることを確かめる
    2. `processed.csv` を開き、見出しと3行（各月の行数と金額）が入っていることを確かめる
    3. **もう一度そのまま実行する**。3か月とも「処理済みのため飛ばす」になり、`終了：成功 0、飛ばした 3、…` になることを確かめる。ブラウザーは月のページを開かない
    4. `processed.csv` から `2026-09` の行を削除して保存し、もう一度実行する。2026-09 だけが取り直されることを確かめる

正しく動いたら、課題1の「わざとエラーを起こすテスト」で、例外の扱いを確かめます。

---

## 【14:30-16:00】 セクション4: 本番の運用

### 4.1 ロボットを本番で動かす流れ（14:30-14:45）

Studio Web で作ったワークフローは、次の流れで本番で動かします。

```mermaid
flowchart LR
  A["Studio Web<br>作る・テストする"] --> B["公開（Publish）<br>バージョンが付く"]
  B --> C["Orchestrator<br>プロセスとして登録"]
  C --> D["トリガー<br>（毎朝 7:00 など）"]
  D --> E["ロボットが実行<br>（ジョブ）"]
  E --> F["ログ・ジョブの結果<br>を Orchestrator で確認"]
```

| 言葉 | 意味 |
|---|---|
| **Orchestrator** | ロボット・プロセス・スケジュール・ログ・Assets をまとめて管理する、UiPath の管理サーバー（#5 で学習） |
| **パッケージ** | 公開したワークフロー。公開するたびにバージョン番号が付く |
| **プロセス** | パッケージを、どのフォルダーで、どの引数で動かすかを決めたもの |
| **トリガー** | プロセスを動かすきっかけ。決まった時刻に動かす **時刻のトリガー** と、キューにデータが入ったら動かす **キューのトリガー** がある（公式の [Managing triggers](https://docs.uipath.com/orchestrator/automation-cloud/latest/user-guide/managing-triggers)） |
| **ジョブ** | プロセスを1回実行したもの。成功・失敗・停止などの状態が残る |

#5 で学んだように、人が操作しているパソコンで人の指示で動くロボットを **有人**（Attended）、人がいないところで決まった時刻に動くロボットを **無人**（Unattended）と呼びます。毎朝の売上明細の取得のような処理は、無人のロボットで動かすのが一般的です。

!!! paid "参考：無人のロボットとサーバーレスのロボット"
    無人のロボットや、UiPath のクラウドの上で動くサーバーレスのロボットを本番で使うには、ふつうは有料のライセンスが必要です。Community プランで試せる範囲は変わることがあるため、ハンズオンには入れていません。最新の条件は UiPath の公式ページで確認してください。

### 4.2 キュー：処理の単位を Orchestrator で管理する（参考）（14:45-15:05）

**キュー**（Queue）は、処理の単位（トランザクション）を Orchestrator に並べて管理する仕組みです（公式の [About Queues and Transactions](https://docs.uipath.com/orchestrator/automation-cloud/latest/user-guide/about-queues-and-transactions)）。この回の `processed.csv` の役割を、Orchestrator が受け持つイメージです。

```mermaid
sequenceDiagram
  participant D as 登録するロボット（Dispatcher）
  participant Q as Orchestrator のキュー
  participant P as 処理するロボット（Performer）
  D->>Q: Add Queue Item（2026-08）
  D->>Q: Add Queue Item（2026-09）
  D->>Q: Add Queue Item（2026-10）
  P->>Q: Get Transaction Item
  Q-->>P: 2026-08（状態：処理中）
  P->>P: 月の処理
  P->>Q: Set Transaction Status（成功）
  P->>Q: Get Transaction Item
  Q-->>P: 2026-09
  P->>P: 月の処理で業務例外
  P->>Q: Set Transaction Status（失敗・業務例外）
```

| この回の作り | キューを使った作り |
|---|---|
| `TargetMonths`（設定ファイル）に対象月を書く | 登録するロボット（Dispatcher）が、対象月をキューに追加する |
| `processed.csv` で処理済みを記録する | キューの項目ごとに、状態（新規・処理中・成功・失敗）が Orchestrator に残る |
| システム例外の月は、もう一度動かしたときに取り直す | キューの設定で、システム例外の項目を自動でもう一度処理できる（再試行の回数を設定する） |
| 1台のロボットが順に処理する | 複数のロボットで、キューの項目を分担して処理できる |
| 失敗した月はログで確かめる | Orchestrator の画面で、失敗した項目と理由の一覧を見られる |

REFramework（2.5）の **Get Transaction Data** は、キューから次の項目を取り出す作りになっていることが多く、キューと REFramework はよく組み合わせて使われます。

### 4.3 監視：異常に気づく（15:05-15:20）

ロボットは、止まっても自分から知らせてくれません。異常に気づく仕組みを作っておきます。

| 監視すること | 方法 | 気づける異常 |
|---|---|---|
| ジョブの結果 | Orchestrator のジョブの一覧、ジョブが失敗したときの通知（メールなど） | システム例外で失敗した |
| ジョブが動いたか | 決まった時刻にジョブがあるかを確かめる | トリガーが止まっていた、ロボットのパソコンが起動していなかった |
| ログの Warn・Error | Orchestrator の **Logs** のページで、レベルで絞り込む（公式の [About Logs](https://docs.uipath.com/orchestrator/automation-cloud/latest/user-guide/about-logs)） | 業務例外が続いている |
| 出力の件数 | 処理済みの記録の件数・金額を、前の月と比べる | 「止まらずに少なく取れた」ような異常 |
| 実行の時間 | いつもより極端に長い・短い | 画面の遅れ、ページ数の異常 |

3.3 で「システム例外があれば、最後に例外で終わる」ようにしたのは、ジョブの結果（成功・失敗）だけで異常に気づけるようにするためです。ログを毎日読まなくても、**失敗のジョブがあったときだけ調べればよい** 状態にしておくのが、運用の負担を減らす工夫です。

### 4.4 障害時の切り分け（15:20-15:35）

ロボットが失敗したときは、次の順番で原因を切り分けます。

```mermaid
flowchart TD
  A["ジョブが失敗した<br>または Warn・Error のログがある"] --> B["ログを読む<br>どの月の、どの処理で、何の例外か"]
  B --> C{"業務例外か"}
  C -- "はい" --> D["データの問題<br>（月の指定・件数の不一致）<br>→ 業務の担当者に確認"]
  C -- "いいえ" --> E["同じ月だけ、手動で<br>練習用ページを開いてみる"]
  E --> F{"人の操作で<br>表示できるか"}
  F -- "できない" --> G["サイト・ネットワークの問題<br>→ サイトの担当に連絡<br>→ 復旧後に再実行"]
  F -- "できる" --> H{"画面が<br>変わっているか"}
  H -- "変わった" --> I["セレクターの修正<br>（#7 の 4.4）<br>→ 変更管理の手順で公開"]
  H -- "変わっていない" --> J["ロボットの環境の問題<br>（拡張機能・権限・ディスクの空き）<br>→ 環境を直して再実行"]
```

切り分けたあとの対応：

| 原因 | 対応 | 再実行 |
|---|---|---|
| 一時的な遅れ（再試行の回数を超えた） | 時間をおいて再実行する。続くなら `RetryCount` を増やす | 処理済みの記録があるので、失敗した月だけが処理される |
| 画面の変更 | セレクターを直し、テストしてから公開する | 公開後に再実行 |
| データの問題（業務例外） | 業務の担当者にデータを直してもらう、または対象から外す | データが直ったら再実行 |
| ロボットの環境 | 拡張機能・権限（Mac ではアクセシビリティと画面収録）・ディスクの空きを確かめる | 環境を直して再実行 |

### 4.5 画面の変更への対応と変更管理（15:35-16:00）

ロボットが操作する画面は、ロボットを作った人とは別の人が管理していることがほとんどです。画面の変更は、予告なしに起きることがあります。

**画面の変更に備える**

- 操作する画面の担当者に、「この画面をロボットが使っている」ことを伝え、変更の予定を教えてもらう
- セレクターは変わりにくい属性で作り、同じ要素の指定は1か所（Object Repository）にまとめる（#7 で学習）
- 件数の突き合わせなど、**止まらずに間違える** 変更に気づく仕組みを入れておく

**変更管理：ロボットを直すときの手順**

```mermaid
flowchart LR
  A["変更の依頼・<br>障害の記録"] --> B["影響の範囲を<br>調べる"]
  B --> C["テスト用の設定で<br>直して試す"]
  C --> D["テストの記録<br>（正常・異常）"]
  D --> E["承認"]
  E --> F["公開<br>（新しいバージョン）"]
  F --> G["本番で1回<br>動きを確かめる"]
  G --> H["変更の記録を残す"]
```

| 手順 | 内容 |
|---|---|
| 影響の範囲 | 直す要素を、どのアクティビティ・どのワークフローで使っているか |
| テスト | 正常な月だけでなく、課題1のような **わざとエラーを起こすテスト** も行う |
| 公開 | 公開するたびにバージョンが上がる。何を直したかを記録する |
| 切り戻し | 新しいバージョンで問題が出たら、前のバージョンに戻せるようにしておく（Orchestrator のプロセスで、使うバージョンを選べる） |
| 記録 | いつ・誰が・何を・なぜ変えたか。次に障害が起きたときの手がかりになる |

!!! tip "テスト用の設定ファイルを用意する"
    設定ファイルを分けておくと、`config_test.csv`（テスト用の月・テスト用のフォルダー）と `config.csv`（本番）を、引数 `in_ConfigPath` を変えるだけで切り替えられます。ワークフローを変えずに、テストと本番で同じものを動かせるのが、設定を外に出すもう1つの利点です。

---

## 【16:00-18:00】 課題

### 課題1: わざとエラーを起こすテスト（60分）

3.4 で作り直した `L08_SalesCollector` で、次の5つのテストを行い、結果を記録してください。各テストのあとは、設定やワークフローを元に戻し、`processed.csv` を削除してから次のテストに進みます。

| No | テストの内容 | 操作 |
|---|---|---|
| T1 | ページが無い月を指定する | `TargetMonths` を `2026-10;2026-11` にする |
| T2 | 月の形が正しくない | `TargetMonths` を `2026/10;2026-09` にする |
| T3 | 表の `id` が変わった想定 | 表を指定している **Check App State** のセレクターの `id='sales'` を `id='sales-list'` に書き換える |
| T4 | 途中で止めて、再実行する | `TargetMonths` を `2026-08;2026-09;2026-10` にし、2026-08 の保存のログが出たところで実行を停止する。そのあと、もう一度実行する |
| T5 | サイトの場所の間違い | `BaseUrl` を `https://techxdevhub.github.io/automation-lessons/practice/sale/`（`sales` を `sale` に）にする |

記録する項目：

- 期待する結果（実行する前に書く）
- 実際の結果（ログの Warn・Error の行、最後の「終了：…」の行、ジョブが成功で終わったか失敗で終わったか、`processed.csv` の中身）
- 期待と違った場合は、その理由

<details markdown>
<summary>解答例</summary>

| No | 期待する結果 | 実際の結果（例） |
|---|---|---|
| T1 | 2026-10 は保存される。2026-11 は Select Item で失敗し、業務例外（`対象月が一覧にない：2026-11`）になる。ロボットは成功で終わる | Warn：`業務例外：2026-11：対象月が一覧にない：2026-11`。終了：`成功 1、飛ばした 0、業務例外 1、システム例外 0`。`processed.csv` は 2026-10 の1行だけ。ジョブは成功 |
| T2 | `2026/10` は画面を開く前に業務例外になる。2026-09 は保存される | Warn：`業務例外：2026/10：対象月の形が正しくない（yyyy-MM で書く）：2026/10`。終了：`成功 1、…、業務例外 1、システム例外 0`。ブラウザーは 2026/10 のときに動かない |
| T3 | すべての月で、表が見つからずシステム例外になる。再試行の対象ではないので、それぞれ10秒ほどで次の月に進む。最後に例外で終わる | Error：`システム例外：2026-08：Exception：売上明細の表が見つからない（画面が変わった可能性）：2026-08`（3か月とも同じ）。終了：`成功 0、…、システム例外 3`。最後に `システム例外が 3 か月で起きた` で失敗。`processed.csv` は見出しだけ |
| T4 | 1回目は 2026-08 だけ保存・記録される。2回目は 2026-08 を飛ばし、2026-09・2026-10 を処理する。CSV の中身は重複しない | 2回目のログ：`処理済みのため飛ばす：2026-08`、終了：`成功 2、飛ばした 1、…`。`processed.csv` は3行で、2026-08 の行は1つだけ。`売上明細_2026-08.csv` は125行のまま |
| T5 | 月の選択画面が表示されず、Retry Scope で3回試したあと、システム例外になる。すべての月で同じ。最後に例外で終わる | Error：`システム例外：2026-08：Exception：月の選択画面が表示されない`（各月で約40秒＝表示の待ち10秒×3回＋再試行の待ち5秒×2回）。終了：`成功 0、…、システム例外 3`。失敗で終わる |

**考え方のポイント**

- **T1 と T3 の違い**：どちらも「見つからない」ですが、T1 はデータ（月）の問題なので業務例外、T3 は画面の問題なのでシステム例外です。T3 は、担当者がセレクターを直さない限り何度動かしても失敗するので、**ジョブを失敗で終わらせて気づかせる** 必要があります
- **T3 で、すべての月が同じ理由で失敗する** 場合、1か月目で止めたほうが時間の無駄が少ない、という考え方もあります。REFramework では、システム例外が決まった回数続いたら処理全体を止める設定ができます。この回のワークフローに足すなら、「`systemErrorCount` が2以上になったら、Throw で For Each を抜ける」ようにします
- **T4 で、2026-08 の CSV の保存のあと、記録の前に止まった場合**：2回目に 2026-08 がもう一度処理されますが、CSV は上書きなので、結果は同じです（べき等）
- **件数が合わないとき（このテストには入れていない）**：3.3 ではシステム例外にしました（#5 の E5）。もし練習用ページの側のデータの不整合が原因だとわかっている業務なら、業務例外にする判断もありえます。原因を区別できないときは、**安全な側（担当者が必ず気づく側）** に倒します。どちらにしたかと、その理由を設計書に書いておきます

</details>

### 課題2: ロボットの運用手順書を書く（40分）

`L08_SalesCollector` を、毎月1日の朝 7:00 に前月分を取得する無人のロボットとして動かすとします。運用手順書を書いてください。少なくとも、次の項目を入れます。

1. ロボットの概要（何をするか、入力、出力、動く時刻）
2. 毎月の作業（設定ファイルの変更、実行後に確かめること）
3. 障害時の対応（エラーの種類ごとの対応と連絡先、再実行の方法）
4. 取り直しの方法
5. 変更するときの手順

<details markdown>
<summary>解答例</summary>

**L08_SalesCollector 運用手順書**

**1. 概要**

| 項目 | 内容 |
|---|---|
| 目的 | 売上明細照会の画面から、前月分の売上明細を取得し、CSV に保存する |
| 動く時刻 | 毎月1日 7:00（Orchestrator の時刻のトリガー） |
| 入力 | 設定ファイル `config.csv`（引数 `in_ConfigPath` で場所を指定）、売上明細照会の画面 |
| 出力 | `売上明細_YYYY-MM.csv`（月ごとの明細）、`processed.csv`（処理済みの記録） |
| 所要時間の目安 | 1か月あたり1分以内 |
| 担当 | ロボットの担当：情報システム部。データの担当：営業事務 |

**2. 毎月の作業**

| いつ | 作業 | 担当 |
|---|---|---|
| ふだん | `config.csv` の `TargetMonths` は空のままにする（実行した日の前月、例：12月1日の実行なら `2026-11` が自動で対象になる）。過去の月を取り直すときだけ、月を書く | 情報システム部 |
| 1日 8:00 | Orchestrator でジョブが **成功** になっていることを確かめる | 情報システム部 |
| 1日 8:00 | `processed.csv` の最後の行で、前月の行数・金額が入っていることを確かめる。前の月と比べて極端に違わないか見る | 情報システム部 |
| 1日 9:00 | `売上明細_YYYY-MM.csv` を営業事務に渡す | 情報システム部 |

**3. 障害時の対応**

| 起きたこと | 確かめ方 | 対応 | 連絡先 |
|---|---|---|---|
| ジョブが失敗（システム例外） | Orchestrator の Logs で Error の行を見る | 売上明細照会の画面を人が開けるか確かめる。開けなければ画面の担当に連絡し、復旧後に再実行。開けて画面が変わっていれば、ロボットの修正（5. の手順） | 画面の担当、ロボットの担当 |
| ジョブは成功だが Warn がある（業務例外） | Logs で Warn の行を見る | `対象月の形が正しくない` → `config.csv` を直して再実行。`対象月が一覧にない` → 画面にその月のデータが出ているか営業事務に確認 | 営業事務 |
| 7:00 にジョブが動いていない | Orchestrator のジョブの一覧 | トリガーが有効か、ロボットのパソコンが起動しているかを確かめ、手動で実行する | ロボットの担当 |

**再実行の方法**：Orchestrator からプロセスを手動で実行する。処理済みの月は自動で飛ばされるので、失敗した月だけが処理される。

**4. 取り直しの方法**

1. `processed.csv` から、取り直したい月の行を削除して保存する
2. `config.csv` の `TargetMonths` に、その月が入っていることを確かめる
3. Orchestrator からプロセスを手動で実行する
4. `processed.csv` に、その月の行が新しい日時で追加されたことを確かめる

**5. 変更するときの手順**

1. 変更の内容と理由を記録する
2. テスト用の設定ファイル（`config_test.csv`、出力はテスト用のフォルダー）で、正常な月と、課題1の T1〜T5 のテストを行い、結果を記録する
3. ロボットの担当の責任者が承認する
4. 公開する（バージョン番号と変更の内容を記録する）
5. 次の実行（または手動の実行）で、正常に動いたことを確かめる。問題があれば、Orchestrator のプロセスで前のバージョンに戻す

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 3.3 のワークフローで、「業務例外にしたもの」と「システム例外にしたもの」を一覧にし、それぞれの理由を1行で書く
2. 課題1のテストで、期待と違った結果と、その理由
3. #7 の課題1（全月の取得）を、この回の作りに直すとしたら、何を変えるか

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 新規の自動化 | 業務例外とシステム例外の分け方、処理の単位、処理済みの記録を、設計の段階で決める。REFramework で作るように決められていることも多い |
| 改修 | 「エラーで止まる」「同じデータを二重に登録した」といった不具合を、Try Catch・再試行・処理済みの確認を加えて直す |
| テスト | 正常な場合だけでなく、課題1のようなわざとエラーを起こすテストで、例外の扱いと再実行の動きを確かめる |
| 運用保守 | Orchestrator のジョブとログで異常に気づき、4.4 の順番で切り分けて、再実行・セレクターの修正を行う。運用手順書を作り、更新する |
| 設計書・手順書の作成 | 例外の一覧と対応、設定ファイルの項目、運用手順書（毎月の作業・障害時の対応・取り直し） |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。座学だけで学んだ内容は「座学で学習」と書きます。

- UiPath Studio Web における例外処理（Try Catch、Retry Scope、業務例外とシステム例外の区別）とログ設計（研修）
- 処理済みの記録と設定ファイルの分離による、再実行可能な RPA ワークフローの実装と、異常系のテスト（研修）
- RPA ロボットの運用手順書（定期実行・監視・障害時の切り分け・変更管理）の作成（研修）
- UiPath Orchestrator のキュー・Assets、REFramework の構成の理解（座学で学習）

---

## 今回のまとめ

### 学習した内容

#### 例外処理

- 例外には、システム例外（仕組みの問題。再試行で直ることがある）と業務例外（データの問題。何度試しても同じ）がある
- Try Catch：Try・Catches（細かい型を上に）・Finally。受け止めたら必ずログに書く
- Throw で自分で例外を起こす。`BusinessRuleException` で業務例外を表す
- Retry Scope：試す回数、待ち時間、業務例外では再試行しない設定
- Log Message のレベル（Trace・Info・Warn・Error・Fatal）

#### 再実行できる設計

- 処理の単位（この回は1か月）を決め、単位ごとに Try Catch で囲む
- データを保存してから、処理済みを記録する。上書きで保存して、べき等にする
- 変わる値は設定ファイルに、認証情報は Orchestrator の Assets などに分ける
- REFramework（参考）：初期化・次のデータ・1件の処理・終了の4つの状態

#### 運用

- 公開 → プロセス → トリガー → ジョブ。キューで処理の単位を管理する（参考）
- 監視：ジョブの結果、ログのレベル、出力の件数
- 障害時は、業務例外か → 人が操作できるか → 画面が変わったか、の順で切り分ける
- 変更管理：影響の範囲、テスト、承認、公開、切り戻し、記録

### 重要なポイント

1. **例外の種類で対応を変える** — システム例外は再試行してだめなら知らせる。業務例外は記録して次へ
2. **受け止めた例外は、必ずログに書く** — 空の Catch は、エラーを隠すだけ
3. **データを保存してから、処理済みを記録する** — 逆にすると、保存に失敗した月を飛ばしてしまう
4. **何度動かしても同じ結果に（べき等）** — 上書きで保存し、処理済みを飛ばす
5. **異常は「ジョブの失敗」で気づけるようにする** — システム例外があれば、最後に失敗として終わる

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| 業務例外が `Exception` の Catch で受け止められる | Catches の順番が逆。`BusinessRuleException` を上、`Exception` を下にする |
| Try Catch で囲んだのに、例外が受け止められない | 中のアクティビティの **Continue on error** が `True` になっている。または Retry Scope の Continue On Error が `True` |
| 存在しない月を、Retry Scope が何度も試して時間がかかる | Select Item を Retry Scope に入れている。再試行して意味のある処理だけを入れ、**Stop retrying on business exception** を `True` にする |
| 再実行すると、同じ明細が二重に入る | 追記で保存している。月ごとのファイルに上書きで保存し、処理済みの月を飛ばす |
| 処理済みなのに CSV がない月がある | 処理済みの記録を、CSV の保存より先に書いている。順番を逆にする |
| エラーで止まったのに、ジョブが「成功」になっている | 例外をすべて受け止めて、最後に何も投げていない。システム例外があれば、最後に Throw する |
| 設定ファイルの値が読めない（キーが見つからない） | `config.csv` の名前の綴り・大文字小文字の違い。見出しの行（`name,value`）がない |

### 次回の予告

次回（#9）からは、Microsoft の **Power Platform** を学びます。最初は **Power Apps** で、業務のアプリを画面の操作で作る考え方を学びます。

- Power Platform の全体像と、Power Apps の種類（キャンバスアプリ・モデル駆動型アプリ）
- データソース（Dataverse・SharePoint リスト・Excel）とコネクタ、委任の注意
- 画面・コントロールと、Power Fx の数式（Filter・Patch・Navigate・If）を読む演習
- 備品購入申請アプリの画面設計書を書く演習

RPA が「既存の画面を操作する」のに対して、Power Apps は「業務の画面そのものを作る」ツールです。#5〜#8 で学んだ「入力・処理・出力・例外」の考え方は、アプリの設計でもそのまま使えます。
