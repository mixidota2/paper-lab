# 商品を吊るすか棚に置くか。棚板の高さと一緒に決める

## 論文の概要

ZajacとKuhnは、扱う商品とカテゴリごとの棚幅を変えずに、見込める粗利を増やす棚割りの作り方を提案しました。商品の大きさと、手に取るための隙間をもとに、棚に収まる配置を探します。商品をフックで吊るすか棚板に置くか、棚板をどの高さに何枚付けるか、商品の正面を縦横にいくつ並べるかを一緒に決める方法です。

著者らは欧州の食品小売企業から、非食品6カテゴリ・237商品の寸法と置き方の制約、既存の棚割りを得ました。各カテゴリに割り当てられた棚幅は既存案と同じです。5店舗分の販売はシミュレーションで求め、粗利率には仮の値を使いました。[表12](https://edoc.ku.de/id/eprint/35545/1/zajac-kuhn-2025-joint-shelf-design-and-space-planning-problem-with-placement-options.pdf#page=18)では提案した配置の推定利益が企業の既存の棚割りより平均4.0%高くなりました。

[別の比較](https://edoc.ku.de/id/eprint/35545/1/zajac-kuhn-2025-joint-shelf-design-and-space-planning-problem-with-placement-options.pdf#page=19)では5店舗の平均需要で作った共通案と、店ごとに作った案を比べました。店舗別の案の推定利益は共通案より平均0.6%高くなりました。比較相手が違うため、4.0%と0.6%は足せません。著者らは、80〜92%の商品が1面ずつの配置になり、店ごとに面数を変える余地が小さかったことを理由の一つに挙げています。どちらも実店舗で棚を変えて利益を測った結果ではありません。

## Labで比べる二つの例

Labでは全商品を置く条件で、二つの小さな例を比べます。どちらも各商品が棚の全幅を使うため、商品を横には並べません。

実験1では1商品を吊るすか棚に置くかと、縦に並べる面数を組み合わせた8案を比べます。初期設定では、取り出す隙間νが1以下なら、吊り2面の利益12√2が最大です。νが1を超えると吊り2面が入らなくなり、棚置き4面の利益16が最大になります。

実験2では2商品の面数と上下の順番からなる18案を比べます。棚板を初期位置に固定した場合の最大利益は18√2です。棚板の高さも選べる場合は10√2+8√3になります。この差を固定案の利益で割ると9.988661%です。いずれも教材用の値で、論文の4.0%とは別の比較です。

2商品はそれぞれ棚の全幅を使います。そのため、棚板の上面を「下の商品高＋取り出す隙間＋板厚」まで下げても、上の商品が収まる余地は減りません。この性質を横にも商品を並べる自由な配置には使えません。3商品以上から扱う商品を選びながら面数を決める実験も含めていません。

## 計算と検査の範囲

検査関数 `check(layout, spec)` は配置候補と商品定義を別々に受け取ります。商品IDの重複や、許可していない面数・寸法・置き方があれば、その候補を認めません。Pythonで扱う寸法と座標は `Fraction` 型です。画面は0.1刻みの寸法を整数に直して計算し、保存した十進表記をPythonの検査に渡します。

利益は浮動小数点で計算し、丸める前の差が1e−10以内なら同率と判定します。同率の件数を数えるときは、面数、置き方、上下の順番が同じ候補を一つにまとめます。連続した座標の違いは数えません。

画面が作った全候補を、Pythonの有理数を使う検査と3,562設定で照合しました。実験1では余白とβを動かせる全範囲、実験2では棚板の高さを選べる案の余白と板厚の全範囲と、棚板を固定した案の1,000標本が対象です。βは面数に応じて需要がどのくらい増えるかを決める係数です。

Labが確認したのは、二つの教材の計算と座標検査です（CONFIRMED）。論文の仕組みとの対応はこの二例に当てた範囲に限ります（PARTIAL）。一般の横並びや回転、大規模な計算の性能、実店舗での成果は確認していません（NOT TESTED）。著者コードと補足資料の設定も未確認です（NOT OBSERVED）。画面の分岐はブラウザーの画面構造を代用した自動テストで確かめます。実ブラウザーでの画面幅、描画、ダウンロードはこの教材の検証範囲に含みません。

## 画面を開く・手元で計算する

[Labの記事](https://mixidota2.github.io/paper-lab/papers/shelf-placement-options.html)と[実験の画面](https://mixidota2.github.io/paper-lab/downloads/shelf-placement-options/interactive.html)を公開しています。図を見ながら条件を変えるには、実験の画面を開きます。

実験を手元で開く場合は、実験用のHTMLと `model.js`、`interactive.js` を同じ場所に置きます。Pythonの計算に必要なのは標準ライブラリだけです。

```bash
uv run --locked papers/shelf-placement-options/run.py
uv run --locked --extra dev pytest tests/test_shelf_placement.py -q
uv run --locked --extra dev pytest tests/test_shelf_ui.py -q
uv run --locked python -m paper_lab.build --out /tmp/paper-lab-shelf-preview
uv run --locked python -m http.server 8000 --directory /tmp/paper-lab-shelf-preview
```

利益の式と入力は [method.md](method.md)、条件と図の見方は [experiment.md](experiment.md) にあります。どこまで計算で確かめたかは [validation.md](validation.md)、原式を実装するときの注意は [implementation.md](implementation.md)、論文との対応は [mapping.md](mapping.md) にあります。いずれも記事に同じ内容を載せています。
