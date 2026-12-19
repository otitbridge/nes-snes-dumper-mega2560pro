# FC／SFC兼用版 C100 の回路とPCB

[初回発注の製造データ・検査済みZIP](manufacturing/README.md)は2026-11-30出力分。[発注記録](../../docs/c100_order_record.md)を参照。

下側120穴のユニバーサル領域 `PROTO1` と、Mega右側のQR・URLを本PCBに反映済み。120ランドは独立した基板加工要素。追加後のDRC違反・未配線・回路図不一致は0件。[追加領域の検査](../../docs/c100_proto_area_review.md)

2026-11-30。100×100mm、4層の基板を配線した。未配線0件、DRC違反0件、回路図との不一致0件。51回路要素と4固定穴は採用配置と同じ座標・向き。製造前レビュー・製造データ照合を完了し、ユーザー発注済み。初回発注版の記録。[配線レビュー](../../docs/fc_sfc_routing_review.md)

現行PCBのC3・C6は秋月117895用の2.00 mmピッチに更新し、「＋」を部品面に追加した。パッド1は＋5 V、パッド2はGND。初回発注ZIPのC3・C6は5 mmピッチで、2 mm版の製造データは未出力。詳細は[現行設計](../../docs/current_design.md)を参照。


FCラベル面はSFC側、スロット中心間は15mm。TP18～27とC4～C6はy=4mmとし、TP文字の上端余裕を約1.15mm確保した。配置SVGと実寸PDFは部品位置の照合に使用する。[配置レビュー](../../docs/passive_placement_review.md)・[FCスロット実測](../../docs/fc_slot_physical.md)

> USB使用条件はUSB-A→C（2026-11-30ユーザー採用）。Megaの5V端子測定はA→Cで5V、C→Cで0V。今回の対象個体・接続条件でA→C給電を確認済み。C→C不給電の原因、保護・逆流防止回路、負荷接続時の電圧、USBデータ通信は未確認。C→C対応改修は行わない。

配置直後の検査は未配線168件、GND面の初回充填後は152件。各段階の検査記録を保存している。[配置時のDRC](reports/placement_drc.json)・[配線条件設定時のDRC](reports/routing_setup_drc.json)

| ファイル | 用途 |
|---|---|
| [配線済みKiCad基板](fc_sfc_dumper.kicad_pcb) / [配線図SVG](../layout/routed_c100.svg) | C100基板、表裏の銅箔・5V分配・GND面 |
| [配線後のDRC](reports/routed_drc.json) / [配線検査集計](reports/routing_summary.json) | 再充填後の検査、帰路、主要パッド間の配線長 |
| [閲覧用SVG](preview/fc_sfc_dumper.svg) | A1の全体回路図。PNGは生成しない |
| [KiCad回路図](fc_sfc_dumper.kicad_sch) | 編集用の兼用回路図 |
| [KiCadプロジェクト](fc_sfc_dumper.kicad_pro) | 兼用版プロジェクト |
| [BOM](bom.csv) / [配線表](pinmap.csv) | 兼用版の部品・J1/J3接続・JP予約。GPIO採用表とは信号名を対応付ける |
| [ネットリスト](reports/netlist.xml) / [ERC](reports/erc.json) | 接続の出力とERC結果 |

J1=SFC、J3=FC、U1=Mega。J2_GROUPはモジュールソケットの購入区分として既存BOMで使用しているため、FCスロットはJ3とした。CPU/PPU共有先は既存SFCネット名を使用し、FC専用ネットには`FC_`を付ける。配線表にはFC信号名と実ネット名の両方を記載する。

反映内容：FC60接点、R8～13（10kΩ）、C4/C5（100nF）、C6（4.7µF）、TP18～27、JP2のD3→D7変更。R/Cは秋月THT品を採用。JP1/2は開放穴、TPは部品不要のメッキ穴。全51要素、U1は64端子接続・22NC。

兼用版BOMはコミット`0ba25ef`で保存済み。次表は基板1枚あたりの使用数で、購入袋数や所持在庫を表すものではない。

| 部品 | SFC専用基準 | FC追加分 | 兼用版合計 |
|---|---:|---:|---:|
| 10kΩ抵抗（R1～13） | 7本 | 6本 | 13本 |
| 100nF（C1/C2/C4/C5） | 2個 | 2個 | 4個 |
| 4.7µF（C3/C6） | 1個 | 1個 | 2個 |
| FC60スロット（J3、手持ち品） | 0個 | 1個 | 1個 |
| TP用メッキ穴（購入不要） | 17点 | 10点 | 27点 |

JP1/JP2は購入BOMに含めない。物理切替スイッチやMSC用部品の追加もない。その他のMega・SFCスロット・ソケット・ヘッダー・支持金具等はBOMに記載済み。

操作方針：給電を外してカートリッジを一方だけ挿入し、USB接続後にPC側でFC／SFCを選択して読出し、PCへ保存する。物理切替スイッチ・機種自動判別・USB MSCは採用しない。電源投入直後は機種指定待ちとする。PCツール・ファームウェアは未実装。詳細は[接続仕様の操作手順](../../docs/fc_stage1_connections.md)を参照。

J3は実測値に基づく `Dumper:FC60_Label_PosY` を0°で配置した。樹脂本体の短手方向位置は脚列中央でユーザー確認済み。カートリッジデータ端子は三状態出力として表現し、初期ファームウェアは両データバス入力固定とする。

検査：ERC **0件（エラー・警告・除外を含む全重大度）**。独立した接続検査は、検証済みSFCネットリストと採用FC60表を基に、全ネットの端子集合・NC・開放JP・部品値・BOM・フットプリントを比較して合格。既存試験を含む8テストメソッドが合格し、旧JP2接続、CPU/PPUデータ短絡、電源接点欠落、/WRプル抵抗欠落、音声端子接続、JP閉鎖、未承認FCフットプリントの7異常を検出した。

2026-11-28、ユーザーが閲覧用SVGの目視レビューについて「問題ない」と回答し、合格を記録した。これはユーザーによる図面確認であり、アシスタントによる画面確認や実機検証の結果ではない。[検証記録](reports/validation_summary.json)にも確認者と範囲を保存。

組立後は、FCとSFCのどちらを先に挿しても2本目が電気接点に触れる前に止まること、負荷時の5V、実カートリッジの読出しを確認する。

再生成・検査（生成コマンドはこのフォルダーの回路・CSV・ライブラリを上書きする）：

```sh
python3 scripts/create_fc_slot_footprint.py
python3 scripts/validate_fc_slot_footprint.py
python3 scripts/create_fc_sfc_schematic.py
kicad-cli sch export netlist --format kicadxml -o hardware/fc_sfc/reports/netlist.xml hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch erc --format json --severity-all --exit-code-violations -o hardware/fc_sfc/reports/erc.json hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch export svg -o hardware/fc_sfc/preview hardware/fc_sfc/fc_sfc_dumper.kicad_sch
python3 scripts/validate_fc_sfc_schematic.py
python3 -m unittest discover -s tests
```

この環境のCLI実体は`$HOME/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`。
