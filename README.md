# FC／SFC兼用ROMダンパー

このブランチの現行設計は **C100（100×100mm・4層、配線済み）** です。2026-11-30、KiCadで未配線0件、DRC違反0件、回路図との不一致0件を確認しました。次は製造前の図面レビューです。[配線図SVG](hardware/layout/routed_c100.svg)・[KiCad基板](hardware/fc_sfc/fc_sfc_dumper.kicad_pcb)・[配線レビュー](docs/fc_sfc_routing_review.md)

FCのラベル面はSFC側を向き、スロット中心間は15mmです。抵抗を各スロットの近くへ、FC用のTP18～27を上辺に左から番号順に配置しています。両カートリッジの電気的な同時接続防止は、組立後に両方の挿入順で確認します。[採用配置](docs/passive_placement_review.md)・[現行設計台帳](docs/current_design.md)

兼用回路図はERC 0件で、2026-11-28にユーザーによる目視レビューを完了しました。[回路図SVG](hardware/fc_sfc/preview/fc_sfc_dumper.svg)・[KiCad回路図](hardware/fc_sfc/fc_sfc_dumper.kicad_sch)・[BOM・配線表・検査記録](hardware/fc_sfc/README.md)・[FCスロット実測仕様](docs/fc_slot_physical.md)

**FC／SFC兼用版の部品表は [hardware/fc_sfc/bom.csv](hardware/fc_sfc/bom.csv) です。** `hardware/bom.csv`はSFC専用C85の比較基準です。兼用版の数量は抵抗13本、100nFコンデンサ4個、4.7µFコンデンサ2個、FCスロット1個を含みます。

兼用版の採用割当：[GPIOの制御タイミング検討・採用記録](docs/fc_gpio_timing_review.md)。CPU制御3本をPE、PPU制御2本をPG、SFC制御・予約をPHへ集約し、JP2の予約先をD3→D7へ変更しました。[工程1 接続仕様](docs/fc_stage1_connections.md)／[FC60端子表](docs/fc_connection_table.md)・検査器も同じ割当です。

バス構成はC案（CPU／PPU独立バス）を採用しました。[初回のGPIO成立性検討](docs/fc_c_gpio_review.md)

## 比較基準のSFC専用版 C85

100×85mm・4層のSFC専用版は、2026-11-16時点の配線済み設計です。

- [現行設計・採用決定・未確認事項](docs/current_design.md)：最初に読む資料。
- [配線レビュー](docs/routing_review.md) / [最新配線SVG](hardware/layout/routed_c85.svg)
- [回路図SVG](hardware/schematic/preview/sfc_dumper.svg) / [KiCad回路図](hardware/schematic/sfc_dumper.kicad_sch) / [KiCad PCB](hardware/schematic/sfc_dumper.kicad_pcb)
- [部品選定](docs/stage3_parts.md) / [BOM](hardware/bom.csv) / [配線表](hardware/pinmap.csv)
- [要件](docs/requirements.md) / [現物確認台帳](docs/board_verification.md) / [試験計画](docs/test_plan.md)
- [図面の新旧対応](hardware/layout/README.md) / [過去記録の読み方](docs/history/README.md) / [出典](docs/sources.md)

「採用済み」は設計方針の決定を意味します。「現物確認済み」「製造承認済み」とは区別します。過去の比較案や引継ぎ書中の旧状態より、現行設計台帳を優先してください。
