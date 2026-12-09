#!/usr/bin/env python3
"""定着レビュー用の機械スキャン。

日本語文書（Markdown / プレーンテキスト）から、「記憶に残る文書設計の原則」の
違反シグナルを行番号つきで列挙する。出力はシグナルであって判定ではない——
引用された悪例の中のヒットは違反ではないので、利用側が文脈を確認すること。

通常段落は 5 文相当以上または 250 字以上を弱い確認開始の目安とする。
計測済みの paragraph_length は配列、未計測は null と paragraph_measurement の理由で示す。
段落の数・最大文数・最大字数も未計測なら null。除外は目視免除ではない。
--paragraphs-unmeasured REASON は HTML 抽出等で構造を失った場合に指定し、他の検査は続ける。

使い方:
    python3 scan.py <file> [--json] [--baseline <前回の --json 出力>] [--preserve <原文>]
    python3 scan.py <file> --profile reference [--json] [--baseline <前回の --json 出力>]

--profile reference は、README・Issue・手順書などの参照系技術文書向けの設定。検出するのは
tech-write/references/style.md の S1（前置きフィラー）・S2（万能語）・S3（太字）・
S4（ヘッジ）・S6（空虚な結び）と、弱シグナルの S10（通常段落の長さ）・S9（記号。下の記号表記）で、語表は style.md の日本語の語に合わせてある。
これに、既定と共通の LLM っぽい言い回し・翻訳調の比喩の弱シグナルを加える。
手順の「〜してください」を指示レジスターとして数えないなど、判断文書向けの原則 2・4・5・8 と
文体レジスターは出力に含めない。太字は箇条書き先頭のラベル（`- **名前**: 説明`）を除いて数える。
既存カテゴリの語彙・太字・統計欄の集計と exit code は変えない。

記号表記（symbol_notation）は、style.md の S9 の字形からはずれた記号を拾う弱シグナルで、
既定と --profile reference の両方に出す。日本語の文字を含む地の文の行にある、日本語を含む
半角の括弧・日本語の直後の半角コロン・日本語に隣接する半角スラッシュ・`~` と「～」（U+FF5E）・
単体の「…」と日本語に隣接する `...`・日本語を囲む半角の二重引用符と、箇条書き先頭の太字の
ラベルを句点で区切った形（`- **名前**。説明`。S3）、ラベルを含めた行に日本語があるときの
ラベル直後の半角コロン（`- **名前**: 説明`・`- **名前:** 説明`。S3）が対象。コードスパン・
コードフェンス・表・見出し・URL・Markdown のリンク先・引用行と、例示のラベル（「例:」「Before:」
「悪い例:」など）で始まる行は対象外。強シグナルではないので、強シグナルの基準
（納品前セルフチェックの「強シグナルは 0」）と exit code は変わらない。

読点の多い文（touten_heavy_sentences）は、style.md の S11 で、括弧の外の読点が 1 文に 3 つ以上ある
日本語の文を拾う弱シグナルで、既定と --profile reference の両方に出す。記号表記と同じく 1 行ずつ見て、行の中を
文末の記号で文に分ける（行はつながないので、文の途中で折り返した文は行ごとに数える）。引用や例示のラベルの行・
コードスパン・コードフェンス・表・ATX の見出しは数えない（字下げのコードと Setext の見出しは数える）。
match は文から行頭の項目の記号（「・」「1）」「①〜⑳」「[ ]」の 4 種）と読点と空白を除いた先頭 120 字で、
--baseline では読点を減らす途中の文と、この 4 種の番号を振り直した項目が同じ指摘として残る（「（1）」などほかの番号は
鍵に残る。同じ文が 2 回あれば 1 つの鍵の件数で比べる）。count は読点の数、line は文のある行、text は文の先頭 120 字の抜粋（表示用で、
長さは検査で固定しない）。短い主題の後の読点と、読点のない長い文は拾わない。
記号表記と同じく弱シグナルだけなので、強シグナルの基準と exit code は変わらない。

読点で割った短い句（wo_comma_phrases。キーの名前は「〜を、〜。」の句だったころのまま）は、style.md の S13 で、見出しを読点で
2 つの句に割る形と、リード文・キャッチコピーの「〜を、〜。」と、述語を省いて助詞で止める文を拾う弱シグナルで、既定と
--profile reference の両方に出す。表示の名前は「読点で割った短い句」。1 行ずつ見て、form に形を入れる。
heading は見出しの行（ATX の #・Setext・HTML の <h1>〜<h6> と <title>・先頭の frontmatter の最上位の title: の値。値を囲む引用符は外す）の、括弧（引用符 “ ” を含む）・コード・URL の外の文字に
読点があるもの（短く立つ句の並びは S9 の中点で書くので、見出しの読点は列挙にも要らない）。コードスパンの中の <h1>〜<h6>・<title>・
HTML の見出しの中の <code>・閉じた HTML のコメント（行をまたぐものは行頭の <!-- で始まるものだけ）の中は見ない。半角の読点「､」・閉じない
開き括弧の後ろの読点・URL の直後に空白なしで続く読点・属性が改行をまたぐ <h2>・引用の中の見出しと、箇条書きの中の # の見出しは拾わない（目で見る）。particle は、見出しでない行の、括弧の外に
読点があり、句点・感嘆符（。！!）の直前が「に・で・へ・を・と・まで・より」で終わる 40 字以下の文（末尾の字だけを見るので、
格助詞でない終わりも拾う。「こと」「あと」「もと」「ひと」「そと」「っと」で終わる文は拾わない）。particle は「から」で止めた句を、
格助詞と理由の「から」を見分けられないので拾わない（目で見る）。line は、括弧の外の読点が「を、」の 1 つだけで、句点で終わる
1 文の行のうち、箇条書きの項目でなく、前後の行と段落をつくらない（前後が空行・見出し・箇条書き・引用・表・コードフェンス・
区切り線・タグで始まる行か文書の端）24 字以下の行。1 つの文は 1 件だけ出し、heading・particle・line の順に形を決める。
句点の無い番号付きの箇条書きの項目（「2. 保存先を指定して、［保存］ボタンをクリック」）は、人が書いた正当な手順と見分けられない
ので拾わない（目で見る）。
字数は空白と文末の句点・感嘆符を除き、括弧の中を含めて数える。上限は AI が書いた文書・人が書いた文書・このスキル群の本文で較正して決めた
（述語まで書いた本文の 1 文の段落は最短で 25 字あり、助詞で止めた形は 60 字まで正当な文に当たらなかった）。
数えない所は読点の多い文にそろえる: コードスパン・コードフェンス・表・`>` の引用行・例示のラベル（「例：」「Before:」など）で
始まる行・URL と HTML のタグの中。括弧（「」『』（）【】［］〔〕と半角の ( )）の中の「を、」と読点も数えない（悪例として引いた句と
見分けるため）。コードスパンと URL は「□」1 字に置き換えて見る（コードで終わる文を助詞で止めたと読まない）。見出しの URL は、
空白か < > までを URL とみなす（URL の中の全角の読点を見出しの読点と読まない）。リンクは文字だけを、太字は印を外して見る。
先頭の YAML の frontmatter の閉じの --- は Setext の見出しの下線と読まない（frontmatter の行は本文として見る）。
match は文から空白を除いた先頭 120 字、text は文の先頭 120 字、line は行番号。述語まで書いた文の、長い目的語の後の読点（S11）は
拾わないので、段落の中や箇条書きの項目の、述語まで書いた「を、」の短い 1 文と、読点が 2 つ以上ある行の「を、」と、本文の？で終わる句と、2 行に折り返した 1 文は目で見る。
弱シグナルだけなので、強シグナルの基準と exit code は変わらない。

語の分野（domain_terms）は、style.md の S7 の表にある語（正本・版・鍵・署名・道具・枝・試験）を、単独の名詞の形で
拾う弱シグナルで、既定と --profile reference の両方に出す。単独の名詞の形は、前がひらがな・「『【（・半角の ( と [・中点・全角のスラッシュ・句点・読点・全角コロンか、行頭（見出し・箇条書き・タスクリストの印・
引用・`#` のコメントの記号の後を含む）か、表のセルの頭で、
後ろが漢字・カタカナでないもの。太字の `**` は外して見る。前が空白の語（第 2 版・Go 版・SSH 鍵・CI 試験）と、開発版・最新版・公開鍵・電子署名・部署名・負荷試験・試験運用は拾わない。
本来の分野の用法（契約書の正本、大工の道具）も拾うので、行を読んで S7 で判断する。表に無い語と、表の語でも
前が空白の形・複合語（版番号・試験結果）などは拾わない（目視で拾う）。`#` 以外のコメントの記号（`//`・`--`）の後の行頭の語と、
`__` で囲んだ太字の語も拾わない。
コードフェンスの中は数えない。match は語、line は行番号。弱シグナルだけなので、強シグナルの基準と exit code は変わらない。

日本語の表記（style.md の S12）の 5 つ、長音の抜け（long_vowel_omissions）・URL の直後の日本語（url_followed_by_ja）・
英数字と日本語の間（ja_alnum_spacing）・全角文字どうしの間（fullwidth_spaces）・数えるときの漢数字（kanji_numeral_counters）も、
既定と --profile reference の両方に出す弱シグナルである。どれもコードフェンス・
コードスパンの中と、『』（作品名。S12 で書き換えないもの）の中は見ない。見出し・表・箇条書き・先頭の YAML の frontmatter
（SKILL.md の description）は見る（このスキル群の本文は、見出しも表もスペースありで書いているため）。字下げ（4 つの空白）の
コードブロックも見る。リンクの宛先として除くのは `[文字](宛先)` の形だけで、参照定義（`[x]: ./サーバ.md`）の宛先は見る。
長音の抜けは、S12 の表の語（LONG_VOWEL_WORDS）を末尾の長音なしで書いた所で、match は長音なしの形（サーバ）。
後ろにカタカナが続く形（サーバプロセス）も拾い、続くと別の語になる形（ユーザビリティ・レジスタンス・サーバント・
アカウンタビリティ・セレクタブル・コンテナライズ・カレンダリング）と -y の語（メモリ）は拾わない。URL・リンクの宛先・HTML のタグの中も見ない。
引用・例示らしい行は、語の分野と同じく in_quote_context を真にする。
URL の直後の日本語は、http:// か https:// の URL（空白・< >・ASCII でない字の手前まで）に、空白なしで漢字・かなが続く所で、
match は URL。< > で囲んだ URL・リンクの文字と宛先・画像の中の URL と、全角の句読点・閉じ括弧が続く所・行末の URL・
/ で終わる URL に漢字・カタカナが続く形（https://example.com/日本語）は、日本語のパスとみなして拾わない
（/ の後がひらがななら、助詞が続いた形として拾う。https://www.jtf.jp/を参照）。半角の `)`・`"`・`*`・`|`・`,` は
URL の字として取り込むので、その後ろに日本語が続けば拾う（`(https://example.com/docs)を参照` の match は `https://example.com/docs)`）。
英数字と日本語の間は、半角の英数字かコードスパンと、漢字・ひらがな・カタカナ（長音記号を含む）が隣り合う境目を、
間が半角スペース 1 つ（あり）と、間に何も無い（なし）に分けて数え、stats の ja_alnum_spaced・ja_alnum_unspaced に置く。
全角の記号（句読点・括弧・中点）との境目と、間が 2 つ以上の空白・タブ・全角の空白の所は数えない。リンクと、`**`・`__` の
太字は表示される文字で見る（`[README](x.md)を` はなし）。`*…*`・`_…_` の斜体と `~~…~~` は印を外さないので、`*README*を` の
境目は数えない。`>` で始まる引用行・URL・< > の中・リンクと画像の宛先・画像は数えない。
行をまたぐ境目（行末の日本語と次の行頭の英字）も数えない。明細は行ごとに 1 件で、match は「スペースなし」か
「スペースあり」、count はその行の境目の数。スペースなしの行は必ず出し、なしがありより多い文書では、少ないほうの
スペースありの行も出す。--baseline は、ほかのカテゴリと同じく「カテゴリ + match」の件数（行の数）で比べる。
テキスト出力の明細は、行の本文を出さずに行番号だけを並べる。
全角文字どうしの間は、全角文字の間に半角スペースがちょうど 1 つある所で、match はスペースとその前後（前後はそれぞれ、
隣が漢字・かなならその並びを 6 字まで、記号ならその 1 字。「初年度 約」「。 付いた朱は」）。全角文字は、漢字・ひらがな・
カタカナ（長音記号・々・〆を含む）と、全角の句読点・中点・コロン・セミコロン・括弧（NOTATION_FW）で、スペースの
後ろには全角の！？も入れる。全角の！？の後のスペースは、文末の！？に別の文が続く形（JTF 3.2.1・3.2.2）なので数えない。
リンクは表示される文字で見て、HTML のタグ（名前が英字で始まる < … >）は外して見る（`くわしくは <a href="#f1">事実 1</a>`
は「くわしくは 事実」に当たる）。太字の印 `**`・`__` は外さないので、印の外側のスペースは、太字を成り立たせるため
（`**削除は取り消せません。** 実行する`）かを見分けずに数えない（`これは **重要** です` も数えない）。`>` で始まる
引用行・行頭の「・」と番号の印（1）・１）・（1）。箇条書きの印の後に続くときも）の後・英数字や半角の記号（表の `|` など）との間・2 つ以上の空白・タブ・全角の空白・
行をまたぐ所と、URL・< > で囲んだ URL・HTML のタグの中・リンクと画像の宛先・画像は数えない。人の名前の姓と名の間
（山田 太郎）のような正当なスペースにも当たるので、行を読んで判断する。in_quote_context は長音の抜けと同じ。
数えるときの漢数字は、漢数字 1 字（一〜九）の直後に「つ」が続く所で、match はその 2 字（二つ。三つ目も三つで拾う）。
S12 と JTF 2.2.2 は、数えられるものを算用数字で書く（1 つ・3 つのボタン）。数を置き換えられない慣用句は、手で並べた
KANJI_NUMERAL_IDIOMS（一つひとつ・一つ一つ・何一つ・今一つ・いま一つ・二つ返事・瓜二つ・真っ二つ・三つ巴・四つ角・五つ星・
七つ道具）だけを拾わない。ほかの慣用句（身一つ など）にも当たるので、行を読んで残す。ほかの助数詞（個・回・件・人）は拾わない。
前に 〇・一〜九・十・百・千・万 が続く形（十二つ）も、2 字以上の漢数字の一部として拾わない。見ない所と in_quote_context は長音の抜けと同じ。
5 つとも弱シグナルだけなので、強シグナルの基準と exit code は変わらない。

コードフェンスは、開きと同じ文字が開き以上の長さで並び、その後ろに半角の空白かタブしか無い行でだけ閉じる
（長いフェンスの中の短い並びや別の文字の並び、後ろに文字が続く並び、4 字以上字下げした並びでは閉じない）。
行の区切りは Python の `splitlines()` に従う。Markdown では行を分けない字（改ページ、垂直タブ、U+0085、
U+2028、U+2029 など）でも行が分かれるので、その直後の並びはフェンスの開きにも表の行にもなる。表は、先頭が `|` の行と、区切り行（`---|---`）で始まりが
分かる表の `|` を含む行。語句の検査は表の行も見る。表を除くのは記号とダッシュの検査だけ。

--baseline を渡すと、前回スキャンとの差分を resolved（前回あり今回なし）/
new（今回のみ）/ persisting（両方）に仕分けて出力に加える。finding の同一性は
「カテゴリ + NFC 正規化した該当語」で判定するため、行番号のずれだけでは new に
ならない。既存カテゴリの baseline 比較と exit code は維持する。段落長は統計を別に比較し、旧形式・未計測は比較不能とする。

--preserve を渡すと、<file>（書き直し後）を原文と突き合わせ、原文にあった数字と
インラインコード（バッククォートで囲んだ部分）が書き直し後に 1 つも残っていないものを、
原文の行番号つきで出力の末尾に加える。数字は NFKC で全角を半角に直し、桁区切りの
カンマを除いて比べる（「32,000」と「32000」は同じ）。出現回数は比べず、英字の製品名など
バッククォートで囲まれていない語は対象にしない。消えた要素があっても exit code は変えない。
--preserve なしでは保持の明細を加えず、exit code は維持する。

語彙系の各ヒットには severity（strong/weak）が付く。weak には、コーパス実測で
正当用法が確認された語と、正当用法を削らせないため予防的に暫定指定した語がある。
同梱の references/scan-guidance.md が文脈判断の基準を示す。出力ではともに [弱] と表示する。
違反の断定ではなく文脈判断に回すこと。

principle_6_style_register は詠嘆・指示レジスターの検出結果で、敬体・常体のどちらの
文体で書かれているかは問わない（既定は「です・ます」調だが、「である」調で書かれた文書を
文体だけを理由に違反にはしない）。規定の本体は retention-write の
references/skeleton.md「文体レジスター」節の 2 軸表。
"""

import argparse
import json
import re
import sys
import unicodedata

# --- 検出パターン ------------------------------------------------------------
# 各リストは「素の AI 文体の癖」対照表（memorable-doc-principles.md 付録）を
# 機械可読に落としたもの。網羅ではなく高頻度パターンに絞る。

FILLERS = [  # 原則 1「賭け金の宣言」に反する前置きフィラー
    "本ドキュメントでは", "本書では", "本稿では", "本資料では",
    "について説明します", "についてまとめます", "について解説します",
    "を紹介します", "一助となれば", "参考になれば",
    # 日本語ビジネス定型の社交フィラー（連絡メモで賭け金を遅らせる）
    "お疲れさまです", "お疲れ様です", "共有させていただきます",
    "よろしくお願いいたします", "よろしくお願いします",
]

STRUCTURE_DECL = re.compile(  # 原則 2「因果の物語」に反する構造宣言
    r"(以下|次)の?\s*[0-9０-９一二三四五六七八九十]+\s*つの(観点|ポイント|側面|項目|柱|軸|カテゴリ)"
)

BUZZWORDS = [  # 原則 3「具体で書く」に反する万能語
    "最適化", "効率化", "簡素化", "高度化", "抜本的",
    "適切な", "適切に", "柔軟な", "柔軟に", "様々な", "さまざまな",
    "総合的に", "積極的に", "シナジー", "ソリューション",
]

DEAD_METAPHORS = [  # 原則 4「スキーマフック」に反する死んだ比喩
    "車の両輪", "銀の弾丸", "諸刃の剣", "両刃の剣", "一石二鳥",
    "追い風", "向かい風", "一丁目一番地",
]

# 既存の万能語・死んだ比喩と分け、両プロファイルで検出する。全語を暫定の弱シグナルにする。
# 文脈判断の基準は同梱の references/scan-guidance.md を参照する。
LLM_PHRASES = [
    "正面から", "多角的", "掘り下げる",
]

TRANSLATED_METAPHORS = [
    "開かれた問い", "議論を運ぶ",
]

INSTRUCTION_MARKERS = [  # 読者へ指示して予測させる形。原則 5 のシグナルであり、同時に
    # 文体レジスター違反でもある（STYLE_REGISTER_MARKERS と併せて principle_6_style_register に
    # 直接合流させる。語尾側だけに任せると「手を止めて数える。」のように語尾がレジスター語で
    # ない指示形が原則 5 にしか出ず、二段計上が語尾に依存して崩れる）
    "予想して", "予測して", "考えてみて", "思い浮かべて", "数えてほしい",
    "手を止めて", "自問して",
]

NEUTRAL_QUESTION_MARKERS = [  # 中立レジスターの問い形（文体レジスター規則が推奨する形）
    "ここで一問", "だろうか。", "でしょうか。",
]
# 既知の限界: 「でしょうか。」「だろうか。」は敬体・常体の疑問文全般に当たるため、修辞疑問や
# 社交疑問も拾う。原則 5 の「有」は問いの存在を保証しない。summarize は該当行を明細に出すので、
# 利用側はその行を読んで生成の問いかどうかを判断すること。

GENERATION_MARKERS = INSTRUCTION_MARKERS + NEUTRAL_QUESTION_MARKERS  # 原則 5 の存在シグナル

# 「でしょうか。」「だろうか。」はヘッジ「（の）ではないでしょうか / ではないだろうか」と
# 語形が衝突する。照合前に行から除去し、ヘッジは原則 6 だけに計上する（生成の問いに数えない）。
# 敬体・常体を対で入れる。長い語形が短い語形を包含するため、どちらを先に除去しても
# 「でしょうか。」「だろうか。」は残らない。ヘッジの検出辞書が敬体・常体の両形を持つので、
# マスクも同じ両形を置く。
GENERATION_HEDGE_MASKS = [
    "のではないでしょうか", "ではないでしょうか",
    "のではないだろうか", "ではないだろうか",
]

HEDGES = [  # 原則 6「断定」に反するヘッジ・両論併記・事なかれ表現
    "可能性があります", "可能性がある", "傾向があります", "傾向がある",
    "場合があります", "と考えられます", "と思われます", "一概に",
    "期待できます", "が望ましい", "検討していく", "検討を進め",
    "判断することが重要", "ことが重要です", "メリットとデメリット", "一長一短",
    "ればと思います", "ではないかと考え", "ではないでしょうか", "ではないだろうか",
]

STYLE_REGISTER_MARKERS = [  # 原則 6 補足：詠嘆・指示レジスター（敬体・常体の両方を検出する）
    # 敬体（です・ます調）の詠嘆・指示形
    "ましょう", "てください", "ですよね", "ますよね", "それだけです。",
    # 常体（である調）の詠嘆・指示形
    "からだ。", "それだけだ。", "てほしい",
]
# 敬体の「〜からです。」は入れない。常体の「〜からだ。」が詠嘆になるのは「である」調の中立形が
# 「〜ためである。」だからで、敬体では「理由は X だからです。」が中立の標準形にあたる。
# 2 軸表の敬体行も同じ理由で当該語形を挙げていない。

RECALL_MARKERS = [  # 原則 8「想起テスト」の存在シグナル
    "読了チェック", "想起テスト", "1 週間後", "一週間後", "1週間後",
    "確認問題", "クイズ", "答えられるか",
]

# --- 弱シグナル ---------------------------------------------------------------
# 正当用法が確認された語と、予防的に暫定指定した語を弱シグナルとして扱う。
# 同梱の references/scan-guidance.md が正当用法を残す判断基準を示す。
# 検出はするが違反の断定ではなく文脈判断に回す。
# 各集合は対応する上のリストの部分集合であること（外れた語は検出されなくなる）。

FILLERS_WEAK_SIGNAL = [
    "について解説します", "を紹介します", "本ドキュメントでは",
]

BUZZWORDS_WEAK_SIGNAL = [
    # 「様々な」「適切に」はヒット 0 だが、実測した「さまざまな」「適切な」の
    # 異表記・活用形のため同一分類（片方だけ強のままでは基準が矛盾する）
    "さまざまな", "様々な", "適切な", "適切に",
]

DEAD_METAPHORS_WEAK_SIGNAL = []  # 基準集合でヒット 0 のため格下げなし（全語保持）

HEDGES_WEAK_SIGNAL = [
    "可能性があります", "可能性がある", "場合があります",
]

# 文体レジスターの弱シグナルは持たない。文脈の例外は references/skeleton.md の規則で判断する。
# 「からだ。」の名詞終止への誤検出は、本ファイル冒頭が全体の前提として掲げる
# 「シグナルであって判定ではない」に委ねる。

# キーは原則番号ではなくカテゴリ名。原則 6 に hedges と style_register の 2 カテゴリが
# 同居するため、番号キーでは片方の弱シグナルをもう片方へ漏らさずに持てない。
_WEAK_BY_CATEGORY = {
    "principle_1_fillers": frozenset(FILLERS_WEAK_SIGNAL),
    "principle_3_buzzwords": frozenset(BUZZWORDS_WEAK_SIGNAL),
    "principle_4_dead_metaphors": frozenset(DEAD_METAPHORS_WEAK_SIGNAL),
    "principle_6_hedges": frozenset(HEDGES_WEAK_SIGNAL),
    # 新しい 2 カテゴリは全語を暫定指定する。0 ヒットは正当用法の実証ではない。
    "llm_phrasing": frozenset(LLM_PHRASES),
    "translated_metaphors": frozenset(TRANSLATED_METAPHORS),
}

# --- 参照文書用プロファイル（--profile reference）-----------------------------
# tech-write/references/style.md の日本語の語をそのまま表にしたもの。既定の語表とは
# 別に持つ（既定の BUZZWORDS などへ足すと、判断文書向けの既定の出力が変わる）。
# style.md の語は文脈で正当にもなる（「以下に」「ここでは」「を示します」など）。
# 出力はシグナルであり、該当行を読んで判断すること。

REFERENCE_FILLERS = [  # S1 前置きフィラー
    "本ドキュメントでは", "について説明します", "以下に", "を示します",
    "ここでは", "を紹介します",
    # style.md の語ではない追加語。実測校正で弱シグナルにした語（FILLERS_WEAK_SIGNAL）を
    # 参照文書でも同じ弱シグナルとして扱うために置く。
    "について解説します",
]

REFERENCE_BUZZWORDS = [  # S2 万能語
    "強力な", "柔軟な", "シームレスな", "包括的な",
    "効率的に", "簡単に", "迅速に", "洗練された",
]

REFERENCE_HEDGES = [  # S4 両論併記・過剰ヘッジ
    "場合によっては", "かもしれません", "一般的には",
]

REFERENCE_CLOSINGS = [  # S6 空虚な結び
    "ぜひご活用ください", "お役に立てれば幸いです",
]

# 既存語の新たな格下げはしない。実測校正を通した FILLERS_WEAK_SIGNAL と、
# 新しい 2 カテゴリの暫定指定を既定プロファイルと共用する。
_REFERENCE_WEAK_BY_CATEGORY = {
    "principle_1_fillers": frozenset(FILLERS_WEAK_SIGNAL),
    "llm_phrasing": frozenset(LLM_PHRASES),
    "translated_metaphors": frozenset(TRANSLATED_METAPHORS),
}

BOLD = re.compile(r"\*\*[^*\n]+?\*\*|__[^_\n]+?__|<(?:b|strong)>(?:(?!</?(?:b|strong)>).)*</(?:b|strong)>")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s")
# コードフェンスの開き。バッククォートかチルダが 3 個以上並ぶ行（並びと、その後ろを取り出す）
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
# ダッシュは違反のカテゴリではなく統計欄の数値だけに使う。連続する「——」は 1 個と数える
DASH_RUN = re.compile(r"[—―]+")
PROSE_INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
TABLE_ROW = re.compile(r"^\s*\|")
# 表の区切り行（`---|---`、`| :-- | --: |`、`-|-` など）。字下げは空白 3 つまで
TABLE_DELIMITER = re.compile(r" {0,3}(?:\|[ \t]*)?:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*(?:\|[ \t]*)?")
THEMATIC_BREAK = re.compile(r" {0,3}(?:\*\s*){3,}| {0,3}(?:-\s*){3,}| {0,3}(?:_\s*){3,}")
# タグ名で始まる HTML のブロック（PARAGRAPH_HTML_BLOCK）のほかに、段落や表を中断する HTML のブロックの開き。
# script・pre・style・textarea（大文字小文字を問わない）、コメント、処理命令、宣言（`<!` の次が大文字）、CDATA。
# 小文字の `<!doctype …>` は、GitHub でも段落の計測でも宣言として扱われないので、ここでも開きにしない
HTML_BLOCK_OPENING = re.compile(
    r" {0,3}<(?:(?i:script|pre|style|textarea)(?:[ \t>]|$)|!--|\?|![A-Z]|!\[CDATA\[)")

# --- 通常段落の弱シグナル（S10）-----------------------------------------------
PARAGRAPH_SENTENCES = 5
PARAGRAPH_CHARS = 250
PARAGRAPH_JA = re.compile(r"[ぁ-んァ-ヶ一-龯]")
PARAGRAPH_ENTITY = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]+);")
PARAGRAPH_LIST = re.compile(r"^( {0,3})([-+*]|[0-9]{1,9}[.)])([ \t]+|$)")
PARAGRAPH_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+|$)")
PARAGRAPH_SETEXT = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
PARAGRAPH_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
PARAGRAPH_HTML_BLOCK = re.compile(
    r"^ {0,3}</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|"
    r"col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|"
    r"form|frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|"
    r"menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|table|"
    r"tbody|td|tfoot|th|thead|title|tr|track|ul)(?:[ \t/>]|$)", re.I)


def fence_marks(lines):
    """行ごとに、コードフェンスの行（開き・中身・閉じ）なら True を並べたリストを返す。

    閉じるのは、開きと同じ文字が開き以上の長さで並び、ほかに半角の空白かタブしか無い行だけ。長いフェンスの中の
    短い並び、別の文字の並び、後ろに文字が続く並び（「```python」）では閉じない。バッククォートの
    並びは、同じ行の後ろにバッククォートがあればコードスパンなので、フェンスを開かない。
    閉じないフェンスは文書の終わりまで続く。

    開きと閉じは、その行の形だけで決める。見るのは、その行の頭の字下げ（3 字まで）と、その後ろの並び（上の
    閉じる条件とコードスパンの条件）だけで、その行がリストの項目・引用・HTML のブロック・段落のどこにあるかは見ない。字下げは、空白のほかに、
    タブ・全角空白・改行しない空白（U+00A0）など、Python が空白と数える字も 1 字と数える（前からの判定。
    タブ 1 つで字下げしたリストの項目の中のフェンスを拾うため）。このため、GitHub の描画と違う形がある。

    開きにしない形（中身は本文として検査される）: 字下げが 4 字以上の並び（リストの項目の中で深く
    字下げしたフェンスを含む）、引用（`>`）の中の並び、リストの記号と同じ行の並び（「- ```python」）。
    閉じにもしない。

    見分けない形（GitHub と違って、後ろの本文が検査されない）: GitHub ではフェンスの開きでない並びも、
    行の形が合えば開きにし、閉じる行か文書の終わりまでを検査から外す。例: タブで字下げした並び
    （リストの項目の外では、GitHub はフェンスにしない）。全角空白や U+00A0 で始まる並び（GitHub では段落）。
    HTML のブロックの中の並び（コメントの中や、`<div>` のすぐ下。GitHub では HTML のまま）。
    リストの項目の中で、字下げ 3 字までで開いて閉じ忘れたフェンス（GitHub では項目の終わりで閉じる。ここでは
    文書の終わりまで続く）。上の「開きにしない形」で GitHub が開いたフェンスの、中身や閉じの行にある
    字下げ 3 字までの並び（リストの記号と同じ行で開いたフェンスは、閉じの行がこれに当たり、その後ろの
    本文は検査されない）。閉じる行も同じ数え方なので、タブ・全角空白・U+00A0 で字下げした並びでも閉じる。
    GitHub はその並びでは閉じず、もっと後ろの行で閉じることがある。そのときは、GitHub が閉じの行と読む
    その行を、ここでは新しい開きとして読む。
    """
    marks = []
    opened = None  # 開いているフェンスの (文字, 長さ)
    for line in lines:
        if opened:
            marks.append(True)
            body = line.lstrip()
            run = body.rstrip(" \t")
            if len(line) - len(body) <= 3 and len(run) >= opened[1] and set(run) == {opened[0]}:
                opened = None
            continue
        opening = FENCE.match(line)
        if opening and not (opening[1][0] == "`" and "`" in opening[2]):
            opened = (opening[1][0], len(opening[1]))
        marks.append(opened is not None)
    return marks


def table_cells(line):
    return line.strip().removeprefix("|").removesuffix("|").split("|")


def table_delimiter(line, header):
    """line が、header を見出し行とする表の区切り行か。

    区切り行は、`|` を 1 つ以上含み、列の数が見出し行と同じ行。`|` の無い `---` は見出しの下線か区切り線で、
    リストの項目の形の行（`- | -`）はリストなので、どちらも区切り行にしない（GitHub の描画と同じ）。
    """
    return bool("|" in line and TABLE_DELIMITER.fullmatch(line) and not PARAGRAPH_LIST.match(line)
                and len(table_cells(header)) == len(table_cells(line)))


def table_marks(lines, fences):
    """行ごとに、区切り行で始まりが分かる表の行なら True を並べたリストを返す。

    表は、`|` を含む行の直後に区切り行（table_delimiter）があるときに始まる（先頭に `|` の無い
    「列 | 値」の形も含む）。空行か、見出し・リスト・引用・HTML のブロック・区切り線・コードフェンスの
    行で終わる。

    GitHub の描画と意図して違える点: 表の範囲の中でも `|` を含まない行は、表の行に数えない（GitHub では
    表の行になる）。見出し行に `|` が無い形（「本文」の下の `|---|`）も、表の始まりにしない（GitHub では
    表になる）。どちらも、本文を検査から外さないため。

    扱わない形: 引用（`>`）の中の表、リストの記号と同じ行から始まる表（「- 列 | 値」）、区切り行の字下げが
    空白 4 つ以上の表（リストの項目の中で深く字下げした表を含む）は、表の始まりにしない。セルの中の
    エスケープした `\\|` やコードスパンの中の `|` も列の区切りとして数えるので、列の数が合わなくなった表は
    始まりにしない。どれも、行は本文として検査される。

    見分けない形（GitHub と違って、行が検査されない）: 表の始まりは、`|` を含む行と、そのすぐ下の区切り行の
    2 行だけで決める。コードフェンスの中かどうかのほかは、その 2 行より前の文脈は見ない。このため、GitHub が前の文脈から表にしない形でも、
    2 行がそろえば表の始まりにし、その行と、続く `|` を含む行は検査されない。例: リストの項目や引用の
    段落を、字下げや `>` を落として続けた行（GitHub では項目や引用の段落の続き）。リストの項目の中の行を
    見出し行にして、区切り行だけが字下げを落とした形も同じ。
    空白 4 つ以上かタブで字下げした行（GitHub では、前の行が段落でなければコードブロック）。閉じていない HTML のブロック（`<details>` など）の
    中の行（GitHub では HTML のまま）。エスケープした `\\|` を区切りに数えたときだけ、見出し行と区切り行の
    列の数が合う行（GitHub では `\\|` は区切りにならない）。表の終わりも、行ごとに決める。表の直後の、
    タグだけの行（`<br>` など）や、空白 4 つ以上で字下げした行では表を終えない。リストの項目の中の表の
    すぐ下に、字下げなしで続けた行でも終えない。どれも、その後ろの `|` を含む行は検査されない（GitHub では
    表が終わる）。
    """
    marks = [False] * len(lines)
    in_table = False
    for index, line in enumerate(lines):
        block_start = bool(PARAGRAPH_HEADING.match(line) or PARAGRAPH_LIST.match(line)
                           or re.match(r"^ {0,3}>", line) or PARAGRAPH_HTML_BLOCK.match(line)
                           or HTML_BLOCK_OPENING.match(line) or THEMATIC_BREAK.fullmatch(line))
        if fences[index] or not line.strip() or block_start:
            in_table = False
        elif in_table:
            marks[index] = "|" in line
        elif "|" in line and index + 1 < len(lines) and table_delimiter(lines[index + 1], line):
            marks[index] = in_table = True  # 次の行（区切り行）は、表の行として次の周で印が付く
    return marks


def prose_lines(lines):
    """地の文の (行番号, 行) を順に返す。表の行・コードフェンス・見出しを除き、
    インラインコードを空白 1 文字に置き換えた行。表の行は、先頭が `|` の行と、
    区切り行で始まりが分かる表の行（table_marks）。"""
    fences = fence_marks(lines)
    tables = table_marks(lines, fences)
    for i, line in enumerate(lines, 1):
        if fences[i - 1] or tables[i - 1] or HEADING.match(line) or TABLE_ROW.match(line):
            continue
        # 空白 1 文字に置き換える。空文字だと前後のダッシュがつながって 1 個に縮む
        yield i, PROSE_INLINE_CODE.sub(" ", line)


class ParagraphUnsupported(ValueError):
    """通常段落の構造・表示文字を保証できない入力。"""


def paragraph_flanking(text, pos, width):
    """delimiter の左右の空白・Unicode 句読点から開閉可能性を判定する。"""
    before = text[pos - 1] if pos else " "
    after = text[pos + width] if pos + width < len(text) else " "
    punctuation = lambda value: unicodedata.category(value)[0] in "PS"
    left = not after.isspace() and (not punctuation(after) or before.isspace() or punctuation(before))
    right = not before.isspace() and (not punctuation(before) or after.isspace() or punctuation(after))
    if text[pos] == "_":
        return left and (not right or punctuation(before)), right and (not left or punctuation(after))
    return left, right


def paragraph_inline(text, depth=0):
    """限定した inline 構文の表示文字。複雑なリンク等は未計測へ戻す。"""
    if depth > 16:
        raise ParagraphUnsupported("深い inline の入れ子")
    out = []
    angle_no_close = False
    unmatched_widths = {}
    pos = 0
    punctuation = r'!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
    while pos < len(text):
        char = text[pos]
        if char == "\\" and pos + 1 < len(text):
            following = text[pos + 1]
            if following == "\n" or following in punctuation:
                out.append(" " if following == "\n" else following)
                pos += 2
                continue
        if char == "&":
            entity = PARAGRAPH_ENTITY.match(text, pos)
            if entity:
                value = entity[0]
                from html import unescape
                from html.entities import html5
                if value.startswith("&#") or value[1:] in html5:
                    out.append(unescape(value))
                    pos += len(value)
                    continue
        if text.startswith("<!--", pos):
            close = text.find("-->", pos + 4)
            body = text[pos + 4:close] if close >= 0 else ""
            if close < 0 or "--" in body or body.startswith((">", "->")) or body.endswith("-"):
                raise ParagraphUnsupported("非対応の inline HTML コメント")
            pos = close + 3
            continue
        if char == "`":
            end = pos + 1
            while end < len(text) and text[end] == "`":
                end += 1
            marker = text[pos:end]
            close = text.find(marker, end)
            # 異なる長さの run を部分一致させない。
            if close >= 0 and (close == 0 or text[close - 1] != "`") and (
                    close + len(marker) == len(text) or text[close + len(marker)] != "`"):
                out.append(" ")
                pos = close + len(marker)
                continue
            raise ParagraphUnsupported("閉じ方または run 長が非対応のコードスパン")
        image = text.startswith("![", pos)
        if char == "[" or image:
            opening = pos + int(image)
            close = text.find("]", opening + 1)
            if close >= 0 and close + 1 < len(text) and text[close + 1] == "(":
                label = text[opening + 1:close]
                if "[" in label or "\\" in label:
                    raise ParagraphUnsupported("入れ子またはエスケープを含むリンク表示文字")
                target_end = text.find(")", close + 2)
                target = text[close + 2:target_end] if target_end >= 0 else ""
                if target_end < 0 or any(char in target for char in "(\\\"'") or re.search(r"\s", target):
                    raise ParagraphUnsupported("閉じ方・入れ子・title・escape が非対応のリンク先")
                out.append(" " if image else paragraph_inline(label, depth + 1))
                pos = target_end + 1
                continue
            raise ParagraphUnsupported("参照リンク・画像または解決不能な角括弧表記")
        if char == "<" and not angle_no_close:
            close = text.find(">", pos + 1)
            if close >= 0:
                value = text[pos + 1:close]
                if re.fullmatch(r"(?:https?://|mailto:)[^\s<>]+", value):
                    out.append(value.removeprefix("mailto:"))
                elif re.fullmatch(r"/?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?", value):
                    if '\"' in value or "'" in value:
                        raise ParagraphUnsupported("引用符を含む inline HTML 属性")
                else:
                    raise ParagraphUnsupported("非対応の inline HTML・autolink")
                pos = close + 1
                continue
            angle_no_close = True
        if char in "*_":
            if text.startswith(char * 3, pos):
                raise ParagraphUnsupported("3 個以上の強調 delimiter run")
            width = 2 if text.startswith(char * 2, pos) else 1
            marker = char * width
            if char in unmatched_widths and unmatched_widths[char] != width:
                raise ParagraphUnsupported("異なる長さの強調 delimiter run の未解決併用")
            close = text.find(marker, pos + width)
            can_open, _ = paragraph_flanking(text, pos, width)
            can_close = close >= 0 and paragraph_flanking(text, close, width)[1]
            if can_open and close >= 0:
                close_width = 1
                while close + close_width < len(text) and text[close + close_width] == char:
                    close_width += 1
                if close_width != width:
                    raise ParagraphUnsupported("異なる長さの強調 delimiter run の部分対応")
            # intraword underscore は装飾としない。
            in_word = char == "_" and pos > 0 and text[pos - 1].isalnum()
            if close >= 0 and not in_word and char == "_" and close + width < len(text) and text[close + width].isalnum():
                raise ParagraphUnsupported("単語に隣接する underscore 強調の閉じ方")
            if can_open and can_close and not in_word:
                if text[pos + width:close].endswith("\\"):
                    raise ParagraphUnsupported("非対応の強調 delimiter の閉じ方")
                inner = text[pos + width:close]
                if inner and not inner[0].isspace() and not inner[-1].isspace():
                    out.append(paragraph_inline(inner, depth + 1))
                    pos = close + width
                    continue
            unmatched_widths[char] = width
            out.append(marker)
            pos += width
            continue
        out.append(char)
        pos += 1
    return "".join(out)


def paragraph_container_content(body):
    """除外 container の leaf が lazy continuation を持つ paragraph か。"""
    nested = 0
    while nested < 16:
        if re.match(r"^ *\t", body):
            raise ParagraphUnsupported("container 内の tab 字下げ")
        quote = re.match(r"^ {0,3}> ?", body)
        listing = PARAGRAPH_LIST.match(body)
        if quote:
            body = body[quote.end():]
        elif listing:
            body = body[listing.end():]
        else:
            break
        nested += 1
    if nested == 16:
        raise ParagraphUnsupported("深い container の入れ子")
    fence = PARAGRAPH_FENCE.match(body)
    if fence:
        if nested:
            raise ParagraphUnsupported("入れ子 container の fence 境界")
        return False, (fence[1][0], len(fence[1]))
    if not body.strip() or body.startswith("    ") or PARAGRAPH_HEADING.match(body) or THEMATIC_BREAK.fullmatch(body):
        return False, None
    if PARAGRAPH_HTML_BLOCK.match(body) or body.lstrip().startswith(("|", "<")):
        raise ParagraphUnsupported("container 内部の table・山括弧表記の境界")
    return True, None


def paragraph_measure(text):
    """依存なしの限定 Markdown 抽出。CommonMark 完全対応は保証しない。

    通常本文、soft/hard break、ATX/Setext、空行区切り、リスト/引用の継続・
    入れ子・lazy continuation、pipe table、同種 fence、4 space code、先頭 YAML
    frontmatter、CommonMark の block tag/comment/script 等を扱う。リスト/引用の
    内部はまとめて除外し、除外の両側は結合しない。リンクは単純な inline 形、
    単純な強調・escape・entity・閉じた単純な inline HTML コメント・同長 backtick span を扱う。参照リンク、3 個以上の
    強調 delimiter・異なる run 長の部分対応や未解決併用・深い入れ子・
    単語境界に曖昧さがある underscore、title/escape/
    入れ子を含むリンク先、引用符付き HTML 属性、escape/code を含む table 見出し
    などの複雑な inline、tab 字下げ（リスト記号後も含む）、入れ子 container の fence、
    container 内部の表・山括弧表記、閉じない frontmatter/HTML 等は
    文書全体を未計測とする。
    日本語を含む本文だけ。字数は非空白 codepoint、文数相当は「。！？!?」の run と
    残りの近似。HTML の flatten 等の構造消失は caller が明示する必要がある。
    """
    lines = text.splitlines()
    rows, current = [], []
    container = None
    after_blank = False
    fence = None
    html_end = None
    html_to_blank = False
    table = False

    def flush():
        if current:
            body = paragraph_inline("\n".join(line for _, line in current))
            if PARAGRAPH_JA.search(body):
                chars = len(re.sub(r"\s", "", body))
                sentences = sum(bool(re.sub(r'[\s」』）)\]】”’]+', "", part))
                                for part in re.split(r"[。！？!?]+", body))
                rows.append(dict(line=current[0][0], end_line=current[-1][0],
                                 sentences=sentences, chars=chars))
            current.clear()

    try:
        start = 0
        if lines and lines[0].strip() == "---":
            closing = next((n for n in range(1, len(lines))
                            if lines[n].strip() in ("---", "...")), None)
            if closing is None:
                raise ParagraphUnsupported("閉じない frontmatter")
            start = closing + 1
        for index in range(start, len(lines)):
            line = lines[index]
            number = index + 1
            if fence:
                if re.fullmatch(r" {0,3}" + re.escape(fence[0]) +
                                "{" + str(fence[1]) + r",}[ \t]*", line):
                    fence = None
                continue
            if html_end:
                if re.search(html_end, line, re.I):
                    html_end = None
                continue
            if not line.strip():
                flush()
                after_blank = True
                if container:
                    if container[0] == "quote":
                        container = None
                    else:
                        container = (container[0], container[1], False, container[3])
                table = html_to_blank = False
                continue
            if html_to_blank:
                continue
            if re.match(r"^ *\t", line):
                raise ParagraphUnsupported("tab 字下げ")
            indent = len(line) - len(line.lstrip(" "))
            if container:
                quote = re.match(r"^ {0,3}> ?", line)
                inside = (container[0] == "quote" and quote) or (container[0] == "list" and indent >= container[1])
                if inside:
                    body = line[quote.end():] if container[0] == "quote" else line[container[1]:]
                    if re.match(r"^ *\t", body):
                        raise ParagraphUnsupported("container 内の tab 字下げ")
                    if container[3]:
                        marker, width = container[3]
                        closing = re.fullmatch(r" {0,3}" + re.escape(marker) + "{" + str(width) + r",}[ \t]*", body)
                        container = (container[0], container[1], False, None if closing else container[3])
                    elif container[2] is True and PARAGRAPH_SETEXT.match(body):
                        container = (container[0], container[1], False, None)
                    elif body.startswith("    ") and container[2] is True and not after_blank:
                        pass  # paragraph の字下げ継続は code block にしない。
                    else:
                        active, inner_fence = paragraph_container_content(body)
                        container = (container[0], container[1], active, inner_fence)
                    after_blank = False
                    continue
                interrupt = bool(PARAGRAPH_HEADING.match(line) or PARAGRAPH_FENCE.match(line)
                                 or PARAGRAPH_HTML_BLOCK.match(line) or quote or PARAGRAPH_LIST.match(line)
                                 or THEMATIC_BREAK.fullmatch(line))
                if interrupt or after_blank or container[2] is False:
                    container = None
                else:
                    continue
            after_blank = False
            if re.match(r"^ {0,3}>", line):
                flush()
                body = re.sub(r"^ {0,3}> ?", "", line, count=1)
                active, inner_fence = paragraph_container_content(body)
                table = False
                container = ("quote", 0, active, inner_fence)
                continue
            if current and PARAGRAPH_SETEXT.match(line):
                current.clear()  # リストより先に直前 paragraph の Setext を判定。
                continue
            listing = PARAGRAPH_LIST.match(line)
            if listing and not THEMATIC_BREAK.fullmatch(line):
                # 2. は既存 paragraph を中断しない（先頭なら ordered list）。
                if not current or re.match(r" {0,3}(?:[-+*]|1[.)])(?:[ \t]+|$)", line):
                    flush()
                    if "\t" in listing[3]:
                        raise ParagraphUnsupported("リスト記号後の tab 字下げ")
                    spaces = len(listing[3])
                    content_indent = len(listing[1]) + len(listing[2]) + (spaces if 1 <= spaces <= 4 else 1)
                    body = line[content_indent:]
                    active, inner_fence = paragraph_container_content(body)
                    table = False
                    container = ("list", content_indent, active, inner_fence)
                    continue
            if table:
                interrupt = bool(PARAGRAPH_HEADING.match(line) or PARAGRAPH_FENCE.match(line)
                                 or PARAGRAPH_LIST.match(line) or re.match(r"^ {0,3}>", line)
                                 or PARAGRAPH_HTML_BLOCK.match(line) or HTML_BLOCK_OPENING.match(line)
                                 or THEMATIC_BREAK.fullmatch(line))
                if not interrupt:
                    continue  # CommonMark+table は pipe なしの本文行も table に含める。
                table = False
            if index + 1 < len(lines) and "|" in line and TABLE_DELIMITER.fullmatch(lines[index + 1]):
                if "\\" in line or "`" in line:
                    raise ParagraphUnsupported("table 見出しの escape・code span")
                if len(table_cells(line)) == len(table_cells(lines[index + 1])):
                    flush()
                    table = True
                    continue
            if PARAGRAPH_HEADING.match(line):
                flush()
                continue
            if THEMATIC_BREAK.fullmatch(line):
                flush()
                continue
            opening = PARAGRAPH_FENCE.match(line)
            if opening:
                flush()
                marker, info = opening.groups()
                if marker[0] == "`" and "`" in info:
                    raise ParagraphUnsupported("backtick を含む fence info")
                fence = (marker[0], len(marker))
                continue
            if indent >= 4 and not current:
                continue
            stripped = line[indent:] if indent <= 3 else ""
            ending = None
            if stripped.startswith("<!--"):
                ending = r"-->"
            elif stripped.startswith("<?"):
                ending = r"\?>"
            elif stripped.startswith("<![CDATA["):
                ending = r"\]\]>"
            elif re.match(r"<![A-Z]", stripped):
                ending = ">"
            else:
                raw_tag = re.match(r"<(script|pre|style|textarea)(?:[ \t>]|$)", stripped, re.I)
                if raw_tag:
                    ending = r"</" + raw_tag[1] + r"\s*>"
            if ending:
                flush()
                if not re.search(ending, stripped, re.I):
                    html_end = ending
                continue
            generic_tag = re.fullmatch(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?>\s*", stripped)
            if PARAGRAPH_HTML_BLOCK.match(line) or (generic_tag and not current):
                flush()
                html_to_blank = True
                continue
            if re.match(r" {0,3}\[[^\]]+\]:", line):
                raise ParagraphUnsupported("参照定義または拡張構文")
            current.append((number, line))
        flush()
        if html_end:
            raise ParagraphUnsupported("閉じない HTML block")
    except ParagraphUnsupported as error:
        return None, dict(status="unmeasured", reason=str(error))
    return rows, dict(status="measured", reason=None)


def paragraph_result(text, unmeasured_reason=None):
    rows, state = (None, dict(status="unmeasured", reason=unmeasured_reason)) if unmeasured_reason else paragraph_measure(text)
    stats = dict(paragraph_count=None, paragraph_max_sentences=None, paragraph_max_chars=None)
    hits = None
    if rows is not None:
        stats = dict(paragraph_count=len(rows),
                     paragraph_max_sentences=max((r["sentences"] for r in rows), default=0),
                     paragraph_max_chars=max((r["chars"] for r in rows), default=0))
        hits = [dict(row, severity="weak") for row in rows
                if row["sentences"] >= PARAGRAPH_SENTENCES or row["chars"] >= PARAGRAPH_CHARS]
    return dict(paragraph_length=hits, paragraph_measurement=state), stats


def paragraph_baseline(baseline, current):
    """移動の同一性は追わず、計測済みの統計だけを比較する。"""
    if "paragraph_measurement" not in baseline:
        return dict(status="not_comparable", reason="旧 baseline に段落計測の情報がない")
    names = ("paragraph_count", "paragraph_max_sentences", "paragraph_max_chars")
    for data in (baseline, current):
        state = data.get("paragraph_measurement")
        if not isinstance(state, dict) or state.get("status") not in ("measured", "unmeasured"):
            return dict(status="not_comparable", reason="baseline の段落計測状態の形式が不正")
        if state["status"] != "measured":
            return dict(status="not_comparable", reason="前回または今回の段落長が未計測")
        stats, hits = data.get("stats"), data.get("paragraph_length")
        if (not isinstance(stats, dict) or not isinstance(hits, list) or
                any(type(stats.get(name)) is not int or stats[name] < 0 for name in names)):
            return dict(status="not_comparable", reason="baseline の段落情報の形式が不正")
        if stats["paragraph_count"] < len(hits):
            return dict(status="not_comparable", reason="baseline の段落件数が不整合")
        for hit in hits:
            if (not isinstance(hit, dict) or hit.get("severity") != "weak" or
                    any(type(hit.get(name)) is not int or hit[name] < 1
                        for name in ("line", "end_line", "chars", "sentences")) or
                    hit["line"] > hit["end_line"] or
                    (hit["sentences"] < PARAGRAPH_SENTENCES and hit["chars"] < PARAGRAPH_CHARS)):
                return dict(status="not_comparable", reason="baseline の段落明細の形式が不正")
    previous = {name: baseline["stats"][name] for name in names}
    following = {name: current["stats"][name] for name in names}
    previous["paragraph_hits"] = len(baseline["paragraph_length"])
    following["paragraph_hits"] = len(current["paragraph_length"])
    return dict(status="comparable", baseline=previous, current=following,
                delta={name: following[name] - previous[name] for name in previous})


def summarize_paragraphs(result):
    state = result["paragraph_measurement"]
    out = ["=== 通常段落の長さ（弱） ===",
           "目安: 5 文相当以上または 250 字以上。論点のまとまりを確認し、長さだけで違反にしない。"]
    if state["status"] != "measured":
        out.append("未計測（該当 0 件ではない）: " + state["reason"])
        return "\n".join(out)
    stats = result["stats"]
    out.append(f"対象 {stats['paragraph_count']} 段落 / 該当 {len(result['paragraph_length'])} 件 / "
               f"最大 {stats['paragraph_max_sentences']} 文相当・{stats['paragraph_max_chars']} 字")
    for hit in result["paragraph_length"]:
        out.append(f"  L{hit['line']}-L{hit['end_line']}: [弱] {hit['sentences']} 文相当 / {hit['chars']} 字")
    return "\n".join(out)


def summarize_paragraph_baseline(comparison):
    if comparison["status"] != "comparable":
        return "=== 段落の baseline 比較 ===\n比較不能: " + comparison["reason"]
    out = ["=== 段落の baseline 比較（位置の同一性を追わない） ==="]
    for name, previous in comparison["baseline"].items():
        out.append(f"{name}: 前回 {previous} → 今回 {comparison['current'][name]} "
                   f"(差 {comparison['delta'][name]:+d})")
    return "\n".join(out)


def prose_text(lines) -> str:
    """地の文。表の行・コードフェンス・見出しを除き、インラインコードを取り除いた本文。"""
    return "\n".join(line for _, line in prose_lines(lines))


# --- 記号表記（S9）-------------------------------------------------------------
# tech-write/references/style.md の S9 の字形からはずれた記号を、日本語の文字を含む
# 地の文の行から拾う。半角の記号は正当な用法が多いので、すべて弱シグナルとして出す。
# 数字と英字は対象にしない。

JA = "぀-ヿ㐀-鿿"  # ひらがな・カタカナ・漢字（文字クラスの中身）
SYMBOL_URL = re.compile(r"https?://\S+|<[^<>\n]+>")  # URL と HTML タグ（属性の引用符を拾わない）
SYMBOL_LINK_TARGET = re.compile(r"\]\([^()\n]*\)")  # Markdown のリンク・画像の宛先。リンクテキストは本文なので残す
SYMBOL_JA_LINE = re.compile(f"[{JA}]")
SYMBOL_PATTERNS = [  # (表示する記号, パターン)
    # 先読みで日本語の有無を見てから本体を取る。日本語を挟む 2 つの `[^()\n]*` を並べると、
    # 閉じ記号のない長い 1 行で試行ごとに行末まで走り、2 乗時間になる
    ("( )", re.compile(rf"\((?=[^()\n]*[{JA}])[^()\n]*\)")),
    (":", re.compile(rf"(?<=[{JA}]):")),
    # 片側が日本語で、もう片側が英数字・パスの文字でないスラッシュ（A/B やパスは除く）
    ("/", re.compile(rf"(?<=[{JA}])/(?![A-Za-z0-9._~-])|(?<![A-Za-z0-9._~-])/(?=[{JA}])")),
    ("~", re.compile(r"(?<!~)~(?![~/])")),
    ("～", re.compile("～")),
    ("…", re.compile("(?<!…)…(?!…)")),
    ("...", re.compile(rf"(?<=[{JA}])\.{{3}}(?!\.)|(?<!\.)\.{{3}}(?=[{JA}])")),
    ('" "', re.compile(rf'"(?=[^"\n]*[{JA}])[^"\n]*"')),
]


def symbol_hits(lines):
    """記号表記のヒット。コードスパン・フェンス・表・見出し・URL・Markdown のリンク先・引用行と、
    例示のラベルで始まる行（is_quotish）は対象外で、日本語の文字を含まない行は記号が半角でも拾わない。ラベル直後の半角コロンだけは、ラベルを含めた
    行に日本語があれば拾い、そのほかの記号はラベルを除いた残りに日本語があるときだけ拾う。"""
    found = []
    for i, line in prose_lines(lines):
        if is_quotish(line):
            continue
        probe = SYMBOL_URL.sub(" ", SYMBOL_LINK_TARGET.sub("]", line))
        # 箇条書き先頭のラベルを句点で区切った形（`- **名前**。説明`）。ラベルの区切りは全角コロン
        if label_period(probe):
            found.append({
                "line": i, "match": "**ラベル**。",
                "text": line.strip()[:120],
                "in_quote_context": False,
                "severity": "weak",
            })
        # 日本語の有無はラベルを含めた行全体で決める（S9: 日本語を含まない行だけが半角のまま残せる）
        line_has_ja = bool(SYMBOL_JA_LINE.search(probe))
        # 箇条書き先頭のラベル（`- **名前:** 説明`）の太字は、末尾のコロンごと対象から外す。
        # ただしラベルと説明を区切る半角コロンそのものは、日本語を含む行なら S3 の字形違反として拾う
        label_start = label_bold_start(probe)
        if label_start is not None:
            if line_has_ja and label_half_colon(probe, label_start):
                found.append({
                    "line": i, "match": "**ラベル**:",
                    "text": line.strip()[:120],
                    "in_quote_context": False,
                    "severity": "weak",
                })
            bold = BOLD.match(probe, label_start)
            probe = probe[:label_start] + " " + probe[bold.end():]
        if not SYMBOL_JA_LINE.search(probe):
            continue
        for label, pattern in SYMBOL_PATTERNS:
            for _ in pattern.finditer(probe):
                found.append({
                    "line": i, "match": label,
                    "text": line.strip()[:120],
                    "in_quote_context": False,
                    "severity": "weak",
                })
    return found


# --- 読点の多い文（S11）--------------------------------------------------------
# tech-write/references/style.md の S11 で、1 文に読点が 3 つ以上ある文を拾う弱シグナル。
# 記号表記と同じく 1 行ずつ見て、行の中を文末の記号（。！？!?）で文に分ける。行はつながない
# （文の途中で行を折り返した文は、行ごとに数える）。括弧の中の読点は数えない（括弧の中は別の構造なので、
# 外の切れ目の重さに入らない）。半角の [ ] は Markdown のリンクの文字を囲むので括弧に数えず、
# リンクの文字は本文として数える。リンクの宛先は ( ) の中なので数えず、URL は除く（URL の中の ( ) の対は 1 段まで URL に含める）。
# どの読点が小さな切れ目かは文脈で決まるので、強シグナルにしない。
# match は、文から行頭の項目の記号（「・」・番号と閉じ丸括弧（全角・半角）・丸数字「①〜⑳」・チェックボックス「[ ]」の 4 種だけ）と、
# URL を除いた後に括弧を含まないリンクの宛先と、読点と空白を除いた先頭 120 字。--baseline は「カテゴリ + match」で
# 同じ指摘かを決めるので、読点を減らす途中の文と、この 4 種の番号を振り直した項目と、http の URL か括弧の無い宛先だけを
# 変えた文は同じ指摘のまま残り（宛先に括弧を含む相対リンクは鍵に残る）、
# 別の文が増えたときだけ new になる。同じ文が 2 回あれば 1 つの鍵にまとまり、件数で比べる。読点の数は count に置く。
# 先頭の YAML の frontmatter は、記号表記や語句のカテゴリと同じく地の文として数える（SKILL.md の description も拾う。段落の長さは frontmatter を除く）。

TOUTEN_LIMIT = 3
TOUTEN_OPEN = "「『（(【［〔"
TOUTEN_CLOSE = "」』）)】］〕"
TOUTEN_END = "。！？!?"
TOUTEN_KEY_DROP = re.compile(r"[、\s]")
# 鍵から落とす行頭の項目の記号（中点・番号と閉じ丸括弧・丸数字・チェックボックス）。番号を振り直しても同じ指摘のまま残す
TOUTEN_KEY_ITEM = re.compile(r"^(?:・|[0-9０-９]+[）)]|[①-⑳]|\[[ xX]\])\s*")
# 読点の検査で除く URL。空白と丸括弧を除く ASCII の字だけを URL とみなし、全角の字（読点・句点・括弧・かな漢字）の
# 手前で止める（記号表記の SYMBOL_URL は空白まで続く）。半角の ) でも止まるので、URL を囲む ( ) は閉じたまま残る。
# URL の直後の半角の ! と ? は URL の一部とみなし、文の区切りにしない。地の文の < … > はタグとして除く（比べの式も消える）。
# URL の中の ( ) の対（Wikipedia の Foo_(bar) など）は 1 段まで URL に含める。これはリンクの宛先を
# SYMBOL_LINK_TARGET（中に括弧の無い宛先）で鍵から除けるようにするためで、括弧の深さは対を含めなくても変わらない
TOUTEN_URL = re.compile(r"https?://(?:[!-'*-~]|\([!-'*-~]*\))+|<[^<>\n]+>")


def touten_hits(lines):
    """読点が TOUTEN_LIMIT 個以上ある日本語の文。line は文のある行、match は文から読点と空白を除いた先頭 120 字、
    count は読点の数、text は文の先頭 120 字。"""
    found = []
    for i, line in prose_lines(lines):
        # 画像の ![ の ! は文末の記号でないので外す。リンクの宛先は ( ) の中にあるので数えない
        # （URL は ) の手前で止まるので、宛先の ( ) は閉じたまま残る）
        probe = TOUTEN_URL.sub(" ", line.replace("![", "["))
        if not probe.strip() or is_quotish(probe):
            continue
        item = LIST_ITEM.match(probe)
        chars, depth, count = [], 0, 0
        for ch in probe[item.end() if item else 0:].strip() + "\n":
            if ch == "\n" or (ch in TOUTEN_END and depth == 0):
                if ch != "\n":
                    chars.append(ch)
                sentence = "".join(chars).strip()
                if count >= TOUTEN_LIMIT and SYMBOL_JA_LINE.search(sentence):
                    found.append({
                        "line": i, "match": TOUTEN_KEY_DROP.sub("", SYMBOL_LINK_TARGET.sub("]", TOUTEN_KEY_ITEM.sub("", sentence)))[:120], "count": count,
                        "text": sentence[:120],
                        "in_quote_context": False,
                        "severity": "weak",
                    })
                chars, depth, count = [], 0, 0
                continue
            chars.append(ch)
            if ch in TOUTEN_OPEN:
                depth += 1
            elif ch in TOUTEN_CLOSE:
                depth = max(0, depth - 1)
            elif ch == "、" and depth == 0:
                count += 1
    return found


# --- 読点で割った短い句（S13）-------------------------------------------------
# tech-write/references/style.md の S13 で、見出しを読点で 2 つの句に割る形と、リード文・キャッチコピーの「〜を、〜。」と、
# 述語を省いて助詞で止める文を拾う弱シグナル。キーの名前 wo_comma_phrases は --baseline の互換のために変えない。
# 拾う形は 3 つ（form に入れる）:
#   heading  … 見出しの行（ATX の #・Setext・HTML の <h1>〜<h6> と <title>・先頭の frontmatter の最上位の title: の値）の、括弧（引用符 “ ” を含む）・コード・URL の外の
#              文字に読点がある。助詞で止めた見出しも列挙の読点の見出しもここに入る（短く立つ句の並びは S9 の中点）。HTML のコメントの中は見ない
#   particle … 見出しでない行の、括弧の外に読点があり、句点・感嘆符の直前が格助詞で終わる、WO_PARTICLE_LIMIT 字以下の文
#   line     … 行の全体が句点で終わる 1 文で、括弧の外の読点が「を、」の 1 つだけの、WO_LINE_LIMIT 字以下の行。箇条書きの項目と、
#              前後の行と段落をつくる行は見ない（このスキル群の本文のように 1 文ずつ改行した段落の、述語まで書いた文に当てないため）
# 数えない所は読点の多い文（touten_hits）にそろえる: コードスパン・コードフェンス・表・`>` の引用行・例示のラベルの行・
# URL と HTML のタグの中。括弧（「」『』（）など）の中の「を、」と読点も数えない（悪例として引いた句と見分けるため）。
# 字数は、括弧の中を含めた文から空白と文末の記号（。！!）を除いて数える。上限は較正で決めた（docstring）。正当な文にも当たるので、強シグナルにしない。

WO_COMMA = "を、"
# 見出しの URL。空白か < > までを URL とみなす（TOUTEN_URL は全角の字の手前で止まるので、URL の中の読点が外に残る）
WO_HEADING_URL = re.compile(r"https?://[^\s<>]+")
# 「から」は入れない。格助詞の「から」（ここから）と理由の「から」（ありませんから）は直前の字で見分けられないため
WO_PARTICLE_END = re.compile(r"(?:まで|より|[にでへをと])$")
# 「と」で終わる名詞・副詞（こと・あと・もっと など）は助詞でないので拾わない
WO_NOT_PARTICLE = re.compile(r"(?:こと|あと|もと|ひと|そと|っと)$")
WO_PARTICLE_LIMIT = 40
WO_LINE_LIMIT = 24
WO_END = "。！!"
WO_ATX = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
WO_HTML_HEADING = re.compile(r"<(h[1-6]|title)\b[^<>]*>(.*?)</\1\s*>", re.I)
# 先頭の frontmatter の最上位（字下げなし）の title: の値と、値を囲む引用符
WO_FRONTMATTER_TITLE = re.compile(r"^title:[ \t]*(.*?)[ \t]*$")
WO_YAML_QUOTED = re.compile(r"""^(["'])(.*)\1$""")
# 見出しの判定だけで数えない括弧。読点の多い文と共用の TOUTEN_OPEN・TOUTEN_CLOSE に、S9 の表の引用符 “ ” を足す
# （TOUTEN_* に足すと、読点の多い文と本文の形の件数も動くので、見出しの判定だけで扱う）
WO_HEADING_OPEN = TOUTEN_OPEN + "“"
WO_HEADING_CLOSE = TOUTEN_CLOSE + "”"
# HTML の見出しの中の <code>…</code>。中の読点を見出しの読点と読まない
WO_HTML_CODE = re.compile(r"<code\b[^<>]*>.*?</code\s*>", re.I)
WO_LINK = re.compile(r"!?\[([^\]\n]*)\]\([^()\n]*\)")
WO_EMPHASIS = re.compile(r"\*\*|__")
WO_ITEM = re.compile(r"^\s*(?:(?:[-*+]|[0-9]+[.)])\s+|(?:・|[0-9０-９]+[）)]|[①-⑳])\s*)(?:\[[ xX]\]\s*)?")


def _wo_probe(text, heading=False):
    """検査に使う文字。リンクは文字だけにし、HTML のタグと太字の印は外す。コードスパンと URL は「□」1 字に置き換える
    （文がコードで終わるとき、その前の助詞で止めたと読まないため）。見出しでは、<code>…</code> も「□」にし、
    URL は空白か < > までを置き換える。"""
    if heading:
        text = WO_HTML_CODE.sub("□", text)
    probe = NOTATION_HTML_TAG.sub("", WO_LINK.sub(r"\1", PROSE_INLINE_CODE.sub("□", text)))
    if heading:
        probe = WO_HEADING_URL.sub("□", probe)
    probe = TOUTEN_URL.sub("□", probe)
    return WO_EMPHASIS.sub("", probe).strip()


def _wo_sentences(text, heading=False):
    """text を括弧の外の文末の記号で文に分け、(文, 括弧の外の文字, 文末の記号) を返す。
    見出しは全体を 1 文とし、引用符 “ ” も括弧に数える。括弧の外の文字では、括弧とその中を「□」1 字に置き換える。"""
    opening, closing = (WO_HEADING_OPEN, WO_HEADING_CLOSE) if heading else (TOUTEN_OPEN, TOUTEN_CLOSE)
    sentences = []
    chars, outer, depth = [], [], 0
    for ch in text + "\n":
        if ch == "\n" or (ch in TOUTEN_END and depth == 0 and not heading):
            sentence = "".join(chars).strip()
            if sentence:
                sentences.append((sentence, "".join(outer).strip(), "" if ch == "\n" else ch))
            chars, outer, depth = [], [], 0
            continue
        chars.append(ch)
        if ch in opening:
            if depth == 0:
                outer.append("□")
            depth += 1
        elif ch in closing and depth > 0:
            depth -= 1
        elif depth == 0:
            outer.append(ch)
    return sentences


def _wo_particle(outer):
    """outer（文末の記号を除いた、括弧の外の文字）に読点があり、格助詞で終わるか。"""
    return "、" in outer and bool(WO_PARTICLE_END.search(outer)) and not WO_NOT_PARTICLE.search(outer)


def _wo_paragraph_edge(lines, fences, index):
    """index の行が、隣の行と同じ段落をつくらない行か（文書の端・空行・見出し・箇条書き・引用・コードフェンス・
    表・区切り線・HTML のタグで始まる行）。"""
    if index < 0 or index >= len(lines) or fences[index]:
        return True
    line = lines[index]
    return bool(not line.strip() or PARAGRAPH_HEADING.match(line) or PARAGRAPH_LIST.match(line)
                or re.match(r"^ {0,3}>", line) or TABLE_ROW.match(line) or THEMATIC_BREAK.fullmatch(line)
                or PARAGRAPH_SETEXT.match(line) or line.lstrip().startswith("<"))


def _wo_length(sentence):
    return len(re.sub(r"\s", "", sentence))


def _wo_mask_comments(lines, fences):
    """見出しの判定に使う行。閉じた HTML のコメントの中を空白に置き換える（行の数と字の位置は変えない）。
    同じ行で閉じるコメントはどこにあっても伏せ、行をまたぐコメントは行頭（字下げ 3 字まで）の <!-- で始まるものだけを伏せる
    （段落の中の閉じない <!-- の後ろの見出しは拾う）。<!-- に最も近い --> で閉じる。コードフェンスの行とコードスパンの中の
    <!-- と --> はコメントの印と読まない。"""
    source = "\n".join(" " * len(line) if fences[k] else PROSE_INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)
                       for k, line in enumerate(lines))
    joined = list("\n".join(lines))
    pos = 0
    while True:
        start = source.find("<!--", pos)
        if start < 0:
            break
        close = source.find("-->", start + 4)
        if close < 0:
            break
        end = close + 3
        # 行をまたぐコメントは、<!-- の前が行頭からの空白 3 字までのときだけ伏せる
        indent = source[source.rfind("\n", 0, start) + 1:start]
        if "\n" in source[start:end] and not (len(indent) <= 3 and not indent.strip(" ")):
            pos = start + 4
            continue
        for k in range(start, end):
            if joined[k] != "\n":
                joined[k] = " "
        pos = end
    return "".join(joined).split("\n")


def wo_comma_hits(lines, fences):
    """読点で割った短い句。line は行番号、form は heading・particle・line のどれか、match は文から空白を除いた先頭 120 字、
    text は文の先頭 120 字。見出しの行は heading だけを見て、ほかの行は particle を先に、次に line を見る（1 つの文は 1 件だけ）。"""
    tables = table_marks(lines, fences)
    frontmatter_end = None
    if lines and lines[0].strip() == "---":
        frontmatter_end = next((j for j in range(1, len(lines)) if lines[j].strip() in ("---", "...")), None)
    masked = _wo_mask_comments(lines, fences)
    found = []

    def hit(i, form, sentence):
        found.append({
            "line": i, "form": form,
            "match": re.sub(r"\s", "", sentence)[:120],
            "text": sentence[:120],
            "in_quote_context": False,
            "severity": "weak",
        })

    def heading_hit(i, text):
        probe = _wo_probe(text, heading=True)
        if not probe:
            return
        # 括弧・かぎ括弧の中は _wo_sentences が「□」に、コードと URL は _wo_probe が「□」にしてある
        _, outer, _ = _wo_sentences(probe, heading=True)[0]
        if "、" in outer:
            hit(i, "heading", probe)

    for index, line in enumerate(lines):
        i = index + 1
        if fences[index] or tables[index] or TABLE_ROW.match(line) or is_quotish(line) or not line.strip():
            continue
        title = WO_FRONTMATTER_TITLE.match(line) if frontmatter_end and 0 < index < frontmatter_end else None
        if title:
            # 先頭の frontmatter の最上位の title: はページの題（<h1>・<title> になる）なので見出しとして見る
            heading_hit(i, WO_YAML_QUOTED.sub(r"\2", title.group(1)))
            continue
        atx = WO_ATX.match(line)
        if atx:
            # HTML のコメントの中の見出しの形は拾わない（コメントの外の部分だけを見出しの文字として見る）
            atx = WO_ATX.match(masked[index])
            if atx:
                heading_hit(i, atx.group(1) or "")
            continue
        following = lines[index + 1] if index + 1 < len(lines) else ""
        if (PARAGRAPH_SETEXT.match(following) and not fences[index + 1] and index + 1 != frontmatter_end
                and not PARAGRAPH_LIST.match(line) and not PARAGRAPH_SETEXT.match(line)
                and not HTML_BLOCK_OPENING.match(line)):
            heading_hit(i, masked[index])
            continue
        # コードスパンと HTML のコメントの中の <h1>〜<h6>・<title> は見出しと読まない
        for m in WO_HTML_HEADING.finditer(PROSE_INLINE_CODE.sub("□", masked[index])):
            heading_hit(i, m.group(2))
        rest = WO_HTML_HEADING.sub(" ", line)
        item = WO_ITEM.match(rest)
        probe = _wo_probe(rest[item.end() if item else 0:])
        sentences = _wo_sentences(probe)
        # 1 文の行は、箇条書きの項目でなく、前後の行と段落をつくらない行（リード文・キャッチコピーの置き方）だけを見る
        alone = (not item and _wo_paragraph_edge(lines, fences, index - 1)
                 and _wo_paragraph_edge(lines, fences, index + 1))
        for sentence, outer, end in sentences:
            if end and end in WO_END and _wo_particle(outer) and _wo_length(sentence) <= WO_PARTICLE_LIMIT:
                hit(i, "particle", sentence)
            elif (alone and len(sentences) == 1 and end == "。" and WO_COMMA in outer and outer.count("、") == 1
                  and _wo_length(sentence) <= WO_LINE_LIMIT):
                hit(i, "line", sentence)
    return found


LIST_ITEM = re.compile(r"^\s*(?:[-*+]|[0-9]+[.)])\s+")
LABEL_TAIL = re.compile(r"\s*(?:[:：]|$)")
LABEL_PERIOD_INSIDE = re.compile(r"。(?:\*\*|__)$")
LABEL_COLON_INSIDE = re.compile(r"[:：](?:\*\*|__|</(?:b|strong)>)$")
LABEL_HALF_COLON_INSIDE = re.compile(r":(?:\*\*|__|</(?:b|strong)>)$")
LABEL_HALF_COLON_AFTER = re.compile(r"\s*:")


def label_half_colon(line: str, start: int) -> bool:
    """ラベル太字（`label_bold_start` が返した位置）が、半角コロンで説明と区切られているか
    （`**名前**:` / `**名前** :` / `**名前:**`）。全角コロンは含めない。"""
    bold = BOLD.match(line, start)
    return bool(LABEL_HALF_COLON_INSIDE.search(bold.group(0))) or bool(LABEL_HALF_COLON_AFTER.match(line, bold.end()))


def label_bold_start(line: str):
    """箇条書き先頭のラベル太字の開始位置。ラベルでなければ None。

    ラベルは、項目の先頭にある太字で、中身がコロンで終わるか、直後にコロンまたは行末が
    続くもの（`- **名前**: 説明` / `- **名前:** 説明` / `1. **手順**`）。
    先頭にあっても直後に文が続く太字（`- **注意** この操作は…`）は強調なのでラベルにしない。
    """
    item = LIST_ITEM.match(line)
    if not item:
        return None
    bold = BOLD.match(line, item.end())
    if not bold:
        return None
    if LABEL_COLON_INSIDE.search(bold.group(0)) or LABEL_TAIL.match(line, bold.end()):
        return bold.start()
    return None


def label_period(line: str) -> bool:
    """箇条書き先頭の太字の直後が句点か（`- **名前**。説明` / `1. **名前。**説明`）。"""
    item = LIST_ITEM.match(line)
    if not item:
        return False
    bold = BOLD.match(line, item.end())
    if not bold:
        return False
    return bool(LABEL_PERIOD_INSIDE.search(bold.group(0))) or line.startswith("。", bold.end())


def is_quotish(line: str) -> bool:
    """引用・例示らしい行か。ヒットを弱シグナル扱いにするためのヒント。"""
    stripped = line.lstrip()
    if stripped.startswith(">"):
        return True
    # 「素の文体:」「Before:」「例:」等のラベル行は悪例引用であることが多い
    return bool(re.match(r"[-*+]?\s*(素の文体|Before|悪い例|例|適用後|After)\s*[:：]", stripped))


# style.md の S7 の表の「語」の列と同じ語。表を変えたら合わせる（dev/tests/test_scan_domain_terms.py が照合する）
DOMAIN_TERMS = ["正本", "版", "鍵", "署名", "道具", "枝", "試験"]
DOMAIN_TERM_PATTERNS = [
    (w, re.compile(r"(?:^|(?<=[ぁ-ゖ「『【（(\[・／。、：|]))" + w + r"(?![一-龥ァ-ヺ])")) for w in DOMAIN_TERMS
]
# 行頭の見出し・箇条書き・タスクリストの印・引用・コメントの記号と空白。外した後の先頭を行頭として扱う
DOMAIN_TERM_LEAD = re.compile(r"^[ \t]*(?:(?:#{1,6}|>|[-*+]|[0-9]{1,9}[.)]|\[[ xX]\])[ \t]+)*")
# 表のセルの頭の空白。外した後の先頭を、前が | の位置として扱う
DOMAIN_TERM_CELL = re.compile(r"\|[ \t]+")


def domain_term_hits(lines, fences):
    """S7 の表の語を、単独の名詞の形で拾う。すべて弱シグナル。"""
    found = []
    for i, line in enumerate(lines, 1):
        if fences[i - 1]:
            continue
        probe = DOMAIN_TERM_CELL.sub("|", DOMAIN_TERM_LEAD.sub("", line.replace("**", "")))
        for word, pattern in DOMAIN_TERM_PATTERNS:
            for _ in pattern.finditer(probe):
                found.append({
                    "line": i, "match": word,
                    "text": line.strip()[:120],
                    "in_quote_context": is_quotish(line),
                    "severity": "weak",
                })
    return found


# --- 日本語の表記（S12）--------------------------------------------------------
# tech-write/references/style.md の S12 のうち、守られにくい 5 つを拾う弱シグナル。
# どれもコードフェンス・コードスパンの中と、『』（作品名）の中は見ない。

# 漢字・ひらがな・カタカナ（長音記号「ー」と「々」を含む）。中点・句読点・括弧などの記号は含めない
NOTATION_JA = "ぁ-ゖゝゞァ-ヺー-ヾ㐀-䶿一-鿿豈-﫿々〆"
# 全角の句読点・中点・コロン・セミコロン・括弧
NOTATION_FW_MARKS = "、。，．・：；「」『』（）［］｛｝【】〔〕〈〉《》"
NOTATION_TITLE = re.compile(r"『[^』\n]*』")
# リンクと画像の宛先。宛先の中の ( ) の対は 1 段まで含める（Wikipedia の Foo_(bar) など）
NOTATION_TARGET = r"\((?:[^()\n]|\([^()\n]*\))*\)"
NOTATION_LINK_TARGET = re.compile(r"\]" + NOTATION_TARGET)
NOTATION_IMAGE = re.compile(r"!\[[^\]\n]*\]" + NOTATION_TARGET)
NOTATION_LINK = re.compile(r"\[([^\]\n]*)\](?:" + NOTATION_TARGET + r"|\[[^\]\n]*\])")
NOTATION_TAG = re.compile(r"<[^<>\n]+>")  # HTML のタグと、< > で囲んだ URL
# URL の直後の日本語で見る URL。空白・< > と ASCII でない字の手前まで。GitHub は日本語の字までリンク先に含めるので、
# その手前で切って続く字を見る
NOTATION_URL = re.compile(r"https?://[!-;=?-~]+")
# 長音・スペースの検出で除く URL。空白と、全角の句読点・括弧・！？の手前までをひとまとまりにする（日本語のパスも
# URL の中なので見ない。https://ja.wikipedia.org/wiki/サーバ）。URL にスペースなしで続いた漢字・かなも一緒に除かれるが、
# その所は URL の直後の日本語が拾う
NOTATION_URL_WHOLE = re.compile(rf"https?://[^\s{NOTATION_FW_MARKS}！？]+")

# style.md の S12 の長音の表の語と同じ語。表を変えたら合わせる（dev/tests/test_scan_notation.py が照合する）
LONG_VOWEL_WORDS = [
    "ユーザー", "サーバー", "ブラウザー", "フォルダー", "コンピューター", "パラメーター", "ヘッダー", "フッター",
    "プリンター", "ドライバー", "メンバー", "レジスター", "カウンター", "コンテナー",
    "エディター", "セレクター",
    "カレンダー",
]
# 長音を除いた形の後ろに続くと、別の語になるカタカナ（ユーザビリティ、レジスタンス、サーバント、
# アカウンタビリティ、セレクタブル、コンテナライズ、カレンダリング）。ほかのカタカナが続く形（サーバプロセス）は長音の抜けとして拾う
LONG_VOWEL_OTHER_WORDS = ("ビリティ", "ブル", "ンス", "ント", "ライズ", "リング")
LONG_VOWEL_PATTERNS = [
    (w[:-1], re.compile(re.escape(w[:-1]) + r"(?!ー|" + "|".join(LONG_VOWEL_OTHER_WORDS) + ")"))
    for w in LONG_VOWEL_WORDS
]


def notation_lines(lines, fences):
    """表記の検査が見る (行番号, 行) の列。コードフェンスの行を除く。見出し・表・箇条書き・frontmatter は含める。"""
    for i, line in enumerate(lines, 1):
        if not fences[i - 1]:
            yield i, line


def long_vowel_hits(lines, fences):
    """LONG_VOWEL_WORDS の語を、末尾の長音なしで書いた所。match は長音なしの形、すべて弱シグナル。"""
    found = []
    for i, line in notation_lines(lines, fences):
        probe = NOTATION_TITLE.sub("『』", PROSE_INLINE_CODE.sub(" ", line))
        probe = NOTATION_URL_WHOLE.sub(" ", NOTATION_TAG.sub(" ", NOTATION_LINK_TARGET.sub("]", probe)))
        for stem, pattern in LONG_VOWEL_PATTERNS:
            for _ in pattern.finditer(probe):
                found.append({
                    "line": i, "match": stem,
                    "text": line.strip()[:120],
                    "in_quote_context": is_quotish(line),
                    "severity": "weak",
                })
    return found


# 数えるときの漢数字。漢数字 1 字に「つ」が続く所（二つ・三つ目）。S12 と JTF 2.2.2 は、数えられるものを算用数字で書く。
# 数を置き換えられない慣用句は、手で並べたこの一覧だけを拾わない（一覧に無い慣用句（身一つ など）には当たる）
KANJI_NUMERAL_IDIOMS = ("一つひとつ", "一つ一つ", "何一つ", "今一つ", "いま一つ", "二つ返事", "瓜二つ", "真っ二つ",
                        "三つ巴", "四つ角", "五つ星", "七つ道具")
KANJI_NUMERAL_IDIOM = re.compile("|".join(map(re.escape, KANJI_NUMERAL_IDIOMS)))
# 前に 〇・一〜九・十・百・千・万 が続く形（十二つ・二十三つ）は、2 字以上の漢数字の一部として拾わない
KANJI_NUMERAL_COUNTER = re.compile("(?<![〇一二三四五六七八九十百千万])[一二三四五六七八九]つ")


def kanji_numeral_hits(lines, fences):
    """漢数字 1 字（一〜九）の直後に「つ」が続く所。match はその 2 字（二つ）、すべて弱シグナル。
    見ない所は長音の抜けと同じ（コードスパン・『』・URL・リンクの宛先・HTML のタグの中）で、KANJI_NUMERAL_IDIOMS の
    慣用句も拾わない。ほかの助数詞（個・回・件・人）と、前に 〇・一〜九・十・百・千・万 が続く形（十二つ）は拾わない。"""
    found = []
    for i, line in notation_lines(lines, fences):
        probe = NOTATION_TITLE.sub("『』", PROSE_INLINE_CODE.sub(" ", line))
        probe = NOTATION_URL_WHOLE.sub(" ", NOTATION_TAG.sub(" ", NOTATION_LINK_TARGET.sub("]", probe)))
        probe = KANJI_NUMERAL_IDIOM.sub(lambda m: "\x03" * len(m.group(0)), probe)
        for m in KANJI_NUMERAL_COUNTER.finditer(probe):
            found.append({
                "line": i, "match": m.group(0),
                "text": line.strip()[:120],
                "in_quote_context": is_quotish(line),
                "severity": "weak",
            })
    return found


def url_ja_hits(lines, fences):
    """http:// か https:// の URL の直後に、スペースなしで漢字・かなが続く所。match は URL、すべて弱シグナル。
    < > で囲んだ URL・リンクの中の URL（文字と宛先）・コードスパンの中は見ない。URL が / で終わり、すぐ後に
    漢字・カタカナが続く形（https://example.com/日本語）は、日本語のパスとみなして拾わない。/ の後がひらがななら
    助詞が続いた形（https://www.jtf.jp/を参照）なので拾う。"""
    found = []
    after = re.compile(f"[{NOTATION_JA}]")
    hiragana = re.compile("[ぁ-ゖゝゞ]")
    for i, line in notation_lines(lines, fences):
        probe = PROSE_INLINE_CODE.sub("\x02", line)
        # 画像（![…](…)）も、リンクの形として一緒に除かれる
        probe = NOTATION_TAG.sub("\x02", NOTATION_LINK.sub("\x02", probe))
        for m in NOTATION_URL.finditer(probe):
            path = m.group(0).endswith("/") and not hiragana.match(probe, m.end())
            if after.match(probe, m.end()) and not path:
                found.append({
                    "line": i, "match": m.group(0),
                    "text": line.strip()[:120],
                    "in_quote_context": is_quotish(line),
                    "severity": "weak",
                })
    return found


NOTATION_ALNUM = "A-Za-z0-9\x01"  # \x01 はコードスパン
NOTATION_BOUNDARY = re.compile(
    rf"(?<=[{NOTATION_JA}]) ?(?=[{NOTATION_ALNUM}])|(?<=[{NOTATION_ALNUM}]) ?(?=[{NOTATION_JA}])")
NOTATION_JA_CHAR = re.compile(f"[{NOTATION_JA}]")
NOTATION_ALNUM_CHAR = re.compile(f"[{NOTATION_ALNUM}]")


def _boundary_word(probe, start, end, codes):
    """境目 probe[start:end]（空か半角スペース 1 つ）の前後に続く同じ種類の字の並びを、コードスパンを戻して返す。"""
    def same(ch):
        return NOTATION_ALNUM_CHAR if NOTATION_ALNUM_CHAR.match(ch) else NOTATION_JA_CHAR
    left, right = same(probe[start - 1]), same(probe[end])
    while start > 0 and left.match(probe[start - 1]):
        start -= 1
    while end < len(probe) and right.match(probe[end]):
        end += 1
    skipped = probe[:start].count("\x01")
    word = probe[start:end]
    for code in codes[skipped:skipped + word.count("\x01")]:
        word = word.replace("\x01", code, 1)
    return word


def ja_alnum_boundaries(lines, fences):
    """半角の英数字かコードスパンと、漢字・かなが隣り合う境目。(行番号, スペースありか, 境目の前後の語) の列。

    スペースありは、間に半角スペースがちょうど 1 つの境目。間が 2 つ以上の空白・タブ・全角の空白の所と、
    全角の記号（句読点・括弧・中点など）との境目は数えない。リンクと太字は表示される文字で見る
    （`[README](x.md)を` は README とをの境目になる）。数えないもの: `>` で始まる引用行、コードスパンの中、
    URL、< > で囲んだ URL、HTML のタグ、リンクと画像の宛先、画像、『』の中（作品名）。
    """
    found = []
    for i, line in notation_lines(lines, fences):
        if line.lstrip().startswith(">"):
            continue
        codes = [m.group(0) for m in PROSE_INLINE_CODE.finditer(line)]
        probe = PROSE_INLINE_CODE.sub("\x01", line)
        probe = NOTATION_LINK.sub(lambda m: m.group(1), NOTATION_IMAGE.sub("\x02", probe))
        probe = NOTATION_URL_WHOLE.sub("\x02", NOTATION_TAG.sub("\x02", probe))
        probe = NOTATION_TITLE.sub("『』", re.sub(r"\*\*|__", "", probe))
        for m in NOTATION_BOUNDARY.finditer(probe):
            found.append((i, m.group(0) == " ", _boundary_word(probe, m.start(), m.end(), codes)))
    return found


def ja_alnum_spacing(boundaries):
    """境目を行ごとにまとめた弱シグナルと、(ありの数, なしの数) を返す。

    スペースなしの行は必ず出す。なしのほうが多い文書（スペースを入れない書き方が主の文書）では、
    少ないほうのスペースありの行も出す。count はその行の境目の数。"""
    spaced = sum(1 for _, s, _ in boundaries if s)
    unspaced = len(boundaries) - spaced
    shown = {False} | ({True} if unspaced > spaced else set())
    by_line = {}
    for line, s, _ in boundaries:
        if s in shown:
            by_line[(line, s)] = by_line.get((line, s), 0) + 1
    hits = [{"line": line, "match": "スペースあり" if s else "スペースなし", "count": n, "severity": "weak"}
            for (line, s), n in sorted(by_line.items(), key=lambda kv: (kv[0][0], kv[0][1]))]
    return hits, spaced, unspaced


# 全角文字どうしの間のスペース。左は漢字・かなと全角の句読点・中点・コロン・セミコロン・括弧、右はそれに全角の！？を足した字。
# 全角の！？の後のスペースは、文末の！？に別の文が続く形（JTF 3.2.1・3.2.2）なので左に入れない
NOTATION_FW = NOTATION_JA + NOTATION_FW_MARKS
NOTATION_FW_SPACE = re.compile(f"(?<=[{NOTATION_FW}]) (?=[{NOTATION_FW}！？])")
NOTATION_FW_RUN = re.compile(f"[{NOTATION_JA}]{{1,6}}")  # match に入れる、スペースの隣の漢字・かなの並び（6 字まで）
# 行頭の「・」と、番号の印（1）・１）・（1））と、その後の空白。印の字が全角なので、外さないとその後の空白が当たる。
# 箇条書きの印（- * +）は、その後に続く「・」や番号の印を外すためにだけ入れる（- ・ 項目、- 1） 項目）。
# ほかの行頭の印（# > 1. [ ] ①）は、後ろの空白の前が全角文字でないので、外さなくても当たらない。その印の後に「・」や番号の印が
# 続く形（1. ・ 項目、## ・ 見出し）は、はがさないので当たる
NOTATION_FW_LEAD = re.compile(r"^[ \t]*(?:(?:[-*+]|・|[0-9０-９]{1,9}）|（[0-9０-９]{1,9}）)[ \t]+)*")
# HTML のタグ（名前が英字で始まるもの）。表示されないので外す。< > で囲んだ URL と、ほかの < … >（<パス> のような置き換える所の印）は残す
NOTATION_HTML_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:[ \t/][^<>\n]*)?>")


def fullwidth_space_hits(lines, fences):
    """全角文字（NOTATION_FW）どうしの間の半角スペース 1 つ。match はスペースとその前後で、前後はそれぞれ、隣が漢字・かな
    ならその並び（6 字まで）、記号ならその 1 字（「初年度 約」「。 付いた朱は」）。すべて弱シグナル。

    リンクは表示される文字で見て、HTML のタグは外して見る（`くわしくは <a href="#f1">事実 1</a>` は「くわしくは 事実」）。
    太字の印 `**`・`__` は外さないので、印の外側のスペースは、太字を成り立たせるためかを見分けずに数えない。数えないもの:
    `>` で始まる引用行、行頭の「・」と番号の印（1）・１）・（1））の後、コードスパンの中、URL、
    < > で囲んだ URL、HTML のタグの中、リンクと画像の宛先、画像、『』の中（作品名）、英数字や半角の記号（`|` など）との間、
    2 つ以上続く空白・タブ・全角の空白、行をまたぐ所、全角の！？の後。
    """
    found = []
    for i, line in notation_lines(lines, fences):
        if line.lstrip().startswith(">"):
            continue
        probe = NOTATION_FW_LEAD.sub("", PROSE_INLINE_CODE.sub("\x01", line))
        probe = NOTATION_LINK.sub(lambda m: m.group(1), NOTATION_IMAGE.sub("\x02", probe))
        probe = NOTATION_TAG.sub("\x02", NOTATION_HTML_TAG.sub("", probe))
        probe = NOTATION_TITLE.sub("『』", NOTATION_URL_WHOLE.sub("\x02", probe))
        for m in NOTATION_FW_SPACE.finditer(probe):
            before, after = probe[:m.start()], probe[m.end():]
            left = "".join(reversed(NOTATION_FW_RUN.match(before[::-1]).group(0))) if NOTATION_JA_CHAR.match(before[-1]) else before[-1]
            right = NOTATION_FW_RUN.match(after).group(0) if NOTATION_JA_CHAR.match(after) else after[0]
            found.append({
                "line": i, "match": f"{left} {right}",
                "text": line.strip()[:120],
                "in_quote_context": is_quotish(line),
                "severity": "weak",
            })
    return found


def scan(text: str, profile=None, paragraphs_unmeasured=None, paragraphs_source=None):
    reference = profile == "reference"
    weak_by_category = _REFERENCE_WEAK_BY_CATEGORY if reference else _WEAK_BY_CATEGORY
    lines = text.splitlines()
    fences = fence_marks(lines)

    def hits_of(patterns, category, masks=()):
        """category はカテゴリキー（principle_N_*）で弱シグナル集合の引き当てに使う。"""
        weak = weak_by_category.get(category, frozenset())
        found = []
        for i, line in enumerate(lines, 1):
            if fences[i - 1]:
                continue
            probe = line
            for m in masks:
                probe = probe.replace(m, "")
            for p in patterns:
                if p in probe:
                    found.append({
                        "line": i, "match": p,
                        "text": line.strip()[:120],
                        "in_quote_context": is_quotish(line),
                        "severity": "weak" if p in weak else "strong",
                    })
        return found

    bold_hits = []
    for i, line in enumerate(lines, 1):
        if fences[i - 1] or HEADING.match(line):
            continue
        label_start = label_bold_start(line) if reference else None
        for m in BOLD.finditer(line):
            if m.start() == label_start:
                continue
            bold_hits.append({
                "line": i, "match": m.group(0)[:80],
                "text": line.strip()[:120],
                "in_quote_context": is_quotish(line),
            })

    struct_hits = []
    for i, line in enumerate(lines, 1):
        if fences[i - 1]:
            continue
        m = STRUCTURE_DECL.search(line)
        if m:
            struct_hits.append({
                "line": i, "match": m.group(0),
                "text": line.strip()[:120],
                "in_quote_context": is_quotish(line),
            })

    # 具体性の粗い指標: 本文 1000 文字あたりの数字トークン数
    body = "\n".join(l for l in lines if not HEADING.match(l))
    digits = len(re.findall(r"[0-9０-９][0-9０-９,.]*", body))
    chars = max(1, len(re.sub(r"\s", "", body)))
    prose = prose_text(lines)
    dashes = len(DASH_RUN.findall(prose))
    prose_chars = max(1, len(re.sub(r"\s", "", prose)))
    stats = {
        "lines": len(lines),
        "chars_no_ws": chars,
        "numeric_tokens": digits,
        "numeric_per_1000_chars": round(digits * 1000 / chars, 1),
        "dash_count": dashes,
        "dash_per_1000_chars": round(dashes * 1000 / prose_chars, 1),
    }

    paragraphs, paragraph_stats = paragraph_result(
        text if paragraphs_source is None else paragraphs_source, paragraphs_unmeasured)
    stats.update(paragraph_stats)

    spacing, spaced, unspaced = ja_alnum_spacing(ja_alnum_boundaries(lines, fences))
    stats.update(ja_alnum_spaced=spaced, ja_alnum_unspaced=unspaced)
    notation = {
        "long_vowel_omissions": long_vowel_hits(lines, fences),
        "url_followed_by_ja": url_ja_hits(lines, fences),
        "ja_alnum_spacing": spacing,
        "fullwidth_spaces": fullwidth_space_hits(lines, fences),
        "kanji_numeral_counters": kanji_numeral_hits(lines, fences),
    }

    if reference:
        return {
            "profile": "reference",
            "principle_1_fillers": hits_of(REFERENCE_FILLERS, "principle_1_fillers"),
            "principle_3_buzzwords": hits_of(REFERENCE_BUZZWORDS, "principle_3_buzzwords"),
            "principle_6_hedges": hits_of(REFERENCE_HEDGES, "principle_6_hedges"),
            "reference_closings": hits_of(REFERENCE_CLOSINGS, "reference_closings"),
            "principle_7_bold_emphasis": bold_hits,
            "symbol_notation": symbol_hits(lines),
            "touten_heavy_sentences": touten_hits(lines),
            "wo_comma_phrases": wo_comma_hits(lines, fences),
            "domain_terms": domain_term_hits(lines, fences),
            **notation,
            "llm_phrasing": hits_of(LLM_PHRASES, "llm_phrasing"),
            "translated_metaphors": hits_of(TRANSLATED_METAPHORS, "translated_metaphors"),
            "stats": stats,
            **paragraphs,
        }

    return {
        "principle_1_fillers": hits_of(FILLERS, "principle_1_fillers"),
        "principle_2_structure_decl": struct_hits,
        "principle_3_buzzwords": hits_of(BUZZWORDS, "principle_3_buzzwords"),
        "principle_4_dead_metaphors": hits_of(
            DEAD_METAPHORS, "principle_4_dead_metaphors"
        ),
        "principle_5_generation_markers": hits_of(
            GENERATION_MARKERS, "principle_5_generation_markers",
            masks=GENERATION_HEDGE_MASKS,
        ),
        "principle_6_hedges": hits_of(HEDGES, "principle_6_hedges"),
        # 指示形は原則 5 と本カテゴリの両方に計上する（二段計上）。計数は他カテゴリと同じく
        # 語単位で、同一行に語幹と語尾の両方が当たれば 2 件になる。
        "principle_6_style_register": hits_of(
            INSTRUCTION_MARKERS + STYLE_REGISTER_MARKERS,
            "principle_6_style_register",
        ),
        "principle_7_bold_emphasis": bold_hits,
        "principle_8_recall_markers": hits_of(
            RECALL_MARKERS, "principle_8_recall_markers"
        ),
        "symbol_notation": symbol_hits(lines),
        "touten_heavy_sentences": touten_hits(lines),
        "wo_comma_phrases": wo_comma_hits(lines, fences),
        "domain_terms": domain_term_hits(lines, fences),
        **notation,
        "llm_phrasing": hits_of(LLM_PHRASES, "llm_phrasing"),
        "translated_metaphors": hits_of(TRANSLATED_METAPHORS, "translated_metaphors"),
        "stats": stats,
        **paragraphs,
    }


# --- baseline 差分 ------------------------------------------------------------

FINDING_KEYS = [
    "principle_1_fillers",
    "principle_2_structure_decl",
    "principle_3_buzzwords",
    "principle_4_dead_metaphors",
    "principle_5_generation_markers",
    "principle_6_hedges",
    "principle_6_style_register",
    "principle_7_bold_emphasis",
    "principle_8_recall_markers",
    "symbol_notation",
    "touten_heavy_sentences",
    "wo_comma_phrases",
    "domain_terms",
    "long_vowel_omissions",
    "url_followed_by_ja",
    "ja_alnum_spacing",
    "fullwidth_spaces",
    "kanji_numeral_counters",
    "llm_phrasing",
    "translated_metaphors",
]

REFERENCE_FINDING_KEYS = [
    "principle_1_fillers",
    "principle_3_buzzwords",
    "principle_6_hedges",
    "reference_closings",
    "principle_7_bold_emphasis",
    "symbol_notation",
    "touten_heavy_sentences",
    "wo_comma_phrases",
    "domain_terms",
    "long_vowel_omissions",
    "url_followed_by_ja",
    "ja_alnum_spacing",
    "fullwidth_spaces",
    "kanji_numeral_counters",
    "llm_phrasing",
    "translated_metaphors",
]

PROFILE_FINDING_KEYS = {None: FINDING_KEYS, "reference": REFERENCE_FINDING_KEYS}


# このバージョンで新設したカテゴリ。baseline の欠落がこれだけなら、利用者が渡した JSON 自体は正しく、
# 古いバージョンの scan.py で作ったことだけが原因だと断定できる。
BASELINE_ADDED_KEYS = frozenset({
    "principle_6_style_register", "symbol_notation", "llm_phrasing", "translated_metaphors",
    "touten_heavy_sentences", "wo_comma_phrases", "domain_terms",
    "long_vowel_omissions", "url_followed_by_ja", "ja_alnum_spacing", "fullwidth_spaces", "kanji_numeral_counters",
})


def _profile_label(profile):
    return profile if profile else "既定（--profile なし）"


def load_baseline(path, profile=None):
    """前回の --json 出力を読み、スキーマを検証する。

    入力エラー（不在・非 JSON・キー欠落・形の不一致・profile の不一致）は検出結果と
    区別するため、黙って比較をスキップせず理由を表示して exit 1 する。
    """
    keys = PROFILE_FINDING_KEYS[profile]
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        sys.exit(f"エラー: baseline を読めません: {e}")
    except json.JSONDecodeError as e:
        sys.exit(f"エラー: baseline が JSON として解釈できません（{path}）: {e}")
    if not isinstance(data, dict):
        sys.exit(f"エラー: baseline のトップレベルがオブジェクトではありません（{path}）")
    # profile の照合はキー欠落の判定より前に行う。別 profile の出力はキー集合が違うため、
    # 先に欠落判定へ進むと「必要なキーがありません」という原因違いの診断になる。
    # profile を持たない JSON は既定（--profile なし）の出力として扱う。
    if data.get("profile") != profile:
        sys.exit(
            f"エラー: baseline の profile が今回の実行と違います（{path}）: "
            f"baseline={_profile_label(data.get('profile'))} / 今回={_profile_label(profile)}\n"
            "同じ --profile で出した --json 出力を渡してください"
        )
    missing = [k for k in keys if k not in data]
    if missing:
        if set(missing) <= BASELINE_ADDED_KEYS:
            sys.exit(
                f"エラー: baseline が旧バージョンの scan.py の出力です（{path}）: "
                f"{', '.join(missing)} がありません\n"
                "比較したい前回時点の原稿（git 管理下なら "
                "git show HEAD~1:<file> > /tmp/prev.md、そうでなければ編集前の控え）に"
                "現行の scan.py で --json をかけ直してください。対象文書そのものから"
                "作り直すと、以後の比較は今回時点を起点にします"
            )
        sys.exit(
            f"エラー: baseline に必要なキーがありません（{path}）: {', '.join(missing)}\n"
            "scan.py の --json 出力をそのまま渡してください"
        )
    for key in keys:
        if not isinstance(data[key], list) or not all(
            isinstance(h, dict) and isinstance(h.get("match"), str) for h in data[key]
        ):
            sys.exit(
                f"エラー: baseline の {key} が期待する形（match を持つオブジェクトの配列）ではありません（{path}）"
            )
    return data


def finding_counts(result, keys=FINDING_KEYS):
    """(カテゴリ, NFC 正規化した該当語) → 出現回数。行番号は同一性に使わない。"""
    counts = {}
    for key in keys:
        for h in result.get(key, []):
            k = (key, unicodedata.normalize("NFC", h["match"]).strip())
            counts[k] = counts.get(k, 0) + 1
    return counts


def baseline_diff(baseline, current, keys=FINDING_KEYS):
    b, c = finding_counts(baseline, keys), finding_counts(current, keys)
    diff = {"resolved": [], "new": [], "persisting": []}
    for key in sorted(set(b) | set(c)):
        entry = {
            "category": key[0],
            "match": key[1],
            "baseline_count": b.get(key, 0),
            "current_count": c.get(key, 0),
        }
        if entry["current_count"] == 0:
            diff["resolved"].append(entry)
        elif entry["baseline_count"] == 0:
            diff["new"].append(entry)
        else:
            diff["persisting"].append(entry)
    return diff


def summarize_diff(diff):
    out = []
    out.append("=== ベースライン比較 ===")
    out.append(
        f"resolved: {len(diff['resolved'])} / new: {len(diff['new'])} / persisting: {len(diff['persisting'])}"
    )
    for label, note in [
        ("resolved", "前回あり今回なし"),
        ("new", "今回のみ"),
        ("persisting", "両方"),
    ]:
        entries = diff[label]
        if not entries:
            continue
        out.append(f"--- {label} ({note}, {len(entries)} 件) ---")
        for e in entries:
            out.append(
                f"  {e['category']}: {e['match']}  (前回 {e['baseline_count']} → 今回 {e['current_count']})"
            )
    return "\n".join(out)


# --- 原文からの保持 -----------------------------------------------------------

# 桁区切りは 3 桁ごとのカンマだけを数字の一部とみなす（「1, 2, 3」の列挙を 1 つにつなげない）
NUMBER = re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?|[0-9]+(?:\.[0-9]+)?")


def preserve_targets(text: str):
    """突き合わせの対象を {数字: 最初の行番号}, {インラインコード: 最初の行番号} で返す。

    コードフェンスの中は対象外。数字はインラインコードを除いた残りから拾い、
    NFKC で全角を半角に直して桁区切りのカンマを除く。
    """
    numbers, codes = {}, {}
    lines = text.splitlines()
    fences = fence_marks(lines)
    for i, line in enumerate(lines, 1):
        if fences[i - 1]:
            continue
        for m in PROSE_INLINE_CODE.finditer(line):
            code = m.group(2).strip()
            if code:
                codes.setdefault(code, i)
        rest = unicodedata.normalize("NFKC", PROSE_INLINE_CODE.sub(" ", line))
        for m in NUMBER.finditer(rest):
            numbers.setdefault(m.group(0).replace(",", ""), i)
    return numbers, codes


def load_preserve(path):
    """原文を読む。読めなければ、検出結果と区別するため理由を表示して exit 1 する。"""
    try:
        # 先頭の BOM は読み飛ばす（下の、検査する文書の読み方と同じ）
        with open(path, encoding="utf-8-sig") as f:
            return unicodedata.normalize("NFC", f.read())
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"エラー: --preserve の原文を読めません（{path}）: {e}")


def preserve_diff(original: str, rewritten: str):
    """原文の数字・インラインコードのうち書き直し後に無いものと、原文の対象件数を返す。"""
    o_numbers, o_codes = preserve_targets(original)
    r_numbers, r_codes = preserve_targets(rewritten)
    diff = {
        "missing_numbers": [
            {"match": k, "line": v} for k, v in o_numbers.items() if k not in r_numbers
        ],
        "missing_code": [
            {"match": k, "line": v} for k, v in o_codes.items() if k not in r_codes
        ],
    }
    return diff, (len(o_numbers), len(o_codes))


def summarize_preserve(diff, totals):
    n_numbers, n_codes = totals
    out = ["=== 原文からの保持 ==="]
    if n_numbers == 0 and n_codes == 0:
        out.append("対象 0 件（原文に数字もインラインコードもありません）")
        return "\n".join(out)
    out.append(f"原文の対象: 数字 {n_numbers} 種 / インラインコード {n_codes} 種")
    out.append(f"消えた数字: {len(diff['missing_numbers'])} 件")
    for e in diff["missing_numbers"]:
        out.append(f"  L{e['line']}: {e['match']}")
    out.append(f"消えたインラインコード: {len(diff['missing_code'])} 件")
    for e in diff["missing_code"]:
        out.append(f"  L{e['line']}: `{e['match']}`")
    return "\n".join(out)


def _count_label(hits):
    """「N 件」に弱シグナル内訳を添える（弱 0 なら従来表示のまま）。"""
    weak = sum(1 for h in hits if h.get("severity") == "weak")
    if weak:
        return f"{len(hits)} 件 (うち弱 {weak})"
    return f"{len(hits)} 件"


def _symbol_lines(hits):
    """記号表記のヒットを行ごとに 1 行へまとめる。(行番号, 該当の記号の列, 本文) の列。"""
    by_line = {}
    for h in hits:
        entry = by_line.setdefault(h["line"], ([], h["text"]))
        if h["match"] not in entry[0]:
            entry[0].append(h["match"])
    return [(line, " ".join(marks), text) for line, (marks, text) in sorted(by_line.items())]


def _append_symbol_detail(out, hits):
    if not hits:
        return
    out.append(f"--- 記号表記 ({_count_label(hits)}) ---")
    for line, marks, text in _symbol_lines(hits):
        out.append(f"  L{line}: [弱] {marks}  |  {text}")
    out.append("")


WO_COMMA_FORMS = {"heading": "見出しの読点", "particle": "助詞で止めた文", "line": "「を、」の短い 1 文の行"}


def _append_wo_comma_detail(out, hits):
    if not hits:
        return
    out.append(f"--- 読点で割った短い句 ({_count_label(hits)}) ---")
    for h in hits:
        out.append(f"  L{h['line']}: [弱] {WO_COMMA_FORMS[h['form']]}  |  {h['text']}")
    out.append("")


def _append_domain_detail(out, hits):
    if not hits:
        return
    out.append(f"--- 語の分野 ({_count_label(hits)}) ---")
    for h in hits:
        q = "  [引用文脈?]" if h["in_quote_context"] else ""
        out.append(f"  L{h['line']}: [弱] {h['match']}  |  {h['text']}{q}")
    out.append("")


def _append_touten_detail(out, hits):
    if not hits:
        return
    out.append(f"--- 読点の多い文 ({_count_label(hits)}) ---")
    for h in hits:
        out.append(f"  L{h['line']}: [弱] 読点 {h['count']} 個  |  {h['text']}")
    out.append("")


def _append_notation_detail(out, result):
    """表記（S12）の 5 つの明細。英数字と日本語の間のスペースは、行番号だけを詰めて出す。"""
    for key, label in (("long_vowel_omissions", "長音の抜け"), ("url_followed_by_ja", "URL の直後の日本語"),
                       ("fullwidth_spaces", "全角文字どうしの間のスペース"), ("kanji_numeral_counters", "数えるときの漢数字")):
        hits = result[key]
        if not hits:
            continue
        out.append(f"--- {label} ({_count_label(hits)}) ---")
        for h in hits:
            q = "  [引用文脈?]" if h["in_quote_context"] else ""
            out.append(f"  L{h['line']}: [弱] {h['match']}  |  {h['text']}{q}")
        out.append("")
    hits = result["ja_alnum_spacing"]
    if not hits:
        return
    s = result["stats"]
    out.append(f"--- 英数字と日本語の間のスペース (あり {s['ja_alnum_spaced']} / なし {s['ja_alnum_unspaced']}) ---")
    for match, label in (("スペースなし", "スペースなしの行"),
                         ("スペースあり", "スペースありの行（なしが多い文書なので、少ないほうも出す）")):
        rows = [f"L{h['line']}" for h in hits if h["match"] == match]
        if rows:
            out.append(f"  [弱] {label}: {' '.join(rows)}")
    out.append("")


def _spacing_count(stats):
    return f"スペースあり {stats['ja_alnum_spaced']} / なし {stats['ja_alnum_unspaced']}"


WEAK_PHRASE_LABELS = [
    ("llm_phrasing", "LLM っぽい言い回し"),
    ("translated_metaphors", "翻訳調の比喩"),
]


def _append_weak_phrase_detail(out, result):
    for key, label in WEAK_PHRASE_LABELS:
        hits = result[key]
        if not hits:
            continue
        out.append(f"--- {label} ({_count_label(hits)}) ---")
        for h in hits:
            q = "  [引用文脈?]" if h["in_quote_context"] else ""
            w = "[弱] " if h.get("severity") == "weak" else ""
            out.append(f"  L{h['line']}: {w}{h['match']}  |  {h['text']}{q}")
        out.append("")


def summarize(result):
    r = result
    has_recall = bool(r["principle_8_recall_markers"])
    has_generation = bool(r["principle_5_generation_markers"])
    out = []
    out.append("=== 定着レビューの機械スキャン ===")
    out.append("(注意: 以下はシグナルであって判定ではない。引用悪例の中のヒットは違反ではない。")
    out.append(" [弱] は実測で正当用法を確認した語・予防的に暫定指定した語・記号表記・読点の多い文・読点で割った短い句・語の分野・表記（長音・URL・英数字と日本語の間・全角文字どうしの間・数えるときの漢数字）・通常段落の長さ。違反断定でなく文脈判断)")
    out.append("")
    out.append(f"太字などの強調      : {len(r['principle_7_bold_emphasis'])} か所  (原則 7: 2 か所以上で違反疑い)")
    out.append(f"前置きフィラー      : {_count_label(r['principle_1_fillers'])}    (原則 1)")
    out.append(f"構造宣言            : {len(r['principle_2_structure_decl'])} 件    (原則 2)")
    out.append(f"万能語              : {_count_label(r['principle_3_buzzwords'])}    (原則 3)")
    out.append(f"死んだ比喩          : {_count_label(r['principle_4_dead_metaphors'])}    (原則 4)")
    out.append(f"ヘッジ・両論併記    : {_count_label(r['principle_6_hedges'])}    (原則 6)")
    out.append(f"文体レジスター      : {_count_label(r['principle_6_style_register'])}    (原則 6 補足: 詠嘆・指示)")
    out.append(f"生成の問いシグナル  : {'有' if has_generation else '無'}     (原則 5)")
    out.append(f"想起テストシグナル  : {'有' if has_recall else '無'}     (原則 8)")
    out.append(f"記号表記            : {_count_label(r['symbol_notation'])}    (記号の字形。S9)")
    out.append(f"読点の多い文        : {_count_label(r['touten_heavy_sentences'])}    (1 文に読点 3 つ以上。S11)")
    out.append(f"読点で割った短い句  : {_count_label(r['wo_comma_phrases'])}    (見出しの読点・助詞で止めた文・「を、」の短い文。S13)")
    out.append(f"語の分野            : {_count_label(r['domain_terms'])}    (S7 の表の語。表に無い語は目視)")
    out.append(f"長音の抜け          : {_count_label(r['long_vowel_omissions'])}    (S12 の表の語の末尾の長音)")
    out.append(f"URL の直後の日本語  : {_count_label(r['url_followed_by_ja'])}    (リンク先に日本語が入る。S12)")
    out.append(f"英数字と日本語の間  : {_spacing_count(r['stats'])}    (境目の数。S12)")
    out.append(f"全角文字どうしの間  : {_count_label(r['fullwidth_spaces'])}    (間の半角スペース。S12)")
    out.append(f"数えるときの漢数字  : {_count_label(r['kanji_numeral_counters'])}    (一つ〜九つ。算用数字で書く。S12)")
    for key, label in WEAK_PHRASE_LABELS:
        out.append(f"{label}：{_count_label(r[key])}（暫定の弱シグナル）")
    s = r["stats"]
    out.append(f"数字の密度          : {s['numeric_per_1000_chars']} 個/1000 字 (数字トークン {s['numeric_tokens']})")
    out.append(f"ダッシュの密度      : {s['dash_per_1000_chars']} 個/1000 字 (ダッシュ {s['dash_count']}。地の文のみで、表・コード・見出しは数えない)")
    out.append("")
    for key, label in [
        ("principle_1_fillers", "前置きフィラー"),
        ("principle_2_structure_decl", "構造宣言"),
        ("principle_3_buzzwords", "万能語"),
        ("principle_4_dead_metaphors", "死んだ比喩"),
        ("principle_5_generation_markers", "生成の問い"),
        ("principle_6_hedges", "ヘッジ・両論併記"),
        ("principle_6_style_register", "文体レジスター（詠嘆・指示）"),
        ("principle_7_bold_emphasis", "強調"),
    ]:
        hits = r[key]
        if not hits:
            continue
        out.append(f"--- {label} ({_count_label(hits)}) ---")
        for h in hits:
            q = "  [引用文脈?]" if h["in_quote_context"] else ""
            w = "[弱] " if h.get("severity") == "weak" else ""
            out.append(f"  L{h['line']}: {w}{h['match']}  |  {h['text']}{q}")
        out.append("")
    _append_symbol_detail(out, r["symbol_notation"])
    _append_touten_detail(out, r["touten_heavy_sentences"])
    _append_wo_comma_detail(out, r["wo_comma_phrases"])
    _append_domain_detail(out, r["domain_terms"])
    _append_notation_detail(out, r)
    _append_weak_phrase_detail(out, r)
    out.append(summarize_paragraphs(r))
    return "\n".join(out)


def summarize_reference(result):
    r = result
    out = []
    out.append("=== 参照文書の機械スキャン（--profile reference）===")
    out.append("(注意: 以下はシグナルであって判定ではない。引用例の中のヒットは違反ではない。")
    out.append(" [弱] は実測で正当用法を確認した語・予防的に暫定指定した語・記号表記・読点の多い文・読点で割った短い句・語の分野・表記（長音・URL・英数字と日本語の間・全角文字どうしの間・数えるときの漢数字）・通常段落の長さ。違反断定でなく文脈判断。")
    out.append(" 手順の「〜してください」と箇条書き先頭のラベルの太字は数えない)")
    out.append("")
    sections = [
        ("principle_1_fillers", "前置きフィラー", "S1"),
        ("principle_3_buzzwords", "万能語", "S2"),
        ("principle_7_bold_emphasis", "太字（ラベルを除く）", "S3"),
        ("principle_6_hedges", "ヘッジ・両論併記", "S4"),
        ("reference_closings", "空虚な結び", "S6"),
    ]
    for key, label, rule in sections:
        out.append(f"{label}: {_count_label(r[key])}    ({rule})")
    s = r["stats"]
    out.append(f"数字の密度: {s['numeric_per_1000_chars']} 個/1000 字 (数字トークン {s['numeric_tokens']})")
    out.append(f"記号表記: {_count_label(r['symbol_notation'])}    (S9)")
    out.append(f"読点の多い文: {_count_label(r['touten_heavy_sentences'])}    (S11)")
    out.append(f"読点で割った短い句: {_count_label(r['wo_comma_phrases'])}    (S13)")
    out.append(f"語の分野: {_count_label(r['domain_terms'])}    (S7 の表の語。表に無い語は目視)")
    out.append(f"長音の抜け: {_count_label(r['long_vowel_omissions'])}    (S12 の表の語の末尾の長音)")
    out.append(f"URL の直後の日本語: {_count_label(r['url_followed_by_ja'])}    (リンク先に日本語が入る。S12)")
    out.append(f"英数字と日本語の間: {_spacing_count(r['stats'])}    (境目の数。S12)")
    out.append(f"全角文字どうしの間: {_count_label(r['fullwidth_spaces'])}    (間の半角スペース。S12)")
    out.append(f"数えるときの漢数字: {_count_label(r['kanji_numeral_counters'])}    (一つ〜九つ。算用数字で書く。S12)")
    for key, label in WEAK_PHRASE_LABELS:
        out.append(f"{label}：{_count_label(r[key])}（暫定の弱シグナル）")
    out.append(f"ダッシュの密度: {s['dash_per_1000_chars']} 個/1000 字 (ダッシュ {s['dash_count']}。地の文のみ)")
    out.append("")
    for key, label, rule in sections:
        hits = r[key]
        if not hits:
            continue
        out.append(f"--- {label} ({_count_label(hits)}) ---")
        for h in hits:
            q = "  [引用文脈?]" if h["in_quote_context"] else ""
            w = "[弱] " if h.get("severity") == "weak" else ""
            out.append(f"  L{h['line']}: {w}{h['match']}  |  {h['text']}{q}")
        out.append("")
    _append_symbol_detail(out, r["symbol_notation"])
    _append_touten_detail(out, r["touten_heavy_sentences"])
    _append_wo_comma_detail(out, r["wo_comma_phrases"])
    _append_domain_detail(out, r["domain_terms"])
    _append_notation_detail(out, r)
    _append_weak_phrase_detail(out, r)
    out.append(summarize_paragraphs(r))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="定着レビュー用の機械スキャン")
    ap.add_argument("file", help="対象ファイル（Markdown / テキスト）")
    ap.add_argument("--json", action="store_true", help="JSON で出力")
    ap.add_argument("--baseline", metavar="PREV_JSON",
                    help="前回の --json 出力と比較し resolved/new/persisting を出力")
    ap.add_argument("--preserve", metavar="ORIGINAL",
                    help="原文と比較し、書き直しで消えた数字とインラインコードを出力")
    ap.add_argument("--profile", choices=["reference"],
                    help="参照系技術文書向けの設定（README・Issue・手順書など。日本語文書のみ）")
    ap.add_argument("--paragraphs-unmeasured", metavar="REASON",
                    help="抽出本文の段落構造を復元できない理由。段落長だけ未計測とする")
    args = ap.parse_args()
    if args.paragraphs_unmeasured is not None and not args.paragraphs_unmeasured.strip():
        ap.error("--paragraphs-unmeasured には理由が必要です")

    # 先頭の BOM（U+FEFF）は読み飛ばす。残すと、1 行目のコードフェンス・見出し・`|` で始まる表の行がそれと読まれず、
    # その行や後ろの本文の扱いがずれる
    with open(args.file, encoding="utf-8-sig") as f:
        original_text = f.read()
        text = unicodedata.normalize("NFC", original_text)

    # 旧語彙検査の NFC は維持し、段落の codepoint 数だけ原表示文字から数える。
    result = scan(text, args.profile, args.paragraphs_unmeasured, original_text)
    paragraph_comparison = None
    diff = None
    if args.baseline:
        baseline = load_baseline(args.baseline, args.profile)
        diff = baseline_diff(baseline, result, PROFILE_FINDING_KEYS[args.profile])
        paragraph_comparison = paragraph_baseline(baseline, result)
    kept = None
    if args.preserve:
        kept = preserve_diff(load_preserve(args.preserve), text)

    if args.json:
        if diff is not None or kept is not None:
            result = dict(result)
        if diff is not None:
            result["baseline_diff"] = diff
            result["paragraph_baseline"] = paragraph_comparison
        if kept is not None:
            result["preserve_diff"] = kept[0]
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print(summarize_reference(result) if args.profile == "reference" else summarize(result))
        if diff is not None:
            print(summarize_diff(diff))
            print(summarize_paragraph_baseline(paragraph_comparison))
        if kept is not None:
            if diff is not None:
                print()
            print(summarize_preserve(*kept))


if __name__ == "__main__":
    main()
