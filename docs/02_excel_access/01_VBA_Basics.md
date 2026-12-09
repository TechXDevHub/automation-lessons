# Excel VBA①：基本文法

> **#2** ／ 講義6時間 + 課題2時間
> 前提知識: [業務自動化とデータ活用の全体像](../01_introduction/01_Automation_and_Data_Overview.md)（#1）

!!! env "この章の環境（確認日：2026-12-09）"
    - この章（#2〜#4）は **座学＋コード読解** です。ツールの操作は必須にしません
    - VBA は、**Windows 版・Mac 版の Excel のデスクトップアプリ** で動きます。**Web 版の Excel（ブラウザで使う Excel）では、VBA のマクロを作成・実行・編集できません**（参考：[Excel for the web で VBA マクロを操作する（Microsoft サポート）](https://support.microsoft.com/ja-jp/office/98784ad0-898c-43aa-a1da-4f0fb5014343)）
    - #4 で扱う Access は、Windows 版のデスクトップアプリだけです
    - 手元に Excel のデスクトップアプリがある人は、この回のコードを実際に動かしてかまいません（準備は 1.6 を参照）。動かさなくても、すべての演習に取り組めます
    - Mac 版の Excel では、Windows 専用の部品（一部のオブジェクトやダイアログ）を使うコードは動きません。この回のコードは、Windows 版・Mac 版のどちらでも動く範囲で書いています
    - 公式のドキュメント: [Excel VBA リファレンス](https://learn.microsoft.com/ja-jp/office/vba/api/overview/excel)、[「開発」タブを表示する（Microsoft サポート）](https://support.microsoft.com/ja-jp/office/e1192344-5e56-4d45-931b-e5fd9bea2d45)

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | Excel 業務の自動化、マクロの記録、VBE、モジュール・Sub・Function、.xlsm とセキュリティの警告 | セクション1 |
| **10:30-12:00** | 変数と型、Option Explicit、If・Select Case、For・For Each・Do While | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | Range・Cells・Worksheets・Workbooks、最終行の求め方、値と書式 | セクション3 |
| **14:30-16:00** | コード読解：出力を予測する問題4問、間違いを探す問題2問 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- マクロの記録と VBA の関係、VBE の画面構成を説明できる
- モジュール・Sub・Function の違いと、マクロ有効ブック（.xlsm）・セキュリティの警告の意味を説明できる
- 変数・データ型・条件分岐（If・Select Case）・繰り返し（For・For Each・Do While）を読める
- セル・範囲・シート・ブックを操作するコードを読み、結果を予測できる
- よくある間違い（型のあふれ、シートの指定もれ、見出し行の扱い）をコードから見つけられる

---

## この回で使うデータ

この回のコードは、サンプル商事の受注データを Excel のブックに貼った想定で書いています。
ブックの名前は `受注データ.xlsm`、シートは次の3つです（CSV の中身をそのまま、1行目を見出しにして貼り付けたもの）。

| シート名 | 元の CSV | 列 | データの行 |
|---|---|---|---|
| orders | [orders.csv](https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv) | A:受注番号（order_no）、B:顧客コード（customer_code）、C:受注日（order_date）、D:担当者（sales_rep） | 2〜1001行目（1,000件） |
| order_items | [order_items.csv](https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv) | A:受注番号、B:行番号（line_no）、C:商品コード（product_code）、D:数量（quantity）、E:金額（amount） | 2〜2686行目（2,685件） |
| products | [products.csv](https://techxdevhub.github.io/automation-lessons/assets/data/products.csv) | A:商品コード、B:商品名、C:分類、D:単価 | 2〜31行目（30件） |

コード読解の問題では、次の先頭の行を使います。セクション4で何度も見返すので、ここで形を確認しておいてください。

**orders シート（1〜16行目）**

| 行 | A: order_no | B: customer_code | C: order_date | D: sales_rep |
|---|---|---|---|---|
| 1 | order_no | customer_code | order_date | sales_rep |
| 2 | SO202500001 | C011 | 2025/01/02 | 伊藤 |
| 3 | SO202500002 | C015 | 2025/01/03 | 高橋 |
| 4 | SO202500003 | C017 | 2025/01/03 | 伊藤 |
| 5 | SO202500004 | C020 | 2025/01/07 | 鈴木 |
| 6 | SO202500005 | C005 | 2025/01/08 | 伊藤 |
| 7 | SO202500006 | C016 | 2025/01/08 | 田中 |
| 8 | SO202500007 | C025 | 2025/01/08 | 佐藤 |
| 9 | SO202500008 | C037 | 2025/01/08 | 佐藤 |
| 10 | SO202500009 | C010 | 2025/01/13 | 田中 |
| 11 | SO202500010 | C040 | 2025/01/14 | 田中 |
| 12 | SO202500011 | C022 | 2025/01/14 | 田中 |
| 13 | SO202500012 | C005 | 2025/01/14 | 伊藤 |
| 14 | SO202500013 | C042 | 2025/01/15 | 渡辺 |
| 15 | SO202500014 | C029 | 2025/01/15 | 伊藤 |
| 16 | SO202500015 | C023 | 2025/01/20 | 伊藤 |

**order_items シート（1〜11行目）**

| 行 | A: order_no | B: line_no | C: product_code | D: quantity | E: amount |
|---|---|---|---|---|---|
| 1 | order_no | line_no | product_code | quantity | amount |
| 2 | SO202500001 | 1 | P003 | 12 | 10800 |
| 3 | SO202500001 | 2 | P001 | 26 | 3120 |
| 4 | SO202500002 | 1 | P018 | 5 | 750 |
| 5 | SO202500003 | 1 | P011 | 34 | 27200 |
| 6 | SO202500003 | 2 | P014 | 15 | 1350 |
| 7 | SO202500003 | 3 | P017 | 22 | 15400 |
| 8 | SO202500004 | 1 | P002 | 10 | 1200 |
| 9 | SO202500005 | 1 | P010 | 39 | 8580 |
| 10 | SO202500005 | 2 | P007 | 30 | 16500 |
| 11 | SO202500005 | 3 | P002 | 18 | 2160 |

> 受注日（C列）は、Excel に貼り付けると日付の値になります。表示の形はパソコンの設定によって `2025/1/2` などになることがあります。

---

## 【9:00-10:30】 セクション1: Excel 業務の自動化とマクロの仕組み

### 1.1 Excel 業務の自動化（9:00-9:15）

#1 の課題で、サンプル商事の営業事務の業務を棚卸ししました。その中には、Excel の中で完結する作業がいくつもありました。

| 業務（#1 の課題より） | Excel の中でしていること |
|---|---|
| E7 受注一覧を担当者ごとのシートに分ける（毎週60分） | シートを作る、行を絞り込んでコピーする |
| E20 顧客別の売上一覧を作る（毎週40分） | 集計する、書式を整える |
| E15 担当者別の受注件数を転記する（毎月60分） | 数える、別のブックに書き写す |

こうした作業を自動化するのが **マクロ** です。

| 用語 | 意味 |
|---|---|
| **マクロ** | Excel の操作を自動で行う仕組み。または、その手順を書いたもの |
| **VBA**（Visual Basic for Applications） | マクロを書くためのプログラムの言語。Excel・Word・Access などの Office のアプリに組み込まれている |
| **VBE**（Visual Basic Editor） | VBA のコードを書く・動かす・調べるための画面。Excel のデスクトップアプリに付いている |

VBA で自動化できることの例：

- シートの追加・削除・名前の変更、行や列のコピー
- セルの値を読んで、条件に合うものだけ数える・合計する・書き出す
- 書式（太字、色、数値の表示形式、列の幅）を整える
- ほかのブックや CSV を開いて読み込む、結果を別のブックに保存する（#3）
- 帳票を作って印刷や PDF の出力をする（#3）

> Excel の自動化には、VBA のほかに Office スクリプト（Web 版の Excel で動く自動化）や Power Query（データの取り込みと整形）などもあります。違いは #3 で比べます。この回は、多くの職場で今も使われている VBA を読めるようになることを目標にします。

### 1.2 マクロの記録と VBA（9:15-9:40）

Excel には、**操作を記録して、VBA のコードを自動で作る機能**（マクロの記録）があります。

#### マクロの記録の流れ

1. **開発** タブ（表示のしかたは env の囲みのリンクを参照）の **マクロの記録** をクリックする
2. マクロの名前を付けて **OK** をクリックする。ここから先の操作が記録される
3. ふだんどおりに Excel を操作する（例：orders シートの見出しを太字にして、黄色に塗り、列の幅を合わせる）
4. **記録終了** をクリックする
5. 記録したマクロは、**開発** タブの **マクロ** から実行できる。コードは VBE で見られる

> メニューの名前や場所は、Excel のバージョンや Windows・Mac で少し違います。最新の画面は [Excel VBA リファレンス](https://learn.microsoft.com/ja-jp/office/vba/api/overview/excel) や Microsoft サポートのページで確認してください。

#### 記録されるコードの例

3 の操作（A1:D1 を太字・黄色にして、A〜D 列の幅を合わせる）を記録すると、次のようなコードができます。

```vba
Sub Macro1()
'
' Macro1 Macro
'

'
    Range("A1:D1").Select
    Selection.Font.Bold = True
    With Selection.Interior
        .Pattern = xlSolid
        .PatternColorIndex = xlAutomatic
        .Color = 65535
        .TintAndShade = 0
        .PatternTintAndShade = 0
    End With
    Columns("A:D").Select
    Selection.Columns.AutoFit
    Range("A1").Select
End Sub
```

ここではまだ文法を細かく覚えなくてかまいません。次の特徴だけをつかんでください。

| 特徴 | 説明 | 困ること |
|---|---|---|
| `Select` と `Selection` が多い | 人の操作（選んでから操作する）をそのまま写している | 遅い。実行中に人が別のセルを触ると結果が変わる |
| セルの場所が固定（`"A1:D1"`） | 記録したときの場所がそのまま入る | データの行数が変わると対応できない |
| どのシートかが書かれていない | 記録したときに開いていたシートに対して動く | 別のシートを開いた状態で実行すると、そのシートが変わってしまう |
| 繰り返し・条件分岐がない | 記録できるのは操作の順番だけ | 「担当者ごとに」「金額が1万円以上なら」が書けない |
| 不要な設定が多い | `.TintAndShade = 0` など、変えていない設定も記録される | 読みにくい |

同じことを、人が書き直すと次のようになります。

```vba
Sub FormatOrdersHeader()
    With ThisWorkbook.Worksheets("orders")
        .Range("A1:D1").Font.Bold = True
        .Range("A1:D1").Interior.Color = RGB(255, 255, 0)   ' 黄色（65535 と同じ色）
        .Columns("A:D").AutoFit
    End With
End Sub
```

> **マクロの記録は「書き方を調べる道具」として使います。** 「列の幅を合わせるにはどう書くのか」がわからないときに記録して、必要な行だけを取り出し、`Select` を使わない形に書き直す、という使い方が実務ではよく行われます。

### 1.3 VBE の画面構成（9:40-10:00）

VBE は、**開発** タブの **Visual Basic** をクリックすると開きます（Windows ではキーボードの **Alt + F11** でも開けます）。

VBE の画面は、主に次の部分でできています。

| 画面の部分 | 場所の目安 | 役割 |
|---|---|---|
| **プロジェクト エクスプローラー** | 左上 | 開いているブックと、その中のシート・モジュールを木の形で表示する。ここでモジュールを選んで開く |
| **プロパティ ウィンドウ** | 左下 | 選んだもの（シートやモジュール）の名前などの設定を表示・変更する |
| **コード ウィンドウ** | 右の大きい部分 | VBA のコードを書く場所 |
| **イミディエイト ウィンドウ** | 下（表示しないと出ない） | `Debug.Print` で出力した値を表示する。1行のコードをその場で試せる |
| **ローカル ウィンドウ** | 下（表示しないと出ない） | 一時停止中に、変数の中身を一覧で見る |

表示されていない部分は、VBE の **表示** メニューから開けます。

```mermaid
flowchart LR
  subgraph V["VBE の画面"]
    direction LR
    subgraph L["左側"]
      PE["プロジェクト エクスプローラー<br>ブック・シート・モジュールの一覧"]
      PW["プロパティ ウィンドウ<br>名前などの設定"]
    end
    subgraph R["右側"]
      CW["コード ウィンドウ<br>コードを書く"]
      IW["イミディエイト ウィンドウ<br>Debug.Print の結果"]
    end
  end
  PE -->|"モジュールを<br>ダブルクリック"| CW
  CW -->|"Debug.Print"| IW
```

#### モジュールの種類

コードは **モジュール** という入れ物に書きます。モジュールにはいくつか種類があります。

| モジュール | 作り方 | 書くもの |
|---|---|---|
| **標準モジュール** | **挿入** メニューの **標準モジュール** | ふつうのマクロ。この回のコードはすべてここに書く |
| シートのモジュール（Sheet1 など） | シートごとに最初からある | そのシートで「セルが変わったとき」などに動く処理（イベント） |
| ThisWorkbook | ブックごとに最初からある | ブックを「開いたとき」「保存する前」などに動く処理（イベント） |
| ユーザーフォーム | **挿入** メニューの **ユーザーフォーム** | 入力画面（ダイアログ） |
| クラスモジュール | **挿入** メニューの **クラス モジュール** | 自分で作るオブジェクトの定義（この研修では扱わない） |

> 既存のマクロを調べるときは、まず **プロジェクト エクスプローラーで、どのモジュールにコードがあるか** を確認します。標準モジュールのほかに、シートや ThisWorkbook のモジュールにもコードが隠れていることがあります。

#### 動かし方と調べ方

| 操作 | 方法 |
|---|---|
| マクロを実行する | コードの Sub の中にカーソルを置いて **実行** メニューの **Sub/ユーザー フォームの実行**（Windows では **F5** キー） |
| 1行ずつ実行する | **デバッグ** メニューの **ステップ イン**（Windows では **F8** キー）。黄色の行がこれから実行される行 |
| 途中で止める | 止めたい行の左の灰色の帯をクリックして **ブレークポイント**（茶色の丸）を置く |
| 変数の中身を見る | 止まっている間に、変数の上にマウスを置く、またはローカル ウィンドウを見る |

### 1.4 Sub と Function（10:00-10:15）

VBA のコードは、**プロシージャ**（処理のまとまり）の単位で書きます。主に2種類あります。

| | Sub プロシージャ | Function プロシージャ |
|---|---|---|
| 役割 | 処理をする（シートを作る、セルに書く） | 計算して **値を返す** |
| 書き方 | `Sub 名前()` 〜 `End Sub` | `Function 名前(引数) As 型` 〜 `End Function` |
| マクロとして実行 | できる（**マクロ** の一覧に出る） | できない（一覧に出ない） |
| セルの数式で使う | できない | できる（例：`=TaxIncluded(E2)`） |

#### Sub の例

```vba
Sub ShowHello()
    MsgBox "受注データの処理を始めます"
End Sub
```

- `Sub ShowHello()` から `End Sub` までが1つのプロシージャです。`ShowHello` が名前です
- `MsgBox` は、メッセージの小さな画面を出す命令です。**OK** を押すまで処理が止まります

#### Function の例

```vba
' 税抜きの金額から、税込みの金額（10%、1円未満は切り捨て）を返す
Function TaxIncluded(amount As Long) As Long
    TaxIncluded = Int(amount * 110 / 100)
End Function
```

- `amount As Long` は **引数**（呼び出す側から渡される値）です
- **Function と同じ名前の変数に値を入れる** と、それが戻り値になります（`TaxIncluded = …`）
- `Int` は小数点以下を切り捨てる関数です
- `1.1` を掛けずに `110 / 100` としているのは、小数の計算でわずかな誤差が出るのを避けるためです

#### Sub から Sub・Function を呼ぶ

```vba
Sub ShowTaxIncluded()
    Dim price As Long
    price = TaxIncluded(10800)          ' Function を呼ぶ → 11880
    MsgBox "税込み: " & price & " 円"
    Call ShowHello                       ' ほかの Sub を呼ぶ（Call は省略してもよい）
End Sub
```

> `'`（シングルクォーテーション）から行の終わりまでは **コメント** です。プログラムとしては無視されます。

### 1.5 マクロ有効ブックとセキュリティの警告（10:15-10:30）

#### ファイルの形式

| 拡張子 | 名前 | マクロ |
|---|---|---|
| .xlsx | Excel ブック | **保存できない**。マクロを書いたブックを .xlsx で保存しようとすると、マクロが消える旨の確認が出る |
| .xlsm | Excel マクロ有効ブック | 保存できる。マクロを含むブックはこの形式にする |
| .xlsb | Excel バイナリ ブック | 保存できる。大きなデータのブックで使われることがある |
| .xlam | Excel アドイン | マクロを、どのブックからでも使えるようにする形式 |

#### セキュリティの警告

マクロは、ファイルの書き換えや削除、ほかのアプリの操作までできる強力な仕組みです。悪意のあるマクロ（ウイルス）を含むファイルがメールで送られてくることもあります。
そのため Excel は、マクロを含むブックを開いたとき、**最初はマクロを動かさない** ようになっています。

| 状況 | Excel の動き（Windows の既定の設定の場合） |
|---|---|
| 自分のパソコンで作ったマクロ有効ブックを開く | 画面の上に **セキュリティの警告** の帯が出る。**コンテンツの有効化** をクリックするとマクロが動く |
| インターネットからダウンロードしたファイルや、メールの添付ファイルを開く | マクロがブロックされ、**コンテンツの有効化** のボタンが出ない。信頼できるファイルだと確認できた場合だけ、ファイルのプロパティでブロックを解除する |
| 会社で「信頼できる場所」に決められたフォルダのファイルを開く | 警告なしでマクロが動く |

- 設定は、Windows では **ファイル** → **オプション** → **トラスト センター** → **トラスト センターの設定** → **マクロの設定** で確認できます（会社では、情報システム部がまとめて設定していることが多くあります）
- インターネットからのファイルのマクロをブロックする仕組みは、Windows 版の Office の動きです。くわしくは [インターネットからのマクロは、Office で既定でブロックされます（Microsoft Learn）](https://learn.microsoft.com/ja-jp/microsoft-365-apps/security/internet-macros-blocked) を参照してください

> **出どころのわからないファイルのマクロを有効にしない。** 業務で受け取ったファイルでも、送り主に確認してから有効にします。自動化を作る側は、「マクロを有効にしてください」と利用者に頼む前に、ファイルの置き場所（信頼できる場所）を情報システム部と相談します。

### 1.6 コードを動かしてみたい人へ（参考）

手元に Excel のデスクトップアプリがある人は、次の準備をすると、この回のコードを動かせます（必須ではありません）。

1. サンプルデータの CSV（orders.csv、order_items.csv、products.csv）をダウンロードする
2. 新しいブックを作り、シートの名前を `orders`、`order_items`、`products` にする
3. それぞれの CSV の中身を、対応するシートの A1 セルから貼り付ける
4. ブックを **Excel マクロ有効ブック（.xlsm）** の形式で、`受注データ.xlsm` という名前で保存する
5. VBE を開き、**挿入** メニューの **標準モジュール** でモジュールを作り、コードを貼り付けて実行する

> CSV をそのまま Excel で開くと、日本語（担当者名など）が文字化けすることがあります。その場合は、**データ** タブにあるテキストファイル・CSV の取り込みの機能で、文字コードに **UTF-8** を指定して読み込んでください（メニューの名前はバージョンや Windows・Mac で違います）。

---

## 【10:30-12:00】 セクション2: 変数・型・条件分岐・繰り返し

### 2.1 変数とデータ型（10:30-10:50）

**変数** は、値に名前を付けて覚えておく入れ物です。VBA では `Dim`（ディム）で変数を宣言します。

```vba
Sub VariableSample()
    Dim orderNo As String      ' 文字列を入れる変数
    Dim quantity As Long       ' 整数を入れる変数
    Dim amount As Long
    Dim orderDate As Date      ' 日付を入れる変数

    orderNo = "SO202500001"
    quantity = 12
    amount = quantity * 900    ' 商品 P003 の単価は 900 円 → 10800
    orderDate = DateSerial(2025, 1, 2)

    Debug.Print orderNo, quantity, amount, orderDate
End Sub
```

- `Dim 変数名 As 型` の形で書きます。**型** は「どんな種類の値を入れるか」です
- `=` は「右の値を左の変数に入れる」という意味です（数学の「等しい」とは違います）
- `Debug.Print` は、イミディエイト ウィンドウに値を表示します。`,` で区切ると、間を空けて並べて表示します

#### よく使うデータ型

| 型 | 入れられる値 | 例 | 注意 |
|---|---|---|---|
| **Long** | 整数（約 −21億〜21億） | 件数、数量、金額、行番号 | 整数はまず Long を使う |
| Integer | 整数（−32,768〜32,767） | — | **3万を超えるとエラー（オーバーフロー）**。行番号や金額には使わない |
| Double | 小数を含む数 | 単価×割引率、平均 | 小数の計算でわずかな誤差が出ることがある |
| Currency | 小数点以下4桁までの数 | お金の計算 | 誤差が出にくい |
| **String** | 文字列 | 受注番号、担当者名 | 値は `"` で囲む |
| **Date** | 日付・時刻 | 受注日 | `DateSerial(2025, 1, 2)` や `#1/2/2025#` で作る |
| Boolean | `True`（はい）か `False`（いいえ） | 見つかったかどうか | |
| **Variant** | 何でも入る | セルの値をそのまま受ける、配列 | 型を書かずに `Dim x` とすると Variant になる |
| Worksheet・Range など | オブジェクト（シートやセル） | `Dim ws As Worksheet` | 値を入れるときは **`Set`** を付ける（3.1） |

#### 変数の初期値

宣言したばかりの変数には、型ごとに決まった値が入っています。

| 型 | 初期値 |
|---|---|
| Long・Integer・Double・Currency | `0` |
| String | `""`（空の文字列） |
| Boolean | `False` |
| Variant | `Empty`（空。数として使うと 0、文字列として使うと `""`） |

コード読解では、「`cnt = cnt + 1` の最初の `cnt` は 0」のように、初期値を前提にしたコードがよく出てきます。

### 2.2 Option Explicit と定数（10:50-11:00）

#### Option Explicit

モジュールの一番上に `Option Explicit` と書くと、**宣言していない変数を使ったときに、実行前にエラーにしてくれます**。

```vba
Option Explicit

Sub TypoSample()
    Dim total As Long
    totl = 100          ' つづりの間違い → 「変数が定義されていません」のエラーになる
    Debug.Print total
End Sub
```

`Option Explicit` がないと、`totl` という新しい変数が黙って作られ、`total` は 0 のまま表示されます。**エラーにならずに結果だけが間違う** のが一番危険です。

> VBE の **ツール** メニューの **オプション** で **変数の宣言を強制する** にチェックを入れると、新しく作るモジュールに `Option Explicit` が自動で入ります。既存のマクロを調べるときは、`Option Explicit` があるかを最初に見ます。

#### 定数（Const）

途中で変わらない値には、名前を付けて **定数** にします。

```vba
Const TAX_RATE_PERCENT As Long = 10        ' 消費税率（%）
Const LARGE_QUANTITY As Long = 50          ' 大口とみなす数量
```

コードの中に `50` とだけ書いてあると、何の 50 なのかわかりません。定数にすると意味がわかり、値を変えるときも1か所を直せば済みます。

### 2.3 演算子（11:00-11:10）

| 種類 | 演算子 | 例 | 結果 |
|---|---|---|---|
| 計算 | `+` `-` `*` `/` | `12 * 900` | 10800 |
| 整数の割り算 | `\` | `17 \ 5` | 3 |
| 割り算の余り | `Mod` | `17 Mod 5` | 2 |
| 文字列をつなぐ | `&` | `"SO" & "2025"` | `"SO2025"` |
| 比べる | `=` `<>` `<` `<=` `>` `>=` | `quantity >= 30` | `True` か `False` |
| 組み合わせる | `And` `Or` `Not` | `quantity >= 30 And amount >= 10000` | 両方が成り立てば `True` |

- `=` は、`If` の条件の中では「等しいか」を比べる意味になります
- `<>` は「等しくない」です
- 文字列をつなぐときは `+` ではなく **`&`** を使います（`+` は数と文字が混ざると思わぬ結果になる）

### 2.4 条件分岐：If と Select Case（11:10-11:30）

#### If

```vba
If 条件 Then
    条件が成り立つときの処理
ElseIf 別の条件 Then
    別の条件が成り立つときの処理
Else
    どれも成り立たないときの処理
End If
```

例：order_items シートの2行目の数量で、大口かどうかを判定する。

```vba
Sub CheckQuantity()
    Dim quantity As Long
    quantity = ThisWorkbook.Worksheets("order_items").Range("D2").Value   ' 12

    If quantity >= 50 Then
        Debug.Print "大口"
    ElseIf quantity >= 20 Then
        Debug.Print "中口"
    Else
        Debug.Print "小口"
    End If
End Sub
```

D2 は 12 なので、`小口` と表示されます。**上から順に条件を調べ、最初に成り立ったところだけを実行する** のがポイントです。

#### Select Case

1つの値を、いくつもの場合に分けるときは `Select Case` が読みやすくなります。

```vba
Sub ShowCategoryMessage()
    Dim category As String
    category = ThisWorkbook.Worksheets("products").Range("C24").Value   ' P023 の分類 → "OA用品"

    Select Case category
        Case "筆記具", "紙製品"
            Debug.Print "消耗品"
        Case "OA用品"
            Debug.Print "OA用品の担当に確認"
        Case "家具"
            Debug.Print "配送の手配が必要"
        Case Else
            Debug.Print "その他"
    End Select
End Sub
```

| `Case` の書き方 | 意味 |
|---|---|
| `Case "筆記具", "紙製品"` | どちらかに等しい |
| `Case 1000 To 9999` | 1000 以上 9999 以下 |
| `Case Is >= 20000` | 20000 以上 |
| `Case Else` | どれにも当てはまらない |

products シートの24行目は P023（トナーカートリッジ 黒、分類は OA用品）なので、`OA用品の担当に確認` と表示されます。

### 2.5 繰り返し：For・For Each・Do While（11:30-12:00）

#### For 〜 Next：回数を決めて繰り返す

```vba
Sub CountOctoberOrders()
    Dim ws As Worksheet
    Dim i As Long
    Dim cnt As Long

    Set ws = ThisWorkbook.Worksheets("orders")
    For i = 2 To 1001                                    ' 2行目から1001行目まで
        If Format(ws.Cells(i, 3).Value, "yyyy-mm") = "2026-10" Then
            cnt = cnt + 1
        End If
    Next i
    Debug.Print "2026年10月の受注: " & cnt & " 件"      ' → 57 件
End Sub
```

- `For i = 2 To 1001` は、`i` を 2, 3, 4, … 1001 と1ずつ増やしながら、`Next i` までをくり返します
- `ws.Cells(i, 3)` は「i 行目の3列目（C列）」のセルです（3.2 でくわしく説明します）
- `Format(日付, "yyyy-mm")` は、日付を `2026-10` の形の文字列にします
- `Step` を付けると増やし方を変えられます。`For i = 1001 To 2 Step -1` は下から上に向かってくり返します（行を削除するときに使う）

#### For Each 〜 Next：集まりの1つずつに対して繰り返す

```vba
Sub ListSheetNames()
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Worksheets
        Debug.Print ws.Name
    Next ws
End Sub
```

ブックの中のシートを1枚ずつ `ws` に入れて、名前を表示します（`orders`、`order_items`、`products`）。
セルの範囲にも使えます：`For Each cell In ws.Range("D2:D16")` は、D2 から D16 のセルを1つずつ `cell` に入れます。

#### Do While 〜 Loop：条件が成り立つ間、繰り返す

```vba
Sub CountUntilBlank()
    Dim ws As Worksheet
    Dim r As Long

    Set ws = ThisWorkbook.Worksheets("products")
    r = 2
    Do While ws.Cells(r, 1).Value <> ""      ' A列が空でない間
        r = r + 1
    Loop
    Debug.Print "商品の件数: " & (r - 2)       ' r は最初の空の行（32）→ 30
End Sub
```

- 行数が決まっていないデータを、**空のセルが出てくるまで** 読むときに使います
- 条件が成り立たなくなる仕組み（ここでは `r = r + 1`）を忘れると、**永久に終わらない（無限ループ）** ので注意します。止まらなくなったら、Windows では **Esc** キーや **Ctrl + Break** キーで中断します

#### 途中で抜ける：Exit For・Exit Do

```vba
For i = 2 To 1001
    If ws.Cells(i, 4).Value = "田中" Then
        Debug.Print "最初の田中は " & i & " 行目"     ' → 7 行目
        Exit For                                     ' ここで For を抜ける
    End If
Next i
```

| 繰り返し | 向いている場面 |
|---|---|
| For 〜 Next | 行の範囲がわかっている（最終行を求めてから使うことが多い） |
| For Each 〜 Next | シートの一覧、セルの範囲など、集まりの全部を順に見る |
| Do While 〜 Loop | 空のセルまで、見つかるまで、など終わりが条件で決まる |

---

## 【13:00-14:30】 セクション3: セル・シート・ブックの操作

### 3.1 オブジェクト・プロパティ・メソッド（13:00-13:15）

VBA では、Excel のブック・シート・セルを **オブジェクト**（操作の対象）として扱います。オブジェクトは、次のような階層になっています。

```mermaid
flowchart TB
  A["Application<br>Excel そのもの"] --> W["Workbooks<br>開いているブックの集まり"]
  W --> WB["Workbook<br>1つのブック（受注データ.xlsm）"]
  WB --> WS["Worksheets<br>シートの集まり"]
  WS --> S["Worksheet<br>1枚のシート（orders）"]
  S --> R["Range<br>セル・セルの範囲（A1:D1）"]
```

コードでは、上から順に `.`（ドット）でつないで書きます。

```vba
ThisWorkbook.Worksheets("orders").Range("A1").Value
```

「このブックの」「orders シートの」「A1 セルの」「値」という意味です。

| 用語 | 意味 | 例 |
|---|---|---|
| **プロパティ** | オブジェクトの性質。読んだり、値を入れたりする | `.Value`（値）、`.Name`（名前）、`.Font.Bold`（太字か） |
| **メソッド** | オブジェクトにさせる動作 | `.Copy`（コピー）、`.Delete`（削除）、`.ClearContents`（値を消す） |

#### Set：オブジェクトを変数に入れる

```vba
Dim ws As Worksheet
Set ws = ThisWorkbook.Worksheets("orders")     ' オブジェクトを入れるときは Set が必要
Debug.Print ws.Range("A2").Value               ' → SO202500001
```

`Set` を忘れると「オブジェクト変数または With ブロック変数が設定されていません」などのエラーになります。

#### ThisWorkbook と ActiveWorkbook・ActiveSheet

| 書き方 | 指すもの | 注意 |
|---|---|---|
| `ThisWorkbook` | **コードが書かれているブック** | いつも同じブックを指すので安全 |
| `ActiveWorkbook` | いま画面で前に出ているブック | 利用者が別のブックを開くと変わる |
| `ActiveSheet` | いま画面で前に出ているシート | シートを追加すると、追加したシートに変わる |
| 何も付けない `Range("A1")`・`Cells(1, 1)` | 標準モジュールでは **ActiveSheet** のセル | どのシートかが、実行したときの状態で変わる |

> **シートを必ず指定して書く** のが、読みやすく壊れにくいコードの基本です。セクション4の間違い探しでも、この点を扱います。

#### With 〜 End With

同じオブジェクトを何度も書くときは、`With` でまとめられます。

```vba
With ThisWorkbook.Worksheets("orders")
    .Range("A1:D1").Font.Bold = True      ' 先頭の「.」は With のオブジェクトを指す
    .Columns("A:D").AutoFit
End With
```

### 3.2 Range と Cells（13:15-13:35）

セルを指す書き方は、主に `Range` と `Cells` の2つです。下の例は、どれも orders シート（`ws`）に対するものです。

| 書き方 | 指すセル | 値（orders シート） |
|---|---|---|
| `ws.Range("D2")` | D2 | 伊藤 |
| `ws.Range("A1:D1")` | A1 から D1 の4つのセル | 見出し |
| `ws.Cells(5, 4)` | 5行目・4列目 ＝ D5 | 鈴木 |
| `ws.Cells(5, "D")` | D5（列は文字でもよい） | 鈴木 |
| `ws.Range("A2").Offset(3, 3)` | A2 から下に3・右に3 ずらした D5 | 鈴木 |
| `ws.Range(ws.Cells(2, 1), ws.Cells(11, 4))` | A2 から D11 の範囲 | 先頭の10件 |
| `ws.Range("A2").Resize(10, 4)` | A2 から始まる 10行 × 4列 ＝ A2:D11 | 先頭の10件 |
| `ws.Rows(1)` | 1行目全体 | 見出しの行 |
| `ws.Columns("D")` | D列全体 | 担当者の列 |

- `Cells(行, 列)` は **行が先、列が後** です。`Range("D5")` は列が先（D）なので、順番が逆になることに注意します
- `Cells` は行と列を数で書けるので、**繰り返しの中で `i` を使うときは Cells** を使います
- 近くのセルは、`Offset` でずらして指せます。`cell.Offset(0, -3)` は「同じ行の3列左」です

#### 値を読む・書く

```vba
Sub ReadWriteSample()
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets("orders")

    Debug.Print ws.Cells(2, 1).Value          ' 読む → SO202500001
    ws.Range("F1").Value = "確認"              ' 1つのセルに書く
    ws.Range("F2:F11").Value = "未"            ' 範囲のすべてのセルに同じ値を書く
    ws.Range("G1").Value = "=COUNTA(A2:A1001)" ' 数式を書く（結果は 1000）
End Sub
```

#### 範囲の値をまとめて写す

範囲の `.Value` を、同じ大きさの範囲の `.Value` に入れると、値をまとめて写せます。

```vba
' orders シートの A1:D11 を、"確認用" シートの A1:D11 に写す
ThisWorkbook.Worksheets("確認用").Range("A1:D11").Value = _
    ThisWorkbook.Worksheets("orders").Range("A1:D11").Value
```

- 行の終わりの ` _`（空白とアンダースコア）は、**1つの文を次の行に続ける** 記号です
- 書式は写らず、値だけが写ります。書式も写したいときは `.Copy` を使います：`ws.Range("A1:D11").Copy Destination:=wsTo.Range("A1")`

### 3.3 Worksheets と Workbooks（13:35-13:50）

#### シートの操作

```vba
Sub SheetSample()
    Dim wsNew As Worksheet

    ' 一番右にシートを追加して、名前を付ける
    Set wsNew = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
    wsNew.Name = "確認用"

    Debug.Print ThisWorkbook.Worksheets.Count       ' シートの枚数（3枚のブックなら → 4）

    ' 削除する（確認のメッセージを出さない）
    Application.DisplayAlerts = False
    ThisWorkbook.Worksheets("確認用").Delete
    Application.DisplayAlerts = True
End Sub
```

| 書き方 | 意味 |
|---|---|
| `Worksheets("orders")` | 名前で指す（おすすめ） |
| `Worksheets(1)` | 左から1枚目のシート。**シートの並び順を変えると別のシートを指してしまう** |
| `Worksheets.Add(After:=…)` | 指定したシートの後ろに追加する。追加したシートを返す |
| `Worksheets.Count` | シートの枚数 |
| `.Name = "…"` | 名前を付ける。**同じ名前のシートがあるとエラー** になる |
| `.Delete` | 削除する。ふつうは確認のメッセージが出るので、`Application.DisplayAlerts = False` で止める（終わったら `True` に戻す） |

#### ブックの操作

```vba
Sub OpenOrdersCsv()
    Dim wb As Workbook
    Dim filePath As String
    Dim lastRow As Long

    ' このブックと同じフォルダにある orders.csv を開く
    filePath = ThisWorkbook.Path & Application.PathSeparator & "orders.csv"
    Set wb = Workbooks.Open(filePath)

    With wb.Worksheets(1)
        lastRow = .Cells(.Rows.Count, 1).End(xlUp).Row
    End With
    Debug.Print wb.Name & " の最終行: " & lastRow     ' → orders.csv の最終行: 1001

    wb.Close SaveChanges:=False                       ' 保存せずに閉じる
End Sub
```

- `ThisWorkbook.Path` は、このブックが保存されているフォルダです
- `Application.PathSeparator` は、フォルダの区切りの文字です（Windows と Mac で違うため、この書き方にしておくとどちらでも動きます）
- CSV を開くと、シートは1枚だけです。`Worksheets(1)` で指せます
- 開いたブックは、**必ず閉じる** ところまで書きます

> Mac 版の Excel では、マクロからファイルを開くときに、ファイルへのアクセスを許可するかを尋ねられることがあります。ファイルの読み書きは #3 でくわしく扱います。

### 3.4 最終行の求め方（13:50-14:10）

データの行数は、毎回変わります。そこで、マクロの最初に **最終行**（データが入っている一番下の行）を求めます。

```vba
lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
```

これは、次の操作と同じです。

1. A列の一番下のセル（`ws.Rows.Count` 行目。今の Excel では 1,048,576 行目）に移る
2. キーボードの **Ctrl + ↑**（Windows の場合）を押したときのように、上に向かってデータのあるセルまで飛ぶ（`End(xlUp)`）
3. そのセルの行番号（`.Row`）を取る

| シート | `ws.Cells(ws.Rows.Count, 1).End(xlUp).Row` の結果 |
|---|---|
| orders | 1001 |
| order_items | 2686 |
| products | 31 |

#### ほかの求め方と注意点

| 書き方 | 結果 | 注意 |
|---|---|---|
| `ws.Cells(ws.Rows.Count, 1).End(xlUp).Row` | A列の一番下のデータの行 | **おすすめ**。途中に空のセルがあっても、一番下まで数えられる |
| `ws.Range("A1").End(xlDown).Row` | A1 から下に向かって、空のセルの手前の行 | 途中に空のセルがあると、そこで止まる |
| `ws.Range("A1").CurrentRegion.Rows.Count` | A1 を含む、空の行・列で囲まれた表の行数（orders では 1001） | 表の途中に空の行があると、そこで切れる |
| `ws.UsedRange.Rows.Count` | 一度でも使われた範囲の行数 | 値を消した後の行も数えることがある |

> **どの列で数えるか** も大事です。必ず値が入る列（受注番号など）を選びます。空欄があり得る列（備考など）で数えると、最後の行がその列で空欄のとき、1行少なく数えてしまいます。

### 3.5 値と書式（14:10-14:30）

#### 値に関するプロパティ

| プロパティ | 意味 | 例（orders の C2、受注日） |
|---|---|---|
| `.Value` | セルの値 | 日付の値 2025/01/02 |
| `.Text` | 画面に表示されている文字列 | 表示の形による（`2025/1/2` など）。列の幅が狭いと `####` になる |
| `.Formula` | 数式（数式でなければ値） | |
| `.NumberFormat` | 表示形式 | `"yyyy/mm/dd"` |

計算や比較には `.Value` を使います。`.Text` は見た目なので、表示形式や列の幅で変わってしまいます。

#### 書式に関するプロパティ

| 書き方 | 意味 |
|---|---|
| `.NumberFormat = "#,##0"` | 3桁ごとにカンマを付ける（42582940 → 42,582,940） |
| `.NumberFormat = "yyyy/mm/dd"` | 日付を 2025/01/02 の形で表示する |
| `.Font.Bold = True` | 太字にする |
| `.Interior.Color = RGB(221, 235, 247)` | 背景を薄い青にする（RGB は赤・緑・青を 0〜255 で指定） |
| `.HorizontalAlignment = xlCenter` | 中央にそろえる |
| `.Borders.LineStyle = xlContinuous` | 罫線を引く |
| `.Columns.AutoFit` | 列の幅を中身に合わせる |
| `.ClearContents` | 値と数式だけを消す（書式は残る） |
| `.Clear` | 値も書式もすべて消す |

#### まとめのコード：担当者別の受注件数の表を作る

ここまでの内容をすべて使ったコードです。orders シートを読んで、「担当者別」シートに担当者ごとの受注件数の表を作ります。

```vba
Option Explicit

' orders シートの担当者（D列）ごとに受注件数を数え、
' 「担当者別」シートに表を作る
Sub CountOrdersByRep()
    Dim wsOrders As Worksheet
    Dim wsOut As Worksheet
    Dim reps As Variant
    Dim lastRow As Long
    Dim i As Long
    Dim j As Long
    Dim orderCount As Long
    Dim outRow As Long

    Set wsOrders = ThisWorkbook.Worksheets("orders")
    Set wsOut = ThisWorkbook.Worksheets("担当者別")     ' あらかじめ作っておいたシート

    reps = Array("佐藤", "鈴木", "高橋", "田中", "伊藤", "渡辺")
    lastRow = wsOrders.Cells(wsOrders.Rows.Count, 1).End(xlUp).Row

    ' 前回の結果を消して、見出しを書く
    wsOut.Cells.Clear
    wsOut.Range("A1").Value = "担当者"
    wsOut.Range("B1").Value = "受注件数"

    outRow = 2
    For j = LBound(reps) To UBound(reps)        ' 担当者ごとに
        orderCount = 0
        For i = 2 To lastRow                    ' 全部の行を見て数える
            If wsOrders.Cells(i, 4).Value = reps(j) Then
                orderCount = orderCount + 1
            End If
        Next i
        wsOut.Cells(outRow, 1).Value = reps(j)
        wsOut.Cells(outRow, 2).Value = orderCount
        outRow = outRow + 1
    Next j

    ' 合計の行
    wsOut.Cells(outRow, 1).Value = "合計"
    wsOut.Cells(outRow, 2).Value = "=SUM(B2:B" & (outRow - 1) & ")"

    ' 書式
    With wsOut
        .Range("A1:B1").Font.Bold = True
        .Range("A1:B1").Interior.Color = RGB(221, 235, 247)
        .Range("B2:B" & outRow).NumberFormat = "#,##0"
        .Range("A1:B" & outRow).Borders.LineStyle = xlContinuous
        .Columns("A:B").AutoFit
    End With
End Sub
```

- `Array(…)` は、いくつかの値をまとめた **配列** を作ります。`reps(0)` が `"佐藤"`、`reps(5)` が `"渡辺"` です
- `LBound(reps)`・`UBound(reps)` は、配列の最初と最後の番号（0 と 5）です
- `"=SUM(B2:B" & (outRow - 1) & ")"` は、文字列をつないで `=SUM(B2:B7)` という数式を作っています

実行すると、「担当者別」シートは次のようになります。

| | A | B |
|---|---|---|
| 1 | 担当者 | 受注件数 |
| 2 | 佐藤 | 207 |
| 3 | 鈴木 | 209 |
| 4 | 高橋 | 139 |
| 5 | 田中 | 136 |
| 6 | 伊藤 | 170 |
| 7 | 渡辺 | 139 |
| 8 | 合計 | 1,000 |

> 担当者が6人なら、担当者ごとに1,000行を見るので、合わせて6,000回の比較をしています。このくらいなら一瞬で終わりますが、データが数十万行になると遅くなります。速くする方法（配列にまとめて読む、Dictionary で数える）は #3 で学びます。また、件数を数えるだけなら、ワークシート関数の COUNTIF を使う方法もあります。

---

## 【14:30-16:00】 セクション4: コード読解

### 4.1 コードを読むときの手順（14:30-14:40）

既存のマクロを調べるときや、問題を解くときは、次の順番で読みます。

1. **どのシート・どのセルを読んで、どこに書くか** を探す（`Worksheets("…")`、`Range`、`Cells`）
2. **変数の一覧** を見る（`Dim`）。型と、初期値（0 や `""`）を確認する
3. **繰り返しの範囲** を見る（`For i = 2 To …`、`Do While …`）。最初と最後の値、途中で抜ける条件（`Exit For`）を確認する
4. **条件分岐** を見る（`If`、`Select Case`）。上から順に判定されることに注意する
5. 小さなデータで、**変数の値の変化を表にして** 追いかける（トレース）

トレースの表の例（2.5 の `CountUntilBlank` を、products シートの最後のほうで追う）：

| r | `ws.Cells(r, 1).Value` | 条件 `<> ""` | 次の r |
|---|---|---|---|
| 30 | P029 | 成り立つ | 31 |
| 31 | P030 | 成り立つ | 32 |
| 32 | （空） | 成り立たない → 終わる | — |

### 4.2 出力を予測する問題（14:40-15:30）

「この回で使うデータ」の表を見ながら、各コードの結果を予測してください。いずれもモジュールの先頭に `Option Explicit` がある前提です。

#### 問題1：数量が30以上の明細（For と If）

```vba
Sub CountLargeQuantity()
    Dim ws As Worksheet
    Dim i As Long
    Dim cnt As Long
    Dim total As Long

    Set ws = ThisWorkbook.Worksheets("order_items")
    For i = 2 To 11
        If ws.Cells(i, 4).Value >= 30 Then
            cnt = cnt + 1
            total = total + ws.Cells(i, 5).Value
        End If
    Next i
    MsgBox cnt & "件、" & Format(total, "#,##0") & "円"
End Sub
```

メッセージには何と表示されますか。

<details markdown>
<summary>解答</summary>

**`3件、52,280円`**

| i | 数量（D列） | 30以上か | cnt | total |
|---|---|---|---|---|
| 2 | 12 | いいえ | 0 | 0 |
| 3 | 26 | いいえ | 0 | 0 |
| 4 | 5 | いいえ | 0 | 0 |
| 5 | 34 | はい | 1 | 27,200 |
| 6 | 15 | いいえ | 1 | 27,200 |
| 7 | 22 | いいえ | 1 | 27,200 |
| 8 | 10 | いいえ | 1 | 27,200 |
| 9 | 39 | はい | 2 | 35,780 |
| 10 | 30 | はい（30 も含む） | 3 | 52,280 |
| 11 | 18 | いいえ | 3 | 52,280 |

- `>=` は「以上」なので、10行目の 30 も数えます
- `Format(total, "#,##0")` で 3桁ごとのカンマが付きます

</details>

#### 問題2：金額のランク分け（Select Case）

```vba
Sub RankAmount()
    Dim ws As Worksheet
    Dim i As Long
    Dim amount As Long

    Set ws = ThisWorkbook.Worksheets("order_items")
    For i = 2 To 6
        amount = ws.Cells(i, 5).Value
        Select Case amount
            Case Is >= 20000
                ws.Cells(i, 6).Value = "A"
            Case Is >= 10000
                ws.Cells(i, 6).Value = "B"
            Case 1000 To 9999
                ws.Cells(i, 6).Value = "C"
            Case Else
                ws.Cells(i, 6).Value = "D"
        End Select
    Next i
End Sub
```

実行した後、F2〜F6 セルには何が入りますか。

<details markdown>
<summary>解答</summary>

| セル | 金額（E列） | 当てはまる Case | 値 |
|---|---|---|---|
| F2 | 10,800 | `Is >= 10000`（`Is >= 20000` には当てはまらない） | **B** |
| F3 | 3,120 | `1000 To 9999` | **C** |
| F4 | 750 | `Case Else` | **D** |
| F5 | 27,200 | `Is >= 20000` | **A** |
| F6 | 1,350 | `1000 To 9999` | **C** |

- Select Case も上から順に調べ、**最初に当てはまった Case だけ** を実行します。27,200 は `Is >= 10000` にも当てはまりますが、先に `Is >= 20000` に当てはまるので A になります
- `Cells(i, 6)` は F列です（6列目）

</details>

#### 問題3：最初の田中を探す（For Each と Exit For）

```vba
Sub FindFirstTanaka()
    Dim ws As Worksheet
    Dim cell As Range
    Dim itoCount As Long

    Set ws = ThisWorkbook.Worksheets("orders")
    For Each cell In ws.Range("D2:D16")
        If cell.Value = "田中" Then
            Debug.Print "田中の最初の行: " & cell.Row & "（" & cell.Offset(0, -3).Value & "）"
            Exit For
        End If
        If cell.Value = "伊藤" Then
            itoCount = itoCount + 1
        End If
    Next cell
    Debug.Print "伊藤の件数: " & itoCount
End Sub
```

イミディエイト ウィンドウには、何が表示されますか（2行）。

<details markdown>
<summary>解答</summary>

```text
田中の最初の行: 7（SO202500006）
伊藤の件数: 3
```

- D2 から順に見て、最初の田中は D7 です。`cell.Row` は 7、`cell.Offset(0, -3)` は同じ行の3列左の A7（受注番号 SO202500006）です
- `Exit For` で繰り返しを抜けるので、**8行目より下は見ません**。D2:D16 の中に伊藤は 6件（2・4・6・13・15・16行目）ありますが、数えられるのは7行目より前の **3件** だけです
- このコードの名前は「田中を探す」ですが、伊藤の件数は範囲全体の件数になっていません。**意図した処理かどうか** をコードの作者に確認すべき点です

</details>

#### 問題4：1つの受注の合計（Do While）

```vba
Sub SumOneOrder()
    Dim ws As Worksheet
    Dim r As Long
    Dim orderNo As String
    Dim total As Long

    Set ws = ThisWorkbook.Worksheets("order_items")
    orderNo = "SO202500003"

    r = 2
    Do While ws.Cells(r, 1).Value <> orderNo
        r = r + 1
    Loop

    Do While ws.Cells(r, 1).Value = orderNo
        total = total + ws.Cells(r, 5).Value
        r = r + 1
    Loop

    Debug.Print orderNo & " の合計: " & total & "、r = " & r
End Sub
```

（1）イミディエイト ウィンドウに何が表示されますか。
（2）`orderNo` を、存在しない受注番号（例：`"SO209900001"`）にすると、どうなりますか。

<details markdown>
<summary>解答</summary>

（1）**`SO202500003 の合計: 43950、r = 8`**

| 段階 | r | A列 | 処理 |
|---|---|---|---|
| 1つめの Do While | 2 | SO202500001 | 違うので r を増やす |
| | 3 | SO202500001 | 違うので r を増やす |
| | 4 | SO202500002 | 違うので r を増やす |
| | 5 | SO202500003 | 等しいので抜ける |
| 2つめの Do While | 5 | SO202500003 | total = 27,200 |
| | 6 | SO202500003 | total = 28,550 |
| | 7 | SO202500003 | total = 43,950 |
| | 8 | SO202500004 | 違うので抜ける |

- 最後に `r = r + 1` をしてから条件を調べるので、抜けたときの r は **8**（次の受注の行）です
- `Format` を使っていないので、カンマは付きません

（2）1つめの Do While が、一致する行を見つけられずに、空の行を過ぎても `r` を増やし続けます。シートの最後の行（1,048,576行目）を越えたところでエラーで止まるまで、長い時間がかかります。**見つからなかったときに止まる条件**（例：`Do While ws.Cells(r, 1).Value <> orderNo And ws.Cells(r, 1).Value <> ""`）を入れるのが正しい書き方です。

</details>

### 4.3 間違いを探す問題（15:30-16:00）

#### 問題5：金額の合計が出ない

order_items シートの金額（E列）をすべて合計するつもりで、次のコードを書きました。このモジュールには `Option Explicit` が **ありません**。

```vba
Sub SumAllAmount()
    Dim ws As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim total As Integer

    Set ws = ThisWorkbook.Worksheets("order_items")
    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    For i = 1 To lastRow
        totl = total + ws.Cells(i, 5).Value
    Next i
    MsgBox "金額の合計: " & total
End Sub
```

（1）このまま実行すると、どうなりますか。
（2）間違いを3つ挙げ、直し方を書いてください。
（3）正しく直すと、合計はいくらになりますか。

<details markdown>
<summary>解答</summary>

（1）最初の繰り返し（`i = 1`）で、**「型が一致しません」のエラー** で止まります。1行目は見出しで、E1 の値は文字列 `amount` です。数と文字列は足し算できません。

（2）

| No | 間違い | 直し方 | 直さないとどうなるか |
|---|---|---|---|
| 1 | `For i = 1` で見出しの行から始めている | `For i = 2 To lastRow` にする | 型が一致しないエラー |
| 2 | `totl` のつづりの間違い。`Option Explicit` がないので、エラーにならず別の変数が作られる | `total = total + …` に直し、モジュールの先頭に `Option Explicit` を書く | エラーにならずに、**合計が 0 と表示される** |
| 3 | `total` が Integer（最大 32,767） | `Dim total As Long` にする | 合計が 32,767 を超えたところで **オーバーフロー** のエラー |

間違いは、1 → 2 → 3 の順に表に出てきます。1つ直すと次の間違いが現れるため、「直したのにまだ動かない」となりやすい例です。

（3）**42,582,940 円**（`Format(total, "#,##0")` を使えば `42,582,940` と表示されます）

直したコード：

```vba
Option Explicit

Sub SumAllAmount()
    Dim ws As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim total As Long

    Set ws = ThisWorkbook.Worksheets("order_items")
    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        total = total + ws.Cells(i, 5).Value
    Next i
    MsgBox "金額の合計: " & Format(total, "#,##0") & " 円"
End Sub
```

</details>

#### 問題6：鈴木のシートが空になる

orders シートから、担当者が鈴木の受注番号だけを「鈴木」シートに書き出すつもりで、次のコードを書きました。orders シートを開いた状態で実行します。

```vba
Option Explicit

Sub MakeSuzukiSheet()
    Dim wsNew As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim outRow As Long

    Set wsNew = Worksheets.Add
    wsNew.Name = "鈴木"
    lastRow = Cells(Rows.Count, 1).End(xlUp).Row
    outRow = 1
    For i = 2 To lastRow
        If Cells(i, 4).Value = "鈴木" Then
            wsNew.Cells(outRow, 1).Value = Cells(i, 1).Value
            outRow = outRow + 1
        End If
    Next i
End Sub
```

（1）1回目に実行すると、「鈴木」シートはどうなりますか。その理由は何ですか。
（2）同じブックでもう一度実行すると、どうなりますか。
（3）正しく動くように直してください。直したコードでは、「鈴木」シートに何件の受注番号が書き出されますか。

<details markdown>
<summary>解答</summary>

（1）**「鈴木」シートは空のまま** です（エラーにはなりません）。
`Worksheets.Add` でシートを追加すると、**追加したシートが ActiveSheet になります**。その後の `Cells(…)`・`Rows.Count` はシートを指定していないので、すべて空の「鈴木」シートを指します。`lastRow` は 1 になり、`For i = 2 To 1` は1回も実行されません。

（2）`wsNew.Name = "鈴木"` で、**同じ名前のシートがすでにあるためエラー** になります。エラーの前に `Worksheets.Add` は実行されているので、「Sheet2」のような名前のシートが1枚増えたまま残ります。

（3）直す点：

- orders シートを変数に入れ、すべての `Cells`・`Rows` にシートを付ける
- 同じ名前のシートがあれば、先に削除する（または、あれば中身を消して使う）
- 追加する場所を指定する（一番右）
- 1行目に見出しを書き、データは2行目から書く（見出しがないと、後で読む人が何の列かわからない）

```vba
Option Explicit

Sub MakeSuzukiSheet()
    Dim wsOrders As Worksheet
    Dim wsNew As Worksheet
    Dim ws As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim outRow As Long

    Set wsOrders = ThisWorkbook.Worksheets("orders")

    ' 「鈴木」シートがすでにあれば削除する
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name = "鈴木" Then
            Application.DisplayAlerts = False
            ws.Delete
            Application.DisplayAlerts = True
            Exit For
        End If
    Next ws

    Set wsNew = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
    wsNew.Name = "鈴木"
    wsNew.Range("A1").Value = "order_no"

    lastRow = wsOrders.Cells(wsOrders.Rows.Count, 1).End(xlUp).Row
    outRow = 2
    For i = 2 To lastRow
        If wsOrders.Cells(i, 4).Value = "鈴木" Then
            wsNew.Cells(outRow, 1).Value = wsOrders.Cells(i, 1).Value
            outRow = outRow + 1
        End If
    Next i
End Sub
```

書き出される件数は **209件** です（A2〜A210）。

</details>

> **問題6 は、実務で最もよく見る不具合の1つです。** 「自分のパソコンでは動いたのに、ほかの人が使うと動かない」という相談の多くは、ActiveSheet・ActiveWorkbook に頼ったコードが原因です。

---

## 【16:00-18:00】 課題

### 課題1: 担当者別のシートを作るマクロの空欄を埋める（60分）

#### 処理仕様

| 項目 | 内容 |
|---|---|
| 目的 | 営業事務が毎週行っている「受注一覧を担当者ごとのシートに分ける」作業（#1 の課題の E7）を自動化する |
| 入力 | 「売上一覧」シート（下の表） |
| 出力 | 担当者ごとのシート（佐藤・鈴木・高橋・田中・伊藤・渡辺）。シートはブックの一番右に追加する |
| 出力の形 | 1行目に「売上一覧」と同じ見出し。2行目からその担当者の行。最後の行の D列に「合計」、E列に金額の合計。E列は 3桁ごとのカンマを付ける |
| 再実行 | 担当者のシートがすでにあれば、削除してから作り直す |
| 終わったとき | 「担当者別のシートを作りました」とメッセージを出す |

「売上一覧」シートは、orders シートに、受注ごとの金額の合計（order_items の金額を受注番号ごとに合計したもの。例：E2 に `=SUMIFS(order_items!E:E, order_items!A:A, A2)`）を加え、値として貼り付けたものです。

| 列 | A | B | C | D | E |
|---|---|---|---|---|---|
| 1行目（見出し） | 受注番号 | 受注日 | 顧客コード | 担当者 | 金額 |
| 2行目 | SO202500001 | 2025/01/02 | C011 | 伊藤 | 13920 |
| 3行目 | SO202500002 | 2025/01/03 | C015 | 高橋 | 750 |
| 4行目 | SO202500003 | 2025/01/03 | C017 | 伊藤 | 43950 |
| … | （1,001行目まで、全1,000件） | | | | |

#### やること

次のコードの【①】〜【⑨】に入るコードを書いてください。

```vba
Option Explicit

' 「売上一覧」シートを、担当者ごとのシートに分ける
Sub SplitSalesByRep()
    Dim src As Worksheet          ' 売上一覧
    Dim dst As Worksheet          ' 担当者のシート
    Dim reps As Variant
    Dim rep As Variant
    Dim lastRow As Long
    Dim i As Long
    Dim outRow As Long
    Dim total As Long

    Set src = ThisWorkbook.Worksheets("売上一覧")
    lastRow = 【①】
    reps = Array("佐藤", "鈴木", "高橋", "田中", "伊藤", "渡辺")

    ' 前回作ったシートを削除する
    【②】
    For Each rep In reps
        If SheetExists(CStr(rep)) Then
            ThisWorkbook.Worksheets(CStr(rep)).Delete
        End If
    Next rep
    Application.DisplayAlerts = True

    ' 担当者ごとにシートを作る
    For Each rep In reps
        Set dst = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(【③】))
        【④】
        dst.Range("A1:E1").Value = src.Range("A1:E1").Value     ' 見出し

        outRow = 2
        total = 0
        For i = 【⑤】
            If 【⑥】 Then
                dst.Range(dst.Cells(outRow, 1), dst.Cells(outRow, 5)).Value = _
                    src.Range(src.Cells(i, 1), src.Cells(i, 5)).Value
                total = total + src.Cells(i, 5).Value
                【⑦】
            End If
        Next i

        dst.Cells(outRow, 4).Value = "合計"
        dst.Cells(outRow, 5).Value = total
        dst.Range("B2:B" & outRow).NumberFormat = "yyyy/mm/dd"
        【⑧】
        dst.Range("A1:E1").Font.Bold = True
        dst.Columns("A:E").AutoFit
    Next rep

    MsgBox "担当者別のシートを作りました"
End Sub

' 指定した名前のシートが、このブックにあれば True を返す
Function SheetExists(sheetName As String) As Boolean
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name = sheetName Then
            【⑨】
            Exit Function
        End If
    Next ws
    SheetExists = False
End Function
```

また、実行した後の各シートの **データの件数** と **合計の金額** を予測してください（ヒント：#1 で見た担当者別の受注件数と同じ件数になります）。

<details markdown>
<summary>解答例</summary>

| 空欄 | コード | 説明 |
|---|---|---|
| ① | `src.Cells(src.Rows.Count, 1).End(xlUp).Row` | 最終行（1001） |
| ② | `Application.DisplayAlerts = False` | 削除の確認のメッセージを出さない |
| ③ | `ThisWorkbook.Worksheets.Count` | 一番右のシートの後ろに追加する |
| ④ | `dst.Name = rep` | シートに担当者の名前を付ける |
| ⑤ | `2 To lastRow` | 見出しを飛ばして2行目から |
| ⑥ | `src.Cells(i, 4).Value = rep` | D列（担当者）が、いま作っているシートの担当者か |
| ⑦ | `outRow = outRow + 1` | 書き込む行を1つ下にずらす |
| ⑧ | `dst.Range("E2:E" & outRow).NumberFormat = "#,##0"` | 金額と合計に 3桁ごとのカンマ |
| ⑨ | `SheetExists = True` | 見つかったら True を返して終わる |

**実行結果**

| シート | データの件数 | データの行 | 合計の行 | 合計の金額 |
|---|---|---|---|---|
| 佐藤 | 207 | 2〜208行目 | 209行目 | 8,443,930 |
| 鈴木 | 209 | 2〜210行目 | 211行目 | 7,981,180 |
| 高橋 | 139 | 2〜140行目 | 141行目 | 6,040,390 |
| 田中 | 136 | 2〜137行目 | 138行目 | 6,259,980 |
| 伊藤 | 170 | 2〜171行目 | 172行目 | 7,371,730 |
| 渡辺 | 139 | 2〜140行目 | 141行目 | 6,485,730 |
| 計 | 1,000 | | | 42,582,940 |

6人の合計 42,582,940 円は、問題5で求めた order_items の金額の合計と一致します。**分けた後の合計が、分ける前の合計と一致するか** を確かめるのは、データを加工する処理のテストの基本です。

**確認ポイント**

- [ ] ① で、シート（`src.`）を付けて最終行を求めたか
- [ ] ② と、ループの後の `Application.DisplayAlerts = True` が対になっていることに気づけたか
- [ ] ⑤ で見出しの行（1行目）を飛ばしたか
- [ ] ⑦ を `If` の中に書いたか（外に書くと、関係のない行の分まで空の行ができる）
- [ ] 合計の行の位置（データの最後の行の次）を、⑦ の動きから説明できるか

</details>

### 課題2: 読みにくいコードのレビュー（40分）

次のコードは動きますが、読みにくく、壊れやすい書き方になっています。ブックのシートは、左から orders、order_items、products の順に並んでいます。

```vba
Sub a()
Dim x, y, z
x = 2
Do While Sheets(2).Cells(x, 1) <> ""
If Sheets(2).Cells(x, 4) >= 50 Then
y = y + 1
z = z + Sheets(2).Cells(x, 5)
End If
x = x + 1
Loop
Sheets(1).Range("H1") = y
Sheets(1).Range("H2") = z
End Sub
```

1. このコードが何をしているかを、1〜2文で説明してください。実行すると H1・H2 に何が入るかも予測してください（数量の最大は 50 です。数量が 50 の明細は 39件、その金額の合計は 887,000 円です）
2. **変数名・インデント・コメント** の観点を中心に、問題点を挙げてください（ほかの観点で気づいたことも書いてかまいません）
3. 問題点を直したコードを書いてください

<details markdown>
<summary>解答例</summary>

**1. 何をしているか**

order_items シートの数量（D列）が 50 以上の明細の件数と金額の合計を求め、orders シートの H1 に件数、H2 に金額の合計を書き出しています。H1 は **39**、H2 は **887000** になります。

**2. 問題点**

| 観点 | 問題点 | 直し方 |
|---|---|---|
| 名前 | プロシージャ名 `a` では何をするかわからない | `CountLargeQuantityItems` など、処理がわかる名前にする |
| 名前 | 変数 `x`・`y`・`z` の意味がわからない | `r`（行）、`itemCount`、`totalAmount` |
| 型 | 型を書いていない（すべて Variant） | `As Long` を付ける |
| 宣言 | `Option Explicit` がない | モジュールの先頭に書く |
| インデント | `Do While`・`If` の中が字下げされておらず、どこまでが繰り返しかわからない | ブロックの中を4文字ずつ字下げする |
| コメント | 何のための処理か、50 が何かの説明がない | 処理の目的と、数字の意味をコメントに書く |
| 数字の直書き | `50`、`4`、`5` の意味がわからない | 定数（`Const`）にする |
| シートの指定 | `Sheets(2)`・`Sheets(1)` は並び順に頼っている。シートの順番を変えると別のシートを読む | `ThisWorkbook.Worksheets("order_items")` のように名前で指す |
| プロパティの省略 | `.Cells(x, 1)` の `.Value` を省略している | `.Value` を書く |
| 出力 | H1・H2 に数字だけが入り、何の数字かわからない。受注のシートに書くのも紛らわしい | 見出しを付ける。結果用のシートに書くことも検討する |

**3. 直したコード**

```vba
Option Explicit

' 受注明細のうち、数量が LARGE_QUANTITY 以上の明細の件数と金額の合計を求め、
' orders シートの G1:H2 に書き出す
Sub CountLargeQuantityItems()
    Const LARGE_QUANTITY As Long = 50   ' 大口とみなす数量
    Const COL_QUANTITY As Long = 4      ' D列：数量
    Const COL_AMOUNT As Long = 5        ' E列：金額

    Dim wsItems As Worksheet
    Dim wsOut As Worksheet
    Dim r As Long
    Dim itemCount As Long
    Dim totalAmount As Long

    Set wsItems = ThisWorkbook.Worksheets("order_items")
    Set wsOut = ThisWorkbook.Worksheets("orders")

    r = 2   ' 1行目は見出しなので2行目から
    Do While wsItems.Cells(r, 1).Value <> ""
        If wsItems.Cells(r, COL_QUANTITY).Value >= LARGE_QUANTITY Then
            itemCount = itemCount + 1
            totalAmount = totalAmount + wsItems.Cells(r, COL_AMOUNT).Value
        End If
        r = r + 1
    Loop

    wsOut.Range("G1").Value = "大口の明細の件数"
    wsOut.Range("H1").Value = itemCount
    wsOut.Range("G2").Value = "大口の明細の金額"
    wsOut.Range("H2").Value = totalAmount
    wsOut.Range("H2").NumberFormat = "#,##0"
End Sub
```

**確認ポイント**

- [ ] 直す前と直した後で、**結果（39 と 887,000）が変わらない** ことを確かめたか（レビューで直すのは読みやすさで、動きは変えない）
- [ ] `Sheets(2)` が並び順に頼っている危険に気づけたか
- [ ] 数字の直書き（50、4、5）を定数にしたか

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 今回の内容で、一番大事だと思ったことを3行でまとめる
2. コード読解の問題1〜6で、予測を間違えたものと、その理由
3. 文法や用語で、よくわからなかったものを書き出す（次回の最初に確認する）

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 既存のマクロの調査 | 「このマクロは何をしているのか」を調べる。プロジェクト エクスプローラーでモジュールを探し、読むシート・書くシート・繰り返しの範囲を追う |
| 改修 | 「担当者が1人増えた」「列が1つ増えた」などの変更に合わせて、配列や列の番号を直す。定数にしておくと直す場所が1か所で済む |
| 不具合の対応 | 「ほかの人のパソコンでは動かない」「急に止まるようになった」を、ActiveSheet への依存・型のあふれ・見出しの行などの観点で調べる |
| テスト | 処理の前と後で、件数と合計が一致するかを確かめる。空のデータ、1件だけのデータ、同じ処理の2回目の実行も試す |
| 新規の自動化 | マクロの記録で書き方を調べ、Select を使わない形に書き直して、繰り返しと条件分岐を加える |
| 移行の調査 | Excel マクロを RPA・ローコード・データ基盤に移すとき、まず今のマクロの処理を読んで仕様を書き出す |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えるなど、読み手が区別できるようにしてください。この回は座学とコード読解なので、実際に動かしていない場合は「座学で学習」と書きます。

- Excel VBA の基本文法（変数・データ型・条件分岐・繰り返し・Sub／Function）の理解（研修、座学で学習）
- Excel VBA によるセル・シート・ブックの操作のコード読解（研修、座学で学習）
- 既存の VBA のコードレビュー（命名・インデント・コメント・シートの指定）と不具合の原因の特定（研修での演習）
- 担当者別のシートを作成するマクロの処理仕様の読解と実装（研修での演習。手元で動かした場合は「研修で実装・動作確認」）

---

## 今回のまとめ

### 学習した内容

#### マクロの仕組み
- マクロ・VBA・VBE の関係、マクロの記録の使い方と、記録されたコードの特徴
- VBE の画面構成（プロジェクト エクスプローラー、コード ウィンドウ、イミディエイト ウィンドウ など）
- モジュールの種類、Sub と Function
- .xlsx と .xlsm、マクロのセキュリティの警告

#### VBA の文法
- 変数とデータ型（Long・String・Date・Variant など）、初期値
- Option Explicit、定数（Const）、演算子
- If・Select Case、For・For Each・Do While、Exit For

#### Excel の操作
- オブジェクト・プロパティ・メソッド、Set、With
- ThisWorkbook と ActiveWorkbook・ActiveSheet の違い
- Range・Cells・Offset・Resize、シートの追加・削除、ブックを開く・閉じる
- 最終行の求め方（`Cells(Rows.Count, 1).End(xlUp).Row`）
- 値（Value・Text）と書式（NumberFormat・Font・Interior・Borders）

### 重要なポイント

1. **Option Explicit を必ず書く** — つづりの間違いが、エラーではなく「間違った結果」になるのを防ぐ
2. **整数は Long を使う** — Integer は 32,767 を超えるとオーバーフローする
3. **シートを必ず指定する** — ActiveSheet に頼ったコードは、実行したときの状態で結果が変わる
4. **見出しの行と最終行を意識する** — 繰り返しは2行目から、最終行は必ず値が入る列で求める
5. **件数と合計で確かめる** — 処理の前と後で件数・合計が一致するかを見るのが、テストの基本

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| `Cells(5, 4)` と `Range("D5")` の順番が逆に見える | Cells は（行, 列）、Range は列の文字＋行の数。どちらも D5 |
| `=` が「入れる」と「比べる」の2つの意味で出てくる | 文の始めの `変数 = 値` は入れる。`If` や `Do While` の条件の中は比べる |
| `Set` を付けるか付けないか迷う | シートやセルなど **オブジェクト** を変数に入れるときだけ `Set` を付ける。数や文字列には付けない |
| マクロの記録のコードをそのまま使ってしまう | Select・Selection をなくし、シートを指定し、場所を最終行から求める形に書き直す |
| 自分のパソコンでは動くのに、ほかの人だと動かない | ActiveSheet・ActiveWorkbook・`Sheets(1)` などに頼っていないかを見る |
| Do While が終わらない | 条件を変える行（`r = r + 1`）があるか、見つからないときに止まる条件があるかを確認する |
| Web 版の Excel でマクロが動かない | Web 版では VBA は作成・実行・編集できない。デスクトップアプリで開く |

### 次回の予告

次回（#3）は、Excel VBA の2回目です。[Excel VBA②：実践的なマクロ](02_VBA_Practice.md)

- フォルダの中のファイルをまとめて処理する、CSV を読み書きする
- 配列と Dictionary を使った速い集計
- テンプレートのシートから帳票（請求書）を作り、PDF で出力する
- エラー処理（On Error）と入力チェック、保守しやすい書き方

今回の課題で作った「担当者ごとに分ける」処理を、より速く、壊れにくく、直しやすい形にしていきます。
