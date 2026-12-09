# Excel VBA②：実践的なマクロ

> **#3** ／ 講義6時間 + 課題2時間
> 前提知識: [Excel VBA①：基本文法](01_VBA_Basics.md)（#2）

!!! env "使用する環境（確認日：2026-12-09）"
    - 前回（#2）と同じです。VBA が動く環境と注意は [#2 の冒頭](01_VBA_Basics.md) を参照してください
    - 今回も**座学＋コード読解**です。Excel のデスクトップアプリ（Windows 版）が手元にある人は、コードを実際に動かしてかまいません（必須ではありません）
    - 今回のコードは **Windows 版の Excel** を前提にしています。Mac 版の Excel との違いは「1.6 Mac 版の Excel との違い」で説明します

## 今回のスケジュール（8時間）

| 時間 | 内容 | 対応セクション |
|---|---|---|
| **9:00-10:30** | フォルダ内のファイルの一括処理、CSV の読み込み、配列と Dictionary を使った集計 | セクション1 |
| **10:30-12:00** | 帳票の作成（テンプレートシートのコピー、印刷範囲、PDF 出力） | セクション2 |
| **12:00-13:00** | 昼休憩 | — |
| **13:00-14:30** | エラー処理、入力チェック、処理の進み具合の表示、画面の更新を止めて速くする | セクション3 |
| **14:30-16:00** | 保守しやすい書き方、マクロの仕様書と変更履歴、他の手段との比較 | セクション4 |
| **16:00-18:00** | 課題 | — |

## この回のゴール

- フォルダ内の複数の CSV を読み込み、Dictionary で集計するコードを読み、結果を予測できる
- テンプレートシートから帳票を作り、PDF で出力するコードの流れを説明できる
- エラー処理（On Error）と入力チェックの書き方、後片付けが必要な理由を説明できる
- 保守しやすいマクロの書き方（設定シート、定数、処理の分割）を説明できる
- マクロの処理仕様書を書き、チェックリストでコードをレビューできる

---

## はじめに：この回の題材

前回は、1つのシートの中でセルを読み書きするコードを読みました。
実務のマクロは、それより一回り大きな仕事をします。**「ファイルを集めて、まとめて、帳票にして、配る」**という流れです。

前回の課題では、`売上一覧` シートを担当者ごとのシートに分けるマクロを読みました（[#2](01_VBA_Basics.md)）。あのコードは、担当者ごとに全1,000行を見直すため、6人なら6,000回の比較をしていました。
今回は、**データを1回読むだけで担当者ごとにまとめる**方法（配列と Dictionary）から始め、帳票の PDF 出力、エラー処理へと進んで、前回の処理を**速く、壊れにくく、直しやすい**形にしていきます。

題材は、架空の会社**サンプル商事株式会社**（事務用品・OA用品の卸売）の営業事務の月末業務です。

| 項目 | 内容 |
|---|---|
| 今の業務 | 販売管理システムから、月ごとの受注明細を CSV で出力する。営業事務の担当者が Excel で開き、担当者別に金額を集計し、顧客ごとに請求書を Word で作って PDF にする |
| かかっている時間 | 月末に約2日（顧客は月に約30社） |
| 困っていること | 手で写すので、金額の写し間違いが年に数回ある。担当者が休むと作業が止まる |
| 作るマクロ | ①フォルダ内の CSV を読み、担当者別に集計する　②顧客ごとの請求書を PDF で出力する |

```mermaid
flowchart LR
  A["販売管理システム"] -->|"月ごとに出力"| B["受注明細CSV<br>2026-08.csv<br>2026-09.csv<br>2026-10.csv"]
  B --> C["マクロ①<br>担当者別に集計"]
  B --> D["マクロ②<br>顧客ごとの請求書"]
  C --> E["担当者別シート"]
  D --> F["請求書PDF<br>（顧客の数だけ）"]
```

### 受注明細 CSV の形

販売管理システムが出力する CSV は、次の11列です。文字コードは **UTF-8**、1行目は見出しです。

| 列 | 見出し | 例 |
|---|---|---|
| 1 | 受注番号 | SO202600464 |
| 2 | 行番号 | 1 |
| 3 | 受注日 | 2026-10-01 |
| 4 | 顧客コード | C025 |
| 5 | 顧客名 | わかばストア |
| 6 | 担当者 | 佐藤 |
| 7 | 商品コード | P004 |
| 8 | 商品名 | シャープペンシル 0.5mm |
| 9 | 単価 | 350 |
| 10 | 数量 | 18 |
| 11 | 金額 | 6300 |

`2026-10.csv` の先頭は次のようになっています（中身は、このコースの共通サンプルデータ [orders.csv](https://techxdevhub.github.io/automation-lessons/assets/data/orders.csv)・[order_items.csv](https://techxdevhub.github.io/automation-lessons/assets/data/order_items.csv) などを結合したものです）。

```text
受注番号,行番号,受注日,顧客コード,顧客名,担当者,商品コード,商品名,単価,数量,金額
SO202600464,1,2026-10-01,C025,わかばストア,佐藤,P004,シャープペンシル 0.5mm,350,18,6300
SO202600464,2,2026-10-01,C025,わかばストア,佐藤,P026,マウス 無線,2200,3,6600
SO202600465,1,2026-10-02,C032,かえでメディカル,鈴木,P025,USBメモリ 64GB,1500,9,13500
SO202600466,1,2026-10-02,C035,つばさストア,伊藤,P012,レポート用紙 A4,280,14,3920
```

各ファイルの件数は次のとおりです。

| ファイル | 受注の数 | 明細の行数 | 金額の合計 |
|---|---|---|---|
| 2026-08.csv | 49 | 125 | 2,086,900 |
| 2026-09.csv | 55 | 148 | 2,658,130 |
| 2026-10.csv | 57 | 156 | 2,228,650 |

### 設定シート

今回のマクロは、前回の `受注データ.xlsm`（シート `orders`・`order_items`・`products`）に、`設定`・`担当者別`・`請求書テンプレート` のシートと、新しいモジュールを加えて使う想定です。

`設定` シートは、利用者が値を書き換えるためのシートです。
フォルダの場所や対象の月をコードに直接書かないのは、セクション4で説明する「保守しやすさ」のためです。

| セル | 項目 | 値の例 |
|---|---|---|
| B2 | 入力フォルダ | `C:\work\受注明細` |
| B3 | 出力フォルダ | `C:\work\請求書` |
| B4 | 対象年月 | `2026-10`（セルの表示形式は「文字列」） |
| B5 | 請求日 | `2026/10/31` |

---

## 【9:00-10:30】 セクション1: ファイルの一括処理と集計

### 1.1 一括処理の全体像（9:00-9:10）

「フォルダの中の CSV をすべて読んで集計する」処理は、どの言語で書いても次の形になります。

```mermaid
flowchart TB
  A["フォルダの中の最初のファイル名を取る"] --> B{"ファイルがある？"}
  B -- "ある" --> C["ファイルを読み込む"]
  C --> D["1行ずつ取り出して集計に足す"]
  D --> E["次のファイル名を取る"]
  E --> B
  B -- "ない" --> F["集計結果をシートに書き出す"]
```

ポイントは3つです。

1. **ファイル名の一覧を取る**（VBA では `Dir` 関数）
2. **1ファイルを読み込む**（今回は UTF-8 の CSV を読む関数を自作する）
3. **キーごとに足し込む**（Dictionary を使う）

### 1.2 Dir 関数でファイル名を順に取る（9:10-9:25）

`Dir` 関数は、条件に合うファイル名を**1つずつ**返します。

- 1回目は、探す条件（フォルダとファイル名のパターン）を渡して呼ぶ：`Dir("C:\work\受注明細\*.csv")`
- 2回目以降は、**引数なし**で呼ぶ：`Dir()`。前回の続きの、次のファイル名が返る
- もうファイルがないときは、空の文字列 `""` が返る

```vba
Option Explicit

Public Sub ファイル名を表示する()
    Dim folderPath As String
    Dim fileName As String

    folderPath = "C:\work\受注明細\"
    fileName = Dir(folderPath & "*.csv")   ' 1回目：条件を渡す
    Do While fileName <> ""
        Debug.Print fileName               ' イミディエイトウィンドウに表示する
        fileName = Dir()                   ' 2回目以降：引数なし
    Loop
End Sub
```

実行すると、イミディエイトウィンドウに次のように表示されます。

```text
2026-08.csv
2026-09.csv
2026-10.csv
```

!!! warning "Dir の注意点"
    - 返るのは**ファイル名だけ**です（フォルダの部分は付かない）。開くときは `folderPath & fileName` のようにつなぎます
    - 返る順番は保証されていません。順番が大事な処理では、いったん配列に集めて並べ替えます
    - ループの途中で、**別の条件で `Dir` を呼び直すと、続きがわからなくなります**（1.7 の演習で確認します）

公式のリファレンス：[Dir 関数](https://learn.microsoft.com/ja-jp/office/vba/language/reference/user-interface-help/dir-function)

### 1.3 UTF-8 の CSV を読み込む（9:25-9:45）

CSV を Excel で開く方法はいくつかありますが、**文字コード**に気をつける必要があります。

| 方法 | 特徴 |
|---|---|
| `Workbooks.Open` で CSV を開く | 手軽。ただし日本語版の Excel では、BOM（文字コードの目印）がない UTF-8 の CSV が**文字化け**することがある。`C001` のようなコードや日付が、勝手に別の形に変わることもある |
| `Open ... For Input` と `Line Input` で1行ずつ読む | VBA の昔からの書き方。Windows 版では文字コードが Shift_JIS（ANSI）として読まれるため、UTF-8 だと日本語が文字化けする |
| `ADODB.Stream` で文字コードを指定して読む | Windows の部品（ADO）を使う。`Charset = "UTF-8"` と指定でき、文字化けしない |

今回は3つ目の方法で、**CSV を読み、見出しを除いた2次元配列で返す関数**を作ります。

```vba
' ===== 受注明細CSV の列の位置（1始まり）=====
Private Const COL_ORDER_NO As Long = 1     ' 受注番号
Private Const COL_LINE_NO As Long = 2      ' 行番号
Private Const COL_ORDER_DATE As Long = 3   ' 受注日
Private Const COL_CUST_CODE As Long = 4    ' 顧客コード
Private Const COL_CUST_NAME As Long = 5    ' 顧客名
Private Const COL_REP As Long = 6          ' 担当者
Private Const COL_PROD_CODE As Long = 7    ' 商品コード
Private Const COL_PROD_NAME As Long = 8    ' 商品名
Private Const COL_UNIT_PRICE As Long = 9   ' 単価
Private Const COL_QTY As Long = 10         ' 数量
Private Const COL_AMOUNT As Long = 11      ' 金額
Private Const COL_COUNT As Long = 11       ' 列の数

' UTF-8 の CSV を読み、見出しを除いた2次元配列（行・列とも1始まり）を返す
' データが1行もないときは Empty を返す
' 注意：値の中にカンマや改行を含む CSV には対応していない
Private Function ReadCsv(ByVal filePath As String) As Variant
    Dim stream As Object
    Dim content As String
    Dim lines As Variant
    Dim fields As Variant
    Dim result() As Variant
    Dim rowCount As Long
    Dim i As Long, r As Long, c As Long

    ' 1. ファイル全体を UTF-8 として読む
    Set stream = CreateObject("ADODB.Stream")
    stream.Type = 2                 ' 2 = テキストとして扱う
    stream.Charset = "UTF-8"
    stream.Open
    stream.LoadFromFile filePath
    content = stream.ReadText(-1)   ' -1 = 最後まで全部読む
    stream.Close

    ' 2. 改行で区切って、行の配列にする（CRLF と LF の両方に対応する）
    content = Replace(content, vbCrLf, vbLf)
    lines = Split(content, vbLf)    ' lines(0) が見出しの行

    ' 3. 空でないデータ行を数える
    For i = 1 To UBound(lines)
        If Len(lines(i)) > 0 Then rowCount = rowCount + 1
    Next i
    If rowCount = 0 Then
        ReadCsv = Empty
        Exit Function
    End If

    ' 4. カンマで区切って、2次元配列に詰める
    ReDim result(1 To rowCount, 1 To COL_COUNT)
    For i = 1 To UBound(lines)
        If Len(lines(i)) > 0 Then
            fields = Split(lines(i), ",")           ' fields は0始まり
            If UBound(fields) + 1 <> COL_COUNT Then
                Err.Raise vbObjectError + 1, "ReadCsv", _
                    filePath & " の " & (i + 1) & " 行目の列の数が " & COL_COUNT & " ではありません"
            End If
            r = r + 1
            For c = 1 To COL_COUNT
                result(r, c) = fields(c - 1)
            Next c
        End If
    Next i

    ReadCsv = result
End Function
```

読むときのポイントです。

- `Split(文字列, 区切り)` は、**0始まり**の配列を返します。`lines(0)` は見出しなので、ループは `1` から始めています
- 戻り値の2次元配列は**1始まり**にそろえました。`result(3, COL_AMOUNT)` は「3件目の明細の金額」です。シートの `Range.Value` で取った配列も1始まりなので、同じ感覚で読めます
- 列の位置は、`11` のような数字ではなく、`COL_AMOUNT` のような**定数**で書いています。CSV の列が増えたときは、定数を直すだけですみます
- 配列の中身はすべて**文字列**です。計算するときは `CLng(...)` で数値に変えます
- 列の数が合わない行があると、`Err.Raise` で**わざとエラーを起こして**処理を止めます。おかしなデータのまま集計を続けないためです（セクション3で詳しく扱います）

公式のリファレンス：[Stream オブジェクト（ADO）](https://learn.microsoft.com/ja-jp/sql/ado/reference/ado-api/stream-object-ado)

### 1.4 配列で処理すると速い理由（9:45-9:55）

セルを1つずつ読み書きすると、そのたびに VBA と Excel の本体の間でやり取りが発生し、遅くなります。

| 書き方 | 1万行×11列を処理するときのやり取りの回数 |
|---|---|
| `Cells(r, c).Value` で1セルずつ読む | 11万回 |
| `Range("A1:K10000").Value` で配列に一度に読み、配列の上で処理する | 1回 |

```vba
Dim data As Variant
data = Worksheets("明細").Range("A1:K10000").Value   ' 1回で読み込む（1始まりの2次元配列）
' …配列 data の上で計算する…
Worksheets("結果").Range("A1:K10000").Value = data   ' 1回で書き込む
```

**「まとめて読む → 配列で計算 → まとめて書く」**が、速いマクロの基本形です。

### 1.5 Dictionary：キーごとに値をためる（9:55-10:15）

**Dictionary（辞書）**は、「キー」と「値」の組を覚えておく入れ物です。
「担当者ごとの合計」「顧客ごとの明細の一覧」のように、**何かごとにまとめる**処理で使います。

| 操作 | 書き方 | 意味 |
|---|---|---|
| 作る | `Set d = CreateObject("Scripting.Dictionary")` | 空の辞書を作る |
| 追加 | `d.Add "佐藤", 0` | キー「佐藤」、値 0 を追加。**同じキーがあるとエラー** |
| ある？ | `d.Exists("佐藤")` | キーがあれば True |
| 読む・書く | `d("佐藤")` / `d("佐藤") = 100` | キーの値を読む・書き換える |
| 件数 | `d.Count` | キーの数 |
| キーの一覧 | `d.Keys` | キーの配列（0始まり）。`For Each` で回せる |
| 削除 | `d.Remove "佐藤"` / `d.RemoveAll` | 1件削除／全部削除 |

```mermaid
flowchart LR
  subgraph IN["CSV の行（担当者, 金額）"]
    R1["佐藤, 6300"]
    R2["佐藤, 6600"]
    R3["鈴木, 13500"]
    R4["伊藤, 3920"]
  end
  subgraph D["Dictionary"]
    K1["佐藤 → 12900"]
    K2["鈴木 → 13500"]
    K3["伊藤 → 3920"]
  end
  R1 --> K1
  R2 --> K1
  R3 --> K2
  R4 --> K3
```

!!! note "読むときに知っておくこと"
    - `d("高橋")` のように、**まだないキーを読むと、そのキーが値 Empty（空）で自動的に追加されます**。`d(k) = d(k) + 100` は、キーがなくてもエラーにならず、100 が入ります。短く書けますが、うっかりキーが増える原因にもなるので、`Exists` で確かめてから `Add` する書き方のほうが意図が伝わります
    - キーの大文字と小文字は、初期設定では**区別されます**（`"c001"` と `"C001"` は別のキー）
    - `Keys` は、追加した順に並びます

公式のリファレンス：[Dictionary オブジェクト](https://learn.microsoft.com/ja-jp/office/vba/language/reference/user-interface-help/dictionary-object)

#### 担当者別に集計するマクロ（完成形）

1.3 の定数と `ReadCsv` 関数と同じモジュールに書きます。

```vba
' 入力フォルダの CSV をすべて読み、担当者別の件数と金額を「担当者別」シートに書き出す
Public Sub 担当者別に集計する()
    Dim folderPath As String
    Dim fileName As String
    Dim data As Variant
    Dim totals As Object        ' キー：担当者、値：金額の合計
    Dim counts As Object        ' キー：担当者、値：明細の行数
    Dim rep As String
    Dim r As Long
    Dim ws As Worksheet
    Dim key As Variant
    Dim outRow As Long

    folderPath = ThisWorkbook.Worksheets("設定").Range("B2").Value
    If Right(folderPath, 1) <> "\" Then folderPath = folderPath & "\"

    Set totals = CreateObject("Scripting.Dictionary")
    Set counts = CreateObject("Scripting.Dictionary")

    ' ----- ファイルを順に読み、担当者ごとに足し込む -----
    fileName = Dir(folderPath & "*.csv")
    Do While fileName <> ""
        data = ReadCsv(folderPath & fileName)
        If Not IsEmpty(data) Then
            For r = 1 To UBound(data, 1)
                rep = data(r, COL_REP)
                If Not totals.Exists(rep) Then
                    totals.Add rep, 0
                    counts.Add rep, 0
                End If
                totals(rep) = totals(rep) + CLng(data(r, COL_AMOUNT))
                counts(rep) = counts(rep) + 1
            Next r
        End If
        fileName = Dir()
    Loop

    ' ----- 結果をシートに書き出す -----
    Set ws = ThisWorkbook.Worksheets("担当者別")
    ws.Cells.ClearContents
    ws.Range("A1:C1").Value = Array("担当者", "明細の行数", "金額")
    outRow = 2
    For Each key In totals.Keys
        ws.Cells(outRow, 1).Value = key
        ws.Cells(outRow, 2).Value = counts(key)
        ws.Cells(outRow, 3).Value = totals(key)
        outRow = outRow + 1
    Next key

    ' 金額の大きい順に並べ替える
    ws.Range("A1").CurrentRegion.Sort _
        Key1:=ws.Range("C1"), Order1:=xlDescending, Header:=xlYes

    MsgBox totals.Count & " 人分を集計しました。", vbInformation
End Sub
```

入力フォルダに 2026-08・09・10 の3ファイルがあるとき、「担当者別」シートは次のようになります。

| 担当者 | 明細の行数 | 金額 |
|---|---|---|
| 伊藤 | 81 | 1,392,250 |
| 佐藤 | 81 | 1,334,540 |
| 渡辺 | 76 | 1,269,840 |
| 鈴木 | 75 | 1,118,950 |
| 高橋 | 53 | 995,570 |
| 田中 | 63 | 862,530 |

合計は 6,973,680 円、明細は 429 行で、「はじめに」の表の3ファイルの合計と一致します。
**「元のデータの合計」と「集計結果の合計」が一致するか**は、集計マクロのテストで必ず確かめる点です。

### 1.6 Mac 版の Excel との違い（10:15-10:25）

Mac 版の Excel でも VBA は動きますが、今回のコードは**そのままでは動かない部分**があります。

| 項目 | 違い |
|---|---|
| `CreateObject("Scripting.Dictionary")` | Dictionary は Windows の部品（Microsoft Scripting Runtime）に含まれるもので、Mac 版では使えないという情報が多くあります。公式の Dictionary のリファレンスには Mac での扱いが書かれていないため、Mac で動かす必要があるときは、実機で確かめてください。代わりに VBA の標準の `Collection` を使う方法があります |
| `CreateObject("ADODB.Stream")`、`CreateObject("Scripting.FileSystemObject")` | これらも Windows の部品です。Mac で動くことは期待しないでください |
| ファイルへのアクセス | Mac 版の Office は**サンドボックス**（アプリが触れる場所を制限する仕組み）の中で動くため、マクロがファイルを開いたり保存したりするときに、利用者に許可を求める画面が出ることがあります。まとめて許可を求める `GrantAccessToMultipleFiles` という Mac 専用の命令があります |
| パスの区切り文字 | Windows は `\`、Mac は `/` です。`Application.PathSeparator` で、動いている環境の区切り文字を取れます |

公式のページ：[Office for Mac の VBA](https://learn.microsoft.com/ja-jp/office/vba/api/overview/office-mac)、[GrantAccessToMultipleFiles](https://learn.microsoft.com/ja-jp/office/vba/office-mac/grantaccesstomultiplefiles)

職場で「Windows と Mac の両方で動くマクロ」を求められることは多くありません。
**「このマクロは Windows 版 Excel 専用」と仕様書に書いておく**ことが大事です。

### 1.7 コード読解（10:25-10:30 ＋ 課題の時間で復習）

#### 演習1：出力を予測する

次のコードを実行すると、イミディエイトウィンドウに何が表示されますか。

```vba
Public Sub 練習1()
    Dim d As Object
    Dim reps As Variant, amounts As Variant
    Dim i As Long
    Dim k As Variant

    Set d = CreateObject("Scripting.Dictionary")
    reps = Array("佐藤", "鈴木", "佐藤", "高橋", "鈴木", "佐藤")
    amounts = Array(1000, 2500, 300, 4000, 500, 700)

    For i = 0 To UBound(reps)
        d(reps(i)) = d(reps(i)) + amounts(i)
    Next i

    For Each k In d.Keys
        Debug.Print k & ":" & d(k)
    Next k
    Debug.Print d.Count
End Sub
```

<details markdown>
<summary>解答</summary>

```text
佐藤:2000
鈴木:3000
高橋:4000
3
```

- まだないキーを `d(reps(i))` で読むと、Empty で追加される。`Empty + 1000` は `1000` になる
- 佐藤 = 1000 + 300 + 700 = 2000、鈴木 = 2500 + 500 = 3000、高橋 = 4000
- `Keys` は追加した順（佐藤 → 鈴木 → 高橋）に並ぶ

</details>

#### 演習2：エラーになる行を探す

演習1の `d(reps(i)) = d(reps(i)) + amounts(i)` を、次のように書き換えました。何回目のループでエラーになりますか。

```vba
    For i = 0 To UBound(reps)
        d.Add reps(i), amounts(i)
    Next i
```

<details markdown>
<summary>解答</summary>

`i = 2`（3回目、2つ目の「佐藤」）でエラーになる。
`Add` は**同じキーがすでにあるとエラー**になる（実行時エラー 457「このキーは既にこのコレクションの要素に割り当てられています。」）。
集計には「`Exists` で確かめてから `Add`、あれば足す」の形を使う。

</details>

#### 演習3：止まらないマクロ

次のコードは、フォルダに CSV が3つあるのに、いつまでも終わりません。原因はどこですか。

```vba
Public Sub 練習3()
    Dim folderPath As String
    Dim fileName As String
    Dim count As Long

    folderPath = "C:\work\受注明細\"
    fileName = Dir(folderPath & "*.csv")
    Do While fileName <> ""
        count = count + 1
        Debug.Print count & " " & fileName
        fileName = Dir(folderPath & "*.csv")
    Loop
End Sub
```

<details markdown>
<summary>解答</summary>

ループの最後で、`Dir()`（引数なし）ではなく `Dir(folderPath & "*.csv")` と**条件を渡して呼び直している**ため、毎回「最初のファイル」に戻ってしまう。
表示は `1 2026-08.csv`、`2 2026-08.csv`、`3 2026-08.csv` … と続き、終わらない（止めるには Esc キー、または Ctrl + Break）。
ループの最後は `fileName = Dir()` にする。

</details>

---

## 【10:30-12:00】 セクション2: 帳票の作成と PDF 出力

### 2.1 テンプレートシート方式（10:30-10:45）

請求書・納品書・見積書のような帳票を Excel で作るときは、**テンプレートシート方式**がよく使われます。

1. 見た目（罫線・フォント・ロゴ・計算式）を整えた**テンプレートシート**を1枚用意しておく
2. マクロは、テンプレートを**コピー**して、コピーしたシートに値だけを書き込む
3. 書き込んだシートを PDF にして保存し、コピーしたシートは削除する

```mermaid
flowchart LR
  T["請求書テンプレート<br>（見た目と計算式）"] -->|"コピー"| W["作業用のシート"]
  D["顧客1社分の明細"] -->|"値を書き込む"| W
  W -->|"PDF に出力"| P["請求書_C036_2026-10.pdf"]
  W -->|"削除"| X["（残さない）"]
```

この方式の良いところは、**見た目の変更をコードの変更なしにできる**ことです。
「ロゴを差し替えたい」「振込先の口座が変わった」といった変更は、テンプレートシートを直すだけですみます。

### 2.2 請求書テンプレートの構成（10:45-11:00）

シート名は `請求書テンプレート` です。マクロが書き込むセルと、テンプレートに最初から入っているものを分けて整理します。

| セル・範囲 | 内容 | 誰が入れるか |
|---|---|---|
| A1 | 「請求書」（タイトル） | テンプレート |
| B4 | 顧客名 ＋「 御中」 | マクロ |
| B5 | 顧客コード | マクロ |
| B6 | 対象（例：`2026-10 ご注文分`） | マクロ |
| F4 | 請求日 | マクロ |
| D4:F8 の残り | 自社の名前・住所・振込先 | テンプレート |
| A10:F10 | 明細の見出し（受注日・受注番号・商品名・数量・単価・金額） | テンプレート |
| A11:F30 | 明細（**最大20行**） | マクロ |
| F32 | 小計 `=SUM(F11:F30)` | テンプレート（計算式） |
| F33 | 消費税 `=ROUNDDOWN(F32*0.1,0)` | テンプレート（計算式） |
| F34 | 合計 `=F32+F33` | テンプレート（計算式） |
| 印刷範囲 | A1:F34 | マクロで設定 |

!!! note "設計で決めておくこと"
    - 明細が**20行を超える**顧客が来たらどうするか（2ページ目を作る／エラーにして知らせる）。今回の 2026-10 のデータでは最大がさくら坂ストア（C036）の19行で、ぎりぎり収まります。来月も収まるとは限らないので、セクション3でチェックを入れます
    - 消費税の端数の扱い（切り捨て・四捨五入）は、**経理部に確認して**決めます。今回は切り捨てにしています

### 2.3 シートのコピー・印刷範囲・PDF 出力（11:00-11:20）

帳票作成で使う命令をまとめます。

| やりたいこと | 書き方 | 補足 |
|---|---|---|
| シートを末尾にコピーする | `template.Copy After:=wb.Worksheets(wb.Worksheets.Count)` | コピーしたシートは、ブックの最後のシートになる |
| コピーしたシートを取る | `Set ws = wb.Worksheets(wb.Worksheets.Count)` | 直前でコピーしたものを指す |
| シート名を付ける | `ws.Name = "C036"` | 31文字まで。`\ / ? * [ ] :` は使えない。同じ名前がすでにあるとエラー |
| 印刷範囲を設定する | `ws.PageSetup.PrintArea = "A1:F34"` | |
| 1ページに収める | `ws.PageSetup.Zoom = False` と `FitToPagesWide = 1`、`FitToPagesTall = 1` | |
| PDF で保存する | `ws.ExportAsFixedFormat Type:=xlTypePDF, Filename:=パス` | 同じ名前のファイルは上書きされる |
| 確認なしでシートを消す | `Application.DisplayAlerts = False` → `ws.Delete` → `Application.DisplayAlerts = True` | 消す前の「削除しますか？」を出さない |
| 再計算する | `ws.Calculate` | 計算方法を「手動」にしているときに必要（セクション3） |

`ExportAsFixedFormat` の主な引数です。

| 引数 | 意味 |
|---|---|
| `Type` | `xlTypePDF`（PDF）または `xlTypeXPS` |
| `Filename` | 保存するファイルのパス |
| `Quality` | `xlQualityStandard`（標準）または `xlQualityMinimum`（小さいファイル） |
| `IgnorePrintAreas` | `False` なら印刷範囲を守る |
| `OpenAfterPublish` | `True` なら保存後に PDF を開く。大量に出力するときは `False` |

公式のリファレンス：[Worksheet.ExportAsFixedFormat メソッド](https://learn.microsoft.com/ja-jp/office/vba/api/excel.worksheet.exportasfixedformat)

### 2.4 顧客ごとに明細を分ける：Dictionary ＋ Collection（11:20-11:35）

1つの CSV には、すべての顧客の明細が混ざっています。顧客ごとの請求書を作るには、まず**顧客ごとに明細を分ける**必要があります。

ここでは Dictionary の値に **Collection**（順番付きの入れ物）を入れ、「顧客コード → その顧客の明細の行番号の一覧」を作ります。

```mermaid
flowchart LR
  subgraph D["Dictionary（キー：顧客コード）"]
    A["C025 → Collection(1, 2)"]
    B["C032 → Collection(3)"]
    C["C035 → Collection(4)"]
  end
```

```vba
Dim rowsByCustomer As Object
Dim r As Long
Dim code As String

Set rowsByCustomer = CreateObject("Scripting.Dictionary")
For r = 1 To UBound(data, 1)
    code = data(r, COL_CUST_CODE)
    If Not rowsByCustomer.Exists(code) Then
        rowsByCustomer.Add code, New Collection    ' 顧客ごとに空の Collection を用意する
    End If
    rowsByCustomer(code).Add r                     ' その顧客の Collection に行番号を足す
Next r
```

こうしておくと、`rowsByCustomer("C036")` で「C036 の明細が配列の何行目にあるか」の一覧が取れます。

### 2.5 請求書を出力するマクロ（基本形）（11:35-11:50）

ここまでの部品を組み合わせた**基本形**です（入力チェックと、全体のエラー処理は、セクション3で足します）。
1.3 の定数と `ReadCsv` 関数と同じモジュールに書きます。

!!! note "定数はモジュールの先頭に置く"
    下のコードの先頭にある `Private Const` の4行は、モジュールの先頭（1.3 の定数の下）に置きます。
    VBA では、モジュール全体で使う定数や変数の宣言は、最初のプロシージャより前に書く決まりです。プロシージャの後ろに書くとコンパイルエラーになります。

```vba
Private Const TEMPLATE_SHEET As String = "請求書テンプレート"
Private Const DETAIL_FIRST_ROW As Long = 11     ' 明細の最初の行
Private Const DETAIL_MAX_ROWS As Long = 20      ' 明細の最大行数
Private Const PRINT_AREA As String = "A1:F34"

' 対象年月の CSV を読み、顧客ごとに請求書の PDF を出力する（基本形）
Public Sub 請求書を出力する_基本形()
    Dim settings As Worksheet
    Dim inputFolder As String, outputFolder As String
    Dim targetMonth As String
    Dim invoiceDate As Date
    Dim data As Variant
    Dim rowsByCustomer As Object
    Dim r As Long
    Dim code As String
    Dim key As Variant

    Set settings = ThisWorkbook.Worksheets("設定")
    inputFolder = settings.Range("B2").Value
    outputFolder = settings.Range("B3").Value
    targetMonth = settings.Range("B4").Value
    invoiceDate = settings.Range("B5").Value
    If Right(inputFolder, 1) <> "\" Then inputFolder = inputFolder & "\"
    If Right(outputFolder, 1) <> "\" Then outputFolder = outputFolder & "\"

    data = ReadCsv(inputFolder & targetMonth & ".csv")

    ' 顧客ごとに、明細の行番号を Collection にためる
    Set rowsByCustomer = CreateObject("Scripting.Dictionary")
    For r = 1 To UBound(data, 1)
        code = data(r, COL_CUST_CODE)
        If Not rowsByCustomer.Exists(code) Then
            rowsByCustomer.Add code, New Collection
        End If
        rowsByCustomer(code).Add r
    Next r

    ' 顧客ごとに請求書を作る
    For Each key In rowsByCustomer.Keys
        CreateInvoice data, rowsByCustomer(key), targetMonth, invoiceDate, _
            outputFolder & "請求書_" & key & "_" & targetMonth & ".pdf"
    Next key

    MsgBox rowsByCustomer.Count & " 件の請求書を出力しました。", vbInformation
End Sub

' 1社分の請求書を作り、PDF で保存する
' （On Error と ErrHandler: の部分は、セクション3で説明します）
Private Sub CreateInvoice(ByRef data As Variant, ByVal rowList As Collection, _
                          ByVal targetMonth As String, ByVal invoiceDate As Date, _
                          ByVal pdfPath As String)
    Dim wb As Workbook
    Dim ws As Worksheet
    Dim firstRow As Long
    Dim i As Long, r As Long, outRow As Long
    Dim errNo As Long, errSource As String, errDesc As String

    On Error GoTo ErrHandler
    Set wb = ThisWorkbook

    ' 1. テンプレートを末尾にコピーする
    wb.Worksheets(TEMPLATE_SHEET).Copy After:=wb.Worksheets(wb.Worksheets.Count)
    Set ws = wb.Worksheets(wb.Worksheets.Count)

    ' 2. 見出し部分を書き込む
    firstRow = rowList(1)
    ws.Range("B4").Value = data(firstRow, COL_CUST_NAME) & " 御中"
    ws.Range("B5").Value = data(firstRow, COL_CUST_CODE)
    ws.Range("B6").Value = targetMonth & " ご注文分"
    ws.Range("F4").Value = invoiceDate

    ' 3. 明細を書き込む
    outRow = DETAIL_FIRST_ROW
    For i = 1 To rowList.Count
        r = rowList(i)
        ws.Cells(outRow, 1).Value = CDate(data(r, COL_ORDER_DATE))
        ws.Cells(outRow, 2).Value = data(r, COL_ORDER_NO)
        ws.Cells(outRow, 3).Value = data(r, COL_PROD_NAME)
        ws.Cells(outRow, 4).Value = CLng(data(r, COL_QTY))
        ws.Cells(outRow, 5).Value = CLng(data(r, COL_UNIT_PRICE))
        ws.Cells(outRow, 6).Value = CLng(data(r, COL_AMOUNT))
        outRow = outRow + 1
    Next i

    ' 4. 計算式を再計算し、印刷範囲を決めて PDF にする
    ws.Calculate
    ws.PageSetup.PrintArea = PRINT_AREA
    ws.ExportAsFixedFormat Type:=xlTypePDF, Filename:=pdfPath, _
        Quality:=xlQualityStandard, IgnorePrintAreas:=False, OpenAfterPublish:=False

    ' 5. 作業用のシートを消す
    Application.DisplayAlerts = False
    ws.Delete
    Application.DisplayAlerts = True
    Exit Sub

ErrHandler:
    ' エラーの情報を先に取っておく（後片付けの途中で Err の中身が変わることがあるため）
    errNo = Err.Number
    errSource = Err.Source
    errDesc = Err.Description
    If Not ws Is Nothing Then
        Application.DisplayAlerts = False
        ws.Delete
        Application.DisplayAlerts = True
    End If
    Err.Raise errNo, errSource, errDesc    ' 呼び出し元へ伝える
End Sub
```

読むときのポイントです。

- **1つのプロシージャには1つの仕事**：全体の流れ（`請求書を出力する_基本形`）と、1社分の帳票作り（`CreateInvoice`）を分けています。1社分の処理だけを直したいときに、読む範囲が狭くてすみます
- `ByRef data`：配列を `ByVal` で渡すと、呼ぶたびに配列が丸ごとコピーされます。読むだけなので `ByRef`（元の配列をそのまま渡す）にしています
- `CDate("2026-10-05")`：`yyyy-mm-dd` の形の文字列は日付に変換できます。文字列のままセルに入れると、Excel が日付として扱わないことがあるため、変換してから入れています
- 顧客名は、最初の明細の行から取っています。顧客名は同じ顧客なら同じ、という前提です

### 2.6 出力結果の確認（11:50-12:00）

対象年月を `2026-10` にして実行すると、**29件**の PDF ができます（2026年10月に受注があった顧客の数）。
明細が一番多い C036 の請求書は、次のようになります。

| 受注日 | 受注番号 | 商品名 | 数量 | 単価 | 金額 |
|---|---|---|---|---|---|
| 2026/10/05 | SO202600468 | レポート用紙 A4 | 7 | 280 | 1,960 |
| 2026/10/05 | SO202600468 | 電卓 12桁 | 2 | 1,800 | 3,600 |
| 2026/10/19 | SO202600495 | トナーカートリッジ 黒 | 5 | 9,800 | 49,000 |
| 2026/10/19 | SO202600495 | シャープペンシル 0.5mm | 19 | 350 | 6,650 |
| 2026/10/19 | SO202600495 | 大学ノート B5 | 12 | 160 | 1,920 |
| 2026/10/19 | SO202600495 | 油性マーカー 太字 | 31 | 180 | 5,580 |
| 2026/10/20 | SO202600497 | コピー用紙 A4 5冊箱 | 7 | 2,600 | 18,200 |
| 2026/10/20 | SO202600497 | 封筒 長形3号 100枚 | 33 | 800 | 26,400 |
| 2026/10/23 | SO202600507 | 収納キャビネット | 1 | 24,000 | 24,000 |
| 2026/10/23 | SO202600507 | リングファイル A4 | 39 | 480 | 18,720 |
| 2026/10/23 | SO202600507 | フラットファイル A4 | 24 | 90 | 2,160 |
| 2026/10/23 | SO202600507 | ゲルインクボールペン 赤 | 35 | 120 | 4,200 |
| 2026/10/26 | SO202600509 | コピー用紙 A4 500枚 | 31 | 550 | 17,050 |
| 2026/10/26 | SO202600509 | はさみ | 30 | 450 | 13,500 |
| 2026/10/26 | SO202600509 | 付箋 75mm角 | 13 | 220 | 2,860 |
| 2026/10/29 | SO202600514 | 収納キャビネット | 2 | 24,000 | 48,000 |
| 2026/10/29 | SO202600514 | 封筒 長形3号 100枚 | 36 | 800 | 28,800 |
| 2026/10/29 | SO202600514 | ゲルインクボールペン 黒 | 35 | 120 | 4,200 |
| 2026/10/29 | SO202600514 | シャープペンシル 0.5mm | 9 | 350 | 3,150 |

| 項目 | 金額 |
|---|---|
| 小計（F32） | 279,950 |
| 消費税（F33） | 27,995 |
| 合計（F34） | 307,945 |

帳票マクロのテストでは、次の点を確かめます。

- [ ] PDF の数が、対象の月に受注があった顧客の数と一致する（29件）
- [ ] 全 PDF の小計の合計が、CSV の金額の合計（2,228,650）と一致する
- [ ] 明細が一番多い顧客（19行）が、1ページに収まっている
- [ ] 作業用のシートがブックに残っていない

---

## 【13:00-14:30】 セクション3: エラー処理と入力チェック

### 3.1 なぜエラー処理が必要か（13:00-13:10）

エラー処理を書いていないマクロで実行時エラーが起きると、次のことが起きます。

| 起きること | 困ること |
|---|---|
| VBA のエラーの画面が出て、処理が途中で止まる | 利用者は「デバッグ」「終了」の意味がわからない。デバッグを押すとコードが見えてしまう |
| 途中まで作ったものが残る | 作業用のシートが残る。PDF が半分だけできている |
| 変えた設定が戻らない | 画面の更新が止まったまま、計算方法が「手動」のまま、ステータスバーに表示が残ったまま |

エラー処理の目的は、**①利用者にわかる言葉で知らせる、②後片付けをして元の状態に戻す**の2つです。

### 3.2 On Error の3つの書き方（13:10-13:30）

| 書き方 | 意味 | 使いどころ |
|---|---|---|
| `On Error GoTo ラベル` | エラーが起きたら、指定したラベルの行へ飛ぶ | **基本はこれ**。プロシージャの最初に書く |
| `On Error Resume Next` | エラーが起きても無視して次の行へ進む | 「失敗してもよい1行」だけを囲む。使ったらすぐ `On Error GoTo 0` で戻す |
| `On Error GoTo 0` | エラー処理を解除する（エラーで止まる状態に戻す） | `Resume Next` のあとに書く |

エラーの情報は `Err` オブジェクトで取れます。

| 書き方 | 内容 |
|---|---|
| `Err.Number` | エラーの番号（例：11 は「0 で割った」、53 は「ファイルが見つからない」、9 は「範囲外の添字（シート名の間違いなど）」） |
| `Err.Description` | エラーの説明の文章 |
| `Err.Raise 番号, 発生元, 説明` | エラーをわざと起こす。自作のエラーは `vbObjectError + 番号` を使う |

エラー処理の後で処理を続ける場所は、`Resume` で決めます。

| 書き方 | 意味 |
|---|---|
| `Resume` | エラーになった行をもう一度実行する（原因を直さないと同じエラーをくり返す） |
| `Resume Next` | エラーになった行の次の行から続ける |
| `Resume ラベル` | 指定したラベルから続ける。**後片付けのラベルへ飛ぶ**のによく使う |

基本の形は次のとおりです。**この形をそのまま覚えて**、どのマクロにも使います。

```vba
Public Sub 処理の名前()
    On Error GoTo ErrHandler

    ' ……本来の処理……

CleanUp:
    ' ……後片付け（成功しても失敗しても必ず通る）……
    Exit Sub

ErrHandler:
    MsgBox "エラーが発生しました。" & vbCrLf & _
           "番号：" & Err.Number & vbCrLf & _
           "内容：" & Err.Description, vbCritical
    Resume CleanUp
End Sub
```

- 正常に終わると、`CleanUp:` を通って `Exit Sub` で終わる
- エラーになると `ErrHandler:` へ飛び、メッセージを出してから `Resume CleanUp` で後片付けへ行く
- `Exit Sub` を忘れると、正常に終わったときにも `ErrHandler:` の中が実行されてしまう

公式のリファレンス：[On Error ステートメント](https://learn.microsoft.com/ja-jp/office/vba/language/reference/user-interface-help/on-error-statement)

#### 演習4：表示される順番を予測する

```vba
Public Sub 練習4()
    On Error GoTo ErrHandler
    Debug.Print "A"
    Debug.Print 10 / 0
    Debug.Print "B"
CleanUp:
    Debug.Print "C"
    Exit Sub
ErrHandler:
    Debug.Print "E" & Err.Number
    Resume CleanUp
End Sub
```

<details markdown>
<summary>解答</summary>

```text
A
E11
C
```

`10 / 0` で「0 で除算しました。」（番号 11）のエラーになり、`ErrHandler:` へ飛ぶ。`"B"` は表示されない。
`Resume CleanUp` で `CleanUp:` に戻って `"C"` を表示し、`Exit Sub` で終わる。

</details>

### 3.3 入力チェック（13:30-13:50）

エラー処理は「起きてしまったエラー」への対応です。その前に、**起きるとわかっている問題は、処理を始める前に調べて止める**ほうが親切です。

請求書マクロで調べることを、設定シートの項目ごとに整理します。

| 項目 | 調べること | メッセージの例 |
|---|---|---|
| 入力フォルダ | 空でない／フォルダがある | 入力フォルダが見つかりません：C:\work\受注明細\ |
| 出力フォルダ | 空でない／フォルダがある | 出力フォルダが見つかりません：C:\work\請求書\ |
| 対象年月 | `2026-10` の形である／その月の CSV がある | 入力フォルダに 2026-10.csv がありません |
| 請求日 | 日付である | 請求日には日付を入力してください |
| データ | 1件以上ある／1社の明細が20行以内 | C036 の明細が 21 行あり、請求書に収まりません |

!!! warning "「2026-10」と入力すると日付に変わる"
    Excel のセルに `2026-10` と入力すると、Excel が日付（2026年10月1日）に変えてしまうことがあります。
    設定シートの対象年月のセルは、表示形式を「文字列」にしておきます。
    コードの側でも、値が日付だったら `Format(値, "yyyy-mm")` で文字列に戻すようにしておくと、より安全です。

入力チェックは、**問題を全部集めてから1回で知らせる**と、利用者が何度もやり直さずにすみます。

```vba
' 設定の値を調べ、問題があればメッセージ（複数行）を返す。問題がなければ "" を返す
Private Function CheckSettings(ByVal inputFolder As String, ByVal outputFolder As String, _
                               ByVal targetMonth As String, ByVal invoiceDateValue As Variant) As String
    Dim msg As String

    If inputFolder = "\" Then
        msg = msg & "・入力フォルダが空です" & vbLf
    ElseIf Dir(inputFolder, vbDirectory) = "" Then
        msg = msg & "・入力フォルダが見つかりません：" & inputFolder & vbLf
    End If

    If outputFolder = "\" Then
        msg = msg & "・出力フォルダが空です" & vbLf
    ElseIf Dir(outputFolder, vbDirectory) = "" Then
        msg = msg & "・出力フォルダが見つかりません：" & outputFolder & vbLf
    End If

    If Not targetMonth Like "####-##" Then
        msg = msg & "・対象年月は 2026-10 の形で入力してください" & vbLf
    ElseIf msg = "" Then
        ' フォルダに問題がないときだけ、CSV があるかを調べる
        If Dir(inputFolder & targetMonth & ".csv") = "" Then
            msg = msg & "・入力フォルダに " & targetMonth & ".csv がありません" & vbLf
        End If
    End If

    If Not IsDate(invoiceDateValue) Then
        msg = msg & "・請求日には日付を入力してください" & vbLf
    End If

    CheckSettings = msg
End Function
```

- フォルダ名の末尾には、呼ぶ前に `\` を足しています。そのため「空」の判定は `= "\"` です
- `Like "####-##"` の `#` は「数字1文字」を表します。`2026-13` のようなありえない月までは調べていません（必要なら追加します）
- `Dir(パス, vbDirectory)` は、フォルダがあれば空でない文字列を返します

### 3.4 速くする・進み具合を見せる（13:50-14:05）

| 設定 | 効果 | 戻し忘れたときの症状 |
|---|---|---|
| `Application.ScreenUpdating = False` | 画面の描き直しを止める。シートのコピーや書き込みが速くなる | 画面が固まったように見える |
| `Application.Calculation = xlCalculationManual` | 書き込むたびの再計算を止める | ブック全体の計算式が更新されない（**金額の間違いにつながる**） |
| `Application.EnableEvents = False` | シートのイベント（変更時のマクロなど）を止める | ほかのマクロが動かなくなる |
| `Application.StatusBar = "処理中… 3 / 29"` | 画面左下に進み具合を表示する | 表示が残り続ける（`False` を入れると元に戻る） |
| `Application.DisplayAlerts = False` | 確認のメッセージを出さない | 本来出るべき確認が出ない |

どれも**後片付けで必ず元に戻す**ものです。だから、3.2 の `CleanUp:` の形が必要になります。
計算方法は、元が「自動」とは限らないので、**始める前の値を変数に取っておき、その値に戻す**のが丁寧な書き方です。

!!! warning "計算を止めたら、PDF の前に再計算する"
    計算方法を手動にすると、テンプレートの小計・消費税・合計の計算式も更新されません。
    2.5 のコードで PDF の前に `ws.Calculate` を入れているのは、このためです。

公式のリファレンス：[Application.ScreenUpdating](https://learn.microsoft.com/ja-jp/office/vba/api/excel.application.screenupdating)、[Application.StatusBar](https://learn.microsoft.com/ja-jp/office/vba/api/excel.application.statusbar)

### 3.5 請求書マクロの完成形（14:05-14:20）

2.5 の基本形に、入力チェック・エラー処理・速くする設定・進み具合の表示を加えます。
`CreateInvoice` と `CheckSettings`、1.3 の定数と `ReadCsv` は同じモジュールにある前提です。

```vba
' 対象年月の CSV を読み、顧客ごとに請求書の PDF を出力する（完成形）
Public Sub 請求書を出力する()
    Dim settings As Worksheet
    Dim inputFolder As String, outputFolder As String
    Dim targetMonth As String
    Dim monthValue As Variant
    Dim invoiceDateValue As Variant
    Dim msg As String
    Dim data As Variant
    Dim rowsByCustomer As Object
    Dim r As Long
    Dim code As String
    Dim key As Variant
    Dim done As Long
    Dim oldCalc As XlCalculation

    ' ----- 1. 設定を読む -----
    Set settings = ThisWorkbook.Worksheets("設定")
    inputFolder = Trim(CStr(settings.Range("B2").Value))
    outputFolder = Trim(CStr(settings.Range("B3").Value))
    If Right(inputFolder, 1) <> "\" Then inputFolder = inputFolder & "\"
    If Right(outputFolder, 1) <> "\" Then outputFolder = outputFolder & "\"

    monthValue = settings.Range("B4").Value
    If VarType(monthValue) = vbDate Then
        targetMonth = Format(monthValue, "yyyy-mm")    ' 日付に変わっていたら文字列に戻す
    Else
        targetMonth = Trim(CStr(monthValue))
    End If
    invoiceDateValue = settings.Range("B5").Value

    ' ----- 2. 入力チェック（問題があれば、何も変えずに終わる）-----
    msg = CheckSettings(inputFolder, outputFolder, targetMonth, invoiceDateValue)
    If msg <> "" Then
        MsgBox "設定シートを確認してください。" & vbLf & vbLf & msg, vbExclamation
        Exit Sub
    End If

    ' ----- 3. ここから先は、エラーになっても後片付けをする -----
    oldCalc = Application.Calculation
    On Error GoTo ErrHandler
    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationManual

    data = ReadCsv(inputFolder & targetMonth & ".csv")
    If IsEmpty(data) Then
        MsgBox targetMonth & ".csv に明細がありません。", vbExclamation
        GoTo CleanUp
    End If

    ' 顧客ごとに、明細の行番号を Collection にためる
    Set rowsByCustomer = CreateObject("Scripting.Dictionary")
    For r = 1 To UBound(data, 1)
        code = data(r, COL_CUST_CODE)
        If Not rowsByCustomer.Exists(code) Then
            rowsByCustomer.Add code, New Collection
        End If
        rowsByCustomer(code).Add r
    Next r

    ' 明細が多すぎる顧客がいないか、作り始める前に調べる
    msg = ""
    For Each key In rowsByCustomer.Keys
        If rowsByCustomer(key).Count > DETAIL_MAX_ROWS Then
            msg = msg & "・" & key & " の明細が " & rowsByCustomer(key).Count & " 行あります" & vbLf
        End If
    Next key
    If msg <> "" Then
        MsgBox "請求書の明細は " & DETAIL_MAX_ROWS & " 行までです。処理を中止しました。" & _
               vbLf & vbLf & msg, vbExclamation
        GoTo CleanUp
    End If

    ' ----- 4. 顧客ごとに請求書を作る -----
    For Each key In rowsByCustomer.Keys
        done = done + 1
        Application.StatusBar = "請求書を作成中… " & done & " / " & rowsByCustomer.Count & "（" & key & "）"
        CreateInvoice data, rowsByCustomer(key), targetMonth, CDate(invoiceDateValue), _
            outputFolder & "請求書_" & key & "_" & targetMonth & ".pdf"
    Next key

    MsgBox done & " 件の請求書を出力しました。" & vbLf & "出力先：" & outputFolder, vbInformation

CleanUp:
    ' ----- 5. 後片付け（成功しても失敗しても通る）-----
    Application.StatusBar = False
    Application.Calculation = oldCalc
    Application.DisplayAlerts = True
    Application.ScreenUpdating = True
    Exit Sub

ErrHandler:
    msg = "請求書の出力中にエラーが発生しました。" & vbLf
    If done > 0 Then
        msg = msg & "作成済み：" & (done - 1) & " 件（" & key & " の作成中に停止）" & vbLf
    End If
    msg = msg & "番号：" & Err.Number & vbLf & "内容：" & Err.Description
    MsgBox msg, vbCritical
    Resume CleanUp
End Sub
```

2.5 の `CreateInvoice` に書いておいたエラー処理（`On Error GoTo ErrHandler` と、最後の `ErrHandler:` の部分）も、ここで読み直してください。
PDF の保存でエラーになると、`ws.Delete` まで進まず、**作業用のシートがブックに残って**しまいます。
そこで `CreateInvoice` の中でエラーを受け止めて作業用のシートを消し、そのあと `Err.Raise` で**同じエラーを呼び出し元に伝え直して**います。呼び出し元（`請求書を出力する`）の `ErrHandler:` が、それを受け取ってメッセージを出します。

読むときのポイントです。

- **入力チェックは `On Error GoTo` より前**です。設定に問題があるときは、画面や計算の設定をまだ何も変えていないので、そのまま `Exit Sub` で終われます
- 「データがない」「明細が多すぎる」は、エラーではなく想定内の中止なので、`GoTo CleanUp` で後片付けへ直接行きます
- エラーのメッセージには、**どこまで終わったか**（作成済みの件数、止まった顧客）を入れています。利用者が「どこからやり直せばよいか」を判断できます
- 実行時エラーの例：出力先の PDF を開いたままにしていると、上書きできずに `ExportAsFixedFormat` でエラーになります

### 3.6 コード読解：間違い探し（14:20-14:30）

#### 演習5：このマクロの問題点を3つ挙げる

```vba
Public Sub 担当者別に集計する_改()
    On Error Resume Next
    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationManual

    ' ……1.5 と同じ集計の処理……

    Application.ScreenUpdating = True
ErrHandler:
    MsgBox "エラーが発生しました：" & Err.Description, vbCritical
End Sub
```

<details markdown>
<summary>解答</summary>

1. **`On Error Resume Next` をプロシージャ全体にかけている**：CSV の列が足りない、金額が数字でない、などのエラーがすべて無視され、**間違った集計結果が何も言わずに出る**。`On Error GoTo ErrHandler` にする
2. **計算方法を「手動」に変えたまま戻していない**：このマクロを実行したあと、ブック全体の計算式が更新されなくなる。始める前の値を取っておき、後片付けで戻す
3. **`ErrHandler:` の前に `Exit Sub` がない**：正常に終わったときも「エラーが発生しました」が表示される（しかも `Err.Description` は空）。`CleanUp:` のラベルと `Exit Sub` を入れ、3.2 の形にする

ほかに、`On Error GoTo ErrHandler` にした場合に、エラーのときは `ScreenUpdating` が戻らない点も直す（後片付けを `CleanUp:` にまとめる）。

</details>

---

## 【14:30-16:00】 セクション4: 保守しやすいマクロ

### 4.1 マクロは「作った人がいなくなってから」が長い（14:30-14:40）

職場の Excel マクロでよく起きるのは、次のような状況です。

- 作った人が異動して、誰も中身がわからない
- 「CSV の列が1つ増えた」だけで動かなくなり、どこを直せばよいかわからない
- 同じようなマクロのコピーが部署ごとにあり、どれが最新かわからない

マクロを作るときは、**「別の人が、半年後に、仕様書とコードだけを見て直せるか」**を基準にします。

### 4.2 保守しやすい書き方（14:40-15:05）

| 観点 | 良くない例 | 良い例 | 理由 |
|---|---|---|---|
| 変わる値 | フォルダのパスをコードに直接書く | **設定シート**に書き、コードはそこから読む | 利用者がコードを触らずに変えられる |
| 列の位置 | `data(r, 11)` | `data(r, COL_AMOUNT)`（**定数**） | 列が増えたとき、定数を1か所直せばすむ |
| 処理の大きさ | 300行の Sub が1つ | 読む・集計する・書き出す、を**別のプロシージャ**に分ける | 直す範囲が狭くなる。部品を使い回せる |
| 名前 | `Sub Macro1()`、変数 `a`、`tmp2` | `Sub 請求書を出力する()`、`rowsByCustomer` | 名前で役割がわかる |
| シートの指定 | `ActiveSheet`、`Sheets(2)` | `ThisWorkbook.Worksheets("設定")` | 利用者が別のシートを開いていても、シートの順番を変えても動く |
| 変数の宣言 | `Option Explicit` がない | モジュールの先頭に `Option Explicit` | 変数名の打ち間違いがコンパイル時に見つかる |
| コメント | 何をしているか（`' i を 1 増やす`） | **なぜそうするか**（`' 計算を止めているので PDF の前に再計算する`） | コードを読めば「何を」はわかる。「なぜ」はコードからわからない |
| エラー | エラー処理なし、または `Resume Next` で全部無視 | `On Error GoTo` と後片付け | 3.1 のとおり |

モジュールの先頭には、**ヘッダーコメント**を書いておくと、開いた人が最初に全体をつかめます。

```vba
'==============================================================================
' モジュール名 : mod請求書
' 目的         : 受注明細CSV から、顧客ごとの請求書 PDF を出力する
' 使い方       : 「設定」シートに入力フォルダ・出力フォルダ・対象年月・請求日を入れて、
'                マクロ「請求書を出力する」を実行する
' 前提         : Windows 版 Excel。CSV は UTF-8、11列（列の順番は COL_ 定数を参照）
' 仕様書       : 請求書出力マクロ_処理仕様書.xlsx
' 変更履歴     : 2026-11-02 v1.0 新規作成（情報システム部）
'                2026-12-01 v1.1 明細が20行を超える顧客がいたら中止するチェックを追加
'==============================================================================
Option Explicit
```

### 4.3 マクロの処理仕様書（15:05-15:30）

コードを書く前（または、既存のマクロを引き継いだとき）に、**処理仕様書**を書きます。
決まった形はありませんが、次の項目があれば、ほかの人が読んで理解できます。

| 項目 | 書くこと |
|---|---|
| 目的 | 何の業務の、どの作業を自動化するか。削減できる時間 |
| 利用者・実行のタイミング | 誰が、いつ（毎月末など）、どこから実行するか |
| 動作環境 | Windows 版 Excel、必要なフォルダへのアクセス権 など |
| 入力 | ファイルの場所・名前の決まり・形式（文字コード、列の一覧）、設定シートの項目 |
| 出力 | ファイルの場所・名前の決まり・形式、帳票のレイアウト（テンプレートのセルの対応表） |
| 処理の流れ | 番号付きの手順、または Mermaid のフロー図 |
| 計算のルール | 消費税の計算と端数処理、合計の取り方 |
| 入力チェック | 調べる項目と、問題があったときのメッセージ |
| エラー時の動き | 止まったとき何が残るか、利用者がどうやり直すか |
| 制約 | 対応していないこと（CSV の値の中のカンマ、21行以上の明細 など） |
| テストの観点 | 合計の一致、件数の一致、境界（20行・21行）、空のファイル |
| 変更履歴 | 日付・版・内容・担当 |

### 4.4 変更履歴とバージョンの管理（15:30-15:40）

Excel のマクロは、ファイルごと共有フォルダに置かれることが多く、**「どれが本物か」がわからなくなりがち**です。

| ルールの例 | 理由 |
|---|---|
| 本番用のブックは1か所に置き、利用者には読み取り専用で配る | コピーが増えるのを防ぐ |
| 直すときは、別の名前（`受注データ_v1.2_作業中.xlsm`）で作業し、テストが終わってから入れ替える | 直している途中のものを誰かが使わないようにする |
| 変更履歴は、モジュールのヘッダーと仕様書の両方に書く | コードを開いた人も、仕様書を読んだ人もわかる |
| VBA のコードをテキストに書き出して保管する（VBE の「ファイルのエクスポート」） | `.xlsm` のままでは、どこが変わったか比べにくい。テキストなら差分を比べられる |

### 4.5 ほかの手段との比較（参考）（15:40-16:00）

Excel の作業を自動化する手段は、VBA だけではありません。それぞれの役割を知っておくと、既存のマクロを読むときや、作り直しを相談されたときに役立ちます。

| 手段 | 動く場所 | 得意なこと | 注意 |
|---|---|---|---|
| Excel VBA | Excel のデスクトップアプリ | ファイル操作、帳票作成、ほかの Office アプリの操作 | Web 版の Excel では動かない。マクロ付きファイルはセキュリティの警告やブロックの対象になりやすい |
| Office スクリプト | Web 版の Excel など（TypeScript で書く） | ブラウザの Excel でのシートの操作。Power Automate から呼び出せる | 職場・学校の Microsoft 365 のアカウントと、対象のライセンスが必要。ローカルのファイル操作はできない |
| Python in Excel | Excel のセルの中（計算は Microsoft のクラウドで行われる） | データの分析・グラフ | 対象のプランとバージョンが限られる。ローカルのファイル操作はできない |
| Power Query | Excel・Power BI のデータの取得と変換の機能 | 複数の CSV の結合、列の整形。**コードを書かずに**「フォルダの CSV をまとめる」ができる | 帳票作り・PDF 出力はできない |
| Power Automate／RPA | クラウド、またはパソコンの上 | 複数のアプリをまたぐ作業 | #5 以降で扱う |

前回（#2）で軽く触れた Office スクリプトと Power Query も、ここで改めて比べています。
今回の「フォルダの CSV をまとめて集計する」部分は、**Power Query でもできます**。
実務では「集計は Power Query、帳票と PDF は VBA」のように組み合わせることもあります。

公式のページ：[Office スクリプトの概要](https://learn.microsoft.com/ja-jp/office/dev/scripts/overview/excel)、[Python in Excel の概要](https://support.microsoft.com/ja-jp/office/55643c2e-ff56-4168-b1ce-9428c8308545)（使える条件は変わることがあるため、ここで確認してください）

---

## 【16:00-18:00】 課題

### 課題1: 請求書を顧客ごとに PDF で出力するマクロの処理仕様書を書く（60分）

この回の請求書マクロ（3.5 の完成形）の**処理仕様書**を、4.3 の項目に沿って書いてください。
Excel・Word・テキストのどれで書いてもかまいません。処理の流れは、Mermaid の flowchart で描いてください。

次の点も、仕様として決めて書いてください。

- 出力する PDF のファイル名の決まり
- 同じ名前の PDF がすでにあるときの動き
- 明細が 21 行以上の顧客がいたときの動き
- テストの観点（5つ以上。期待する結果も書く）

<details markdown>
<summary>解答例</summary>

**1. 目的**
月末に、受注明細 CSV から顧客ごとの請求書 PDF を作る。手作業で約2日かかっている作業を、確認を含めて約1時間にする。金額の写し間違いをなくす。

**2. 利用者・実行のタイミング**
営業事務の担当者が、毎月の締め日の翌営業日に実行する。

**3. 動作環境**
Windows 版 Excel（デスクトップアプリ）。入力フォルダの読み取りと、出力フォルダへの書き込みの権限があること。

**4. 入力**

| 入力 | 内容 |
|---|---|
| 受注明細 CSV | 入力フォルダの `yyyy-mm.csv`。UTF-8、1行目は見出し、11列（受注番号・行番号・受注日・顧客コード・顧客名・担当者・商品コード・商品名・単価・数量・金額） |
| 設定シート | B2 入力フォルダ、B3 出力フォルダ、B4 対象年月（文字列 `yyyy-mm`）、B5 請求日 |
| 請求書テンプレート | シート `請求書テンプレート`。明細は 11〜30 行目（20行）、F32〜F34 に計算式 |

**5. 出力**
出力フォルダに `請求書_顧客コード_対象年月.pdf`（例：`請求書_C036_2026-10.pdf`）。対象の月に受注があった顧客ごとに1ファイル。

**6. 処理の流れ**

```mermaid
flowchart TB
  A["設定シートを読む"] --> B{"入力チェック<br>OK？"}
  B -- "NG" --> B2["問題をまとめて表示して終了"]
  B -- "OK" --> C["CSV を読む"]
  C --> D["顧客ごとに明細を分ける"]
  D --> E{"20行を超える<br>顧客がいる？"}
  E -- "いる" --> E2["顧客コードを表示して中止"]
  E -- "いない" --> F["顧客ごとに<br>テンプレートをコピー→書き込み→PDF→シート削除"]
  F --> G["件数と出力先を表示"]
```

**7. 計算のルール**
小計＝明細の金額の合計。消費税＝小計×10%（1円未満切り捨て）。合計＝小計＋消費税。計算はテンプレートの計算式で行う。

**8. 入力チェック**
3.3 の表のとおり（フォルダの有無、対象年月の形、CSV の有無、請求日が日付か、1社の明細が20行以内か）。問題はまとめて1回で表示する。

**9. エラー時の動き**
作成済みの件数と、止まった顧客コードを表示する。画面の更新・計算方法・ステータスバーは元に戻す。作成済みの PDF は残る。原因を直して最初から実行し直せばよい（同じ名前の PDF は上書きされる）。

**10. 同じ名前の PDF があるとき**
上書きする。ただし PDF を開いたままだと上書きできずエラーになるため、実行前に閉じるよう手順書に書く。

**11. 制約**
CSV の値の中のカンマ・改行には対応しない。明細が21行以上の顧客がいる月は処理できない（今後、2ページ目への対応を検討）。

**12. テストの観点**

| No. | 観点 | 期待する結果 |
|---|---|---|
| 1 | 2026-10.csv で実行 | PDF が29件できる |
| 2 | 全 PDF の小計の合計 | CSV の金額の合計 2,228,650 と一致 |
| 3 | C036（19行）の請求書 | 1ページに収まり、小計 279,950、消費税 27,995、合計 307,945 |
| 4 | 1社の明細が20行ちょうどの CSV | 1ページに収まる |
| 5 | 1社の明細が21行の CSV | 中止のメッセージに顧客コードが出て、PDF は1件も作られない |
| 6 | 入力フォルダが存在しない | 入力チェックのメッセージが出て、何も変わらない |
| 7 | 見出ししかない CSV | 「明細がありません」と表示される |
| 8 | 出力先の PDF を開いたまま実行 | エラーのメッセージに作成済み件数が出て、作業用シートが残らない |

**13. 変更履歴**
2026-11-02 v1.0 新規作成。

</details>

### 課題2: コードレビュー（40分）

次のコードは、ある社員が作った「担当者別の集計」のマクロです。
下のチェックリストを使ってレビューし、**問題点と直し方**を表にまとめてください（8件以上）。

```vba
Sub Macro1()
    Dim d
    Set d = CreateObject("Scripting.Dictionary")
    f = Dir("C:\Users\sato\Desktop\受注\*.csv")
    Do While f <> ""
        Workbooks.Open "C:\Users\sato\Desktop\受注\" & f
        For i = 2 To ActiveSheet.Cells(Rows.Count, 1).End(xlUp).Row
            d(Cells(i, 6).Value) = d(Cells(i, 6).Value) + Cells(i, 11).Value
        Next
        ActiveWorkbook.Close
        f = Dir()
    Loop
    Sheets(2).Select
    j = 2
    For Each k In d.keys
        Cells(j, 1) = k
        Cells(j, 2) = d(k)
        j = j + 1
    Next
End Sub
```

**チェックリスト**

- [ ] `Option Explicit` があり、変数がすべて宣言されているか
- [ ] プロシージャ名・変数名で役割がわかるか
- [ ] 変わる値（パス）がコードに直接書かれていないか
- [ ] 列の位置が数字のまま書かれていないか
- [ ] `ActiveSheet`・`Cells`（シートの指定なし）・`Sheets(番号)` に頼っていないか
- [ ] ファイルの文字コード・形式の前提は正しいか
- [ ] エラー処理と後片付けがあるか
- [ ] 速さ（セルを1つずつ読んでいないか）
- [ ] 前回の結果が残らないか
- [ ] 終わったことが利用者にわかるか

<details markdown>
<summary>解答例</summary>

| No. | 問題点 | 直し方 |
|---|---|---|
| 1 | `Option Explicit` がなく、`f`・`i`・`j`・`k` が宣言されていない。`d` も型がない | `Option Explicit` を付け、`Dim fileName As String` などと宣言する |
| 2 | `Macro1`、`d`、`f`、`j` では役割がわからない | `担当者別に集計する`、`totals`、`fileName`、`outRow` などにする |
| 3 | フォルダのパスが、作った人のデスクトップ（`C:\Users\sato\...`）で直接書かれている。ほかの人の PC では動かない | 設定シートから読む |
| 4 | 列の位置が `6`・`11` の数字で書かれている | `COL_REP`・`COL_AMOUNT` などの定数にする |
| 5 | `ActiveSheet`・`Cells(...)`（シートの指定なし）・`Sheets(2)` に頼っている。開いた CSV がアクティブでないとき、シートの順番が変わったときに、別のシートを読み書きしてしまう | `Workbooks.Open` の戻り値を `Set wb = ...` で受け取り、`wb.Worksheets(1)` を明示する。書き出し先は `ThisWorkbook.Worksheets("担当者別")` |
| 6 | UTF-8 の CSV を `Workbooks.Open` で開いており、日本語版の Excel では担当者名が文字化けするおそれがある | 1.3 の `ReadCsv`（文字コードを指定して読む）を使う |
| 7 | `ActiveWorkbook.Close` に `SaveChanges:=False` がなく、保存の確認が出ることがある | `wb.Close SaveChanges:=False` |
| 8 | エラー処理がない。途中で止まると、CSV が開いたまま残る | `On Error GoTo ErrHandler` と `CleanUp:` を入れ、開いたブックを閉じる |
| 9 | セルを1つずつ読んでいる（遅い） | 範囲を配列に一度に読み込んでから集計する |
| 10 | 書き出し先を消していないため、前回より担当者が少ないと、前回の行が残る | 書き出す前に `ClearContents` する。見出しも書く |
| 11 | 終わったことが利用者にわからない | 最後に件数を `MsgBox` で表示する |
| 12 | `d(キー) = d(キー) + ...` で、空のセル（担当者が空欄）があると、空のキーが作られる | 担当者が空の行はチェックして知らせる、またはスキップして件数を表示する |

</details>

### 課題3: 振り返り（20分）

次の3つを書いてください。

1. 今回の内容で、一番大事だと思ったことを3行でまとめる
2. 「エラー処理」と「入力チェック」の違いを、自分の言葉で説明する
3. 自分の身の回りの Excel 作業で、今回のマクロの形（集める→まとめる→帳票にする）に当てはまるものを1つ挙げる

---

## 実務でどう使われるか

| よくある作業 | この回の内容との関係 |
|---|---|
| 既存マクロの調査 | 引き継いだマクロを読み、入力・出力・処理の流れを仕様書にまとめる。`Dir` のループ、Dictionary での集計、テンプレートのコピーはよく出てくる形 |
| 改修 | 「CSV の列が増えた」「帳票のレイアウトが変わった」などの依頼に対し、定数・設定シート・テンプレートのどこを直せばよいかを判断する |
| 不具合の調査 | 「金額が合わない」「途中で止まる」などの問い合わせに対し、計算方法の戻し忘れ、`On Error Resume Next` による無視、文字化けなどを疑う |
| テスト | 合計・件数の一致、境界値（20行・21行）、空のファイル、ファイルが開いたまま、などの観点でテストする |
| 運用保守 | 変更履歴の管理、本番用ブックの置き場所のルール作り、利用者向けの手順書の作成 |
| 移行の検討 | VBA のマクロを Power Query・Office スクリプト・RPA などに置き換えるか検討するとき、今の処理を仕様書に起こす |

## スキルシートに書ける表現の例

> 研修で学んだ内容と、実務で経験した内容は区別して書きます。研修で学んだものは「（研修）」と書き添えます。今回は座学とコード読解のため、「座学で学習」と区別して書いてください。

- Excel VBA による複数 CSV ファイルの一括読み込みと集計（Dictionary）のコード読解（研修・座学で学習）
- テンプレートシートを使った帳票作成と PDF 出力のマクロの処理の理解（研修・座学で学習）
- VBA のエラー処理（On Error、後片付け）と入力チェックの設計（研修・座学で学習）
- 帳票出力マクロの処理仕様書の作成と、チェックリストによるコードレビュー（研修での演習）

---

## 今回のまとめ

### 学習した内容

- `Dir` 関数でフォルダ内のファイルを順に処理する形
- UTF-8 の CSV を文字コードを指定して読み、2次元配列にする方法
- 配列でまとめて処理すると速い理由
- Dictionary（キーごとの集計）と、Dictionary ＋ Collection（キーごとに明細を分ける）
- テンプレートシートのコピー、印刷範囲、`ExportAsFixedFormat` での PDF 出力
- `On Error GoTo` と `CleanUp:`・`ErrHandler:` の形、`Resume`、`Err.Raise`
- 入力チェック、画面の更新・計算の停止、ステータスバーでの進み具合の表示
- 設定シート・定数・処理の分割・ヘッダーコメント、処理仕様書と変更履歴
- Mac 版 Excel との違い、ほかの手段（Office スクリプト・Python in Excel・Power Query）との違い

### 重要なポイント

1. **一括処理は「集める → まとめる → 書き出す」** — Dir のループ、Dictionary、配列の組み合わせで書ける
2. **集計のテストは合計の一致から** — 元のデータの合計と、結果の合計が一致するかを必ず確かめる
3. **変えた設定は必ず戻す** — `On Error GoTo` と `CleanUp:` の形を、どのマクロでも使う
4. **`On Error Resume Next` を広くかけない** — エラーが消えるのではなく、見えなくなるだけ
5. **変わる値はコードの外へ** — フォルダは設定シート、列の位置は定数、見た目はテンプレート

### 初心者がつまずきやすいポイント

| つまずきポイント | 結論 |
|---|---|
| `Dir` のループが終わらない | 2回目以降は `Dir()`（引数なし）で呼ぶ。ループの中で条件を渡し直さない |
| CSV の日本語が文字化けする | 文字コード（UTF-8 か Shift_JIS か）を確かめ、それに合った読み方をする |
| 配列の添字が0始まりか1始まりかわからなくなる | `Split` と `Array` と `Keys` は0始まり、`Range.Value` で取った配列は1始まり。関数の戻り値をどちらにするか決め、コメントに書く |
| Dictionary にキーが勝手に増える | まだないキーを `d(キー)` で読むと追加される。`Exists` で確かめてから使う |
| エラー処理を書いたのに、正常終了でもエラーのメッセージが出る | `ErrHandler:` の前の `Exit Sub` を忘れている |
| PDF の合計金額がおかしい | 計算方法を手動にしたまま PDF にしている。PDF の前に `ws.Calculate` |
| `2026-10` が日付になる | 設定セルを文字列の形式にする。コードでも日付なら文字列に戻す |
| Mac で動かない | Dictionary や ADODB.Stream などの Windows の部品を使っている。仕様書に動作環境を書いておく |

### 次回の予告

次回（#4）は、**Access** です。

- Access の構成（テーブル・クエリ・フォーム・レポート・マクロ・モジュール）と、Excel との違い
- テーブル設計とリレーション、クエリを SQL として読む
- Access の VBA（フォームのイベント、DoCmd、DAO のレコードセット）
- 既存の Access のアプリを調べて、移行先を検討する進め方

今回の「Excel のマクロ」より大きな、**データベースを使った小さな業務アプリ**を読んでいきます。
