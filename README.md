# bb-doc-skills

Claude Code・Codex CLI・Grok Build・Antigravity CLI で使える、日本語の執筆・レビュー・図解と、書いた文書への朱入れの 6 スキルです。

紹介動画（56 秒）です。`redpen` を除く 5 つのスキルを、公開版を入れた Claude Code で実際に動かして録りました（`redpen` を足す前に録った動画です）。作業の部分は早送りです。

https://github.com/user-attachments/assets/96a6f9f3-4dbb-4fa6-b1c6-c713486cf6e4

読者が何をするための文書かに合わせて、スキルを選びます。

| スキル | 用途 |
|---|---|
| `retention-write` | 提案書・設計メモなど、判断や主張を伝える散文を書く |
| `retention-review` | その散文の論証・構成・日本語の文体をレビューする |
| `tech-write` | README・Issue・手順書・コメントなどの参照文書と、書き手の意見を足さない論文・記事の紹介を書く。比較や計測の調査も自分で行い、確かめた方法を添えた調査レポートを書く。Git Flow のような技術トピックの解説も、出典を添えて書き手の評価を足さずに書く。手順書・チュートリアルは、対象の環境ごとに導入の手順をたどって書く。ソフトウェアのマニュアルは、読者の作業ごとに章を立て、画面の文言・オプション・既定値を製品と照合して書く |
| `tech-review` | 参照文書を目的と文体の原則に沿ってレビューし、論文・記事の紹介は原典と照合し、調査レポートは確かめた方法をたどり直し、技術トピックの解説は出典と時点を確かめ、手順書・チュートリアルは対象の環境ごとに確かめた範囲を分け、マニュアルは章の立て方と、画面の文言・オプション・既定値が製品のコードと合っているかを確かめる |
| `explain` | 図・裏取りの状態・比喩の限界を持つローカル HTML で題材を説明する |
| `redpen` | 上の 3 つの書くスキルが書いた文書をブラウザーで開き、直してほしい箇所に朱（コメント）を付けてもらう。朱は、その文書を書いたスキルの検査を通して直す |

スキルの指示と文体検査は日本語です。6 スキル、共有 references、[文書設計の規範](memorable-doc-principles.md)をまとめて 1 つのプラグインとして配布します。

スキルが書く日本語の文書の表記は、『JTF日本語標準スタイルガイド（翻訳用）第4.0版』に沿います。JTF の決めと逆にするのは、全角と半角の間のスペース（「README を書く」「32 件」）だけです。JTF は入れない形で、このスキル群は入れる形を選んでいます。「スペースを入れないで」のように指示すれば別の書き方にでき、既存の文書への追記ではその文書の書き方を継ぎます。

## 導入

使う CLI の節のコマンドを shell で実行します。共有 references とスキャナーを使うため、6 スキルはまとめて入れます。

### Claude Code

user scope へ導入します。プラグインの管理方法は[公式の案内](https://code.claude.com/docs/en/discover-plugins)を参照してください。

```sh
claude plugin marketplace add B16B1RD/bb-doc-skills
claude plugin install bb-doc-skills@bb-doc-skills-marketplace --scope user
claude plugin list
```

### Codex CLI

1 行目で marketplace を登録します。2 行目で、その marketplace からプラグインを入れます。

```sh
codex plugin marketplace add B16B1RD/bb-doc-skills
codex plugin add bb-doc-skills@bb-doc-skills-marketplace
codex plugin list
```

### Grok Build

`--trust` は、確認のプロンプトを出さずにプラグインを信頼して入れる指定です。

```sh
grok plugin install B16B1RD/bb-doc-skills --trust
grok plugin list
```

### Antigravity CLI

```sh
agy plugin install https://github.com/B16B1RD/bb-doc-skills
agy plugin list
```

### 確かめた環境

2026 年 12 月 9 日に WSL2 の Ubuntu で、公開版 0.24.0 と、公開前の候補を使って確かめました。候補には、確かめるために 0.24.1 のバージョン番号を付けました。公開するときのバージョン番号は、CHANGELOG で決まります。

| CLI | バージョン | モデル |
|---|---|---|
| Claude Code | 2.1.339 | claude-sonnet-5-5（`explain` では claude-haiku-5-5 も使われました） |
| Codex CLI | 0.174.0 | 不明（実行の出力にモデルが出ませんでした） |
| Grok Build | 1.0.108 | grok-4.7-build |
| Antigravity CLI | 1.5.26 | 非対話の実行では不明。対話のセッションでは「Gemini 4 Neon (High)」と表示されました |

0.24.1 の候補で、5 つのスキルを動かした結果です。「届いた」は、そのスキルが納品まで進んだことを表します。

| スキル | Claude Code | Codex CLI | Grok Build | Antigravity CLI |
|---|---|---|---|---|
| `tech-write` | 届いた | 届いた | 届いた | 届いた |
| `retention-write` | 届いた | 届いた | 届いた | 届いた |
| `explain` | 届いた | 届いた | 届いた（裏取りの 5 件はすべて未確認） | 届いた |
| `retention-review` | 届いた | 届いた | 届いた | 届いた |
| `redpen` | サーバーが起動し、ページが返った | サーバーを起動できず、サーバーなしで開く HTML を示した | サーバーが起動し、ページが返った | 対話のセッションでは、ページに届かず、サーバーなしで開く HTML を示した |
| `tech-review` | 動かしていない | 動かしていない | 動かしていない | 動かしていない |

- 実行の形：Antigravity CLI の `redpen` のほかは、非対話の実行（`claude -p`・`codex exec -s workspace-write`・`grok -p`・`agy -p`）です。対話のセッションで動かしたのは、Antigravity CLI の `redpen` だけです。`agy -p` の `redpen` は URL を出しましたが、実行の終わりでサーバーも止まりました。
- Grok Build の `explain`：1 回目は、確かめるときに決めた 25 分の上限に達しました。2 回目は、上限を 50 分にして 18 分 39 秒で納品しました。どちらの回も、裏取りのサブエージェントの起動を拒まれました。
- Claude Code の `explain`：ファイルの編集（Edit）を許可していない回は、修正の段で許可を待って止まりました。許可した回で納品しました。
- GitHub からの導入：公開版 0.24.0 は、Claude Code・Grok Build・Antigravity CLI に入りました。Codex CLI では `codex plugin add` が「plugin `bb-doc-skills` was not found」で失敗しました。この失敗は、候補で直しました。0.24.1 の候補は、手元のディレクトリからも 4 つの CLI に入り、4 つとも 6 スキルが一覧に出ました。
- 導入・更新・撤去を続けて流した確かめ方：Claude Code・Grok Build・Antigravity CLI では、0.24.0 を GitHub から入れた後に、「更新」と「失敗時に戻す」を書いてある順に流しました。Codex CLI には 0.24.0 が入らないので、公開後の形から 0.24.1 の候補を入れた後に、同じ 2 つの節を流しました。更新の先は、公開の履歴に 0.24.1 の候補を積んだリポジトリです。git の `insteadOf` で GitHub の URL をそのリポジトリに向けて、公開後の形を再現しました。
- 更新の結果：Claude Code は 0.24.0 から 0.24.1 に上がりました。Codex CLI は、公開後の形から入れた 0.24.1 が、テスト用にバージョンだけを上げた 0.24.2 に替わりました。Grok Build は `updated (<前の commit> → <新しい commit>)` と出て、`grok plugin details` が v0.24.1 を表示しました。Antigravity CLI は `replaced existing installation` と出て、0.24.1 になりました。
- 撤去の結果：4 つの CLI とも、撤去の後の一覧から bb-doc-skills が消えました。
- 確かめていないこと：
  - `tech-review` の実行。
  - 更新と撤去の後に、新しいセッションでスキルを動かすこと。
  - ブラウザーで朱を付ける操作と、`<文書>.review.json` への保存。MDX の文書を `redpen` で開くこと。
  - Claude Code のサンドボックスの中で `redpen` が開けないときの案内。Claude Code の user scope のほかの scope に入れた場合の撤去。
  - macOS と、WSL2 でない Linux。

## 呼び出し方

導入後に新しいセッションを開始し、スキル名で呼び出します。呼び出しの形は CLI ごとに違います。

| CLI | 呼び出しの形 |
|---|---|
| Claude Code | `/bb-doc-skills:<スキル名>` |
| Codex CLI | `$bb-doc-skills:<スキル名>` |
| Grok Build | `/<スキル名>` |
| Antigravity CLI | `/<スキル名>` |

次の例は Claude Code の形です。ほかの CLI では、行の先頭の `/bb-doc-skills:` を上の表の形に置き換えます（Codex CLI なら `$bb-doc-skills:retention-write`、Grok Build と Antigravity CLI なら `/retention-write`）。

```text
/bb-doc-skills:retention-write この事実と決めたいことを基に提案書を書いて。
/bb-doc-skills:retention-review proposal.md をレビューし、直すべき点を説明して。
/bb-doc-skills:tech-write このリポジトリの実際の動作を基に README を書いて。
/bb-doc-skills:tech-review README.md をリポジトリと照らしてレビューして。
/bb-doc-skills:explain DNS を中学生向けに説明して。
/bb-doc-skills:redpen proposal.md をブラウザーで開いて、直してほしい所に朱を付けたい。
```

依頼には、元の資料・想定読者・保存先も添えてください。

## 更新

公開された新しいバージョンを使うときは、使う CLI の節のコマンドを実行します。インストール済みのファイルを直接編集しません。

### Claude Code

marketplace の情報を更新してから、同じ user scope の plugin を更新します。

```sh
claude plugin marketplace update bb-doc-skills-marketplace
claude plugin update bb-doc-skills@bb-doc-skills-marketplace --scope user
claude plugin list
```

### Codex CLI

1 行目で marketplace の情報を更新します。2 行目で plugin をもう一度入れます。新しいバージョンが出ていれば、入っている plugin がそのバージョンに替わります。

```sh
codex plugin marketplace upgrade bb-doc-skills-marketplace
codex plugin add bb-doc-skills@bb-doc-skills-marketplace
codex plugin list
```

### Grok Build

`grok plugin update` は、GitHub から入れた plugin に、公開リポジトリの新しい commit を取り込みます。確かめた回では `updated (<前の commit> → <新しい commit>)` と出ました。`grok plugin list` はバージョンを表示しないので、`grok plugin details` で確かめます。

```sh
grok plugin update bb-doc-skills
grok plugin details bb-doc-skills
```

### Antigravity CLI

導入と同じコマンドをもう一度実行すると、入っている plugin が置き換わります。出力の行に `replaced existing installation` が付きます。

```sh
agy plugin install https://github.com/B16B1RD/bb-doc-skills
agy plugin list
```

### 更新を確かめる

更新後は新しいセッションで、表示されたバージョンが新しいバージョンへ変わり、6 スキルの認識と規範・共有資料の読み取りが継続していることを確認します。バージョンが変わらない、更新が失敗する、参照に失敗する場合は成功とせず、失敗内容を控えます。使い続けられない場合は、次の「失敗時に戻す」で撤去します。

4 つの CLI で新しいバージョンへ替わったことと、その確かめ方は、「導入」の「確かめた環境」に書きました。

## 失敗時に戻す

この手順で入れた公開版を撤去します。無関係な plugin は変更しません。撤去の後、新しいセッションで 6 スキルが使えないことを確認します。

### Claude Code

この手順で導入した user scope の公開版を無効化してから撤去します。コマンドは `--scope user` だけを指定します。別 scope に同 plugin がある場合は、実際の登録を確認してから判断します（別 scope に入れた場合の動きは確かめていません）。

```sh
claude plugin disable bb-doc-skills@bb-doc-skills-marketplace --scope user
claude plugin uninstall bb-doc-skills@bb-doc-skills-marketplace --scope user
claude plugin list
```

### Codex CLI

1 行目で plugin を撤去します。2 行目で marketplace の登録を消します。

```sh
codex plugin remove bb-doc-skills@bb-doc-skills-marketplace
codex plugin marketplace remove bb-doc-skills-marketplace
codex plugin marketplace list
```

### Grok Build

Claude Code にも入れていると、撤去の後も、Claude Code に入れた 6 スキルが Grok Build に出ます（「CLI ごとの違い」の Grok Build の行）。

```sh
grok plugin uninstall bb-doc-skills
grok plugin list
```

### Antigravity CLI

```sh
agy plugin uninstall bb-doc-skills
agy plugin list
```

## 前提と動作

日本語文体のスキャナーは `python3` と Python 標準ライブラリだけで動き、追加の Python パッケージは不要です。

使う CLI がプラグインと指定資料を読み、shell のツールで `python3` の検査を実行し、指定された成果物を利用者の作業領域へ保存できる権限が必要です。文書のレビューではスキャナーの出力をシグナルとして使い、文脈に照らした判断はモデルが行います。独立した読み手として、新しい文脈のサブエージェントを使う場合もあります。ツールの利用許可は、利用者の CLI の設定に従います。

書くスキル（`tech-write`・`retention-write`）は、セルフチェックの最後に稿の重複と無駄（消しても読者の操作・判断・理解が変わらない文）を表に書き出させるために、読み手とは別の新しい文脈のサブエージェントをもう 1 つ使います。サブエージェントは稿を書き換えず、書いたスキルが表の行ごとに稿を直します。本文から外した【要確認】は、納品報告の残件に書きます。`retention-write` は、材料が無いために書かなかった節も残件に書きます。本文が 1 段落だけの稿などでは省き、納品報告に理由を書きます。サブエージェントの表を使えないときは、書いたスキルが自分で表を作り、納品報告にそう書きます。このサブエージェントは「確かめた環境」の日にはまだありませんでした。2026 年 12 月 16 日に Claude Code 2.1.348 の非対話の実行で文書を書かせると、claude-opus-5-5 は 12 回とも検査のサブエージェントを使い、claude-sonnet-5-5 が使ったのは 12 回のうち 5 回でした。検査しなかった手順書には、条件を文と箇条書きで 2 度書いたものがありました。納品報告に「重複と無駄の検査」が「行った」とも「省いた」とも書かれていなければ（「書き手が表を作った」を含みます）、「別のエージェントに重複と無駄の検査をさせて」と頼んでください。Claude Code のほかの CLI では、まだ試していません。文を消す直しなので、「1 回に 1 年だけ」のような限定が残っているかと、注意が作業の直前にあるかを、納品された文書で確かめてください。担当者名や「集計の途中で」のような経緯の細部は、検査の前の稿から書かれないこともあります。必要な細部は、依頼のときに指定してください。

レビューのスキル（`tech-review`・`retention-review`）は、重複と無駄を表にして、直した後の文と一緒に報告します。表のとおりに直すと、観測した事実のような細部が一緒に消えることがあります。直した後の文書を元の文書と見比べてください。

`explain` は、草稿と独立したサブエージェントと検索・取得のツールで事実を裏取りしてから HTML を作ります。Context7 は利用できる場合のライブラリ文書の取得手段で、必須ではありません。使えない場合は Web の検索・取得へ進みます。このプラグインは MCP server の導入や認証情報の提供を行いません。ツールが使えない場合や確認がつかない事実は、未検証として報告し、検証済みにはしません。納品前には読みやすさも点検します。日本語のページはスキャナーにかけ、どのページも独立した読み手のサブエージェントに読ませます。

HTML は利用者の作業領域または指定された場所へ保存します。`explain` の既定はカレントディレクトリの `explain-<slug>.html` です。「Artifact で」と明示した場合は、そのツールがある環境に限って Artifact 公開も行います。Artifact は Claude Code でも必須の機能ではありません。使えなければローカル保存だけを行い、未公開と報告します。ブラウザーによる目視確認も使えるツールに依存し、ソースだけで確認した場合はその旨を報告します。

`redpen` は、文書を表示するローカルのサーバーを `python3` で起動します。サーバーは 127.0.0.1 だけで待ち受け、利用者がブラウザーで開いて朱を付けます。朱は文書の隣の `<文書>.review.json` に保存します。MDX などのビルドしないと描けない文書では、そのプロジェクトの開発用サーバーなどを起動し、redpen がそのサーバー（127.0.0.1・localhost・[::1] だけ）からページを取り寄せて表示します。CLI のサンドボックスの中では、サーバーを起動できないか、起動したサーバーにブラウザーから届かないことがあります。その場合は、サーバーなしで開ける HTML を書き出す方法を案内します。Claude Code では、利用者が設定の `sandbox.excludedCommands` に 1 行を足してサーバーをサンドボックスの外で動かす方法も案内します。非対話の実行（`agy -p` など）では、実行が終わるとサーバーも止まることがあります。`redpen` は対話のセッションで使ってください。

事実の正しさや長期記憶への定着を保証するものではありません。生成した文書と裏取りの結果を確認してから使ってください。記憶研究は設計上の参考であり、その効果を AI 生成文書で実証したものではありません。

### CLI ごとの違い

CLI ごとに、次の動きが違います。確かめた結果は、「導入」の「確かめた環境」の日付とバージョンのものです。

| CLI | 違う動き | 利用者がすること |
|---|---|---|
| 4 つの CLI | Artifact のツールは、Grok Build と Antigravity CLI のツールの一覧にありませんでした。Claude Code でも、確かめた設定（OAuth トークンでログインした使い捨ての設定）の一覧にありませんでした。Codex CLI はツールの一覧を出さず、モデルは無いと答えました。 | Artifact で公開できるのは、そのツールがある環境だけです。無いときは、`explain` がローカルに保存した HTML を使います。 |
| Codex CLI | サンドボックス（`-s workspace-write`）では、`redpen` がサーバーを起動できません。redpen.py は `redpen: ERROR: ポート 0 で待ち受けられません: [Errno 1] Operation not permitted` の行で終わります。`redpen` は、サーバーなしで開く HTML を書き出し、その場所と開き方を伝えます。 | 書き出された HTML を、文書と同じフォルダーに置いたままブラウザーで開きます。 |
| Grok Build | 独立した読み手と裏取りのサブエージェントの起動を、Grok Build の自動の許可判定（Auto mode）が拒むことがあります。拒まれると、スキルはその点検を「未実施」と、裏取りを「未確認」と報告します。確かめた日には、早い時刻の実行で同じ起動が通り、後の時刻の実行では 9 回とも拒まれました。 | 報告に「未実施」の点検や「未確認」の事実があれば、それは済んでいないものとして扱います。 |
| Grok Build | 互換の読み込みを切っていなければ、ホームディレクトリの下の `.claude` に Claude Code で入れたプラグインも読み込みます（`grok inspect` で `[claude]` が付きます）。`CLAUDE_CONFIG_DIR` でホームディレクトリの外に置いた設定のプラグインは読みませんでした。Grok Build にも入れると、6 スキルは Grok Build に入れた側だけが出て、重複しませんでした。 | Grok Build で、Grok Build に入れたバージョンを使いたいときは、Grok Build にも入れます。 |
| Antigravity CLI | `redpen` のサーバーには、対話のセッションでも手元から届きませんでした（Antigravity CLI がサーバーを別の network namespace で動かしました）。サンドボックスで動かした回では、Web の取得のツールがありませんでした。 | `redpen` で開けないときは、開けないと伝えます。`redpen` がサーバーなしで開く HTML を書き出します。`explain` が未検証と報告した出典は、自分で開いて確かめます。 |
| Codex CLI・Grok Build・Antigravity CLI | `explain` が frontmatter の `allowed-tools` に書いたツールの許可を使いません（試しのスキルで、許可に無いシェルが動きました）。 | ツールの利用許可は、CLI の設定で決めます。 |

## 謝辞

次の公開資料から、表に記した考え方を取り入れています。影響を受けた範囲を示すもので、実装全体の移植や研究手法の再現を意味しません。

| 資料・著者 | 取り入れた考え方 |
|---|---|
| [AIっぽい文章表現大全](https://note.com/yusuke_motoyama/n/n2a1218636f56) — もとやま | 規範と文書スキルの日本語文体の見直し。 |
| [『JTF日本語標準スタイルガイド（翻訳用）第4.0版』](https://www.jtf.jp/tips/styleguide) — 一般社団法人日本翻訳連盟 | 日本語の表記の規則。要点を抜き出して改変し、文体の規則に入れています（CC BY 4.0）。 |
| [yomiyasu](https://github.com/nanaism/yomiyasu) — nanaism | 修正回数の上限と、原文にない事実を補わない規則。書き直しで許可・能力・義務・保証の言い切りを入れ替えないこと、漢語を開きすぎないこと、本文を一括置換で直さないこと。開発時に、スキルなし・数行の指示と目隠しで比べる評価。 |
| [japanese-tech-writing](https://gist.github.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d/8f2d57610a73efc97d743c9b0b0ecb1002e09fa4) — k16shikano | 4 文書スキルの論証・読者負荷・視点。 |
| [編集者は日本語をどうやって推敲しているか](https://golden-lucky.hatenablog.com/entry/2026/08/20/185818) — golden-lucky | 段落の関係を読み、読者が迷う位置を見つける手順。 |
| [ELI5](https://github.com/anthropics/claude-plugins-community/tree/main/eli5) — Thariq Shihipar | explain の絵を主役にした短い説明。 |
| [説明スキルの比較：ELI5、Archify、Explainer](https://blog.lai.so/eli5-archify-explainer-skills/) — laiso | 説明手順の改善を検討するきっかけとなった比較。 |
| [Explainer](https://github.com/mizchi/explainer) — mizchi | laiso の比較記事を介した、配布先の既知・未解決の問い・実行による裏取りの発想。主張と根拠を両方向から消して確かめる点検。 |
| [Archify](https://github.com/tt-a1i/archify) — tt-a1i | laiso の比較記事を介した、題材に合う分岐・状態遷移・往復の図を選ぶ発想。出典を読者が開けるリンクにすること、例の値を例と示すこと、計算で出した値を計算し直すこと、公開するページにローカルのパスを残さないこと。 |
| [Writes and Write-Nots](https://paulgraham.com/writes.html) — Paul Graham | 文体を整える前に、書き手の決定と主張を確定する設計。 |
| [Diátaxis](https://diataxis.fr/) — Daniele Procida and contributors | 読者の目的に応じて技術文書の原則を選ぶ設計。四象限をそのまま実装したものではない。 |
| [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) — ASD Simplified Technical English Maintenance Group | 文体の規則 S14「文の組み立て」のうち、英語の文書に掛ける決めと、日本語にも掛ける 3 つの決めの英語の形。1 文 1 操作・語数の目安・能動態など文の書き方の規則を、ソフトウェアの文書に合わせて抜き出して言い換えたもの。日本語の形は、AI と人の日本語の文書の比較で選んだ。承認語の辞書は取り入れていない。 |
| [rite workflow](https://github.com/B16B1RD/cc-rite-workflow) — B16B1RD and contributors | 共有 references、独立した読み手、裏取りの判定区分。 |
| [Memory and comprehension of narrative versus expository texts: A meta-analysis](https://doi.org/10.3758/s13423-020-01853-1) — Raymond A. Mar et al. | 規範の因果の物語による構成。 |
| [Test-Enhanced Learning](https://doi.org/10.1111/j.1467-9280.2006.01693.x) — Henry L. Roediger III and Jeffrey D. Karpicke | 規範と retention 系の想起を伴う読了チェック。 |
| [Levels of processing](https://doi.org/10.1016/S0022-5371(72)80001-X) — Fergus I. M. Craik and Robert S. Lockhart | 見た目の流暢さだけでなく、意味の処理を促す規範。 |
| [Telling Lies to Children](https://serc.carleton.edu/earthandmind/posts/lies_children.html) — Kim Kastens and Dana Chayes | explain で単純化と、後で撤回が必要になる虚偽を区別する考え方。 |
| [Chain-of-Verification](https://aclanthology.org/2024.findings-acl.212/) — Shehzaad Dhuliawala et al. | 草稿を見せない別文脈で事実を検証する発想。 |
| [Enabling Large Language Models to Generate Text with Citations](https://arxiv.org/abs/2305.14627) — Tianyu Gao et al. | 主張ごとに出典の支持を確認する考え方。 |
| [natural-japanese](https://github.com/coji/natural-japanese) — coji | 開発時の発動境界評価における train/test 分離と競合検出。誤解されそうなときだけ打ち消しを残すこと、書き直して長くなった分を確かめること。retention-write の納品報告の先頭に、出す前の判定と、出す前にやることを書き換え先つきで出すこと。 |
| [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) — Anthropic | 初期 4 スキルの作成・試走・改善。 |
| [Defuddle](https://github.com/kepano/defuddle) — kepano and contributors | 評価資料の Web 本文抽出。 |

skill-creator・Defuddle は開発と評価のツールとしての謝辞です。natural-japanese も含め、どれも実行時の依存ではありません。JTF のスタイルガイドは表記の規則の出典で、ASD-STE100 は S14 の英語の決めの出典です。どちらも実行時に読む資料でもツールでもありません。[文書設計の規範](memorable-doc-principles.md)には、このほかの研究出典も残しています。

## ライセンス

[MIT](LICENSE)。バージョンごとの変更は[変更履歴](CHANGELOG.md)を参照してください。

独立したプロジェクトであり、対応する CLI を提供する各社の公式製品ではなく、公認・提携を示すものでもありません。製品名は対応環境や参照資料を示すために記載しています。
