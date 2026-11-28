# SFC ROMダンパー — 現行資料の入口

> 2026-11-28：このブランチでは[FC／SFC兼用化](docs/fc_sfc_feasibility.md)のC案（CPU／PPU独立バス）を採用しました。[GPIO割当検討](docs/fc_c_gpio_review.md)は完了し、回路反映は未実施です。以下は変更前のSFC専用基準設計であり、兼用版の完成状態ではありません。

2026-11-16更新。現在は **C85（100×85mm・4層）の配線済み設計**です。製造承認・発注・実機動作確認はまだ行っていません。

- [現行設計・採用決定・未確認事項](docs/current_design.md)：最初に読む資料。
- [配線レビュー](docs/routing_review.md) / [最新配線SVG](hardware/layout/routed_c85.svg)
- [回路図SVG](hardware/schematic/preview/sfc_dumper.svg) / [KiCad回路図](hardware/schematic/sfc_dumper.kicad_sch) / [KiCad PCB](hardware/schematic/sfc_dumper.kicad_pcb)
- [部品選定](docs/stage3_parts.md) / [BOM](hardware/bom.csv) / [配線表](hardware/pinmap.csv)
- [要件](docs/requirements.md) / [現物確認台帳](docs/board_verification.md) / [試験計画](docs/test_plan.md)
- [図面の新旧対応](hardware/layout/README.md) / [過去記録の読み方](docs/history/README.md) / [出典](docs/sources.md)

「採用済み」は設計方針の決定を意味します。「現物確認済み」「製造承認済み」とは区別します。過去の比較案や引継ぎ書中の旧状態より、現行設計台帳を優先してください。
