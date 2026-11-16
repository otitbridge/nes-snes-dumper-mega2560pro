> **検討・工程記録（本文は当時の状態）**。現行の採用仕様・未完了項目は[決定台帳](current_design.md)を参照してください。本文中の「未選定」「次工程」「現行」は現在の作業指示ではありません。U1は現在41接続・45NC、J1を含む全31要素のFP割当・C85配線は完了しています。

# 工程2：論理回路図の検査結果

2026-11-15、KiCad 10.0.6。確認ポイント③を完了。物理端子・フットプリント未確定の論理回路図であり、製造承認ではない。

## 結果と修正

- 初稿を`a54d4a4`に保存した後、ERCを実施。初回158件（グリッド外134件、ライブラリ未登録23件、電源未駆動1件）。
- 接続点を50milグリッドに揃えた。ネットの端子所属は下記の機械照合で維持を確認。
- Draft.kicad_sym、プロジェクトのsym-lib-table、kicad_proを追加してライブラリ解決を有効にした。
- U1のGNDを、モジュールから供給される電源リターンを表すpower_outに修正。+5Vと同様の論理モデルであり、電源経路の現物確認を代替しない。PWR_FLAGによる警告隠しは行っていない。
- 最終ERC：エラー0、警告0、個別除外0。KiCad既定の無効チェック4項目はreports/erc.jsonに記録。設定による追加抑制は行っていない。
- ネットリスト照合：合格。全ネットの所属端子、NCの単独状態、23部品（U1、J1、R7個、C3個、TP11個）、部品値、フットプリント空欄を確認。
- /WRネットの端子はJ1-54、R3-2、TP6-1のみで、U1への接続なし。
- 新規検査器の異常系6種類（D8接続追加、端子欠落、短絡、抵抗値違い、未承認フットプリント、NC接続追加）を全て検出。工程1分と合わせてunittestの5メソッドが成功。
- 更新後のSVGを出力し、全体画像で配置と見切れを確認。GUIでの編集操作試験は未実施。

## 再実行

ルートディレクトリで以下を実行する。CLIの場所は環境に合わせる。
既存レポートだけを検査せず、回路図を変更したら必ず再出力する。

```sh
KICAD_CLI=$HOME/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
"$KICAD_CLI" sch export netlist --format kicadxml -o hardware/schematic/reports/netlist.xml hardware/schematic/sfc_dumper.kicad_sch
python3 scripts/validate_schematic.py
"$KICAD_CLI" sch erc --severity-all --exit-code-violations --format json -o hardware/schematic/reports/erc.json hardware/schematic/sfc_dumper.kicad_sch
python3 scripts/validate_hardware.py
python3 -m unittest discover -s tests -v
"$KICAD_CLI" sch export svg -o hardware/schematic/preview/ hardware/schematic/sfc_dumper.kicad_sch
```

生成器は回路図とローカルライブラリを上書きする。KiCadで手編集した後に無条件で再実行しない。
CLI実行時にFontconfigのキャッシュ警告が出たが、出力は成功した。ERC違反とは別の実行環境メッセージである。

## 残る条件

U1は使用端子のみの論理モデルで、完全な現物ヘッダー表ではない。J2群、実物スロットの番号対応、部品型番、穴径・間隔、電源経路は未確定。DRC・基板設計・実機検証・通電は未実施。Gate E全体を合格にはしない。
次は工程3の部品選定・現物確認。スロット選択、寸法、THTコンデンサの適合型番などでユーザー判断が必要になる場合は停止して相談する。本作業は工程2の区切りで停止する。
