# 参照資料と帰属表示

工程1整理日：2026-11-15。文書整理：2026-11-16。現行の採用仕様は[決定台帳](current_design.md)、機能要件は[要件書](requirements.md)を参照。引継ぎ書v0.1は初期仕様と検討履歴として保持する。
資料で確認した事実、独自の設計判断、現物未確認事項を区別する。

## 固定参照版

- Repository: `sanni/cartreader`
- Commit: `060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d`（2026-03-16 UTC）
- `Cart_Reader/SNES.ino`: `97f84055907bc4222295556c8843c6827fe24519`
- `hardware/snes_adapter/snes_adapter.kicad_pcb`: `b2bc17b3d3f8caddffa4f210f7ea4efe5c5a7907`
- `hardware/snes_adapter/snes_adapter.kicad_sch`: `7f8671130922cc4ea0bb7a58cf0530b8e6d89335`

## オフライン検査用の保存資料

`hardware/reference/oscr_snes_adapter.kicad_pcb`は上記PCBの無改変コピー。
本会話の資料照合でGitHubから取得した内容を保存し、Git blob SHAで同一性を検査する。
製造用基板として採用したものではなく、J3の端子・ネット比較の根拠専用。
OSCR（sanni/cartreaderおよび貢献者）による原資料。ハードウェアの宣言は
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)であり、同ディレクトリの
`OSCR_HARDWARE_LICENSE.md`に元のhardware/README.mdを保存した。

`hardware/pinmap.csv`はこの接続情報と引継ぎ書から作成した派生接続表。
変更点はJ3→J1、/WRのMCU切離し、追加プル抵抗、CIC/CPUクロック固定、未使用接点のNC化。その後、承認済み拡張予約としてJP1/JP2の開放経路とTP12～17を追加した。現在の接続はpinmap.csvと回路図を参照。
上流の全機能やフットプリントの適合を主張しない。
ソフトウェアを今後流用する際はGPLv3と各ファイル・依存物の条件を別途管理する。
今回、OSCRファームウェアの実装コードは組み込んでいない。

## 確認履歴と限界

- 本会話の2026-11-15照合：固定コミット、SNESコード、PCB、回路図、ルートLICENSE、hardware/README、Arduinoピン配置、Microchipデータシートを参照。
- CIC補助資料は原著サイト https://problemkaputt.de/fullsnes.htm も確認。
- 旧RobotDyn資料は互換ボードの実装根拠にはしない。本工程での再取得は行っていない。
- AliExpressの商品ページ取得は失敗。ユーザー提示画像でTYPE-C選択を識別。商品画像のAI概要は電気仕様の根拠にしない。
- 全部品を手はんだし、JLCPCBはPCB製造のみを利用する。Basic区分は選定条件にしない。抵抗・コンデンサは秋月電子のTHTリード部品を選定済み。[採用品と資料確認範囲](stage3_parts.md)を参照。購入時の在庫と現物適合は別途確認する。

## 引継ぎ書の出典一覧


参照確認日：2026-11-15。リンクのうちOSCRは固定コミットを使用する。以下の資料は、購入個体そのものの回路保証ではない。

### [S1] OSCR SNES adapter：実際のパッド番号・ネット・寸法を確認したKiCad PCB

`https://github.com/sanni/cartreader/blob/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d/hardware/snes_adapter/snes_adapter.kicad_pcb`

元資料のスロット部品番号はJ3。信号名と配線の主要根拠。対応する .kicad_sch はCodexで併せて確認する。

対応回路図：`https://github.com/sanni/cartreader/blob/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d/hardware/snes_adapter/snes_adapter.kicad_sch`

### [S2] OSCR SNES読出しコード

`https://github.com/sanni/cartreader/blob/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d/Cart_Reader/SNES.ino`

`setup_Snes()`、`readBank_SNES()`、`checkcart_SNES()`、`readROM_SNES()` 等。通常読出しだけでなく、特殊チップの書込みやSD/UI依存も含む点に注意。

### [S3] Arduino Mega 2560 Rev3公式フルピンアウト

`https://docs.arduino.cc/static/edb006e0a180e80b9ea9cf8b4859dcd4/A000067-full-pinout.pdf`

PDFの図を確認。Arduino番号とAVRポートの対応に使用し、Mega Pro USB-Cの機械寸法・電源回路には転用しない。

### [S4] Microchip ATmega640/1280/1281/2560/2561データシート

`https://ww1.microchip.com/downloads/en/devicedoc/atmega640-1280-1281-2560-2561-datasheet-ds40002211a.pdf`

動作条件、SRAM、GPIO、JTAG、外部メモリインターフェースの根拠。USB-C互換基板自体の電源定格はこの資料からは分からない。

### [S5] nevikstiによるSNESカートリッジ／チップのピン調査（Caitsith2掲載）

`https://www.caitsith2.com/snes/flashcart/cart-chip-pinouts.html`

スロット・アドレス・デコードの補助照合。ページ自身が未確認としている拡張／CIC等の項目を、単独で確定根拠にしない。

### [S6] nocash fullsnes：CIC等のピン情報（閲覧できたミラー）

`https://patrickjohnston.org/ASM/ROM%20data/snestek.htm`

CICキー側RESET／STARTとクロックの区別の補助資料。R5～R7の受動バイアス値は本書の設計判断。

### [S7] 旧RobotDyn Mega Pro CH340G参考回路図（配布PDF）

`https://makerhero.com/img/files/download/MEGA-PRO-CH340GATmega2560-Schematic.pdf`

歴史的な同系統ボードの参考資料。購入するUSB-C互換品と同一回路だと認定したものではない。

### [S8] 旧OSCRのソフトウェア・ハードウェアライセンス

`https://github.com/sanni/cartreader/blob/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d/LICENSE`

ハードウェアの個別宣言は下記 hardware/README.md。

ハードウェア：`https://github.com/sanni/cartreader/blob/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d/hardware/README.md`

### [S9] 参照コミットと上流移行案内

`https://github.com/sanni/cartreader/commit/060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d`

READMEに新しいプロジェクトURLへの案内がある参照コミット。最新上流の機能互換を主張するためには使用しない。

上流移行先案内：`https://github.com/oscartreader`

### [U1] ユーザー提示の購入候補

`https://a.aliexpress.com/_mKCTBC3`

商品画像では「Mega2560 Pro TYPE-C」「5V」「CH340G」「ATmega2560-16AU」と表示されている。商品画像を対象ボードの識別に使うが、画像だけでは回路・クロック実装・寸法・USB-C C-to-C動作の全てを保証できない。販売個体の公式回路図・寸法図は本書では取得できていない。


## 合意後の追加参照

- 選択商品：https://ja.aliexpress.com/item/1005001780449595.html
- Super Mario World実物基板：https://snescentral.com/pcb_test.php?id=0000&num=0
- ROMヘッダ：https://smw-editor.github.io/docs/smw-rom/internal-rom-header/
- スタック情報：https://gcc.gnu.org/onlinedocs/gcc-15.1.0/gcc/Developer-Options.html

地域・版未確認のカートリッジに既知ハッシュを決め打ちしない。

## Mega TYPE-C給電調査（2026-11-30）

[給電調査記録](mega_usb_power_review.md)にユーザー写真・測定と公開資料の適用範囲を整理。JinRui JK-nSMDの刻印表・電気特性表と、旧RobotDyn MEGA PRO回路図を照合。現物JGはPTC候補であり、対象TYPE-C基板の型番・保護性能を確定したものではない。

## CheapDumperJP（発注後に追加した比較資料）

2026-11-30、ユーザー指定により追加。採用済みC100の回路・配線を決めた根拠には遡及して含めない。発注済みPCBは変更せず、抵抗とFC/SFC GPIO・ファームウェア構成を比較した。2026-12-12にバス共用の利点・制約、Si5351、BS01について議論を整理し、比較資料へ追記。

- 記事：[5千円でつくるFC/SFC/GB/MD/MSX吸い出し機](https://yamanekovillage.com/articles/dumper/)。記事表示の更新日は2026-02-24。
- リポジトリ：[PepperCat-YamanekoVillage/CheapDumperJP](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP)。固定コミット `df74b2cf9c0d6646756988ffc171455afc442d1c`。
- 対象：`hardware/main.kicad_pcb`、`main.kicad_sch`・`core.kicad_sch`・`cart/fc.kicad_sch`・`cart/sfc.kicad_sch`、`software/DEVICE/src/main.cpp`・`IOShim.cpp`・`oscr/NES.hpp`・`oscr/SNES.hpp`。
- OSCR由来、改変者PepperCat。hardware/README.mdのハードウェアCC BY 4.0表記、software/DEVICE/LICENSE.txtのGPLv3を確認。ソフトウェアの取り込みは行っていない。
- [比較結果・確認限界](cheapdumperjp_comparison.md)・[FC/SFC全端子比較](cheapdumperjp_pin_comparison.md)。公開PCBと回路図のスロット端子・抵抗ネットを照合。実機検証・ビルドは未実施。
