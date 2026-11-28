# 回路図・PCBの入口

**FC／SFC兼用回路は[../fc_sfc/README.md](../fc_sfc/README.md)へ。** 兼用版の回路反映・ERCを完了しました。このフォルダーの回路図・PCBはSFC専用C85の比較基準です。

> 下記ファイルはSFC専用C85のままで、FC追加・JP2のD3→D7変更はこのフォルダーには反映しません。変更後の回路は上記の兼用版フォルダーを参照してください。

[現行仕様と決定状態](../../docs/current_design.md)を先に参照してください。C85（100×85mm・4層）は配線済み、製造前レビュー待ちです。

| ファイル | 用途 |
|---|---|
| [sfc_dumper.kicad_sch](sfc_dumper.kicad_sch) | 編集用の回路図 |
| [preview/sfc_dumper.svg](preview/sfc_dumper.svg) | 回路図の閲覧用SVG |
| [sfc_dumper.kicad_pro](sfc_dumper.kicad_pro) | KiCadプロジェクト・設計ルール |
| [sfc_dumper.kicad_pcb](sfc_dumper.kicad_pcb) | 現行配線済みPCB |
| [reports/netlist.xml](reports/netlist.xml) | 回路接続の出力 |
| [reports/erc.json](reports/erc.json) | 保存済みERC結果 |
| [reports/routed_drc.json](reports/routed_drc.json) | 現行配線のDRC・未配線・回路図比較 |
| [reports/routing_summary.json](reports/routing_summary.json) | 配線集計・検証対象ハッシュ |

回路31要素にFP割当済み。PCBのみのH1～4を加えて35要素です。JP1/2は開放穴のみ、BOM対象外。TP1～17も部品を購入しないメッキ穴です。U1は41端子接続・45NC、ICSP6穴は未接続です。

検査は `python3 scripts/validate_hardware.py`、`python3 scripts/validate_schematic.py`、`python3 -m unittest discover -s tests`。配線検査と再現手順は[配線レビュー](../../docs/routing_review.md)と[配線作業記録](../routing/README.md)。回路・配置生成スクリプトの再実行は成果物を書き換えるため、文書確認のためだけに実行しません。

[整理前の回路検討記録](../../docs/history/hardware/schematic/README.md)
