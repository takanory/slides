```{eval-rst}
:og:image: _images/20270130oscosaka.png
:og:image:alt: Python 3.13~3.15新機能総まとめ

.. |cover| image:: images/20270130oscosaka.png
```

# Python 3.13~3.15の**新機能**総まとめ

Takanori Suzuki

[OSC 2027 Osaka](https://event.ospn.jp/osc2027-osaka/) / 2027 Jan 30

## 今日**はなすこと** {nekochan}`osirase`

* Pythonは現在も**進化**を続けている
* Python 3.13~3.15の新機能を**4つに分けて**紹介
  * **注目**の新機能
  * **うれしい**改善
  * **高速化**
  * **調査ツール**の進化

### 今日の**ゴール** {nekochan}`soccer`

* 新機能の**便利なポイント**を知る
* **アップグレード**するか考える

## Photos {nekochan}`camera` Tweets {nekochan}`kuchibue` {nekochan}`good`

`#osc27os` / `@takanory`

### [`slides.takanory.net`](https://slides.takanory.net/) {nekochan}`presen`

```{image} images/slides-takanory-net.png
:alt: slides.takanory.net
:width: 80%
```

## **Who** am I? / お前 **誰よ** {nekochan}`hai`

* Takanori Suzuki / 鈴木 たかのり ({fab}`twitter` [@takanory](https://twitter.com/takanory))
* [BeProud](https://www.beproud.jp/) 取締役 / Python Climber
* [PyCon JP Association](https://www.pycon.jp/) 代表理事
* [Python Boot Camp](https://www.pycon.jp/support/bootcamp.html) 講師、[Python mini Hack-a-thon](https://pyhack.connpass.com/) 主催、[Pythonボルダリング部](https://kabepy.connpass.com/) 部長

```{image} /assets/images/sokidan-square.jpg
:alt: takanory profile
:height: 150px
```
```{image} /assets/images/kurokuri.jpg
:alt: kuro-chan and kuri-chan
:height: 150px
```

### PyCon JP **Association** {nekochan}`hebi`

日本国内のPythonユーザのために、**Pythonの普及及び開発支援**を行うために、継続的にカンファレンス(**PyCon**)を開くことを目的とした **非営利組織**

[`www.pycon.jp`](https://www.pycon.jp)

![pycon jp logo](/assets/images/pyconjp_logo.png)

### **PyCon JP 2027**

* 日程：2027年9月24日(金)~26日(日)
* 場所：静岡・沼津 **プラサヴェルデ**
* URL：[`2027.pycon.jp`](https://2027.pycon.jp/)
* **主催メンバー**募集中

### PyCon JP Associationブース

* **Pythonクイズ**に挑戦！
* 成績優秀者に**Tシャツ**をプレゼント

% 写真を入れるときは、以下のコメントを外す
% ```{image} images/pyconjp-booth.jpg
% :alt: PyCon JP Associationブース
% :width: 70%
% ```

### **BeProud** Inc. {nekochan}`suit`

* [BeProud](https://www.beproud.jp/)：Pythonシステム開発、コンサル
* [connpass](https://connpass.com/)：IT勉強会支援プラットフォーム
* [PyQ](https://pyq.jp/)：Python独学プラットフォーム
* [TRACERY](https://tracery.jp/)：システム開発ドキュメントサービス

![BeProud logos](/assets/images/beproud-logos.png)

## Pythonの**リリース** {nekochan}`calendar`

### リリーススケジュール

* 毎年10月にリリース、5年で**サポート終了**

![](https://devguide.python.org/_static/release-cycle.svg) [^downloads]

[^downloads]: <https://www.python.org/downloads/>

## **注目**の新機能 {nekochan}`kitai`

* **遅延インポート**（lazy import）（3.15）
* **frozendict**（3.15）
* **t-strings**（3.14）

### **遅延インポート**（lazy import）（3.15） {nekochan}`utatane`

### モジュールの**遅延インポート** {nekochan}`mada`

* `import`文に`lazy`**キーワード**を付ける[^pep810]
* **起動が速く**なる

```{code-block} python
lazy import json
lazy from pathlib import Path

print("start")  # まだ読み込まれていない
# ここでjsonモジュールが読み込まれる
print(json.dumps({"beer": "IPA"}))
```

[^pep810]: [PEP 810 – Explicit lazy imports](https://peps.python.org/pep-0810/)

### 遅延インポートが**うれしい**パターン

* **コマンドライン**でヘルプを表示するとき
* **ユニットテスト**
* 依存ライブラリが多い**サーバーの起動**

### 遅延インポートの**注意点** {nekochan}`ng`

* 関数、クラス、`try`の中には**書けない**
* モジュールがないエラーは**使うまで**出ない

```{code-block} python
def main():
    lazy import json  # SyntaxError
```

```{code-block} python
lazy import jsan  # 名前の間違い。ここではエラーにならない

print("start")
jsan.dumps({})  # ここでModuleNotFoundError
```

### **frozendict**（3.15） {nekochan}`freeze`

### **イミュータブル**（不変）の辞書

* 要素の追加、削除、値の変更が**できない**[^pep814]

```{code-block} python
>>> beer = frozendict(name="IPA", price=800)
>>> beer["name"]
'IPA'
>>> beer["price"] = 900
Traceback (most recent call last):
  ...
TypeError: 'frozendict' object does not support
    item assignment
```

[^pep814]: [PEP 814 – Add frozendict built-in type](https://peps.python.org/pep-0814/)

### `frozendict`の**使いどころ** {nekochan}`hirameita`

* **書き換えたくない**設定や定数
* **辞書のキー**にできる（普通の辞書はできない）

```{code-block} python
beer = frozendict(name="IPA", price=800)
stock = {beer: 10}  # 辞書のキーに使う
# 一部を変更した、新しいfrozendictを作る
new_beer = beer | {"price": 900}
```

### `frozendict`の**注意点** {nekochan}`ng`

* `dict`の**サブクラスではない**
* 値が**可変**だと**辞書のキー**にできない

```{code-block} python
>>> beer = frozendict(name="IPA", hops=["Citra"])
>>> isinstance(beer, dict)  # dictのサブクラスではない
False
>>> stock = {beer: 10}  # 値のリストは可変
Traceback (most recent call last):
  ...
TypeError: cannot use 'frozendict' as a dict key
    (unhashable type: 'list')
```

### **t-strings**（3.14） {nekochan}`memo`

### f-stringsとの**違い**

* f-strings：**文字列**になるため、固定の部分と埋め込んだ値を、あとから区別できない
* t-strings：**Template型**になり、固定の文字列と埋め込まれた値を区別できる[^pep750]

```{code-block} python
>>> name = "IPA"
>>> f"Hello {name}"
'Hello IPA'
>>> t"Hello {name}"
Template(strings=('Hello ', ''),
         interpolations=(
             Interpolation('IPA', 'name', None, ''),))
```

[^pep750]: [PEP 750 – Template Strings](https://peps.python.org/pep-0750/)

### t-stringsの**使いどころ** {nekochan}`barrier`

* **SQLインジェクション**や**XSS**対策の**ライブラリ**
* [t-sql](https://github.com/nhumrich/t-sql)（SQL用）、[tdom](https://github.com/t-strings/tdom)（HTML用）など

```{code-block} python
import tsql  # SQL用のライブラリ
name = "' OR 1=1; --"  # 悪意のあるSQL
tsql.render(t"SELECT * FROM users WHERE name={name}")
# RenderedQuery(sql='SELECT * FROM users WHERE name=?',
#               values=["' OR 1=1; --"])
```

```{code-block} python
from tdom import html  # HTML用のライブラリ
name = "<script>"  # 悪意のあるHTML
html(t"<p>{name}</p>")  # <p>&lt;script&gt;</p>
```

## **うれしい**改善 {nekochan}`yatta`

* **対話モード**（REPL）の改善（3.13、3.14）
* **エラーメッセージ**の改善（3.13~3.15）
* 標準の文字コードが**UTF-8**に（3.15）
* **Zstandard**で圧縮（3.14）

### **対話モード**（REPL）の改善 {nekochan}`mukiau`

### REPLの**おもな改善点** {nekochan}`naruhodo`

* 3.13：プロンプトとエラーが**カラー**に
* 3.13：**複数行**をまとめて編集
* 3.13：`exit`で**終了**（`()`は不要）
* 3.14：コードを**シンタックスハイライト**
* 3.14：**タブ補完**が`import`文にも対応

### REPLを**動かしてみる** {nekochan}`work`

```{image} images/repl.gif
:alt: Python 3.14のREPLを操作している画面
:width: 70%
```

### **エラーメッセージ**の改善（3.13~3.15）

* **Did you mean**（もしかして）がどんどん親切に

```{code-block} python
# 3.13: 引数の名前
>>> open("beer.txt", encodeng="utf-8")
TypeError: open() got an unexpected keyword
    argument 'encodeng'. Did you mean 'encoding'?

# 3.14: キーワード
>>> whille True:
SyntaxError: invalid syntax. Did you mean 'while'?

# 3.15: 他のプログラミング言語のメソッド名
>>> [1, 2, 3].push(4)
AttributeError: 'list' object has no attribute 'push'.
    Did you mean '.append'?
```

### 標準の文字コードが**UTF-8**に（3.15） {nekochan}`daijoubu`

* `encoding`を省略すると**UTF-8**になる[^pep686]
* Windowsでの**文字化け**やエラーが減る

```{code-block} python
# 3.14まで: 日本語のWindowsではShift_JIS（cp932）
# 3.15から: どの環境でもUTF-8
with open("beer.txt") as f:
    print(f.read())

# Shift_JISのファイルは指定が必要になる
with open("sjis.txt", encoding="cp932") as f:
    print(f.read())
```

[^pep686]: [PEP 686 – Make UTF-8 mode default](https://peps.python.org/pep-0686/)

### **Zstandard**で圧縮（3.14） {nekochan}`itabasami`

* **高効率で高速**な圧縮形式が標準ライブラリに[^pep784]
* `tarfile`や`zipfile`でも使える

```{code-block} python
from compression import zstd

data = b"beer " * 1000
compressed = zstd.compress(data)
print(len(data), len(compressed))  # 5000 23
print(zstd.decompress(compressed) == data)  # True
```

[^pep784]: [PEP 784 – Adding Zstandard to the standard library](https://peps.python.org/pep-0784/)

## **高速化** {nekochan}`sinkansen`

* **フリースレッド**（3.13、3.14）
* **`concurrent.interpreters`**（3.14）
* **JIT**コンパイラー（3.13~3.15）

### **GIL**ってなに？ {nekochan}`hate-nya`

* Global Interpreter Lock
* Pythonのコードを**同時に1スレッド**だけ動かすしくみ
* スレッドを増やしても**計算は速くならない**
  * 通信などの**待ち時間**が多い処理には有効
* 並列に計算できる方法が**増えてきた**

### **フリースレッド**（3.13、3.14） {nekochan}`choo-choo-train`

* **GILなし**のPython。スレッドで並列計算
* 3.13で実験的に導入、3.14で**正式サポート**[^pep779]
* `python3.14t`で実行。**対応ライブラリ**を確認
* 1スレッドの処理は**少し遅く**なる

[^pep779]: [PEP 779 – Criteria for supported status for free-threaded Python](https://peps.python.org/pep-0779/)

### **`concurrent.interpreters`**（3.14）

* 1つのプロセスの中で**複数のPythonインタープリター**を動かす[^pep734]
* **通常版**のPythonで並列計算できる
* データは**共有されない**ので、受け渡しが必要

```{code-block} python
from concurrent.futures import InterpreterPoolExecutor

# 関数workを、複数のインタープリターで並列に実行
with InterpreterPoolExecutor() as executor:
    results = list(executor.map(work, data))
```

[^pep734]: [PEP 734 – Multiple Interpreters in the Stdlib](https://peps.python.org/pep-0734/)

### 3つの**Executor**の違い {nekochan}`hueta`

```{image} images/executors.svg
:alt: ThreadPoolExecutor、InterpreterPoolExecutor、ProcessPoolExecutorの違い
:width: 100%
```

### **JIT**コンパイラー（3.13~3.15） {nekochan}`robot`

* 実行中に、よく使う処理を**機械語に変換**して高速化
* まだ**実験的**な機能で、標準では**オフ**
* 3.15で大きく改善。これからに**期待** {nekochan}`kitai`

```{code-block} bash
% PYTHON_JIT=1 python3.15 beer.py
```

## **調査ツール**の進化 {nekochan}`miru`

* 新プロファイラー**Tachyon**（3.15）
* **デバッガーインターフェース**（3.14）
* **asyncio**のタスク可視化（3.14）

### **Tachyon**（3.15） {nekochan}`angel`

```{image} images/tachyon-logo.png
:alt: Tachyonのロゴ
:width: 40%
```

### 新しい**プロファイラー** {nekochan}`megane`

* **どこが遅いか**を調べるツール[^pep799]
* 対象のプログラムに**負荷をかけない**
* 動作中のプログラムにも**あとから**接続できる

```{code-block} bash
# グラフ（HTML）で出力
% python3.15 -m profiling.sampling run --flamegraph beer.py
# 動作中のプログラムをリアルタイムに表示
# 同じバージョン同士で接続。管理者権限が必要な場合あり
% python3.15 -m profiling.sampling attach --live 1234
```

[^pep799]: [PEP 799 – A dedicated profiling package](https://peps.python.org/pep-0799/)

### さまざまな**出力形式**

* `--pstats`：**テキスト**の表（標準）
* `--flamegraph`：**フレームグラフ**（HTML）
* `--heatmap`：行ごとの**ヒートマップ**（HTML）
* `--gecko`：**Firefox Profiler**用のデータ
* `--live`：**リアルタイム**に表示

### **フレームグラフ**で見る {nekochan}`fire`

* 横幅が**広い**ほど、時間がかかっている処理[^flamegraph]

```{image} images/tachyon-flamegraph.png
:alt: Tachyonのフレームグラフ
:width: 100%
```

[^flamegraph]: 画像：[Python 3.15の新プロファイラーTachyonの紹介 | gihyo.jp](https://gihyo.jp/article/2026/11/monthly-python-2611)

### **デバッガーインターフェース**（3.14）

* 動作中のプログラムに**デバッガー**を接続[^pep768]
* **再起動**も、コードの**変更**もいらない

```{code-block} bash
# プロセスID 1234のプログラムに接続
# 同じバージョン同士のみ。管理者権限が必要な場合あり
% python3.14 -m pdb -p 1234
```

* **止められない**サーバーの調査に便利

[^pep768]: [PEP 768 – Safe external debugger interface for CPython](https://peps.python.org/pep-0768/)

### **asyncio**のタスク可視化（3.14） {nekochan}`miteru`

* asyncio：通信などの**待ち時間**を有効活用
* 動作中のプログラムの**タスク**を表示[^asyncio-ps]

```{code-block} bash
# プロセスID 1234のタスクを表で表示
% python3.14 -m asyncio ps 1234
# タスクの呼び出し関係をツリーで表示
% python3.14 -m asyncio pstree 1234
```

[^asyncio-ps]: [asyncioタスク可視化機能を使ってみよう | gihyo.jp](https://gihyo.jp/article/2025/09/monthly-python-2509)

## まとめ {nekochan}`good`

* **注目**の新機能：遅延インポート、frozendict、t-strings
* **うれしい**改善：対話モード（REPL）、エラーメッセージ、UTF-8、Zstandard
* **高速化**：フリースレッド、`concurrent.interpreters`、JIT
* **調査ツール**の進化：Tachyon、デバッガーインターフェース、asyncio

### **どのバージョン**を使う？ {nekochan}`kamon`

* これから始める人：**3.15**
* 仕事で使っている人：**ライブラリの対応**を確認して3.14か3.15
* 3.12以前の人：新機能がたくさん。**アップグレード**しよう
  * 3.13で**削除された標準ライブラリ**に注意（`cgi`など）[^pep594]

[^pep594]: [PEP 594 – Removing dead batteries from the standard library](https://peps.python.org/pep-0594/)

## **参考資料** {nekochan}`benkyou`

### [Python Monthly Topics](https://gihyo.jp/list/group/Python-Monthly-Topics): 3.13

* [Python 3.13で更新された機能の紹介](https://gihyo.jp/article/2025/02/monthly-python-2502)
* [PythonのGILと3.13の実験的な新機能「free threading」を知る](https://gihyo.jp/article/2025/03/monthly-python-2503)

### [Python Monthly Topics](https://gihyo.jp/list/group/Python-Monthly-Topics): 3.14

* [asyncioタスク可視化機能を使ってみよう](https://gihyo.jp/article/2025/09/monthly-python-2509)
* [t-string：テンプレート文字列リテラルの紹介](https://gihyo.jp/article/2025/11/monthly-python-2511)
* [InterpreterPoolExecutorで新しい並列処理を体験しよう](https://gihyo.jp/article/2026/03/monthly-python-2603)
* [free-threaded Pythonでasyncioイベントループを複数動かす](https://gihyo.jp/article/2026/09/monthly-python-2609)

### [Python Monthly Topics](https://gihyo.jp/list/group/Python-Monthly-Topics): 3.15

* [lazy imports（遅延インポート）の紹介](https://gihyo.jp/article/2026/06/monthly-python-2606)
* [新プロファイラーTachyonの紹介](https://gihyo.jp/article/2026/11/monthly-python-2611)
* [イミュータブルな辞書frozendictの紹介](https://gihyo.jp/article/2026/12/monthly-python-2612)

### [PyCon JP TV](https://tv.pycon.jp/)の動画 {nekochan}`camera`

* [#43: Python 3.13の新機能を試す - 2024-08-09](https://tv.pycon.jp/episode/43.html)
* [#54: Python 3.14の新機能を試す - 2025-07-04](https://tv.pycon.jp/episode/54.html)
* [#66: Python 3.15の新機能を試す - 2026-07-07](https://tv.pycon.jp/episode/66.html)
* [#69: Python 3.15からの新しいプロファイラを試すライブデモ - 2026-10-06](https://tv.pycon.jp/episode/69.html)

## Thank You {nekochan}`pray`

{fas}`desktop` [slides.takanory.net](https://slides.takanory.net/)

{fab}`twitter` [takanory](https://twitter.com/takanory)
{fab}`github` [takanory](https://github.com/takanory/)
{fab}`linkedin` [takanory](https://www.linkedin.com/in/takanory/)
{fab}`untappd` [takanory](https://untappd.com/user/takanory/)

[ネコチャン絵文字](https://note.com/shikamatsu/n/nd217dc0617db)：しかまつさん作成・配布

![takanory profile](/assets/images/sokidan-square.jpg)
![kuro-chan and kuri-chan](/assets/images/kurokuri.jpg)

