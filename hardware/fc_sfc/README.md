# FC／SFC兼用版の回路図

2026-11-28。採用GPIO割当を論理回路へ反映済み。**PCB未作成・製造不可**。旧SFC専用C85は`../schematic/`に比較基準として保持する。

| ファイル | 用途 |
|---|---|
| [閲覧用SVG](preview/fc_sfc_dumper.svg) | A1の全体回路図。PNGは生成しない |
| [KiCad回路図](fc_sfc_dumper.kicad_sch) | 編集用の兼用回路図 |
| [KiCadプロジェクト](fc_sfc_dumper.kicad_pro) | 兼用版プロジェクト |
| [BOM](bom.csv) / [配線表](pinmap.csv) | 兼用版の部品・J1/J3接続・JP予約。GPIO採用表とは信号名を対応付ける |
| [ネットリスト](reports/netlist.xml) / [ERC](reports/erc.json) | 接続の出力とERC結果 |

J1=SFC、J3=FC、U1=Mega。J2_GROUPはモジュールソケットの購入区分として既存BOMで使用しているため、FCスロットはJ3とした。CPU/PPU共有先は既存SFCネット名を使用し、FC専用ネットには`FC_`を付ける。配線表にはFC信号名と実ネット名の両方を記載する。

反映内容：FC60接点、R8～13（10kΩ）、C4/C5（100nF）、C6（4.7µF）、TP18～27、JP2のD3→D7変更。R/Cは既存秋月THT品とフットプリントを再利用。JP1/2は開放穴、TPは部品不要のメッキ穴。全51要素、U1は64端子接続・22NC。

操作方針：給電を外してカートリッジを一方だけ挿入し、USB接続後にPC側でFC／SFCを選択して読出し、PCへ保存する。物理切替スイッチ・機種自動判別・USB MSCは採用しない。電源投入直後は機種指定待ちとする。PCツール・ファームウェアは未実装。詳細は[接続仕様の操作手順](../../docs/fc_stage1_connections.md)を参照。

J3は論理接点番号だけを定義し、物理フットプリントを未割当とした。現物の向き・接点と脚の対応・寸法は保留中。回路図のJ3の上下順はスロットの物理配置を示さない。カートリッジデータ端子は三状態出力として表現するが、物理的な同時挿入防止をERCで保証するものではない。初期ファームウェアは両データバス入力固定。

検査：ERC **0件（エラー・警告・除外を含む全重大度）**。独立した接続検査は、検証済みSFCネットリストと採用FC60表を基に、全ネットの端子集合・NC・開放JP・部品値・BOM・フットプリントを比較して合格。既存試験を含む8テストメソッドが合格し、旧JP2接続、CPU/PPUデータ短絡、電源接点欠落、/WRプル抵抗欠落、音声端子接続、JP閉鎖、未承認FCフットプリントの7異常を検出した。

SVGはKiCadから出力済み。ブラウザー接続が利用できなかったため画面上の目視確認は未完了。実機・給電経路・波形・機械干渉の確認も未実施。次は回路図の確認ポイントで区切り、その後にスロット現物確認とPCB設計へ進む。

再生成・検査（生成コマンドはこのフォルダーの回路・CSV・ライブラリを上書きする）：

```sh
python3 scripts/create_fc_sfc_schematic.py
kicad-cli sch export netlist --format kicadxml -o hardware/fc_sfc/reports/netlist.xml hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch erc --format json --severity-all --exit-code-violations -o hardware/fc_sfc/reports/erc.json hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch export svg -o hardware/fc_sfc/preview hardware/fc_sfc/fc_sfc_dumper.kicad_sch
python3 scripts/validate_fc_sfc_schematic.py
python3 -m unittest discover -s tests
```

この環境のCLI実体は`$HOME/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`。
