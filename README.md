# SFC ROMダンパー — 現行資料の入口

兼用版の採用割当：[GPIOの制御タイミング検討・採用記録](docs/fc_gpio_timing_review.md)。CPU制御3本をPE、PPU制御2本をPG、SFC制御・予約をPHへ集約し、JP2の予約先をD3→D7へ変更する仕様を採用済みです。[工程1 接続・起動状態・追加部品案](docs/fc_stage1_connections.md)／[FC60端子表](docs/fc_connection_table.md)・検査器も採用割当へ統一しました。次は回路図等への反映です。

> 2026-11-28：このブランチでは[FC／SFC兼用化](docs/fc_sfc_feasibility.md)のC案（CPU／PPU独立バス）と上記の具体的GPIO割当を採用しました。[初回のGPIO成立性検討](docs/fc_c_gpio_review.md)は比較履歴です。回路反映は未実施です。以下は変更前のSFC専用基準設計であり、兼用版の完成状態ではありません。

2026-11-16更新。現在は **C85（100×85mm・4層）の配線済み設計**です。製造承認・発注・実機動作確認はまだ行っていません。

- [現行設計・採用決定・未確認事項](docs/current_design.md)：最初に読む資料。
- [配線レビュー](docs/routing_review.md) / [最新配線SVG](hardware/layout/routed_c85.svg)
- [回路図SVG](hardware/schematic/preview/sfc_dumper.svg) / [KiCad回路図](hardware/schematic/sfc_dumper.kicad_sch) / [KiCad PCB](hardware/schematic/sfc_dumper.kicad_pcb)
- [部品選定](docs/stage3_parts.md) / [BOM](hardware/bom.csv) / [配線表](hardware/pinmap.csv)
- [要件](docs/requirements.md) / [現物確認台帳](docs/board_verification.md) / [試験計画](docs/test_plan.md)
- [図面の新旧対応](hardware/layout/README.md) / [過去記録の読み方](docs/history/README.md) / [出典](docs/sources.md)

「採用済み」は設計方針の決定を意味します。「現物確認済み」「製造承認済み」とは区別します。過去の比較案や引継ぎ書中の旧状態より、現行設計台帳を優先してください。
