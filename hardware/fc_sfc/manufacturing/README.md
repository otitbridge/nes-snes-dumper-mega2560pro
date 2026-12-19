# C100 製造データ（2026-11-30）

このディレクトリは初回発注の記録。収録ZIPのC3・C6は5 mmピッチ。現行KiCad PCBの2 mmピッチ版を製造する際は、現行PCBから製造データを新規出力する。


**Gerber・ドリルの照合完了。2026-11-30にユーザーが発注完了、到着待ち。**

[発注条件・費用の記録](../../../docs/c100_order_record.md)：基板USD 8＋OCS NEP送料USD 1＝USD 9、クレジットカード請求1,436円。

対象PCBはコミット `8bb13c7`。SHA-256は `54d1255dcaaa091f9d08872733d3c7e6ed1a282049299512a1fa5bce526a7368`。出力前後でPCBは変更していない。下側120穴、Mega右側QR/URLを含む。

提出用ファイルは [fc_sfc_c100_8bb13c7_2026-11-30.zip](fc_sfc_c100_8bb13c7_2026-11-30.zip)。9 Gerber＋2 Excellon、計11ファイルをZIP直下に格納。購入BOM、SVG、検査JSON、KiCadジョブ情報は含めない。

## 層と加工データ

すべて `fc_sfc_dumper-` がファイル名の先頭に付く。

| ファイル末尾 | 用途 |
|---|---|
| F_Cu.gtl | L1 表面信号・電源 |
| In1_Cu.g1 | L2 GND |
| In2_Cu.g2 | L3 GND |
| B_Cu.gbl | L4 裏面信号・電源 |
| F_Mask.gts / B_Mask.gbs | 表／裏のレジスト開口 |
| F_Silkscreen.gto / B_Silkscreen.gbo | 表／裏シルク。裏面は印字なし（開口除外用のクリア図形のみ） |
| Edge_Cuts.gm1 | 外形中心線100×100mm、閉じた4辺 |
| PTH.drl | メッキ貫通穴690個＝部品・追加ランド397＋ビア293 |
| NPTH.drl | 非メッキ固定穴4個、径3.2mm |

Gerber X2、座標小数6桁、同一絶対原点、鏡像化なし。Excellonはmm・小数点付き・PTH/NPTH分離。穴座標は出力で0.001mm単位に丸められ、PCBに対する各軸最大差は0.0005mm。穴径は一致。THT実装のためペースト層は出力しない。

`gerbers/fc_sfc_dumper-job.gbrjob` はKiCad自動生成の参考情報として残すが、ZIPには含めない。Size=100.05は0.05mm幅の外形線を含む外接寸法であり、加工線中心の100×100mmとは異なる。Finish=Noneも表面処理の採用指定ではない。

## 出力データの検証

[機械照合結果](validation.json)・[ドリル集計](drill_report.txt)・[最終確認・ZIPハッシュ](release_check.json)

- KiCadとは別のパーサーgerbonara 0.13.0で9層と2ドリルを再読込。
- 全694穴をPCBから抽出した位置・径と照合。PTH/NPTHの区別はファイル名とX2 FileFunctionでも確認。
- 表裏の401レジスト開口をPCBのパッド座標・径と照合。ビアの追加開口なし。
- 全120独立ランドが4銅箔層に出力されていることを確認。PCBでの独立性・GND接続・DRCは[製造前レビュー](../../../docs/c100_preproduction_review.md)を参照。
- 外形4辺の中心座標と閉ループを照合。Gerberから再描画した表裏銅箔・内層・シルクを確認。
- `--subtract-soldermask` 適用後の表シルクGerberからQRを復号し、`https://github.com/otitbridge/nes-snes-dumper-mega2560pro` との一致を確認。
- ZIPのCRC検査と、格納ファイル全件のSHA-256一致を確認。

GerbonaraはKiCad ExcellonのG90の位置について警告するが、全穴を読み取り上記照合に合格した。PTH/NPTH属性の自動分類は使用せず、明示した2ファイルを別々に検査した。

## 確認用SVG

SVGは実際の製造データから再生成した図。裏面も部品面から見た向きで、鏡像ではない。銅箔図は黒が銅箔、穴はドリル別ファイルのため銅箔図では塗りつぶされる。シルク図の緑は確認用背景で、発注色の確定ではない。

[表銅箔](preview/top_copper.svg)・[裏銅箔](preview/bottom_copper.svg)・[内層1](preview/inner_1_copper.svg)・[内層2](preview/inner_2_copper.svg)・[表シルク](preview/top_silk.svg)・[表開口](preview/top_mask.svg)・[裏開口](preview/bottom_mask.svg)・[外形](preview/mechanical_outline.svg)

## 発注済み条件と確認範囲

5枚、100×100mm、4層、FR-4 TG135、公称1.6mm、外層1oz／内層0.5oz、緑レジスト・白シルク、有鉛HASL、Via Covering=Plugged。PCBのみ注文、全て手はんだ。個別積層指定なし。[注文記録](../../../docs/c100_order_record.md)

Confirm Production fileは追加料金を避けるユーザー裁定でNo。アップロード後のViewerで4銅箔層の認識を確認したが、製造処理後の最終CAMは未確認。到着後の穴適合・外観・実機試験は引き続き必要。BOMの旧説明更新は購入準備へ引き継ぐ。

`release_check.json` の uploaded/ordered=falseは出力検査時点の履歴であり、現在の発注状態は上記注文記録を優先する。

## 再生成

KiCad 10.0.6の `kicad-cli` を使用。プロジェクトルートで以下を実行する。

```sh
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask --check-zones -o hardware/fc_sfc/manufacturing/gerbers/ hardware/fc_sfc/fc_sfc_dumper.kicad_pcb
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-report --report-path hardware/fc_sfc/manufacturing/drill_report.txt -o hardware/fc_sfc/manufacturing/gerbers/ hardware/fc_sfc/fc_sfc_dumper.kicad_pcb
python scripts/validate_c100_manufacturing.py --pcb-python /path/to/kicad/python3
```

検査スクリプト側Pythonにはgerbonara 0.13.0が必要。再生成すると作成日時・ハッシュが変わるため、QR復号・ZIP再梱包・ハッシュ検査も再実施する。
