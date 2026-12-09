# UiPath②：Web 画面とデータの処理

> **#7** ／ 講義6時間 + 課題2時間
> 前提知識: [UiPath①：Studio Web の基本](02_UiPath_Basics.md)（#6）

!!! env "使用する環境（確認日：2026-12-09）"
    - 環境: #6 で登録した UiPath Automation Cloud（Community プラン）の Studio Web と、UiPath Assistant。登録と準備は [#6](02_UiPath_Basics.md) を参照
    - ブラウザー: Google Chrome（Mac は Safari も可）と、UiPath のブラウザー拡張機能（#6 で入れたもの）。ブラウザーを操作するアクティビティを初めて置くと、拡張機能を入れるよう案内が出る（[公式：Studio Web での UI の自動化](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/using-ui-automation)）
    - 実行の方法: #6 と同じく、手元のパソコンで動かす（デバッグのボタンの横の▼で **On local machine** を選ぶ。Mac は UiPath Assistant、Windows は UiPath Robot）。サーバーレスの実行は使わない。Mac では Assistant にアクセシビリティと画面収録の権限を与えておく（[公式：macOS での自動化の作り方](https://docs.uipath.com/activities/other/latest/ui-automation/building-macos-native-automations)）
    - 練習用ページ: [サンプル商事 売上明細照会](https://techxdevhub.github.io/automation-lessons/practice/sales/index.html)（研修用に用意した、架空の会社のページ）
    - 突き合わせに使う CSV: [products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv)
    - 画面の名前やボタンの位置は変わることがあります。最新の内容は公式ページで確認してください。

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | UI の自動化の考え方、画面の要素の指定（セレクター・アンカー）、待ち合わせ | セクション1 |
| **10:30-12:00** | 🖐 練習用ページで月を選んで表示し、表を全ページ抽出して CSV に保存する | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | 🖐 DataTable：CSV の読み込み、絞り込み、並べ替え、集計、書き出し | セクション3 |
| **14:30-16:00** | 🖐 抽出したデータと CSV の突き合わせ、画面の要素の指定が変わったときの直し方 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- 画面の要素の指定（セレクター・アンカー）と、待ち合わせが必要な理由を説明できる
- ブラウザーの画面を操作するワークフロー（選択・クリック・文字の取得・表の抽出）を作れる
- ページが分かれた表を、「次へ」が無くなるまで繰り返して取得できる
- DataTable の読み込み・絞り込み・並べ替え・集計・書き出しができる
- 画面の要素の指定が変わって動かなくなったときに、原因を調べて直せる

---

## 【9:00-10:30】 セクション1: UI の自動化の考え方

### 1.1 ロボットは画面をどう操作するか（9:00-9:15）

#5 で学んだように、RPA のロボットは「人が画面でする操作」をまねて動きます。ただし、人とロボットでは画面の見方が違います。

| | 人 | ロボット |
|---|---|---|
| ボタンの見つけ方 | 見た目（位置・色・文字）で探す | 画面の部品の **属性**（id、名前、種類など）で探す |
| 画面が表示されるまで | 自然に待つ | **待つように作らないと**、表示される前に操作して失敗する |
| 画面が少し変わったとき | 気づいて合わせる | 指定と合わなくなると、見つけられずに止まる |
| 同じ操作の繰り返し | 疲れる・間違える | 速く、同じように繰り返せる |

この回では、ブラウザーの画面を操作するロボットを作ります。Web の画面は **HTML** という文書で作られていて、ロボットは HTML の部品（**要素**）を手がかりに操作します。

```mermaid
flowchart LR
  R["ロボット<br>（UiPath Assistant）"] --> X["ブラウザーの<br>拡張機能"]
  X --> B["ブラウザーで開いた<br>練習用ページ"]
  B --> H["HTML の要素<br>select・button・table"]
  R --> F["CSV ファイル<br>（自分のパソコン）"]
```

ブラウザーの中の要素は、UiPath の **ブラウザー拡張機能** を通して読み取り・操作します。拡張機能が入っていない、または無効になっていると、ブラウザーの操作はすべて失敗します。

### 1.2 HTML の要素と属性（9:15-9:35）

練習用ページの入口（月を選ぶ画面）の HTML のうち、ロボットが使う部分は次のとおりです（実際のページから抜き出したもの。月の選択肢は2025年1月から2026年10月まで22個あるので、ここでは最初の2つと最後の1つだけ載せています）。

```html
<form id="search">
  <label for="month">対象月</label>
  <select id="month" name="month">
    <option value="2025-01">2025年1月</option>
    <option value="2025-02">2025年2月</option>
    <option value="2026-10">2026年10月</option>
  </select>
  <button type="submit" id="show">表示</button>
</form>
```

| 用語 | 意味 | この例では |
|---|---|---|
| **タグ** | 要素の種類 | `select`（ドロップダウン）、`option`（選択肢）、`button`（ボタン） |
| **属性** | 要素に付いている情報（`名前="値"`） | `id="month"`、`value="2025-01"` |
| **id** | ページの中で1つだけの名前。ロボットが要素を探す、いちばん確かな手がかり | `month`、`show` |
| **テキスト** | 画面に表示される文字 | `2026年10月`、`表示` |

ドロップダウンの選択肢は、**画面に表示される文字**（`2026年10月`）と、**内部の値**（`2026-10`）が別になっています。UiPath の **Select Item** は、画面に表示される文字で選びます。

月のページ（例：2026年10月の1ページ目）でロボットが使う部分は次のとおりです。

```html
<p id="summary">2026年10月：全156件（1/4ページ）</p>
<table id="sales">
  <thead><tr><th>受注番号</th><th>行番号</th><th>受注日</th><th>顧客コード</th><th>顧客名</th><th>商品コード</th><th>商品名</th><th>数量</th><th>金額</th></tr></thead>
  <tbody>
    <tr><td>SO202600464</td><td class="num">1</td><td>2026-10-01</td><td>C025</td><td>わかばストア</td><td>P004</td><td>シャープペンシル 0.5mm</td><td class="num">18</td><td class="num">6300</td></tr>
  </tbody>
</table>
<nav><span>前へ</span><a id="next" href="page-2.html">次へ</a></nav>
```

最後のページでは、「次へ」がリンクではなくなります。

```html
<nav><a id="prev" href="page-3.html">前へ</a><span>次へ</span></nav>
```

| 要素 | id | 中身 |
|---|---|---|
| 件数とページ | `summary` | `2026年10月：全156件（1/4ページ）` の形の文字 |
| 売上明細の表 | `sales` | 9列（受注番号・行番号・受注日・顧客コード・顧客名・商品コード・商品名・数量・金額）。1ページに50行まで |
| 次のページへのリンク | `next` | 最後のページには **ない**（`id` の付かない `span` に変わる） |
| 前のページへのリンク | `prev` | 最初のページにはない |

練習用ページは、月ごとに50行ずつのページに分かれています。たとえば2026年10月は156行なので、50・50・50・6行の4ページです。

!!! handson "ハンズオン：ブラウザーの開発者ツールで要素を確かめる"
    1. Google Chrome で [練習用ページ](https://techxdevhub.github.io/automation-lessons/practice/sales/index.html) を開く
    2. **対象月** のドロップダウンを右クリックし、**検証** を選ぶ（開発者ツールが開き、その要素の HTML が選ばれた状態になる）
    3. `select` の行に `id="month"` があることを確かめる
    4. 同じ方法で、**表示** ボタンの `id`（`show`）を確かめる
    5. **2026年10月** を選んで **表示** をクリックし、月のページを開く
    6. 件数の文字・表・「次へ」のリンクを右クリックして **検証** を選び、それぞれの `id`（`summary`、`sales`、`next`）を確かめる
    7. 「次へ」を3回クリックして4ページ目まで進み、「次へ」を **検証** して、`id` の付かない `span` になっていることを確かめる

### 1.3 セレクター：要素を探すための住所（9:35-9:55）

UiPath では、要素を探すための指定を **セレクター** と呼びます。セレクターは、ウィンドウから目的の要素までを順にたどる「住所」のようなもので、XML に似た形で書かれます。

```xml
<html app='chrome.exe' title='サンプル商事 売上明細照会' />
<webctrl id='month' tag='SELECT' />
```

- 1行目：どのウィンドウ（どのブラウザーの、どのページ）か。`title` はページのタイトル
- 2行目：ページの中のどの要素か。`webctrl` は Web の要素を表し、`id` と `tag`（タグの種類）で特定している

1行目の `app` の値は、Windows と Mac、ブラウザーの種類で変わります。Studio Web で要素を指定（**Indicate target**）すると自動で作られるので、自分で書く必要はありません。自分で直すのは、主に2行目の属性です。

#### よいセレクター・悪いセレクター

ページを作り直したり、データが変わったりしても同じ要素を指し続けるのが、よいセレクターです。

| セレクターの手がかり | よい／悪い | 理由 |
|---|---|---|
| `id='sales'` | よい | 開発者が付けた名前で、ふつうは変わらない |
| `tag='TABLE' idx='1'`（ページで1つ目の表） | 注意 | 表が1つ増えると、別の表を指してしまう |
| `aaname='2026年10月：全156件（1/4ページ）'`（表示されている文字） | 悪い | 月やページが変わると文字が変わり、見つからなくなる |
| `title='売上明細 2026年10月'`（ページのタイトル） | 悪い | 別の月を開くとタイトルが変わる。`title='売上明細 *'` のように `*`（何文字でもよい）を使えば使える |

`*`（ワイルドカード）は「ここは何文字でもよい」、`?` は「ここは1文字なら何でもよい」という意味です。月によって変わる部分は `*` にします。

#### Studio Web の要素の指定方法

最近の UiPath の UI 操作のアクティビティは、1つの要素を **いくつかの方法を組み合わせて** 探します（**Targeting methods**）。

| 方法 | 内容 | 向いている場面 |
|---|---|---|
| **Strict selector**（厳密なセレクター） | 属性が完全に一致する要素を探す | id がある要素。この回の練習用ページはすべてこれで探せる |
| **Fuzzy selector**（あいまいなセレクター） | 属性が「だいたい一致」する要素を探す | 属性の一部が変わることがある画面 |
| **Image**（画像） | 見た目の画像で探す | 公式のドキュメントでは Windows のプロジェクトだけで使える（Studio Web のプロジェクトでは使えない） |
| **Anchor**（アンカー） | 近くにある、見つけやすい要素（ラベルなど）を目印にする | 同じ種類の要素が並んでいて、セレクターだけでは区別しにくいとき |

アンカーは「『対象月』という文字の右にあるドロップダウン」のように、**目印との位置関係** で要素を特定するしくみです。入力欄がたくさん並ぶ画面で役に立ちます。この回の練習用ページは要素に id が付いているので、アンカーがなくても特定できます。

各方法の細かい設定は、公式の [Selectors](https://docs.uipath.com/activities/other/latest/ui-automation/selectors) のページで確認してください。

### 1.4 待ち合わせ：表示されるのを待つ（9:55-10:15）

Web の画面は、ボタンを押してから次のページが表示されるまでに時間がかかります。ロボットは人より速いので、**表示される前に次の操作をして失敗する** ことがよくあります。

```mermaid
sequenceDiagram
  participant R as ロボット
  participant B as ブラウザー
  R->>B: 「表示」をクリック
  Note over B: 次のページを読み込み中
  R->>B: 表を抽出（待ち合わせなし）
  B-->>R: 表がまだない → 失敗、または前のページの表を読んでしまう
  Note over B: 読み込みが終わる
```

UiPath の UI 操作のアクティビティには、待ち合わせの仕組みが入っています。

| 仕組み | 内容 |
|---|---|
| **Timeout**（タイムアウト） | 要素が見つかるまで待つ最大の時間。過ぎると例外（エラー）になる。Extract Table Data の既定は30秒 |
| **Wait for page load** | 操作の前に、ページの読み込みを待つかどうか（**None**／**Interactive**／**Complete**） |
| **Delay before / Delay after** | 操作の前後に入れる、決まった長さの待ち |
| **Check App State** | 「要素が表示されたか」を確かめ、表示された場合とされなかった場合で処理を分ける |

**Check App State** は、この回で何度も使う大事なアクティビティです。

- **Wait for** に **Element to appear**（要素が表示されるのを待つ）を選ぶ
- **Timeout (seconds)** の時間まで待つ（公式のドキュメントでは既定は5秒）
- 表示されたら **Target appears** の中の処理、表示されなかったら **Target does not appear** の中の処理を行う

「次へ」のリンクがあるかどうかを確かめるのにも使います。最後のページには `id='next'` の要素がないので、**Target does not appear** のほうに進みます。

!!! warning "Delay（決まった時間の待ち）に頼らない"
    「とりあえず5秒待つ」は、遅い日には足りず、速い日には時間の無駄になります。まず「この要素が表示されるまで待つ」で作り、決まった時間の待ちは最後の手段にします。

### 1.5 ログインがある画面の場合（10:15-10:30）

練習用ページにはログインがありませんが、実務で操作する画面の多くはログインが必要です。ログインの自動化は、次の流れになります。

```mermaid
flowchart TD
  A["ログイン画面を開く"] --> B["利用者 ID を入力<br>（Type Into）"]
  B --> C["パスワードを入力<br>（パスワード用の安全な入力）"]
  C --> D["ログインボタンをクリック"]
  D --> E{"ログイン後の画面の要素が<br>表示されたか<br>（Check App State）"}
  E -- "表示された" --> F["次の処理へ"]
  E -- "表示されない" --> G["エラーのメッセージを読み取り、<br>例外にして止める"]
```

ここで大事なのは、次の2点です。

- **パスワードをワークフローに直接書かない**。どこに置くかは #8 で学びます
- **ログインできたことを、画面の要素で確かめる**。クリックしただけでは、パスワードの間違いや画面の変更に気づけません

---

## 【10:30-12:00】 セクション2: 練習用ページから表を取得する

### 2.1 作るワークフローの全体（10:30-10:40）

#5 で書いた自動化設計書（記入例）の手順を、UiPath のワークフローにします。出力のファイル名も設計書に合わせて `売上明細_YYYY-MM.csv` にします。次の流れのワークフローを作ります。

```mermaid
flowchart TD
  A["入口のページを開く"] --> B["対象月を選ぶ<br>（Select Item）"]
  B --> C["「表示」をクリック<br>（Click）"]
  C --> D{"表が表示されたか<br>（Check App State）"}
  D -- "されない" --> X["例外にして止める"]
  D -- "された" --> E["件数の文字を取得<br>（Get Text）"]
  E --> F["表を抽出<br>（Extract Table Data）"]
  F --> G["全体の表に追加<br>（Merge Data Table）"]
  G --> H{"「次へ」があるか<br>（Check App State）"}
  H -- "ある" --> I["「次へ」をクリック"] --> F
  H -- "ない" --> J["件数を確かめて<br>CSV に保存（Write CSV）"]
```

使うアクティビティは次のとおりです。名前は Studio Web の英語の表示です（Studio Web でアクティビティを追加するときに、この名前で検索します）。

| アクティビティ | 役割 |
|---|---|
| **Use Application/Browser** | 操作するブラウザー（ページ）を決める入れ物。中に置いた UI 操作のアクティビティは、このブラウザーに対して動く |
| **Select Item** | ドロップダウンから選ぶ |
| **Click** | クリックする |
| **Check App State** | 要素が表示されたかで処理を分ける |
| **Get Text** | 要素の文字を取得する |
| **Extract Table Data** | 画面の表を DataTable（表のデータ）として取り出す |
| **Merge Data Table** | 表を別の表の後ろに追加する |
| **While** | 条件が成り立つ間、繰り返す（#6 で学習） |
| **Create Folder** / **Write CSV** | フォルダーを作る／DataTable を CSV ファイルに書き出す |

### 2.2 変数と、この回で使う式の書き方（10:40-10:55）

Studio Web の式は **VB（Visual Basic）** で書きます（#6 と同じ）。この回で使う書き方をまとめます。

| 書き方 | 意味 | 例 |
|---|---|---|
| `"文字"` | 文字列 | `"2026-10"` |
| `&` | 文字列をつなぐ | `baseUrl & "index.html"` |
| `CInt(…)` / `CLng(…)` | 整数に変換する（`CLng` は大きな数まで扱える） | `CLng("6300")` → `6300` |
| `.ToString` | 文字列に変換する | `pageNo.ToString` |
| `New DataTable()` | 空の DataTable を作る | |
| `dt.Rows.Count` | DataTable の行数 | |
| `System.IO.Path.Combine(a, b)` | フォルダー名とファイル名をつなぐ（Windows と Mac の区切りの違いを吸収する） | |

このワークフローで使う変数を、Studio Web の **Data Manager**（変数・引数を管理する画面。#6 で使ったもの）で作ります。

| 変数名 | 型 | 初期値 | 用途 |
|---|---|---|---|
| `baseUrl` | String | `"https://techxdevhub.github.io/automation-lessons/practice/sales/"` | 練習用ページの場所 |
| `in_TargetMonth`（引数・In） | String | `"2026-10"` | 外から受け取る対象月。空なら前月にする |
| `targetMonth` | String | （なし） | 取得する月（内部の値の形） |
| `monthLabel` | String | （なし） | ドロップダウンに表示される文字（`2026年10月`） |
| `outputFolder` | String | 下の注を参照 | CSV を保存するフォルダー |
| `summaryText` | String | （なし） | 件数の文字 |
| `dtPage` | DataTable | （なし） | 1ページ分の表 |
| `dtAll` | DataTable | （なし） | 全ページ分の表 |
| `hasNext` | Boolean | `True` | 「次へ」があるか |
| `pageNo` | Int32 | `0` | 何ページ目を読んでいるか |

`outputFolder` の初期値は、自分のパソコンのフォルダーにします（ユーザー名の部分は、ここに自分の値を入れる）。

```vb
' Mac の例
"/Users/ここに自分のユーザー名/Documents/uipath_sales"
' Windows の例
"C:\Users\ここに自分のユーザー名\Documents\uipath_sales"
```

変数の名前は #6 と同じく、引数は `in_` で始め、変数はキャメルケース（2語目から大文字）にします。

`targetMonth` は、#5 の設計書の「対象月は、指定がなければ実行日の前月」に合わせて、引数 `in_TargetMonth` から決めます。#6 で学んだ前月の求め方を使います。

```vb
If(String.IsNullOrEmpty(in_TargetMonth), Today.AddMonths(-1).ToString("yyyy-MM"), in_TargetMonth)
```

`If(条件, 成り立つときの値, 成り立たないときの値)` は、条件で値を選ぶ式です。練習用ページのデータは2026年10月までなので、ハンズオンでは `in_TargetMonth` の既定値を `"2026-10"` にしておきます（空にすると、実行した日の前月になり、まだページがない月を指定することになります。そのときの動きは #8 で扱います）。

`monthLabel` は、`targetMonth` から作ります。`2026-10` を日付として読み、`yyyy年M月` の形の文字にします（`M` は1桁の月を `01` ではなく `1` と書く指定）。

```vb
Date.ParseExact(targetMonth, "yyyy-MM", System.Globalization.CultureInfo.InvariantCulture).ToString("yyyy年M月")
```

`targetMonth` が `"2026-10"` なら `"2026年10月"`、`"2025-01"` なら `"2025年1月"` になります。

### 2.3 ハンズオン：月を選んで表を表示する（10:55-11:20）

!!! handson "ハンズオン：月を選んで、表が表示されたことを確かめる"
    1. Studio Web で新しい RPA のプロジェクト（**RPA Workflow**）を作り、名前を `L07_SalesCollector` にする
    2. 2.2 の表のとおりに変数を作る
    3. Chrome で [練習用ページ](https://techxdevhub.github.io/automation-lessons/practice/sales/index.html) を開いておく（Studio Web と同じ Chrome で開く）
    4. **Assign** を2つ置き、`targetMonth` に 2.2 の `If(String.IsNullOrEmpty(…), …)` の式、`monthLabel` に `Date.ParseExact(…)` の式を入れる（#6 のとおり、Multiple Assign はクロスプラットフォームでは使えないので、Assign を1つずつ置く）
    5. **Assign** を2つ置き、`dtAll` に `New DataTable()`、`pageNo` に `0` を入れる
    6. **Use Application/Browser** を置き、**Work in scope** のドロップダウンで、手順3で開いた練習用ページのタブを選ぶ
    7. **Use Application/Browser** の中に **Select Item** を置き、**Indicate target** で **対象月** のドロップダウンを指定する。**Item to select** には、式で `monthLabel` を指定する（一覧から選ぶと、その月に固定されてしまう）
    8. その下に **Click** を置き、**表示** ボタンを指定する
    9. その下に **Check App State** を置き、**Wait for** を **Element to appear** にする。まず手動で2026年10月の表を開き、表を指定したら、入口のページに戻しておく。**Timeout (seconds)** は `10` にする
    10. **Target appears** に **Log Message** を置き、メッセージを `"表が表示された：" & targetMonth` にする
    11. **Target does not appear** に **Throw** を置き、例外を `New Exception("売上明細の表が表示されない：" & targetMonth)` にする
    12. **Check App State** の下（ブロックの外）に **Get Text** を置き、件数の文字（`id='summary'`）を指定し、出力を `summaryText` にする
    13. **Log Message** を置き、`summaryText` を出す
    14. デバッグのボタンの横の▼で **On local machine** を選んで実行する（#6 と同じ）。ブラウザーで月が選ばれ、表が表示され、出力に `2026年10月：全156件（1/4ページ）` が出れば成功

Studio Web でアクティビティを追加する方法と、実行・デバッグのボタンの場所は #6 と同じです。画面の最新の配置は [公式：Studio Web での UI の自動化](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/using-ui-automation) で確認してください。

!!! tip "指定した要素のセレクターを確かめる"
    要素を指定したあと、アクティビティのプロパティの **Target** を開くと、**Strict selector** に作られたセレクターが表示されます。`id='month'`、`id='show'`、`id='sales'` が入っているかを見てください。入っていなければ、別の要素（たとえば表の中のセル）を指定している可能性があります。

### 2.4 ハンズオン：表を全ページ抽出する（11:20-11:50）

続けて、表の抽出と「次へ」の繰り返しを作ります。完成したワークフローの構造は次のとおりです（行頭の記号は入れ子の深さを表す。`[ ]` の中はプロパティの値）。

```text
Main
├─ Assign  targetMonth = If(String.IsNullOrEmpty(in_TargetMonth), Today.AddMonths(-1).ToString("yyyy-MM"), in_TargetMonth)
├─ Assign  monthLabel = Date.ParseExact(targetMonth, "yyyy-MM", System.Globalization.CultureInfo.InvariantCulture).ToString("yyyy年M月")
├─ Assign  dtAll = New DataTable()
├─ Assign  pageNo = 0
├─ Assign  hasNext = True
├─ Use Application/Browser  [Work in scope: 練習用ページのタブ]
│   ├─ Select Item  [対象月 id='month'] [Item to select: monthLabel]
│   ├─ Click  [表示 id='show']
│   ├─ Check App State  [表 id='sales'] [Element to appear] [Timeout: 10]
│   │   ├─ Target appears:          Log Message  "表が表示された：" & targetMonth
│   │   └─ Target does not appear:  Throw  New Exception("売上明細の表が表示されない：" & targetMonth)
│   ├─ Get Text  [件数 id='summary'] → summaryText
│   └─ While  [条件: hasNext]
│       ├─ Assign  pageNo = pageNo + 1
│       ├─ Extract Table Data  [表 id='sales'] [Limit extraction to: No Limit] → dtPage
│       ├─ Merge Data Table  [Source: dtPage] [Destination: dtAll] [Missing Schema Action: Add]
│       ├─ Log Message  pageNo.ToString & "ページ目：" & dtPage.Rows.Count.ToString & "行（累計 " & dtAll.Rows.Count.ToString & "行）"
│       └─ Check App State  [次へ id='next'] [Element to appear] [Timeout: 3]
│           ├─ Target appears:          Click  [次へ id='next'] [Wait for page load: Complete]
│           └─ Target does not appear:  Assign  hasNext = False
├─ Create Folder  outputFolder
└─ Write CSV  [Write from: dtAll] [Write to: System.IO.Path.Combine(outputFolder, "売上明細_" & targetMonth & ".csv")] [Include headers: オン]
```

!!! handson "ハンズオン：表の抽出と「次へ」の繰り返し"
    1. **Assign** を1つ追加し、`hasNext` に `True` を入れる（2.3 の Assign の並びに足す）
    2. **Get Text** の下に **While** を置き、条件を `hasNext` にする
    3. **While** の中に **Assign** を置き、`pageNo` に `pageNo + 1` を入れる
    4. **Extract Table Data** を置き、**Indicate target on screen** から表の抽出のウィザード（**Table Extraction**）を開く。ブラウザーで売上明細の表を指定し、9列すべてが取り出されることをプレビューで確かめる
    5. **Extract Table Data** のプロパティで、**Limit extraction to** を **No Limit** にする（または **Number of items** を `0` にする）。出力の **Destination data table** を `dtPage` にする
    6. **Merge Data Table** を置き、**Source Data Table** を `dtPage`、**Destination Data Table** を `dtAll` にする
    7. **Log Message** を置き、上の構造のメッセージを入れる
    8. **Check App State** を置き、ブラウザーで2026年10月の1ページ目を開いた状態で「次へ」のリンクを指定する。**Timeout (seconds)** を `3` にする
    9. **Target appears** に **Click** を置き、「次へ」を指定する。プロパティの **Wait for page load** を **Complete** にする
    10. **Target does not appear** に **Assign** を置き、`hasNext` に `False` を入れる
    11. **Use Application/Browser** の外（下）に **Create Folder** を置き、フォルダーに `outputFolder` を指定する
    12. **Write CSV** を置き、書き出すデータを `dtAll`、ファイルを `System.IO.Path.Combine(outputFolder, "売上明細_" & targetMonth & ".csv")` にし、見出しを含める設定をオンにする
    13. ブラウザーを入口のページに戻してから実行する。出力に「1ページ目：50行」から「4ページ目：6行（累計 156行）」まで出て、`売上明細_2026-10.csv` ができれば成功

!!! warning "表の抽出の上限に注意"
    公式のドキュメントでは、Studio Web（クロスプラットフォーム）の **Extract Table Data** は、**Limit extraction to** の既定が **Max Rows**（行数の上限あり）になっています。上限のままだと、行が多いページで途中までしか取り出されません。**No Limit** にするか、**Number of items** を `0`（すべて）にします。

!!! note "Extract Table Data だけでページを進める方法もある"
    表の抽出のウィザードでは、「次のページ」のボタンやリンクを指定して、アクティビティだけで全ページを取り出すこともできます（プロパティの **Delay between pages** で、ページを読み込む待ち時間を決める）。この回では、ページを進める仕組みを理解するために、While と Check App State で自分で繰り返しを作っています。実務では、画面に合わせてどちらかを選びます。最後のページでもリンクが押せる状態のまま残る画面では、ウィザードの方法では止まらなくなることがあるので、自分で終わりの条件を作るほうが確実です。

### 2.5 結果を確かめる（11:50-12:00）

作った CSV を確かめます。CSV はテキストエディタ（Mac はテキストエディット、Windows はメモ帳）で開くと、そのままの中身を見られます。

| 確認すること | 期待する結果（2026年10月） |
|---|---|
| 行数（見出しを除く） | 156行 |
| 1行目の見出し | 受注番号,行番号,受注日,顧客コード,顧客名,商品コード,商品名,数量,金額 |
| 最初の行 | SO202600464,1,2026-10-01,C025,わかばストア,P004,シャープペンシル 0.5mm,18,6300 |
| 出力のログ | 1〜3ページ目が50行、4ページ目が6行 |
| 受注番号の種類 | 57件（1件の受注に、明細の行が1〜5行ある） |

!!! warning "Excel で開くと文字化けする場合"
    UTF-8 の CSV を Excel で直接開くと、日本語が文字化けすることがあります。中身を確かめるときはテキストエディタで開くか、Excel の **データ** タブから文字コードを指定して取り込みます。**Write CSV** には文字コードを指定するプロパティ（**Encoding**）もあります。

---

## 【13:00-14:30】 セクション3: DataTable の操作

### 3.1 DataTable とは（13:00-13:15）

**DataTable** は、行と列でできた表のデータです。Excel のシート1枚のようなものを、変数として持てます。

| 用語 | 意味 | 式の例 |
|---|---|---|
| 列（Column） | 名前と型を持つ。例：`金額` | `dt.Columns.Count`（列の数） |
| 行（Row） | 1件分のデータ。**DataRow** という型 | `dt.Rows.Count`（行の数） |
| セルの値 | 行と列の名前で取り出す | `row("金額")` |
| 何行目かで取り出す | 0から数える | `dt.Rows(0)("受注番号")`（1行目の受注番号） |

```mermaid
flowchart LR
  subgraph T["DataTable：dtAll"]
    direction TB
    H["列：受注番号 / 行番号 / 受注日 / … / 数量 / 金額"]
    R0["Rows(0)：SO202600464 / 1 / 2026-10-01 / … / 18 / 6300"]
    R1["Rows(1)：SO202600464 / 2 / 2026-10-01 / … / 3 / 6600"]
    R2["…（全156行）"]
  end
```

**大事な注意**：画面から抽出した値や、CSV から読み込んだ値は、ふつう **文字列（String）** として入っています。`金額` の列の `6300` も、数ではなく「6300という文字」です。計算や並べ替えの前に、数に変換する必要があります。

```vb
' セルの値を数にする（row は DataRow）
CLng(row("金額").ToString)
```

### 3.2 ハンズオン：CSV を読み込んで確かめる（13:15-13:30）

セクション2で作った CSV を読み込みます。画面の操作と、データの処理を **別のワークフローに分ける** と、データの処理を何度も試すときに、毎回ブラウザーを動かさずにすみます。

!!! handson "ハンズオン：CSV を読み込む"
    1. プロジェクトに新しいワークフローを追加し、名前を `ProcessSales` にする
    2. 変数 `outputFolder`（String、セクション2と同じ値）、`targetMonth`（String、`"2026-10"`）、`dtSales`（DataTable）を作る
    3. **Read CSV** を置き、ファイルを `System.IO.Path.Combine(outputFolder, "売上明細_" & targetMonth & ".csv")` にし、出力を `dtSales` にする。**Has headers**（1行目が見出し）がオンになっていることを確かめる
    4. **Log Message** を置き、`"読み込んだ行数：" & dtSales.Rows.Count.ToString & "、列数：" & dtSales.Columns.Count.ToString` を出す
    5. もう1つ **Log Message** を置き、`"1行目：" & dtSales.Rows(0)("受注番号").ToString & " " & dtSales.Rows(0)("顧客名").ToString & " " & dtSales.Rows(0)("金額").ToString` を出す
    6. `ProcessSales` を実行する（ワークフローを右クリックして実行する方法は #6 で学習）。`読み込んだ行数：156、列数：9` と `1行目：SO202600464 わかばストア 6300` が出れば成功

!!! tip "DataTable の中身を一度に見る"
    **Output Data Table** を使うと、DataTable を1つの文字列にできます。それを **Log Message** で出すと、全体を見られます。行が多いと読みにくいので、少ない行の表で使います。

### 3.3 絞り込み：Filter Data Table（13:30-13:45）

**Filter Data Table** は、条件に合う行だけを残す（または消す）アクティビティです。

!!! handson "ハンズオン：1つの顧客の行だけにする"
    1. 変数 `dtCustomer`（DataTable）を作る
    2. `ProcessSales` に **Filter Data Table** を置き、**DataTable** を `dtSales` にする
    3. **Filter conditions** で、列 `顧客コード` が `"C036"` と等しい、という条件を作る
    4. 詳細のオプションの **Action** が「残す（Keep）」になっていることを確かめ、**Filtered data table** を `dtCustomer` にする
    5. **Log Message** で `"C036 の行数：" & dtCustomer.Rows.Count.ToString` を出す
    6. 実行して `C036 の行数：19` が出れば成功

!!! warning "数の大きさで絞り込むときの注意"
    `金額` は文字列なので、「`金額` が 50000 以上」という条件は、数の大きさではなく **文字の並び順** で比べられることがあります。数で比べたいときは、3.5 のように数の列を作ってから絞り込むか、3.4 のように1行ずつ数に変換して判定します。

### 3.4 1行ずつ処理する：For Each Row in Data Table（13:45-14:05）

**For Each Row in Data Table** は、DataTable の行を1行ずつ取り出して、同じ処理を繰り返します。取り出した行は、既定では `CurrentRow` という名前で使えます。

合計金額と、金額が50,000円以上の行の数を数えます。

| 変数名 | 型 | 初期値 |
|---|---|---|
| `totalAmount` | Int64 | `0` |
| `bigCount` | Int32 | `0` |
| `amount` | Int64 | `0` |

```text
ProcessSales（続き）
├─ For Each Row in Data Table  [dtSales]（行は CurrentRow）
│   ├─ Assign  amount = CLng(CurrentRow("金額").ToString)
│   ├─ Assign  totalAmount = totalAmount + amount
│   └─ If  [条件: amount >= 50000]
│       └─ Then:  Assign  bigCount = bigCount + 1
└─ Log Message  "合計金額：" & totalAmount.ToString("#,##0") & " 円、50,000円以上の行：" & bigCount.ToString & " 行"
```

!!! handson "ハンズオン：合計と件数を数える"
    1. 上の表の変数を作る（Int64 は大きな整数の型。金額の合計は大きくなるので、Int32 ではなく Int64 にする）
    2. 上の構造のとおりにアクティビティを置く
    3. 実行して `合計金額：2,228,650 円、50,000円以上の行：3 行` が出れば成功

`ToString("#,##0")` は、数を3桁ごとのカンマ区切りの文字にする書き方です。

### 3.5 並べ替え：Sort Data Table と「文字列の並び順」（14:05-14:20）

**Sort Data Table** は、指定した列で表を並べ替えます。ここで、文字列のまま並べ替えるとどうなるかを確かめます。

!!! handson "ハンズオン：金額の大きい順に並べる（失敗する例と直し方）"
    1. 変数 `dtSorted`（DataTable）を作る
    2. **Sort Data Table** を置き、**DataTable** を `dtSales`、**Column** を `"金額"`、**Order** を **Descending**（大きい順）、**Sorted Data Table** を `dtSorted` にする
    3. **Log Message** で `dtSorted.Rows(0)("受注番号").ToString & " " & dtSorted.Rows(0)("金額").ToString` を出す
    4. 実行する。結果は `SO202600489 9880` のように、最大の金額（72,000円）ではない行が出る

文字列の並べ替えは、**左の文字から1文字ずつ** 比べます。`"9880"` と `"72000"` では、1文字目の `9` と `7` を比べて `"9880"` のほうが大きいと判断されます。数として並べるには、数の型の列を作ります。

```text
ProcessSales（続き）
├─ Add Data Column  [DataTable: dtSales] [列名: "金額_数値"] [型: Int64]
├─ For Each Row in Data Table  [dtSales]
│   └─ Assign  CurrentRow("金額_数値") = CLng(CurrentRow("金額").ToString)
├─ Sort Data Table  [dtSales] [Column: "金額_数値"] [Descending] → dtSorted
└─ For Each Row in Data Table  [dtSorted] （先頭の5行だけ出すため、If で数える）
    ├─ Assign  rank = rank + 1
    └─ If  [条件: rank <= 5]
        └─ Then:  Log Message  rank.ToString & "位：" & CurrentRow("受注番号").ToString & "-" & CurrentRow("行番号").ToString & " " & CurrentRow("顧客名").ToString & " " & CurrentRow("商品名").ToString & " " & CLng(CurrentRow("金額_数値")).ToString("#,##0")
```

!!! handson "ハンズオン：数の列を作って並べ直す"
    1. 変数 `rank`（Int32、初期値 `0`）を作る
    2. 上の構造のとおりに、**Add Data Column**、**For Each Row in Data Table**、**Sort Data Table**、もう1つの **For Each Row in Data Table** を置く（**Add Data Column** の型の指定のしかたは、プロパティの画面で確認する）
    3. 実行して、次の5行が出れば成功

| 順位 | 受注番号-行番号 | 顧客名 | 商品名 | 金額 |
|---|---|---|---|---|
| 1 | SO202600511-3 | たちばな企画 | 収納キャビネット | 72,000 |
| 2 | SO202600485-1 | ふたばストア | トナーカートリッジ 黒 | 68,600 |
| 3 | SO202600501-1 | さくら坂スクール | トナーカートリッジ 黒 | 68,600 |
| 4 | SO202600495-1 | さくら坂ストア | トナーカートリッジ 黒 | 49,000 |
| 5 | SO202600491-2 | なでしこ文具店 | インクカートリッジ 4色 | 48,600 |

2位と3位は同じ金額です。同じ値の行の順番は、並べ替えの方法によって入れ替わることがあります。

!!! tip "数の列があれば、集計の式も使える"
    数の型の列を作ると、DataTable の `Compute` で合計を1行で求められます。たとえば `dtSales.Compute("SUM(金額_数値)", "顧客コード = 'C036'")` は、顧客 C036 の金額の合計（279950）を返します（結果は Object 型なので、使うときは `CLng(…)` で数にします）。

### 3.6 顧客ごとの集計と書き出し（14:20-14:30）

顧客ごとの合計金額を、新しい DataTable に作って CSV に書き出します。Studio Web（クロスプラットフォーム）のプロジェクトでは、表をその場で組み立てる **Build Data Table** が使えない（公式の [互換性の一覧](https://docs.uipath.com/activities/other/latest/workflow/system-project-compatibility)）ので、`New DataTable()` と **Add Data Column**・**Add Data Row** で作ります。

```text
ProcessSales（続き）
├─ Assign  dtByCustomer = New DataTable()
├─ Add Data Column  [dtByCustomer] [列名: "顧客コード"] [型: String]
├─ Add Data Column  [dtByCustomer] [列名: "顧客名"] [型: String]
├─ Add Data Column  [dtByCustomer] [列名: "合計金額"] [型: Int64]
├─ Sort Data Table  [dtSales] [Column: "顧客コード"] [Ascending] → dtSales
├─ For Each Row in Data Table  [dtSales]
│   ├─ Assign  code = CurrentRow("顧客コード").ToString
│   └─ If  [条件: dtByCustomer.Select("顧客コード = '" & code & "'").Length = 0]
│       └─ Then:  Add Data Row  [dtByCustomer] [Array Row: {code, CurrentRow("顧客名").ToString, CLng(dtSales.Compute("SUM(金額_数値)", "顧客コード = '" & code & "'"))}]
├─ Sort Data Table  [dtByCustomer] [Column: "合計金額"] [Descending] → dtByCustomer
└─ Write CSV  [dtByCustomer] [System.IO.Path.Combine(outputFolder, "売上集計_顧客別_" & targetMonth & ".csv")] [Include headers: オン]
```

- `dtByCustomer.Select("顧客コード = 'C036'")` は、条件に合う行の配列を返します。`.Length = 0` なら、まだその顧客の行を作っていないということです
- `{a, b, c}` は、値を並べた配列の書き方です。**Add Data Row** の **Array Row** に渡すと、列の順に入ります

!!! note "#5 の設計書では、集計は Excel のファイル"
    #5 の設計書の記入例では、集計を `売上集計_YYYY-MM.xlsx`（シート「顧客別」「分類別」）に出力するとしていました。この回は、どのパソコンでも中身を確かめやすい CSV（`売上集計_顧客別_YYYY-MM.csv`、`売上集計_分類別_YYYY-MM.csv`）で書き出します。Studio Web で Excel のファイルに書き出すアクティビティと、その条件は、公式のドキュメントで確認してください。

2026年10月の結果は21社で、上位5社は次のとおりです。

| 顧客コード | 顧客名 | 合計金額 |
|---|---|---|
| C036 | さくら坂ストア | 279,950 |
| C011 | さくら坂スクール | 210,060 |
| C040 | ふたばストア | 179,660 |
| C024 | なでしこ文具店 | 146,900 |
| C013 | たちばな企画 | 133,300 |

---

## 【14:30-16:00】 セクション4: 突き合わせと、画面の変更への対応

### 4.1 なぜ突き合わせるのか（14:30-14:40）

ロボットが取得したデータは、**正しく取れたことを確かめてから** 使います。取得の失敗は、エラーで止まるとは限りません。

| 起きること | エラーで止まるか | 気づく方法 |
|---|---|---|
| 表が見つからない | 止まる | 例外のメッセージ |
| 1ページ目しか取れなかった（「次へ」を見つけられなかった） | **止まらない** | 画面の件数（`全156件`）と行数を比べる |
| 前のページの表をもう一度読んだ（待ち合わせの不足） | **止まらない** | 件数の比較、受注番号＋行番号の重複の確認 |
| 列がずれた（表の列が増えた） | **止まらない** | 値の形（コードの形・数か）を確かめる、別のデータと比べる |

この回では、次の2つの突き合わせを作ります。#5 の設計書の例外 **E5**（取得した行数が画面の件数と合わない）と **E6**（商品マスタにない商品コードがある）を確かめる処理です。

1. **件数の突き合わせ**：画面の `全156件` と、取得した行数
2. **マスタとの突き合わせ**：商品のマスタ（products.csv）の単価で、`数量 × 単価 = 金額` になっているか。あわせて、商品の分類ごとの合計を出す

### 4.2 ハンズオン：件数を突き合わせる（14:40-14:55）

件数の文字 `2026年10月：全156件（1/4ページ）` から、`156` を取り出します。文字の中から決まった形の部分を取り出すには、**正規表現**（文字の形を表す書き方）を使います。

```vb
CInt(System.Text.RegularExpressions.Regex.Match(summaryText, "全(\d+)件").Groups(1).Value)
```

| 部分 | 意味 |
|---|---|
| `全` と `件` | その文字そのもの |
| `\d+` | 数字（`\d`）が1文字以上（`+`）続く |
| `( )` | ここを取り出す（1つ目の組 → `Groups(1)`） |

!!! handson "ハンズオン：L07_SalesCollector に件数の確認を加える"
    1. `L07_SalesCollector` の Main に変数 `expectedCount`（Int32）を作る
    2. **Get Text** の下に **Assign** を置き、`expectedCount` に上の式を入れる
    3. **Write CSV** の前に **If** を置き、条件を `dtAll.Rows.Count <> expectedCount` にする
    4. **Then** に **Throw** を置き、例外を `New Exception("件数が合わない：画面 " & expectedCount.ToString & " 件、取得 " & dtAll.Rows.Count.ToString & " 件")` にする
    5. 実行して、これまでどおり CSV ができることを確かめる
    6. 確認のため、「次へ」を確かめる **Check App State** のセレクターの `id='next'` を、一時的に `id='next-link'` に書き換えて実行する。「次へ」を見つけられずに1ページ目（50行）で終わり、件数の例外（`画面 156 件、取得 50 件`）で止まることを確かめる（確かめたら `id='next'` に戻す）

!!! note "`<>` は「等しくない」"
    VB では、「等しい」は `=`、「等しくない」は `<>` と書きます。

### 4.3 ハンズオン：商品のマスタと突き合わせる（14:55-15:30）

[products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv) をダウンロードし、`outputFolder` のフォルダーに置きます。列は `product_code, product_name, category, unit_price` です。

**Join Data Tables** で、売上明細の `商品コード` と商品のマスタの `product_code` が等しい行を結合します。

```mermaid
flowchart LR
  A["dtSales<br>（売上明細 156行）<br>商品コード・数量・金額"] --> J["Join Data Tables<br>Left<br>商品コード = product_code"]
  B["dtProducts<br>（商品 30行）<br>product_code・category・unit_price"] --> J
  J --> C["dtJoined<br>（156行）<br>明細＋分類＋単価"]
  C --> D["1行ずつ<br>数量 × 単価 = 金額 か"]
  C --> E["分類ごとの合計"]
```

| Join の種類 | 残る行 |
|---|---|
| **Inner** | 両方の表で一致した行だけ |
| **Left** | 1つ目の表の行はすべて残す。一致しなければ2つ目の表の列は空 |
| **Full** | 両方の表の行をすべて残す |

ここでは **Left** にすると、マスタにない商品コードが明細にあった場合に、分類が空の行として見つけられます。**Inner** にすると、その行は消えて見落とします。突き合わせでは **Left** を使います。

```text
CheckSales（新しいワークフロー）
├─ Read CSV  売上明細_2026-10.csv → dtSales
├─ Read CSV  products.csv → dtProducts
├─ Join Data Tables  [Data Table 1: dtSales] [Data Table 2: dtProducts] [JoinType: Left] [Join Rules: 商品コード = product_code] → dtJoined
├─ Assign  mismatchCount = 0
├─ Assign  unknownCount = 0
├─ Assign  dtResult = New DataTable()
├─ Add Data Column  [dtResult] [列名: "分類"] [型: String]
├─ Add Data Column  [dtResult] [列名: "合計金額"] [型: Int64]
├─ For Each Row in Data Table  [dtJoined]
│   └─ If  [条件: CurrentRow("category") Is DBNull.Value]
│       ├─ Then:  Assign  unknownCount = unknownCount + 1
│       │         Log Message [Warn]  "マスタにない商品コード：" & CurrentRow("商品コード").ToString
│       └─ Else:  If  [条件: CLng(CurrentRow("数量").ToString) * CLng(CurrentRow("unit_price").ToString) <> CLng(CurrentRow("金額").ToString)]
│                 └─ Then:  Assign  mismatchCount = mismatchCount + 1
│                           Log Message  "金額が合わない：" & CurrentRow("受注番号").ToString & "-" & CurrentRow("行番号").ToString
├─ For Each  [item in {"筆記具", "紙製品", "ファイル", "事務用品", "OA用品", "家具"}]
│   └─ Add Data Row  [dtResult] [Array Row: {item, dtJoined.AsEnumerable().Where(Function(r) r("category").ToString = item).Sum(Function(r) CLng(r("金額").ToString))}]
├─ Write CSV  [dtResult] [System.IO.Path.Combine(outputFolder, "売上集計_分類別_2026-10.csv")] [Include headers: オン]
└─ Log Message  "突き合わせ：" & dtJoined.Rows.Count.ToString & " 行、マスタにない商品 " & unknownCount.ToString & " 行、金額が合わない行 " & mismatchCount.ToString & " 行"
```

`dtJoined.AsEnumerable().Where(…).Sum(…)` は、DataTable の行の中から条件に合う行を選び（`Where`）、金額を足す（`Sum`）書き方です。`Function(r) …` は「行 `r` を受け取って … を返す」という小さな関数です。

!!! note "`AsEnumerable` が使えないと言われた場合"
    `AsEnumerable` は .NET の機能で、プロジェクトの設定（読み込んでいる名前空間）によっては使えないことがあります。その場合は、3.5 と同じように数の列（`金額_数値`）を作り、`CLng(dtJoined.Compute("SUM(金額_数値)", "category = '" & item & "'"))` で合計を求めます。

!!! handson "ハンズオン：突き合わせのワークフローを作る"
    1. 新しいワークフロー `CheckSales` を作り、変数 `outputFolder`、`dtSales`、`dtProducts`、`dtJoined`、`dtResult`（DataTable）、`mismatchCount`、`unknownCount`（Int32、初期値 `0`）を作る
    2. 上の構造のとおりにアクティビティを置く。**Join Data Tables** の **Join Rules** では、1つ目の表の列 `商品コード` と、2つ目の表の列 `product_code` が等しい、という条件を作る
    3. 実行して、ログに `突き合わせ：156 行、マスタにない商品 0 行、金額が合わない行 0 行` が出ることを確かめる
    4. `売上集計_分類別_2026-10.csv` を開き、下の表と同じ値になっていることを確かめる

| 分類 | 合計金額 |
|---|---|
| 筆記具 | 315,820 |
| 紙製品 | 500,140 |
| ファイル | 140,490 |
| 事務用品 | 290,620 |
| OA用品 | 470,100 |
| 家具 | 511,480 |
| （合計） | 2,228,650 |

分類ごとの合計を足すと、3.4 の合計金額（2,228,650円）と一致します。**別の方法で計算した合計が一致するか** を見るのも、突き合わせの基本です。

!!! tip "突き合わせが動くかを、わざと間違えて確かめる"
    `products.csv` のコピーを作り、どれか1つの商品の `unit_price` を書き換えて読み込ませると、「金額が合わない」の行が出るはずです。**チェックが正しく失敗すること** を確かめておくと、チェックそのものの不具合に気づけます（確かめたら元のファイルに戻す）。

### 4.4 画面の要素の指定が変わったとき（15:30-16:00）

ロボットを長く使うと、操作する画面が変わります。よくある変更と、ロボットへの影響は次のとおりです。

| 画面の変更 | ロボットへの影響 | 直し方 |
|---|---|---|
| 要素の `id` が変わった（例：`sales` → `sales-list`） | 要素が見つからず、タイムアウトの例外で止まる | 要素を指定し直す、またはセレクターの `id` を直す |
| ページのタイトルが変わった | ウィンドウ（ページ）が見つからない | セレクターの1行目の `title` を直す。変わる部分は `*` にする |
| 表の列が増えた・順番が変わった | 止まらずに、違う列の値を読むことがある | 表の抽出のウィザードで、列を指定し直す。突き合わせで気づく |
| 読み込みが遅くなった | タイムアウトの例外、または前のページを読む | 待ち合わせ（Check App State・Wait for page load）を見直す |
| ボタンの文字が変わった（「表示」→「検索」） | 文字でセレクターを作っていると見つからない | `id` など変わりにくい属性で指定し直す |

#### 直すときの手順

```mermaid
flowchart TD
  A["エラーのメッセージを読む<br>どのアクティビティで止まったか"] --> B["ブラウザーで、その画面を開く"]
  B --> C["開発者ツールで、要素の HTML を見る<br>（id・タグ・文字）"]
  C --> D["アクティビティの Strict selector と比べる"]
  D --> E{"どこが違うか"}
  E -- "属性の値が変わった" --> F["セレクターを直す<br>または Indicate target で指定し直す"]
  E -- "要素がまだ表示されていない" --> G["待ち合わせを見直す"]
  E -- "要素そのものがない" --> H["画面の流れが変わった<br>→ 業務の担当者に確認する"]
  F --> I["直したアクティビティだけでなく、<br>同じ要素を使うすべての場所を直す"]
  G --> I
  I --> J["もう一度、全体を実行して確かめる"]
```

!!! handson "ハンズオン：id が変わった想定で、壊して直す"
    1. `L07_SalesCollector` の **Extract Table Data** を選び、プロパティの **Target** を開いて、**Strict selector** の中の `id='sales'` を `id='sales-list'` に書き換える（「画面の `id` が変わった」状態を、ロボットの側で再現する）
    2. 実行する。表の抽出で止まり、要素が見つからないという例外になることを確かめる。止まるまでの時間（タイムアウト）と、エラーのメッセージを記録する
    3. ブラウザーの開発者ツールで、表の本当の `id` が `sales` であることを確かめる
    4. セレクターを `id='sales'` に戻すか、**Indicate target on screen** から **Edit target**（またはウィザードを開き直す）で表を指定し直す
    5. もう一度実行して、156行の CSV ができることを確かめる

同じ要素（表や「次へ」）を、いくつものアクティビティで指定していることに注意してください。この回のワークフローでは、表を **Check App State** と **Extract Table Data** の2か所で指定しています。画面が変わったら、すべての場所を直す必要があります。

!!! note "要素の指定を1か所にまとめる：Object Repository"
    UiPath には、画面の要素の指定を1か所に登録して、いくつものアクティビティから使い回す **Object Repository** という仕組みがあります。要素を登録しておくと、画面が変わったときに登録を1か所直せば、使っているすべてのアクティビティに反映されます。アクティビティのメニューの **Add to Object Repository** から登録できます。くわしくは [公式：Selectors](https://docs.uipath.com/activities/other/latest/ui-automation/selectors) から関連のページをたどってください。

---

## 【16:00-18:00】 課題

### 課題1: 全月・全ページの売上明細を1つの CSV に保存する（80分）

練習用ページの **すべての月**（2025年1月〜2026年10月）の、**すべてのページ** の表を取得し、1つの CSV（`売上明細_全期間.csv`）に保存するワークフローを作ってください。

条件：

- 月の一覧は、2025年1月から2026年10月まで1か月ずつ進めて作る（月を手で22個並べない）
- 各月で、件数の突き合わせ（4.2）を行う。合わなければ例外にして止める
- 月ごとに、取得した行数をログに出す
- 最後に、全体の行数と金額の合計をログに出す

ヒント：

- 日付の型の変数を `New DateTime(2025, 1, 1)` から始め、`.AddMonths(1)` で1か月ずつ進めると、月の一覧を作らなくてもよい。`.ToString("yyyy-MM")` で `2025-01` の形にできる
- 月のページへは、入口でドロップダウンを選ぶ方法のほかに、**Go To URL** で `baseUrl & targetMonth & "/page-1.html"` を直接開く方法もある

<details markdown>
<summary>解答例</summary>

**変数**

| 変数名 | 型 | 初期値 |
|---|---|---|
| `baseUrl` | String | `"https://techxdevhub.github.io/automation-lessons/practice/sales/"` |
| `outputFolder` | String | 自分のフォルダー（2.2 と同じ） |
| `currentMonth` | DateTime | `New DateTime(2025, 1, 1)` |
| `lastMonth` | DateTime | `New DateTime(2026, 10, 1)` |
| `targetMonth` | String | （なし） |
| `summaryText` | String | （なし） |
| `expectedCount` | Int32 | `0` |
| `monthRows` | Int32 | `0` |
| `totalPages` | Int32 | `0` |
| `hasNext` | Boolean | `True` |
| `dtPage` | DataTable | （なし） |
| `dtAll` | DataTable | `New DataTable()` |

**構造**

```text
Main
├─ Use Application/Browser  [Work in scope: 練習用ページのタブ]
│   └─ While  [条件: currentMonth <= lastMonth]
│       ├─ Assign  targetMonth = currentMonth.ToString("yyyy-MM")
│       ├─ Go To URL  baseUrl & targetMonth & "/page-1.html"
│       ├─ Check App State  [表 id='sales'] [Element to appear] [Timeout: 10]
│       │   └─ Target does not appear:  Throw  New Exception("売上明細の表が表示されない：" & targetMonth)
│       ├─ Get Text  [件数 id='summary'] → summaryText
│       ├─ Assign  expectedCount = CInt(System.Text.RegularExpressions.Regex.Match(summaryText, "全(\d+)件").Groups(1).Value)
│       ├─ Assign  monthRows = 0
│       ├─ Assign  hasNext = True
│       ├─ While  [条件: hasNext]
│       │   ├─ Extract Table Data  [表 id='sales'] [Limit extraction to: No Limit] → dtPage
│       │   ├─ Merge Data Table  [Source: dtPage] [Destination: dtAll]
│       │   ├─ Assign  monthRows = monthRows + dtPage.Rows.Count
│       │   ├─ Assign  totalPages = totalPages + 1
│       │   └─ Check App State  [次へ id='next'] [Element to appear] [Timeout: 3]
│       │       ├─ Target appears:          Click  [次へ id='next'] [Wait for page load: Complete]
│       │       └─ Target does not appear:  Assign  hasNext = False
│       ├─ If  [条件: monthRows <> expectedCount]
│       │   └─ Then:  Throw  New Exception("件数が合わない：" & targetMonth & " 画面 " & expectedCount.ToString & " 件、取得 " & monthRows.ToString & " 件")
│       ├─ Log Message  targetMonth & "：" & monthRows.ToString & " 行"
│       └─ Assign  currentMonth = currentMonth.AddMonths(1)
├─ Create Folder  outputFolder
├─ Write CSV  [dtAll] [System.IO.Path.Combine(outputFolder, "売上明細_全期間.csv")] [Include headers: オン]
└─ Log Message  "全体：" & dtAll.Rows.Count.ToString & " 行、" & totalPages.ToString & " ページ、金額の合計 " & dtAll.AsEnumerable().Sum(Function(r) CLng(r("金額").ToString)).ToString("#,##0") & " 円"
```

**正しく動いたときの結果**

- 最後のログ：`全体：2685 行、62 ページ、金額の合計 42,582,940 円`
- 月ごとのログの例：`2025-01：76 行`、`2025-10：169 行`、`2026-10：156 行`
- `売上明細_全期間.csv` は見出しを含めて2,686行

| 月 | 行数 | 月 | 行数 |
|---|---|---|---|
| 2025-01 | 76 | 2025-12 | 127 |
| 2025-02 | 80 | 2026-01 | 140 |
| 2025-03 | 135 | 2026-02 | 124 |
| 2025-04 | 117 | 2026-03 | 127 |
| 2025-05 | 98 | 2026-04 | 142 |
| 2025-06 | 88 | 2026-05 | 135 |
| 2025-07 | 91 | 2026-06 | 136 |
| 2025-08 | 85 | 2026-07 | 164 |
| 2025-09 | 123 | 2026-08 | 125 |
| 2025-10 | 169 | 2026-09 | 148 |
| 2025-11 | 99 | 2026-10 | 156 |

**考え方のポイント**

- 月ごとの件数の突き合わせを、全体の最後ではなく **月ごと** に行うと、どの月で問題が起きたかがすぐわかる
- `monthRows` を月の初めに `0` に戻すのを忘れると、2か月目から件数が合わなくなる
- 22か月・62ページを処理するので、数分かかる。途中で止まったときに最初からやり直すのは時間の無駄になる。途中から再開できる作り方は、次回（#8）で学ぶ

</details>

### 課題2: 振り返り（40分）

次の3つを書いてください。

1. この回で作ったワークフロー（`L07_SalesCollector` の Main・`ProcessSales`・`CheckSales`、課題1）について、「入力」「出力」「使った主なアクティビティ」を表にまとめる
2. つまずいた点と、その原因・解決方法を、少なくとも3つ記録する（例：「表が見つからないと言われた → 原因：〜 → 解決：〜」）。エラーのメッセージは、そのまま書き写しておく
3. 練習用ページが次のように変わったとき、ワークフローのどこを直せばよいかを書く
    - 表の `id` が `sales` から `sales-table` に変わった
    - 1ページの行数が50行から100行に変わった
    - 表に「担当者」の列が増えた

<details markdown>
<summary>3. の解答例</summary>

| 変更 | 直す場所 | 理由 |
|---|---|---|
| 表の `id` が `sales-table` に変わった | 表を指定しているすべてのアクティビティ（Check App State と Extract Table Data）のセレクター | `id='sales'` の要素が見つからなくなり、タイムアウトの例外で止まる |
| 1ページの行数が100行に変わった | 直す必要はない | 「次へ」が無くなるまで繰り返す作りなので、ページの数が変わっても動く。件数の突き合わせも、画面の件数と比べているので影響を受けない |
| 表に「担当者」の列が増えた | Extract Table Data の列の指定（ウィザードで指定し直す）。CSV を使う後の処理（列の数や順番に頼っている処理） | 抽出する列を固定していると、新しい列は取り出されない。列を名前で使っていれば、後の処理は影響を受けにくい |

**考え方のポイント**：「ページの行数」や「ページの数」のように、**画面の都合で変わりうる数を、ワークフローに書き込まない** と、変更に強くなります。

</details>

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 新規の自動化 | 「社内システムの照会画面から一覧を取り出し、CSV や Excel にまとめる」は、RPA で最もよく作られる処理の1つ。月を選ぶ → 表示 → 全ページ抽出 → 保存、という流れはそのまま使える |
| 改修 | 画面の変更（`id`・列・ページの分け方）に合わせて、セレクターや抽出の列を直す。同じ要素を使うすべての場所を直す |
| テスト | 画面の件数と取得した行数、別の方法で計算した合計の突き合わせで、「止まらずに間違える」不具合を見つける |
| 運用保守 | 「急に止まった」という問い合わせで、エラーのメッセージ・開発者ツール・セレクターを比べて原因を調べる |
| データの調査 | 取得した DataTable を絞り込み・並べ替え・集計して、顧客別・分類別の数字を出す |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。

- UiPath Studio Web を用いた、Web 画面からの表データの取得（複数ページの繰り返し、件数の検証）とCSV 出力の自動化（研修）
- UiPath の DataTable 操作（Read CSV、Filter Data Table、Sort Data Table、Join Data Tables、集計）によるデータの加工と突き合わせ（研修）
- セレクター・待ち合わせ（Check App State）を用いた、画面の変更に強い UI 自動化の実装と、セレクター変更時の修正（研修）

---

## 今回のまとめ

### 学習した内容

#### UI の自動化

- ロボットは、HTML の要素の属性（`id`・タグ・文字）で画面の部品を探す
- セレクターは要素の「住所」。変わりにくい属性（`id`）で作り、変わる部分は `*` にする
- 要素の指定方法（Strict selector・Fuzzy selector・アンカー）を組み合わせて探す
- 待ち合わせ：Timeout、Wait for page load、Check App State

#### 練習用ページの操作

- Use Application/Browser の中で、Select Item・Click・Get Text・Extract Table Data を使う
- 「次へ」があるかを Check App State で確かめ、無くなるまで While で繰り返す
- Merge Data Table でページの表をつなぎ、Write CSV で保存する

#### DataTable

- 抽出・読み込みした値は文字列。計算や並べ替えの前に `CLng` などで数にする
- Filter Data Table（絞り込み）、For Each Row in Data Table（1行ずつ処理）、Sort Data Table（並べ替え）、Add Data Column・Add Data Row（表を組み立てる）、Join Data Tables（結合）

### 重要なポイント

1. **要素は変わりにくい属性で指定する** — `id` が最も確か。表示される文字やページの順番に頼らない
2. **表示されるのを待ってから操作する** — 決まった時間の待ちではなく、要素の表示を待つ
3. **終わりの条件を画面から読み取る** — ページ数や行数をワークフローに書き込まない
4. **取得したデータは突き合わせる** — 画面の件数、別の方法で計算した合計、マスタとの照合。「止まらずに間違える」ことに気づける
5. **数字の列は文字列で入っている** — 並べ替え・比較・合計の前に数に変換する

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| ブラウザーの操作がすべて失敗する | UiPath のブラウザー拡張機能が入っていない・無効になっている。Studio Web と同じブラウザーで練習用ページを開いているかも確かめる |
| 表の抽出で、一部の行しか取れない | **Limit extraction to** が **Max Rows** のまま。**No Limit** にする |
| 「次へ」をクリックしたあと、同じページの表をもう一度読んでしまう | 次のページの読み込みを待っていない。Click の **Wait for page load** を **Complete** にし、件数の突き合わせで気づけるようにする |
| 金額の大きい順に並べたのに、9,880円が1位になる | 文字列の並べ替えになっている。数の型の列を作ってから並べ替える |
| 合計を計算すると `"6300" + "6600"` のように文字がつながる | `CLng(…)` で数にしてから足す。VB の文字のつなぎは `&` を使う |
| Select Item で、いつも同じ月が選ばれる | **Item to select** を一覧から選んで固定している。変数（`monthLabel`）を式で指定する |
| ドロップダウンで `2026-10` を選べない | Select Item は画面に表示される文字（`2026年10月`）で選ぶ。内部の値（`value`）ではない |
| Excel で CSV を開くと文字化けする | 文字コードの違い。テキストエディタで開くか、Excel のデータの取り込みで文字コードを指定する |

### 次回の予告

次回（#8）は、今回のワークフローを **止まりにくく、止まっても再実行できる** ように作り直し、本番で動かすための運用を学びます。

- 例外の種類（システム例外と業務例外）と、Try Catch・Retry Scope・ログの使い方
- 処理済みの記録と、途中で止まっても同じ結果になる作り方
- 設定ファイルと認証情報を、ワークフローから分ける
- わざとエラーを起こすテスト（ページが無い月を指定する、表の `id` が変わった想定 など）
- Orchestrator でのスケジュール実行とキュー、REFramework の考え方（参考）

今回の課題1で、22か月分の取得に数分かかったことを思い出してください。途中で止まったら、どこから再開すればよいかを考えておくと、次回の内容が理解しやすくなります。
