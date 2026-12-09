# UiPath①：Studio Web の基本

> **#6** ／ 講義6時間 + 課題2時間
> 前提知識: [RPA の全体像と Power Automate Desktop](01_RPA_Overview_PAD.md)（#5）

!!! env "使用する環境（確認日：2026-12-09）"
    **この章（#6〜#8）では、UiPath Automation Cloud の Community プランの Studio Web を使います。**

    **1. Community プラン（無料）**

    - 公式の登録ページ: [UiPath Automation Cloud の Community プランの登録](https://cloud.uipath.com/portal_/register?subscriptionPlan=community-trial)
    - プランの内容（公式）: [Community プラン](https://docs.uipath.com/automation-cloud/automation-cloud/latest/admin-guide/community-plan)
    - 個人の開発者・学習者向けの無料プランです。公式の説明では、次のとおりです
        - 期限なしで使える（中のライセンスは12か月ごとに自動で更新される）
        - 1つの組織に、テナントが1つ、ユーザーのライセンス（Pro と Plus）が1つずつ、無人のロボット（Unattended Robot）が1つ付く。数は増やせない
        - Studio Web は Pro・Plus のどちらのユーザーでも使える。有人のロボット（Attended Robot）も含まれる
        - 毎月リセットされる使用量の枠（Credits）があり、残りは **Licenses** のページで確認する。無人の実行は、**サーバーレスの実行**（Serverless Execution）か、自分で用意したパソコンの無人のロボットで行い、サーバーレスの実行はこの月の枠を使う（枠の量は公式ページに数値の記載がない）
        - 組織は EU のリージョンに作られる。使わない状態が続いた組織は、通知のあと自動で削除される
        - UiPath のサポート窓口はなく、質問は [UiPath Community Forum](https://forum.uipath.com/) で行う
    - **利用規約（Community Agreement）の条件を満たす個人の利用** が対象です。登録の前に、登録ページの規約を読んでください。会社の業務での利用には使いません

    **2. Studio Web と、手元のパソコンのアプリ（必須）**

    - 公式: [Studio Web のユーザーガイド](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/introduction)、[RPA ワークフローのローカルでの準備（Local setup）](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/local-setup-for-rpa-workflow-and-app-projects)
    - Studio Web はブラウザーで使う開発ツールですが、**RPA ワークフローの編集と実行（デバッグ）には、手元のパソコンのアプリが必要** です（Community プランは 2026年7月22日 で、クラウドだけで編集・実行する方式の猶予期間が終わっています）
        - **Mac**：**UiPath Assistant** を入れて、起動したままにする
        - **Windows**：**UiPath Robot** を入れる（Robot の中の JavaScript Robot Add-on が入っていることを確認する）
        - Linux・タブレット・スマートフォンでは、RPA ワークフローを編集・実行できない
    - アプリのバージョンは、公式ページの表にある版以上が必要です（確認日の時点：STS 2026.0.190 以上、LTS 2025.10.15 以上、LTS 2024.10.26 以上）
    - 公式の説明では、このローカルでの準備で Studio Web を使うのに **追加のライセンスは不要** です
    - ブラウザー：Chrome・Edge では、初回に「このサイトがパソコンのアプリにアクセスする」許可を求められたら許可する。Safari では UiPath の拡張機能を入れる

    **3. Mac で使う場合の UiPath Assistant**

    - 公式: [UiPath Assistant on Mac](https://docs.uipath.com/assistant/standalone/latest/user-guide/uipath-assistant-on-mac)
    - 対応する macOS：10.15（Catalina）以降。Intel の Mac と Apple シリコンの Mac で、別のインストーラー（DMG）がある
    - 入手：Automation Cloud の **Downloads** から入手する（Studio Web で RPA ワークフローを開いたときに、入っていなければ案内が出る）
    - Mac の Assistant で動くのは、**クロスプラットフォーム**（Windows・Mac の両方で動く形）のワークフローだけ。Studio Web の RPA ワークフローはこの形
    - #7 で行うブラウザーの操作には、Chrome または Safari の **UiPath の拡張機能** が必要（Assistant の設定、または Studio Web から入れる。入れたらブラウザーを再起動して、拡張機能を有効にする）

    **4. この教材での使い方**

    - ハンズオンは、すべて **手元のパソコン（Mac は Assistant、Windows は Robot）での実行** で行います。サーバーレスのロボットでの実行は、月の使用量の枠を使うため、ハンズオンでは使いません
    - 式（計算や条件）は **VB（Visual Basic）** で書きます。Studio Web の式のエディターは VB の演算子と関数を使う方式です（[公式：式のエディター](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/the-expression-editor)、[VB の式](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/vb-expressions)）
    - 条件は変わることがあります。登録の前と、受講の前に、公式ページで最新の内容を確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | UiPath の製品構成、Community プランの登録、Studio Web の画面、UiPath Assistant の準備 | セクション1 |
| **10:30-12:00** | 最初のワークフロー：ログ、変数、引数で値を受け取る、VB の式の基本 | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | 条件分岐（If・Switch）、繰り返し（For Each・While）、文字列と日付の操作 | セクション3 |
| **14:30-16:00** | デバッグ（ブレークポイント、ステップ実行、変数の確認）、ワークフローの分割と引数 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- UiPath の製品構成（Studio・Studio Web・Assistant・Robot・Orchestrator）と、それぞれの役割を説明できる
- Studio Web で RPA ワークフローを作り、手元のパソコンで実行してログを確認できる
- 変数・引数を作り、VB の式で値を計算できる
- 条件分岐（If・Switch）と繰り返し（For Each・While）を使い、文字列と日付を操作できる
- ブレークポイントとステップ実行でワークフローの動きを確かめ、ワークフローを分割して引数で値を受け渡せる

---

## 【9:00-10:30】 セクション1: UiPath の製品構成と環境の準備

### 1.1 UiPath の製品構成（9:00-9:20）

#5 で学んだ「開発ツール・ロボット・管理サーバー」の3つが、UiPath では次の製品になります。

| 役割 | 製品 | 内容 |
|---|---|---|
| 開発ツール | **Studio**（デスクトップ版） | Windows に入れる本格的な開発ツール。Pro のユーザー向け |
| 開発ツール | **Studio Web** | ブラウザーで使う開発ツール。この研修で使う |
| 開発ツール | StudioX | 業務の担当者向けの、簡単な操作の開発ツール（Studio の中の切り替えで使う形） |
| ロボット | **Robot** | ワークフローを実行するソフトウェア。有人（Attended）と無人（Unattended）がある |
| ロボット | **Assistant** | 利用者がロボットを操作する画面（ワークフローの一覧から選んで実行する）。Mac ではこれが手元のロボットの役割も持つ |
| ロボット | サーバーレスのロボット | UiPath のクラウドの実行環境で動くロボット。パソコンを用意しなくてよい |
| 管理サーバー | **Orchestrator** | ワークフローの配布、スケジュール、ジョブの記録、ログ、認証情報、キューの管理 |
| 全体 | **Automation Cloud** | 上の管理の機能や Studio Web を、クラウドでまとめて提供するサービス。Community プランはこの無料のプラン |

```mermaid
flowchart LR
  subgraph S1["Automation Cloud（クラウド）"]
    SW["Studio Web<br>（ブラウザーで開発）"]
    OR["Orchestrator<br>（管理）"]
    SL["サーバーレスの<br>ロボット"]
  end
  subgraph S2["手元のパソコン"]
    BR["ブラウザー"]
    AS["Assistant（Mac）<br>Robot（Windows）"]
  end
  BR --> SW
  SW <-->|"編集・デバッグ"| AS
  SW -->|"公開"| OR
  OR -->|"実行の指示"| SL
  OR -->|"実行の指示"| AS
```

この研修のハンズオンでは、**Studio Web で作り、手元のパソコンの Assistant（または Robot）で実行する** 流れを使います。

#### ワークフローの形：クロスプラットフォーム

UiPath のワークフローには、動く環境によって形があります。

| 形 | 動く環境 | 作れるツール |
|---|---|---|
| Windows | Windows だけ | Studio |
| **クロスプラットフォーム** | Windows・Mac・Linux（サーバーレス） | Studio、**Studio Web** |

Studio Web の RPA ワークフローは **クロスプラットフォーム** の形です。そのため、Windows でしか動かないアクティビティ（処理の部品）は使えません。この回に関係するものは次のとおりです（[公式：アクティビティごとの対応表](https://docs.uipath.com/activities/other/latest/workflow/system-project-compatibility)）。

| アクティビティ | クロスプラットフォーム | この回での扱い |
|---|---|---|
| Message Box（メッセージの表示） | 使えない | 結果は **Log Message** でログに出して確認する |
| Input Dialog（入力の画面） | 使えない | 入力は **引数**（ワークフローに外から渡す値）で受け取る |
| Multiple Assign（まとめて代入） | 使えない | Assign を1つずつ使う |
| Log Message、For Each、While、Do While、Invoke Workflow File | 使える | この回で使う |

> 入門書や古い記事では、Message Box と Input Dialog を最初に使うことが多いのですが、Studio Web の RPA ワークフローでは使えません。この教材では、ログと引数で同じことを行います。

### 1.2 ハンズオン：Community プランに登録する（9:20-9:40）

!!! handson "ハンズオン：Community プランに登録する"
    1. 公式の [登録ページ](https://cloud.uipath.com/portal_/register?subscriptionPlan=community-trial) を開く
    2. 個人のメールアドレス、または Google・Microsoft などのアカウントで登録する
    3. 画面の案内に従って、名前・国などを入力し、利用規約を読んで同意する
    4. 組織の名前（URL の一部になる）を決める。英小文字と数字で、自分だとわかる名前にする（例：`taro-rpa-study`）
    5. 登録が終わると、Automation Cloud のホームの画面が開く。ブラウザーのブックマークに入れておく
    6. 左のメニュー（または画面の上部）から **Admin** → **Licenses** を開けるか確認する（月の使用量の枠を確認する場所）

> 登録の画面の項目と順番は、変わることがあります。うまく進まないときは、[Community プランの公式ページ](https://docs.uipath.com/automation-cloud/automation-cloud/latest/admin-guide/community-plan) と、画面の案内を確認してください。

!!! warning "Community プランの組織を放置しない"
    使わない状態が続いた組織は、通知のあと自動で削除されます。UiPath からのメールを受け取れるアドレスで登録し、削除の予告のメールが届いたら内容を確認してください。

### 1.3 ハンズオン：手元のパソコンの準備（9:40-10:05）

Studio Web の RPA ワークフローは、手元のパソコンのアプリと組み合わせて動きます。Mac と Windows で準備が違います。

!!! handson "ハンズオン：Mac で UiPath Assistant を準備する"
    1. Automation Cloud の画面で **Downloads**（ヘルプのアイコンから開く）を開き、**UiPath Assistant** の Mac 版をダウンロードする。Apple シリコンの Mac（M1 以降）か Intel の Mac かで、合うものを選ぶ（アップルメニュー → **この Mac について** の「チップ」または「プロセッサ」で確認できる）
    2. ダウンロードした DMG ファイルを開き、表示された UiPath Assistant のアイコンを **アプリケーション** のフォルダーにドラッグする
    3. **アプリケーション** から UiPath Assistant を起動する
    4. Assistant の画面で、サインインして、**Studio Web と同じ組織** に接続する
    5. Chrome の拡張機能を入れるよう案内が出たら、案内に従って入れる（#7 で使う。入れたら Chrome を再起動し、拡張機能を有効にする）
    6. Assistant は起動したままにしておく（メニューバーにアイコンが出る）

!!! handson "ハンズオン：Windows で UiPath Robot を準備する"
    1. Automation Cloud の **Downloads** から、Windows 用のインストーラーをダウンロードする
    2. インストーラーを実行する。インストールの種類は、手元で開発・実行する用途のもの（Automation Developer や Attended など）を選ぶ。**Extensions** → **Tools** の中の **JavaScript Robot Add-on** にチェックが入っていることを確認する
    3. インストールが終わったら UiPath Assistant を起動し、**Studio Web と同じ組織** にサインインする

> ダウンロードの場所、インストーラーの画面、必要なバージョンは変わることがあります。最新の手順は [Local setup の公式ページ](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/local-setup-for-rpa-workflow-and-app-projects) と [Mac の Assistant の公式ページ](https://docs.uipath.com/assistant/standalone/latest/user-guide/uipath-assistant-on-mac) で確認してください。

### 1.4 Studio Web の画面（10:05-10:30）

Automation Cloud のホームから **Studio** を開くと、Studio Web のホーム（**Workspace**：自分のプロジェクトの一覧）が開きます。プロジェクトを開いたときの画面は、次の部分でできています（画面の配置の説明です）。

| 場所 | 部分 | 役割 |
|---|---|---|
| 中央 | **デザイナー**（キャンバス） | ワークフローの本体。アクティビティが上から順に並ぶ。アクティビティの間の **+**（**Add activity**）から、次のアクティビティを追加する |
| 左のバー | **Explorer**（**Open project explorer**） | プロジェクトの中のファイル（ワークフロー）の一覧。ワークフローの追加・名前の変更・呼び出しの設定 |
| 左のバー | **Data Manager**（**Open Data Manager**） | 変数と引数の一覧と作成 |
| 右 | **Properties**（プロパティ） | 選んだアクティビティの設定項目 |
| 右 | **Open watches panel** | デバッグ中の変数の値を見る（セクション4） |
| 下 | **Run output** | 実行の進み具合と、ログの出力 |
| 上 | デバッグのボタン | 実行（**Debug**）と、1つずつの実行（**Debug step-by-step**）。横の▼から、実行する場所（**On local machine** など）を選ぶ |

```mermaid
flowchart LR
  L["左のバー<br>Explorer<br>Data Manager"] --- C["デザイナー<br>（アクティビティが<br>上から順に並ぶ）"]
  C --- R["右<br>Properties<br>Watches"]
  C --- B["下<br>Run output"]
```

> 画面の表示の言語を日本語にしている場合は、ボタンや項目の名前が日本語で表示されます。この教材では、公式ドキュメントの英語の名前で書きます。

#### この回で使う用語

| 用語 | 意味 |
|---|---|
| プロジェクト | ワークフローのファイルや設定をまとめたもの。Studio Web では **RPA ワークフロー**（RPA Workflow）の種類で作る |
| ワークフロー | 処理の手順を書いたファイル（`.xaml`）。最初に動くものを **Main**（メインのワークフロー）と呼ぶ |
| アクティビティ | ワークフローの1つの部品（ログを出す、値を入れる、条件で分ける など）。PAD の「アクション」にあたる |
| 変数 | ワークフローの中で値を覚えておく入れ物 |
| 引数 | ワークフローの外との間で値を受け渡す入れ物（In：受け取る、Out：返す、In/Out：両方） |
| 式 | 値を計算する書き方。この教材では VB で書く |

---

## 【10:30-12:00】 セクション2: 最初のワークフロー

### 2.1 ハンズオン：ログを出すワークフロー（10:30-10:50）

!!! handson "ハンズオン：最初のワークフローを作って実行する"
    1. Studio Web のホーム（Workspace）から新しいプロジェクトを作る。種類は **RPA ワークフロー** を選ぶ
    2. プロジェクトの名前を `L06_Basics` にする（Explorer でプロジェクトの名前を変更できる）
    3. デザイナーの **+**（**Add activity**）をクリックし、検索欄に `Log Message` と入れて **Log Message** を追加する
    4. Properties で、**Level** を **Info** にし、**Message** に `"はじめてのワークフローです"` と入れる（式として入れるので、文字は `"` で囲む）
    5. その下にもう1つ **Log Message** を追加し、Message に `"今日は " & Now.ToString("yyyy-MM-dd") & " です"` と入れる
    6. 上のデバッグのボタンの横の▼を開き、**On local machine**（手元のパソコン）を選んで実行する
    7. 下の **Run output** に、2つのメッセージが表示されることを確認する。各アクティビティに緑のチェックが付けば成功

> 初めて実行するときは、手元のアプリとのやりとりの準備（部品のダウンロード）で時間がかかります。手元のアプリにサインインしていない、または起動していないと、実行できません（Mac は Assistant が起動していることを確認する）。

#### Log Message と Write Line

| アクティビティ | 出力先 | 使い分け |
|---|---|---|
| **Log Message** | Run output と、実行のログ（Orchestrator にも送られる） | 本番でも残したい記録。レベル（Trace・Info・Warn・Error・Fatal）を選べる |
| **Write Line** | Run output | 開発中の一時的な確認 |

この研修では、**記録には Log Message を使う** ことにします。#5 で学んだログのレベルの考え方（Info は通常の進み具合、Warn は確認したほうがよいこと、Error は失敗）をここで使います。

### 2.2 変数と型（10:50-11:10）

**変数** は、値に名前を付けて覚えておく入れ物です。変数には **型**（どんな種類の値を入れるか）があります。

| Studio Web での型の表示 | VB の型 | 入れる値の例 |
|---|---|---|
| Text（String） | String | `"SO202600466"`、`"つばさストア"` |
| Number（Integer） | Integer（Int32） | `5`、`156`（整数。約±21億まで） |
| Number（Double） | Double | `1.1`、`0.08`（小数） |
| True or false（Boolean） | Boolean | `True`、`False` |
| Date | Date（DateTime） | 2026年10月2日 |
| Array [] | 配列（例：Integer()） | `{3920, 3000, 29600}` |
| List | List | 順番に並んだ値（あとから追加できる） |
| Dictionary | Dictionary | 「名前 → 値」の組 |

> 型の一覧は [公式：プロジェクトのデータの管理](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/managing-the-data-in-a-project) にあります。一覧にない型は **Advanced types** から選びます。Studio Web の Date の型に、日付だけの型（DateOnly）と日時の型があるなど、細かい違いもこのページで確認できます。

#### 変数の作り方

!!! handson "ハンズオン：変数を作る"
    1. 左のバーの **Data Manager** を開く
    2. **Variables** の横の **+**（**Add new item**）をクリックする
    3. **Variable name** に `unitPrice`、**Type** に **Number (Integer)**、**Default value** に `800` を入れて **Create** をクリックする
    4. 同じように、次の変数を作る

        | Variable name | Type | Default value |
        |---|---|---|
        | `quantity` | Number (Integer) | `37` |
        | `amount` | Number (Integer) | （空） |
        | `productName` | Text (String) | `"封筒 長形3号 100枚"` |

    5. 作った変数が Data Manager の一覧に表示されることを確認する

> Studio Web の変数は、ワークフロー全体で使える（Global）ものとして作られます。

#### 変数の名前の付け方

| ルール | 良い例 | 悪い例 |
|---|---|---|
| 何の値かがわかる英語の名前 | `unitPrice`、`orderCount` | `a`、`data1` |
| 2語目から先頭を大文字（キャメルケース） | `targetMonth` | `targetmonth` |
| 真偽値は「is」「has」で始める | `isLargeOrder` | `flag` |
| 引数は向きを先頭に付ける（セクション4） | `in_TargetDate`、`out_MonthEnd` | `date` |

### 2.3 VB の式の基本と Assign（11:10-11:35）

変数に値を入れるには **Assign** のアクティビティを使います（ドキュメントや表示によっては **Set Variable Value** という名前で出てきます。どちらも「変数に値を入れる」アクティビティです）。

Assign は、**左側（To）の変数に、右側（Value）の式の結果を入れる** アクティビティです。

```text
To:    amount
Value: unitPrice * quantity
```

#### VB の式の書き方

| 書き方 | 意味 | 例 | 結果 |
|---|---|---|---|
| `"..."` | 文字列 | `"つばさストア"` | つばさストア |
| `&` | 文字列をつなげる | `"合計：" & "29600"` | 合計：29600 |
| `+ - * /` | 足し算・引き算・掛け算・割り算 | `800 * 37` | 29600 |
| `\` | 割り算の整数部分 | `156 \ 50` | 3 |
| `Mod` | 割り算の余り | `156 Mod 50` | 6 |
| `.ToString` | 数値・日付を文字列にする | `amount.ToString` | "29600" |
| `.ToString("#,##0")` | 桁区切りの文字列にする | `2228650.ToString("#,##0")` | "2,228,650" |
| `CInt(...)` | 整数に変換する | `CInt("156")` | 156 |
| `CDbl(...)` | 小数に変換する | `CDbl("1.1")` | 1.1 |
| `=`、`<>` | 等しい、等しくない | `quantity = 37` | True |
| `>`、`>=`、`<`、`<=` | 大小の比較 | `amount >= 50000` | False |
| `AndAlso`、`OrElse`、`Not` | かつ、または、否定 | `a > 0 AndAlso b > 0` | |

> **VB の注意点**
>
> - 文字列のつなぎは `&` を使う（`+` でもつながることがあるが、数値と混ぜると意図しない結果になるため使わない）
> - 等しいかの比較は `=` が1つ（`==` ではない）
> - 大文字と小文字を区別しない（`Amount` と `amount` は同じ変数として扱われる）
> - 「かつ」「または」は `AndAlso`・`OrElse` を使う（`And`・`Or` は左右の両方を必ず計算してしまう）

!!! handson "ハンズオン：金額を計算してログに出す"
    1. 2.1 の2つの Log Message の下に **Assign** を追加し、To に `amount`、Value に `unitPrice * quantity` を入れる
    2. その下に **Log Message**（Level：Info）を追加し、Message に次の式を入れる

        ```vb
        productName & "：" & unitPrice.ToString & " 円 × " & quantity.ToString & " 個 = " & amount.ToString("#,##0") & " 円"
        ```

    3. **On local machine** で実行し、Run output に `封筒 長形3号 100枚：800 円 × 37 個 = 29,600 円` と出ることを確認する
    4. Data Manager で `quantity` の Default value を `21` に変えて実行し、`16,800 円` になることを確認する

> 式を入れる欄は、そのまま入力するほかに、**式のエディター**（Expression editor）を開いて書けます。長い式は式のエディターで書くと、変数の名前の候補が出て便利です。

### 2.4 引数で値を受け取る（11:35-12:00）

デスクトップ版の Studio では、実行中に入力の画面（Input Dialog）を出して値を受け取れますが、Studio Web の RPA ワークフロー（クロスプラットフォーム）では使えません。代わりに、**In の引数** でワークフローの外から値を受け取ります。

| 使い方 | 値の渡し方 |
|---|---|
| 開発中 | Data Manager で、In の引数の **Default value** に値を入れて実行する |
| 本番（Orchestrator から実行） | 実行するとき、またはスケジュールの設定で、引数の値を指定する（#8 で説明） |
| ほかのワークフローから呼ぶ | 呼び出す側から値を渡す（セクション4） |

!!! handson "ハンズオン：In の引数で対象日を受け取る"
    1. Data Manager で、**Inputs** の横の **+**（**Add new item**）をクリックする
    2. **Argument name** に `in_TargetDate`、**Direction** に **In**、**Type** に **Text (String)**、**Default value** に `"2026-10-02"` を入れて **Create** をクリックする
    3. 変数 `targetDate` を、Type を **Date** にして作る（Default value は空）
    4. ワークフローの最後に **Assign** を追加し、To に `targetDate`、Value に次の式を入れる

        ```vb
        DateTime.ParseExact(in_TargetDate, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture)
        ```

    5. その下に **Log Message**（Level：Info）を追加し、Message に次の式を入れる

        ```vb
        "対象日：" & targetDate.ToString("yyyy年M月d日") & "（" & "日月火水木金土".Substring(CInt(targetDate.DayOfWeek), 1) & "）"
        ```

    6. 実行し、`対象日：2026年10月2日（金）` と出ることを確認する
    7. `in_TargetDate` の Default value を `"2026/10/02"`（区切りが違う）にして実行し、Assign でエラーになることを確認する。確認したら `"2026-10-02"` に戻す

| 式の部分 | 意味 |
|---|---|
| `DateTime.ParseExact(文字列, 形式, カルチャ)` | 決まった形式の文字列を日付に変換する。形式が違うとエラーになる |
| `"yyyy-MM-dd"` | 年4桁-月2桁-日2桁（`MM` は月、`mm` は分なので注意） |
| `CultureInfo.InvariantCulture` | 国や言語の設定に左右されずに変換する |
| `targetDate.DayOfWeek` | 曜日（日曜が 0、土曜が 6） |
| `"日月火水木金土".Substring(n, 1)` | 文字列の n 文字目（0 から数える）から1文字を取り出す |

> **外から受け取る値は、形式が正しいとは限りません。** 手順7のように、形式が違うと処理が止まります。止まったときの扱い（Try Catch）は #8 で学びます。

---

## 【13:00-14:30】 セクション3: 条件分岐・繰り返し・文字列と日付

### 3.1 条件分岐：If（13:00-13:20）

**If** は、条件（**Condition**）が成り立つときは **Then** の中を、成り立たないときは **Else** の中を実行します。Studio Web では、条件を **Condition builder**（条件を組み立てる画面）で作るか、式で書けます。

例として、受注金額で「大口・中口・小口」を分けます（サンプル商事のルールとして、10万円以上を大口、5万円以上を中口とします）。

```mermaid
flowchart TD
  A["受注金額"] --> B{"100,000 以上か"}
  B -- "はい" --> C["大口"]
  B -- "いいえ" --> D{"50,000 以上か"}
  D -- "はい" --> E["中口"]
  D -- "いいえ" --> F["小口"]
```

!!! handson "ハンズオン：If で受注の規模を判定する"
    1. 新しいプロジェクト `L06_ControlFlow`（RPA ワークフロー）を作る
    2. Data Manager で、変数 `orderAmount`（Number (Integer)、Default value `56140`）と `orderSize`（Text (String)、空）を作る
    3. **If** を追加し、Condition に `orderAmount >= 100000` と入れる
    4. Then の中に **Assign** を追加し、`orderSize` に `"大口"` を入れる
    5. Else の中に **If** を追加し、Condition に `orderAmount >= 50000` と入れる。その Then の中で `orderSize` に `"中口"`、Else の中で `"小口"` を入れる
    6. If の下（外）に **Log Message** を追加し、Message に `"受注金額 " & orderAmount.ToString("#,##0") & " 円：" & orderSize` と入れる
    7. 実行して `受注金額 56,140 円：中口` と出ることを確認する。`orderAmount` を `120000`、`30000` に変えて、`大口`・`小口` になることも確認する

> 56,140 円は、練習用ページの2026年10月の受注 `SO202600466`（つばさストア、5行）の金額の合計です。
> If の中に If を入れる代わりに、**Else If** のアクティビティを使うと、条件をまっすぐ並べて書けます。どちらでも結果は同じです。

### 3.2 条件分岐：Switch（13:20-13:35）

**Switch** は、1つの値（**Expression**）が何であるかによって、複数の行き先に分けます。値の候補ごとに **Case** を作り、どれにも当てはまらないときは **Default** に進みます。

例として、商品の分類によって、出荷の注意を決めます。

| 分類（Case） | 出荷の注意 |
|---|---|
| 家具 | 大型のため、配送の日時を事前に連絡する |
| OA用品 | 保証書を同梱する |
| （それ以外：Default） | 通常の出荷 |

!!! handson "ハンズオン：Switch で出荷の注意を決める"
    1. 変数 `category`（Text (String)、Default value `"家具"`）と `shippingNote`（Text (String)、空）を作る
    2. 3.1 の Log Message の下に **Switch** を追加する。値の型（型の引数）が選べる場合は **String** にする
    3. Expression に `category` と入れる
    4. Case を追加し、値を `家具` にして、中に Assign（`shippingNote` に `"配送の日時を事前に連絡する"`）を入れる
    5. Case を追加し、値を `OA用品` にして、中に Assign（`shippingNote` に `"保証書を同梱する"`）を入れる
    6. Default の中に Assign（`shippingNote` に `"通常の出荷"`）を入れる
    7. Switch の下に Log Message を追加し、`category & "：" & shippingNote` を出す
    8. `category` を `"家具"`、`"OA用品"`、`"筆記具"` に変えて実行し、結果を確かめる

> Case の値の入れ方（`"` で囲むかどうか、値の型の指定）は、Studio Web の画面の更新で変わることがあります。うまくいかないときは、Case の値の欄の説明と [Studio Web のユーザーガイド](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/introduction) を確認してください。

| 使い分け | If | Switch |
|---|---|---|
| 条件 | 大小の比較、複数の条件の組み合わせ | 1つの値が「どれと等しいか」 |
| 例 | 金額が10万円以上か | 分類が家具か、OA用品か、それ以外か |

### 3.3 繰り返し：For Each（13:35-13:55）

**For Each** は、一覧（配列やリスト）の要素を1つずつ取り出して、同じ処理を繰り返します。

例として、受注 `SO202600466` の5行の金額を合計します。

| 行番号 | 商品名 | 金額 |
|---|---|---|
| 1 | レポート用紙 A4 | 3,920 |
| 2 | ホッチキス針 1000本 | 3,000 |
| 3 | 封筒 長形3号 100枚 | 29,600 |
| 4 | 油性ボールペン 10本セット | 10,800 |
| 5 | デスクトレー | 8,820 |

!!! handson "ハンズオン：For Each で金額を合計する"
    1. 新しいプロジェクト `L06_Loop`（RPA ワークフロー）を作る
    2. 変数を作る：`lineAmounts`（**Array []** で、要素の型を Integer にする。Default value は空）、`total`（Number (Integer)、Default value `0`）
    3. 最初に **Assign** を追加し、To に `lineAmounts`、Value に `New Integer() {3920, 3000, 29600, 10800, 8820}` を入れる
    4. **For Each** を追加し、繰り返す対象の一覧に `lineAmounts` を指定する。今の要素の名前（既定では `currentItem` などの名前が付く）を `lineAmount` にする
    5. For Each の中（Body）に **Assign** を追加し、To に `total`、Value に `total + lineAmount` を入れる
    6. 同じく For Each の中に **Log Message**（Level：Trace）を追加し、`"明細の金額 " & lineAmount.ToString & " を足して、合計 " & total.ToString` を出す
    7. For Each の下（外）に **Log Message**（Level：Info）を追加し、`"受注の合計：" & total.ToString("#,##0") & " 円（" & lineAmounts.Length.ToString & " 行）"` を出す
    8. 実行し、最後に `受注の合計：56,140 円（5 行）` と出ることを確認する

> For Each の項目の名前（繰り返す対象、今の要素の名前、要素の型）は、Properties で確認してください。要素の型が `Object` のままだと、足し算でエラーになることがあります。その場合は、要素の型を Int32（Integer）にします。

**繰り返しの中で値を足していく変数（`total`）は、繰り返しの前に 0 にしておきます。** #5 のフローを読む演習で見た「繰り返しの中で初期化してしまう」間違いと同じです。

### 3.4 繰り返し：While と Do While（13:55-14:10）

**While** は、条件が成り立つ間、中の処理を繰り返します。**Do While** は、先に中の処理を1回行ってから条件を確かめます。

| アクティビティ | 条件を確かめるタイミング | 1回も実行しないことがあるか |
|---|---|---|
| While | 中の処理の **前** | ある |
| Do While | 中の処理の **後** | ない（必ず1回は実行する） |

例として、対象日の月の1日から月末まで、1日ずつ進めて「平日の日数」を数えます。月末日の計算は 3.5 で説明します。

!!! handson "ハンズオン：While で平日を数える"
    1. `L06_Loop` に、変数を作る：`firstDay`（Date）、`monthEnd`（Date）、`currentDate`（Date）、`weekdayCount`（Number (Integer)、Default value `0`）
    2. **Assign**：`firstDay` に `New DateTime(2026, 11, 1)`
    3. **Assign**：`monthEnd` に `firstDay.AddMonths(1).AddDays(-1)`
    4. **Assign**：`currentDate` に `firstDay`
    5. **While** を追加し、Condition に `currentDate <= monthEnd` と入れる
    6. While の中に **If** を追加し、Condition に `currentDate.DayOfWeek <> DayOfWeek.Saturday AndAlso currentDate.DayOfWeek <> DayOfWeek.Sunday` と入れる。Then の中に Assign（`weekdayCount` に `weekdayCount + 1`）を入れる
    7. If の下（While の中）に **Assign**：`currentDate` に `currentDate.AddDays(1)`
    8. While の下（外）に **Log Message**：`firstDay.ToString("yyyy-MM") & " の月末は " & monthEnd.ToString("yyyy-MM-dd") & "、平日は " & weekdayCount.ToString & " 日"`
    9. 実行し、`2026-11 の月末は 2026-11-30、平日は 21 日` と出ることを確認する

!!! warning "While は、必ず終わるようにする"
    手順7の `currentDate.AddDays(1)` を忘れると、`currentDate` がずっと11月1日のままで、条件がいつまでも成り立ち、**処理が終わりません**（無限ループ）。While を書いたら、「中の処理で、条件に関わる変数が必ず変わるか」を確認してください。止まらなくなったら、デバッグの **Stop** で止めます。

> 回数が決まっている繰り返しには、**Repeat Number of Times** のアクティビティもあります。

### 3.5 文字列と日付の操作（14:10-14:30）

#### 文字列の操作

受注番号 `SO202600466` を例にします。

| 式 | 結果 | 意味 |
|---|---|---|
| `orderNo.Length` | 11 | 文字数 |
| `orderNo.Substring(2, 4)` | "2026" | 2文字目（0から数える）から4文字 |
| `orderNo.Substring(6)` | "00466" | 6文字目から最後まで |
| `CInt(orderNo.Substring(6))` | 466 | 数値に変換（先頭の 0 は消える） |
| `orderNo.StartsWith("SO")` | True | 指定の文字で始まるか |
| `orderNo.Contains("2026")` | True | 指定の文字を含むか |
| `orderNo.Replace("SO", "受注-")` | "受注-202600466" | 置き換え |
| `"  つばさストア ".Trim` | "つばさストア" | 前後の空白を取る |
| `"P003,P011,P030".Split(","c)` | {"P003", "P011", "P030"} | 区切り文字で分けて配列にする（`","c` は1文字を表す書き方） |
| `"P003,P011,P030".Split(","c).Length` | 3 | 分けた数 |
| `466.ToString.PadLeft(5, "0"c)` | "00466" | 左を 0 で埋めて5桁にする |
| `String.IsNullOrWhiteSpace(customerName)` | True / False | 空または空白だけか |

#### 日付の操作

`targetDate` が 2026年11月15日（日）のときの例です。

| 式 | 結果 | 意味 |
|---|---|---|
| `targetDate.Year`、`.Month`、`.Day` | 2026、11、15 | 年・月・日 |
| `targetDate.AddDays(1)` | 2026-11-16 | 1日後（マイナスなら前） |
| `targetDate.AddMonths(-1)` | 2026-10-15 | 1か月前 |
| `New DateTime(targetDate.Year, targetDate.Month, 1)` | 2026-11-01 | その月の1日 |
| `New DateTime(targetDate.Year, targetDate.Month, 1).AddMonths(1).AddDays(-1)` | 2026-11-30 | その月の月末（翌月1日の前の日） |
| `DateTime.DaysInMonth(targetDate.Year, targetDate.Month)` | 30 | その月の日数 |
| `targetDate.DayOfWeek` | DayOfWeek.Sunday | 曜日（値は日曜が 0） |
| `targetDate.ToString("yyyy-MM")` | "2026-11" | 年月の文字列（練習用ページの月の値と同じ形） |
| `targetDate.AddMonths(-1).ToString("yyyy-MM")` | "2026-10" | 前月の年月の文字列 |
| `(monthEnd - firstDay).Days + 1` | 30 | 2つの日付の間の日数（両端を含む） |
| `Now`、`Today` | 実行した日時、日付 | |

> **「月末日」は「翌月1日の前の日」で求める** のが確実です。「30日を足す」「日付を31にする」といった方法は、月によって間違えます（2月、うるう年）。
>
> **前月の求め方**：#5 の設計書の「対象月は、指定がなければ実行日の前月」は、`Today.AddMonths(-1).ToString("yyyy-MM")` で求められます。1月に実行すると前年の12月になることも、`AddMonths` が正しく扱います。

!!! handson "ハンズオン：受注番号と日付を操作する"
    1. `L06_Loop` に変数 `orderNo`（Text (String)、Default value `"SO202600466"`）を作る
    2. Log Message を3つ追加し、次の式を出す
        - `"受注の年：" & orderNo.Substring(2, 4) & "、連番：" & CInt(orderNo.Substring(6)).ToString`
        - `"実行日の前月：" & Today.AddMonths(-1).ToString("yyyy-MM")`
        - `"2024年2月の日数：" & DateTime.DaysInMonth(2024, 2).ToString`
    3. 実行し、`受注の年：2026、連番：466`、前月の年月（実行した日による）、`2024年2月の日数：29` が出ることを確認する

---

## 【14:30-16:00】 セクション4: デバッグとワークフローの分割

### 4.1 デバッグの道具（14:30-14:45）

**デバッグ** は、ワークフローを少しずつ動かして、どこで何が起きているかを確かめることです。Studio Web には次の道具があります（[公式：プロジェクトの実行とデバッグ](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/running-a-project)）。

| 道具 | 使い方 | 何がわかるか |
|---|---|---|
| **Debug step-by-step** | 1つのアクティビティごとに止まりながら実行する | 処理の順番、条件でどちらに進んだか |
| **Next Step** | ステップ実行中に、次の1つだけ実行する | |
| **Continue** | 次のブレークポイント（なければ最後）まで実行する | |
| **Stop** | 実行を止める | 無限ループのときに使う |
| **ブレークポイント** | アクティビティの **Actions**（…のメニュー）→ **Add breakpoint**。そのアクティビティの前で止まる | 調べたい場所まで一気に進める |
| **Watches**（**Open watches panel**） | ステップ実行中の変数・引数の値を見る。式を入れて Enter を押すと、その式の値も見られる | 変数の値がどう変わったか |
| アクティビティの印 | 実行中は砂時計、成功は緑のチェック、失敗は赤いアイコン（ポインターを当てるとエラーの内容が出る） | どこで失敗したか |

### 4.2 ハンズオン：わざと入れた不具合をデバッグで見つける（14:45-15:10）

!!! handson "ハンズオン：ステップ実行とブレークポイント"
    1. `L06_Loop` の 3.4 の While の Condition を、わざと `currentDate < monthEnd`（`=` を消す）に変える
    2. 実行すると、`平日は 20 日` になる（正しくは21日）
    3. While の中の If に、**Actions** → **Add breakpoint** でブレークポイントを付ける
    4. デバッグのボタンの▼から **Debug step-by-step** を選んで（実行する場所は手元のパソコン）実行する。ブレークポイントで止まったら、**Open watches panel** を開き、`currentDate` と `weekdayCount` の値を見る
    5. Watches に式 `currentDate.ToString("yyyy-MM-dd ddd")` を入れて Enter を押し、日付と曜日が見やすく表示されることを確認する
    6. **Continue** を何回か押し、`currentDate` が1日ずつ進むことを確認する
    7. ブレークポイントを外し、While の後の Log Message にブレークポイントを付け直して **Continue** を押す。止まったときの `currentDate` が `2026-11-30` であることを確認する（11月30日の分は While の中を通っていない）
    8. 11月30日は月曜日なので、数えもらしていることがわかる。Condition を `currentDate <= monthEnd` に戻し、21日になることを確認する

| 不具合の調べ方の流れ | このハンズオンでは |
|---|---|
| ① 期待する結果と実際の結果を比べる | 21日のはずが20日 |
| ② 怪しい場所の前後で止める | While の中と、While の後 |
| ③ 変数の値を見る | 最後の `currentDate` が 11-30 |
| ④ 原因を1つに絞って直す | 条件の `<` を `<=` にする |
| ⑤ 直したあと、もう一度確かめる | 21日になった。ほかの月（2026-09 など）でも確かめる |

> **境界の値（最初の日・最後の日）で間違えやすい** ことを覚えておいてください。#7 の「最後のページ」も同じ種類の不具合が起きやすい場所です。

### 4.3 ワークフローの分割と引数（15:10-15:40）

ワークフローが長くなったら、**意味のまとまりごとに別のワークフローのファイルに分けます**。

| 分けるとよいもの | 理由 |
|---|---|
| 何度も使う処理（月末日・営業日数の計算など） | 1か所直せば、使っているすべての場所に反映される |
| 1つの業務の手順のまとまり（ログイン、データの取得、集計） | どこで何をしているかが読みやすい。1つずつテストできる |

分けたワークフローとの値の受け渡しには、**引数** を使います。

| 向き | 意味 | 名前の付け方（この研修のルール） |
|---|---|---|
| In | 呼ぶ側から受け取る | `in_` で始める（`in_TargetDate`） |
| Out | 呼ぶ側に返す | `out_` で始める（`out_MonthEnd`） |
| In/Out | 受け取って、変えて返す | `io_` で始める |

```mermaid
sequenceDiagram
  participant M as Main（呼ぶ側）
  participant C as CalcMonthEnd（呼ばれる側）
  M->>C: in_TargetDate = "2026-11-15"
  Note over C: 日付に変換し、<br>月の1日と月末を計算する
  C-->>M: out_FirstDay = 2026-11-01<br>out_MonthEnd = 2026-11-30
  Note over M: 受け取った値をログに出す
```

!!! handson "ハンズオン：月末日の計算を別のワークフローに分ける"
    1. 新しいプロジェクト `L06_Invoke`（RPA ワークフロー）を作る
    2. **Explorer** を開き、右上の **Add to project** から **ワークフロー**（Workflow）を追加し、名前を `CalcMonthEnd` にする
    3. `CalcMonthEnd` を開き、Data Manager で引数を作る
        - **Inputs**：`in_TargetDate`（In、Text (String)、Default value `"2026-11-15"`）
        - **Outputs**：`out_FirstDay`（Out、Date）、`out_MonthEnd`（Out、Date）
    4. `CalcMonthEnd` に次のアクティビティを並べる
        - **Assign**：`out_FirstDay` に `New DateTime(DateTime.ParseExact(in_TargetDate, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture).Year, DateTime.ParseExact(in_TargetDate, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture).Month, 1)`
        - **Assign**：`out_MonthEnd` に `out_FirstDay.AddMonths(1).AddDays(-1)`
    5. Main のワークフローを開き、変数 `firstDay`（Date）と `monthEnd`（Date）を作る
    6. Explorer で `CalcMonthEnd` の右クリック（コンテキストメニュー）から **Invoke in current workflow** を選ぶ。Main の最後に **Invoke Workflow File** のアクティビティが追加される
    7. Invoke Workflow File の Properties で、引数の受け渡しを設定する：`in_TargetDate` に `"2026-11-15"`、`out_FirstDay` に `firstDay`、`out_MonthEnd` に `monthEnd`
    8. Invoke Workflow File の下に **Log Message**：`"月の1日：" & firstDay.ToString("yyyy-MM-dd") & "、月末：" & monthEnd.ToString("yyyy-MM-dd")`
    9. Main を実行し、`月の1日：2026-11-01、月末：2026-11-30` と出ることを確認する。`in_TargetDate` に渡す値を `"2024-02-10"` に変えて、月末が `2024-02-29` になることも確認する

> 手順4の式は、同じ変換を2回書いていて読みにくいので、`CalcMonthEnd` に変数 `targetDate`（Date）を作り、先に Assign で変換してから `New DateTime(targetDate.Year, targetDate.Month, 1)` とするほうが読みやすくなります。課題1では、この形で書いてください。
>
> Invoke Workflow File の引数の設定画面の名前と操作は、[公式：プロジェクトのファイルとフォルダーの管理](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/managing-project-files-and-folders) と画面の表示で確認してください。複数のワークフローがあるプロジェクトで、Main 以外のワークフローを単独で動かしたいときは、Explorer でそのワークフローの右クリックから **Debug** を選びます。

### 4.4 読みやすいワークフローの書き方（15:40-16:00）

ワークフローは、作った人以外も読みます（#5 の「設計書がないと誰も直せない」と同じです）。

| 書き方 | 内容 |
|---|---|
| アクティビティに名前を付ける | 「Assign」ではなく「月末日を計算する」のように、何をしているかがわかる表示名にする |
| 変数の名前を意味のあるものにする | 2.2 の名前の付け方を守る |
| 処理のまとまりの最初と最後にログを出す | 「月末日の計算：開始（対象日 2026-11-15）」「終了（月末 2026-11-30）」 |
| 固定の値を式の中に直接書かない | `100000` のような値は、変数や引数にして名前を付ける（`largeOrderThreshold`）。あとで変えるときに探しやすい |
| 1つのワークフローを長くしない | 画面に収まらないほど長くなったら、分割を考える |
| 説明が必要な場所にはコメントを残す | **Comment** のアクティビティで、なぜその処理が必要かを書く |

---

## 【16:00-18:00】 課題

### 課題1: 入力した日付から月末日と営業日数を求めるワークフロー（70分）

次の仕様のワークフローを、新しいプロジェクト `L06_BusinessDays` に作ってください。

**仕様**

| 項目 | 内容 |
|---|---|
| 入力（Main の In の引数） | `in_TargetDate`（Text (String)、`yyyy-MM-dd` の形の日付）、`in_Holidays`（Text (String)、祝日・会社の休日をカンマで区切った文字列。例：`"2026-11-03,2026-11-23"`。なければ空の文字列 `""`） |
| 処理 | ① 対象日を日付に変換する ② その月の1日と月末日を求める ③ 1日から月末日までのうち、土曜・日曜と `in_Holidays` の日を除いた日数（営業日数）を数える |
| 分割 | 月末日の計算は、4.3 の `CalcMonthEnd` と同じ形で別のワークフローにして、Invoke Workflow File で呼ぶ |
| 出力 | Log Message（Info）で次の形で出す：`対象月：2026-11、月末日：2026-11-30（月）、平日：21日、休日の指定：2日、営業日数：19日` |
| ログ | 開始と終了に Info のログを出す。土日以外で休日に当たった日は、Trace のログで「2026-11-03 は休日の指定のため除外」と出す |

**確認用のデータ**（実際に計算した値です）

| in_TargetDate | in_Holidays | 月末日 | 平日 | 休日の指定（平日に当たった日） | 営業日数 |
|---|---|---|---|---|---|
| `"2026-11-15"` | `"2026-11-03,2026-11-23"` | 2026-11-30（月） | 21 | 2 | 19 |
| `"2026-09-10"` | `"2026-09-21,2026-09-22,2026-09-23"` | 2026-09-30（水） | 22 | 3 | 19 |
| `"2026-12-01"` | `"2026-12-29,2026-12-30,2026-12-31"` | 2026-12-31（木） | 23 | 3 | 20 |
| `"2024-02-10"` | `""` | 2024-02-29（木） | 21 | 0 | 21 |
| `"2026-10-31"` | `"2026-10-12"` | 2026-10-31（土） | 22 | 1 | 21 |

> ヒント：`in_Holidays` を `Split(","c)` で配列にし、`Array.IndexOf(配列, currentDate.ToString("yyyy-MM-dd")) >= 0` で、その日が休日の指定に含まれるかを調べられます。空の文字列のときの扱いに注意してください。

<details markdown>
<summary>解答例</summary>

**CalcMonthEnd（呼ばれる側）**

| 種類 | 名前 | 型 |
|---|---|---|
| In の引数 | `in_TargetDate` | Text (String) |
| Out の引数 | `out_FirstDay` | Date |
| Out の引数 | `out_MonthEnd` | Date |
| 変数 | `targetDate` | Date |

| No | アクティビティ（表示名） | 設定 |
|---|---|---|
| 1 | Assign（対象日を日付に変換する） | `targetDate` ← `DateTime.ParseExact(in_TargetDate, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture)` |
| 2 | Assign（月の1日を求める） | `out_FirstDay` ← `New DateTime(targetDate.Year, targetDate.Month, 1)` |
| 3 | Assign（月末日を求める） | `out_MonthEnd` ← `out_FirstDay.AddMonths(1).AddDays(-1)` |

**Main（呼ぶ側）**

| 種類 | 名前 | 型 | Default value |
|---|---|---|---|
| In の引数 | `in_TargetDate` | Text (String) | `"2026-11-15"` |
| In の引数 | `in_Holidays` | Text (String) | `"2026-11-03,2026-11-23"` |
| 変数 | `firstDay`、`monthEnd`、`currentDate` | Date | |
| 変数 | `holidays` | Array []（要素は String） | |
| 変数 | `weekdayCount`、`holidayCount`、`businessDays` | Number (Integer) | `0` |
| 変数 | `isWeekend` | True or false (Boolean) | |

| No | アクティビティ（表示名） | 設定 |
|---|---|---|
| 1 | Log Message（開始） | Info：`"営業日数の計算を開始：対象日 " & in_TargetDate & "、休日の指定 " & in_Holidays` |
| 2 | Invoke Workflow File（月の1日と月末日を求める） | CalcMonthEnd。`in_TargetDate` ← `in_TargetDate`、`out_FirstDay` → `firstDay`、`out_MonthEnd` → `monthEnd` |
| 3 | If（休日の指定があるか） | Condition：`String.IsNullOrWhiteSpace(in_Holidays)` ／ Then：Assign `holidays` ← `New String() {}` ／ Else：Assign `holidays` ← `in_Holidays.Replace(" ", "").Split(","c)` |
| 4 | Assign（1日から始める） | `currentDate` ← `firstDay` |
| 5 | While（月末日まで繰り返す） | Condition：`currentDate <= monthEnd` |
| 5-1 | 　Assign（土日かどうか） | `isWeekend` ← `currentDate.DayOfWeek = DayOfWeek.Saturday OrElse currentDate.DayOfWeek = DayOfWeek.Sunday` |
| 5-2 | 　If（平日か） | Condition：`Not isWeekend` |
| 5-2-1 | 　　Then：Assign（平日を数える） | `weekdayCount` ← `weekdayCount + 1` |
| 5-2-2 | 　　Then：If（休日の指定に含まれるか） | Condition：`Array.IndexOf(holidays, currentDate.ToString("yyyy-MM-dd")) >= 0` ／ Then：Assign `holidayCount` ← `holidayCount + 1` と Log Message（Trace）`currentDate.ToString("yyyy-MM-dd") & " は休日の指定のため除外"` |
| 5-3 | 　Assign（次の日へ） | `currentDate` ← `currentDate.AddDays(1)` |
| 6 | Assign（営業日数） | `businessDays` ← `weekdayCount - holidayCount` |
| 7 | Log Message（結果） | Info：`"対象月：" & firstDay.ToString("yyyy-MM") & "、月末日：" & monthEnd.ToString("yyyy-MM-dd") & "（" & "日月火水木金土".Substring(CInt(monthEnd.DayOfWeek), 1) & "）、平日：" & weekdayCount.ToString & "日、休日の指定：" & holidayCount.ToString & "日、営業日数：" & businessDays.ToString & "日"` |
| 8 | Log Message（終了） | Info：`"営業日数の計算を終了"` |

**ポイント**

- 休日の指定は、**平日に当たった日だけ** を数える（土日に重なる休日を二重に引かない）。5-2 の Then の中で調べているのはそのため
- `in_Holidays` が空のとき、`"".Split(","c)` は空の文字列1つの配列になる。どの日付とも一致しないので結果は正しいが、意図をはっきりさせるため、No.3 で空の配列にしている
- 休日の指定に `" 2026-11-23"` のような空白が入っても一致するよう、`Replace(" ", "")` で空白を取っている

**確認ポイント**

- [ ] 確認用のデータの5つのケースで、表と同じ値になったか
- [ ] 2024年2月（うるう年）の月末日が 29日になったか
- [ ] 2026-10-31 のように、月末日が土曜でも正しく数えられたか（月末日の当日も数える：`<=`）
- [ ] 月末日の計算を別のワークフローに分け、引数で受け渡せたか
- [ ] アクティビティに、何をしているかがわかる表示名を付けたか

</details>

### 課題2: 処理仕様を1枚にまとめる（30分）

課題1で作ったワークフローの **処理仕様書** を、A4 1枚に収まる分量で書いてください。#5 の自動化設計書のうち、次の項目を使います。

1. 概要（何をするワークフローか、誰がいつ使うか）
2. 入力と出力（引数の名前・型・形式・例、ログの出力）
3. 処理の流れ（番号付きの手順、または図）
4. 業務のルール（営業日の定義）
5. 例外と対応（入力の形式が違う、休日の指定の形式が違う など。今回は対応を作っていなくてよい。どうすべきかを書く）
6. テストの結果（確認用のデータの5ケースの結果）

<details markdown>
<summary>解答例</summary>

**月次の営業日数の計算 処理仕様書**

**1. 概要**
指定した日付の月について、月末日と営業日数を求めてログに出す。#7 以降の月次の処理（対象月の決定、締め日の計算）で使う部品として作る。

**2. 入力と出力**

| 区分 | 名前 | 型 | 形式・例 |
|---|---|---|---|
| 入力 | `in_TargetDate` | String | `yyyy-MM-dd`。例：`"2026-11-15"` |
| 入力 | `in_Holidays` | String | `yyyy-MM-dd` をカンマ区切り。空も可。例：`"2026-11-03,2026-11-23"` |
| 出力 | ログ（Info） | — | `対象月：2026-11、月末日：2026-11-30（月）、平日：21日、休日の指定：2日、営業日数：19日` |

**3. 処理の流れ**
1. 開始のログを出す
2. CalcMonthEnd を呼び、月の1日と月末日を受け取る
3. 休日の指定をカンマで分けて配列にする（空なら空の配列）
4. 1日から月末日まで1日ずつ、土日でなければ平日として数え、休日の指定に含まれていれば休日として数える
5. 営業日数 ＝ 平日 − 休日の指定（平日に当たった日）
6. 結果と終了のログを出す

**4. 業務のルール**
営業日は、土曜・日曜と、休日の指定の日を除いた日。休日の指定が土日に当たる場合は、二重に除かない。

**5. 例外と対応（今後の対応）**

| 例外 | 対応 |
|---|---|
| `in_TargetDate` の形式が違う（`2026/11/15` など） | 変換に失敗するので、Error のログに受け取った値を書いて終了する（#8 で Try Catch を追加） |
| `in_Holidays` に日付でない値がある | 一致しないだけで処理は進む。形式を確かめて、Warn のログを出すように直す |
| 休日の指定が対象月の外の日付 | 影響なし（一致しない）。ログに出すかは利用者と相談する |

**6. テストの結果**
確認用のデータの5ケースすべてで、期待する値と一致した（2026-11：19日、2026-09：19日、2026-12：20日、2024-02：21日、2026-10：21日）。

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 今回の内容で、一番大事だと思ったことを3行でまとめる
2. デバッグで、どの道具（ステップ実行、ブレークポイント、Watches）が役に立ったか。どんな場面で使ったか
3. VB の式で間違えたこと（エラーの内容と、直し方）

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 新規の自動化 | 画面の操作の前後にある、対象月の決定、日付・金額の計算、条件での振り分けは、この回の変数・条件分岐・繰り返し・式で作る |
| 改修 | 「締め日のルールが変わった」「大口の基準が変わった」といった依頼で、条件や固定の値を直す。値を変数・引数にしておくと直しやすい |
| テスト | 境界の値（月末日、うるう年、月末が土日）を含むテストのデータを用意し、ステップ実行と Watches で動きを確かめる |
| 運用保守 | ロボットが止まったとき、ログのメッセージと実行の記録から、どのアクティビティで止まったかを調べる。開始・終了・件数のログがないと調べられない |
| 共通部品の整備 | 月末日・営業日数のような計算を、別のワークフローに分けて、複数のロボットで使い回す |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- UiPath の製品構成（Studio・Studio Web・Assistant・Robot・Orchestrator）を理解（研修）
- UiPath Studio Web（Automation Cloud Community プラン）での RPA ワークフローの作成と、ローカル実行・デバッグ（ブレークポイント、ステップ実行、Watches）（研修）
- VB の式による変数・引数・条件分岐（If・Switch）・繰り返し（For Each・While）・文字列と日付の操作（研修）
- ワークフローの分割と引数（In・Out）による値の受け渡し、月末日・営業日数を求める共通部品の作成（研修での演習）
- 処理仕様書（入力・出力・処理の流れ・例外・テストの結果）の作成（研修での演習）

---

## 今回のまとめ

### 学習した内容

#### 環境編
- UiPath の製品構成と、Studio Web（ブラウザー）＋手元のアプリ（Mac は Assistant、Windows は Robot）で編集・実行する仕組み
- Community プランの内容（ライセンスの数、月の使用量の枠、サーバーレスの実行、放置した組織の削除）
- クロスプラットフォームの形では、Message Box・Input Dialog が使えないこと

#### ワークフロー編
- Log Message（レベル付きのログ）と Write Line
- Data Manager での変数・引数の作成、型（String・Integer・Double・Boolean・Date・配列）
- Assign と VB の式（`&`、比較、`AndAlso`・`OrElse`、型の変換）
- If・Else If・Switch、For Each・While・Do While
- 文字列（Substring・Split・Replace・PadLeft）と日付（ParseExact・AddDays・AddMonths・月末日・曜日）の操作

#### デバッグと構成編
- Debug step-by-step・Next Step・Continue・Stop、ブレークポイント、Watches
- ワークフローの分割、In・Out の引数、Invoke Workflow File

### 重要なポイント

1. **Studio Web の RPA ワークフローは、手元のアプリと組み合わせて動く** — Mac は Assistant を起動しておく
2. **結果はログで確かめる** — Message Box の代わりに Log Message を使い、レベルを使い分ける
3. **型を意識する** — 文字列と数値・日付は、変換してから計算する
4. **繰り返しは、必ず終わるか、境界で数えもらしがないかを確認する** — `<` と `<=` の違い
5. **月末日は「翌月1日の前の日」** — 日数を決め打ちしない
6. **長くなったら分けて、引数で受け渡す** — `in_`・`out_` で向きがわかる名前にする

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| 実行のボタンを押しても動かない | 手元のアプリ（Mac は Assistant、Windows は Robot）が起動していて、Studio Web と同じ組織にサインインしているかを確認する |
| Message Box・Input Dialog が見つからない | Studio Web の RPA ワークフロー（クロスプラットフォーム）では使えない。Log Message と引数を使う |
| 文字列を入れたのにエラーになる | 式では文字列を `"` で囲む。`"` がないと変数の名前として扱われる |
| `"合計" + 100` がおかしな結果になる | 文字列のつなぎは `&` を使う |
| 日付の変換でエラーになる | `ParseExact` の形式と、渡した文字列の形式（区切りの `-` と `/`、桁数）が一致しているか確認する。月は `MM`、分は `mm` |
| While が終わらない | 中で条件に関わる変数（`currentDate`）を変えているか確認する。止めるときは **Stop** |
| 平日の日数が1日少ない | 条件の `<` と `<=` を確認する。最後の日を数えているか |
| For Each の中で足し算がエラーになる | 要素の型が Object のままになっていないか確認し、Integer などに変える |
| 分割したワークフローの値が返ってこない | 呼ばれる側の引数の向きが Out になっているか、Invoke Workflow File で呼ぶ側の変数を対応付けたかを確認する |

### 次回の予告

次回（#7）は、いよいよ画面の操作を自動化します。

- UI の自動化の考え方、画面の要素の指定（セレクター・アンカー）、表示の待ち合わせ
- 練習用ページ（売上明細照会）で、月を選び、表示し、表のデータを抽出する
- 表データ（DataTable）の読み込み・絞り込み・並べ替え・集計・書き出し
- 全ページの明細を取得して CSV に保存する（#5 で書いた設計書をもとに作る）

今回作った「前月の年月を求める」「月末日を求める」処理と、変数・繰り返し・ログの使い方を、そのまま使います。
