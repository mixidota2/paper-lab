# 小実験の再実行

リポジトリの最上位から次のコマンドを実行すると、人工例の結果と操作ページを作り直せます。操作ページはオフラインでも開けます。

```sh
python papers/fafe-goyal-multilocation-newsvendor/run.py
python papers/fafe-goyal-multilocation-newsvendor/render.py
node --test papers/fafe-goyal-multilocation-newsvendor/*.test.cjs
python papers/fafe-goyal-multilocation-newsvendor/independent_oracle.py
```

照合に使う参照値は、教材の式とは別に需要分布の裾を積分して求めたものです。もう一つの検算では需要を細かい区間に分け、区間ごとの費用を平均します。どちらも著者のデータやコードを使っていません。
