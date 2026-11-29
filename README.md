# SFC ROMダンパー — 現行資料の入口

> 現行保存版（2026-11-30）：[R/C/TP近傍配置](docs/passive_placement_review.md)。抵抗をJ1/J3近傍へ移動、TP18～27を上辺左から連番化、J1文字位置を修正済み。55要素の配置と回路一致を検査済み、未配線168件。以下の工程完了記録・旧状態より本項と現行設計台帳を優先する。

> 現行更新（2026-11-30）：[C100全部品配置・方向比較](docs/fc_sfc_full_placement.md)を完了。FCラベル面はSFC側、中心間15mm。51回路要素＋固定穴4個を未配線PCBへ配置。DRC違反0・回路図不一致0・未配線168件。以下の「方向未選定」「追加部品未配置」「兼用PCB未作成」は更新前の状態。電気的同時接続防止は未検証。確認ポイントで停止し、配線は未着手。

> 更新（2026-11-29）：[FCスロット実測仕様・番号・検査](docs/fc_slot_physical.md)を反映し、J3のフットプリント作成・割当を完了。寸法回答保留は解除。以下の約80mm・参照外形・フットプリント未割当は更新前の記録。C100図は2026-11-30に実測寸法と採用中心間15mmを反映済み。FC中心(50,15)、SFC中心(50,30)。筐体による挿入阻止は現物確認済み、電気的同時接続防止は未検証。次はFC方向比較と追加部品配置。短手方向の樹脂位置は脚列中央でユーザー確認済み。

**工程2「兼用回路図への反映」完了（2026-11-28）**：[閲覧用SVG](hardware/fc_sfc/preview/fc_sfc_dumper.svg)／[KiCad回路図](hardware/fc_sfc/fc_sfc_dumper.kicad_sch)／[BOM・配線表・検査記録](hardware/fc_sfc/README.md)。ERC 0件、全接続検査・ユーザー目視レビュー合格。実測寸法・フットプリント割当・中心間15mmの配置図反映まで完了。兼用PCBは未作成です。

**FC／SFC兼用版の部品表は [hardware/fc_sfc/bom.csv](hardware/fc_sfc/bom.csv) です。** `hardware/bom.csv`はSFC専用C85の比較基準です。兼用版の数量は抵抗13本、100nFコンデンサ4個、4.7µFコンデンサ2個、FCスロット1個を含みます。

兼用版の採用割当：[GPIOの制御タイミング検討・採用記録](docs/fc_gpio_timing_review.md)。CPU制御3本をPE、PPU制御2本をPG、SFC制御・予約をPHへ集約し、JP2の予約先をD3→D7へ変更しました。[工程1 接続仕様](docs/fc_stage1_connections.md)／[FC60端子表](docs/fc_connection_table.md)・検査器も同じ割当です。

> このブランチはC案（CPU／PPU独立バス）を採用し、兼用回路を作成済みです。[初回のGPIO成立性検討](docs/fc_c_gpio_review.md)は比較履歴です。以下は変更前のSFC専用C85基準設計であり、兼用版のPCB完成状態ではありません。

2026-11-16更新。現在は **C85（100×85mm・4層）の配線済み設計**です。製造承認・発注・実機動作確認はまだ行っていません。

- [現行設計・採用決定・未確認事項](docs/current_design.md)：最初に読む資料。
- [配線レビュー](docs/routing_review.md) / [最新配線SVG](hardware/layout/routed_c85.svg)
- [回路図SVG](hardware/schematic/preview/sfc_dumper.svg) / [KiCad回路図](hardware/schematic/sfc_dumper.kicad_sch) / [KiCad PCB](hardware/schematic/sfc_dumper.kicad_pcb)
- [部品選定](docs/stage3_parts.md) / [BOM](hardware/bom.csv) / [配線表](hardware/pinmap.csv)
- [要件](docs/requirements.md) / [現物確認台帳](docs/board_verification.md) / [試験計画](docs/test_plan.md)
- [図面の新旧対応](hardware/layout/README.md) / [過去記録の読み方](docs/history/README.md) / [出典](docs/sources.md)

「採用済み」は設計方針の決定を意味します。「現物確認済み」「製造承認済み」とは区別します。過去の比較案や引継ぎ書中の旧状態より、現行設計台帳を優先してください。
