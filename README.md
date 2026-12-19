# NES / SNES Dumper for Mega2560 Pro

Arduino Mega2560 Pro（USB Type-C）を使った、ファミコン（FC）とスーパーファミコン（SFC）のカートリッジROM読み出し機です。専用基板の設計、手はんだでの組み立て、Macでのシリアル読み出しを記録した個人製作プロジェクトです。

## 実機で確認した範囲

| 対象 | 読み出し確認済み |
| --- | --- |
| FC NROM-128 | ドンキーコングJr.、ベースボール、テニス、ピンボール |
| SFC LoROM／HiROM | スーパーマリオワールド、スーパーボンバーマン4、スーパーマリオカート |

読み出しにはFCまたはSFCの診断スケッチを使います。カートリッジは1本ずつ挿入し、PCとUSBシリアルで通信します。組み立てた個体では、両方の挿入順で2本目が接点に届く前に筐体同士が当たることを確認しました。汎用ダンパーファームウェアやSA-1対応は未完成です。ROMイメージは配布物に含めていません。

- [FCの試験結果](docs/fc_nrom_test_results.md) · [SFCの試験結果と立ち上げ記録](docs/test_plan.md)
- [FC診断スケッチ](firmware/fc_nrom_test/fc_nrom_test.ino) · [SFC診断スケッチ](firmware/sfc_dump_test/sfc_dump_test.ino) · [ROM転送の設計メモ](docs/rom_transfer.md)

## 基板 C100

100 × 100 mmの4層基板に、FC用60ピンスロットとSFC用62ピンスロットを載せています。初回発注版で実機試験を実施しました。現行KiCad設計ではC3・C6を秋月117895の4.7 µFアルミ電解コンデンサに合わせて2 mmピッチに更新し、極性表示を追加しています。C6移動後の現物適合は未確認です。

- [配置図SVG](hardware/layout/fc_sfc_c100.svg) · [配線図SVG](hardware/layout/routed_c100.svg) · [回路図SVG](hardware/fc_sfc/preview/fc_sfc_dumper.svg)
- [KiCad PCB](hardware/fc_sfc/fc_sfc_dumper.kicad_pcb) · [KiCad回路図](hardware/fc_sfc/fc_sfc_dumper.kicad_sch) · [BOM](hardware/fc_sfc/bom.csv) · [配線表](hardware/fc_sfc/pinmap.csv)
- [現行設計と過去案](docs/current_design.md) · [初回発注の製造データ（C3・C6は5 mmピッチ）](hardware/fc_sfc/manufacturing/README.md)

## 出典とライセンス

自作コードはMIT、自作の基板設計・図面・製造データ・文書はCC BY-SA 4.0です。外部由来のデータには元のライセンスが適用されます。[ライセンスと適用範囲](LICENSE.md) · [外部由来資料の帰属](docs/licensing.md) · [その他の参照資料](docs/sources.md)
