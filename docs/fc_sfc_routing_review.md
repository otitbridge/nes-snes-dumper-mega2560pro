# FC／SFC兼用 C100 配線レビュー

下側120穴を追加し、FC PPU A13の下辺配線を調整、QR・URLをMega右側へ移動した。追加後も未配線・DRC違反・回路図不一致は0件。PCBは56フットプリント、既存回路の277パッドに独立ランド120個を追加。[変更と検査の詳細](c100_proto_area_review.md)

2026-11-30。100×100mm、板厚1.6mm、4層の兼用基板を配線した。KiCad 10.0.6でGND面を再充填し、**未配線0件、DRC違反0件、回路図との不一致0件**を確認した。製造前レビューの結果は[確認記録](c100_preproduction_review.md)に記載した。[配線済みKiCad基板](../hardware/fc_sfc/fc_sfc_dumper.kicad_pcb)・[配線図SVG](../hardware/layout/routed_c100.svg)・[KiCad DRC](../hardware/fc_sfc/reports/routed_drc.json)

## 配置と接続

配線開始時点はコミット `cff363f`。51回路要素と4固定穴の位置・向き、各パッドの番号・座標・穴形状、基板外形、銅箔禁止領域を配線前後で照合した。上辺のFC用TP18～27とC4～C6は y=4mm。FCスロットJ3は (50,15)mm、SFCスロットJ1は (50,30)mmで、FCラベル面はSFC側を向く。[採用配置](passive_placement_review.md)

保存したPCBの電気パッド277個を回路図ネットリストと突き合わせ、同一ネットの全パッドへの導通を銅箔データから検査した。JP1・JP2は各2穴が別ネットの開放点。Megaの未使用22端子とFC音声端子J3-45、J3-46にはトラック・ビアを接続していない。[配線検査の集計](../hardware/fc_sfc/reports/routing_summary.json)

5V幹線と主要な制御経路を先に確保し、残る信号の経路探索にはローカルでFreerouting 2.5.0を使用した。未接続箇所と迂回した経路を個別に修正し、最終結果をKiCad基板に保存した。[使用したFreeroutingのリリース](https://github.com/freerouting/freerouting/releases/tag/v2.5.0)

## 5V分配とコンデンサ

U1の5V1と5V3を0.80mm幅で結んだ。5V1から表面でFCのJ3-31へ、裏面でC1、SFCのJ1-27・58を経てFCのJ3-30へ分配する。4接点への経路はいずれも始点から終点まで0.80mm幅で、途中の層替えは0回。幹線から分かれる枝線には0.50mm幅を使用した。配線図の左下で、表面を赤、裏面を青で追える。[5V経路図](../hardware/layout/routed_c100.svg)

| スロットの5V接点 | U1の5V1からの配線長 | 対応する100nFの5V側までの配線長 |
|---|---:|---:|
| FC J3-31 | 79.40mm | C5まで9.15mm |
| FC J3-30 | 120.21mm | C4まで16.10mm |
| SFC J1-27 | 101.38mm | C1まで15.57mm |
| SFC J1-58 | 106.38mm | C2まで21.61mm |

4.7µFのC6まではJ3-31から18.68mm、C3まではC2の5V側から9.16mm。C1～C6のGND側はすべて両内層へ接続する。上表は銅箔中心線に沿った距離。動作中の電圧とデカップリングの効果は実機で評価する。

## 制御信号

M2、ROM選択、読書制御の7本はMegaからスロットまでの経路を先に確保し、抵抗・TPへの枝を接続した。表はパッド中心間を実配線に沿ってたどった最短経路。長さには枝線やビアの垂直方向を加算していない。

| 信号 | Mega | 接点 | 配線長 | 層替え |
|---|---|---|---:|---:|
| FC M2 | D5 | J3-32 | 79.96mm | 1 |
| FC /ROMSEL | D2 | J3-44 | 83.41mm | 2 |
| FC CPU R/W | D3 | J3-14 | 79.70mm | 1 |
| FC PPU /RD | D41 | J3-17 | 38.26mm | 1 |
| FC PPU /WR | D40 | J3-47 | 40.86mm | 1 |
| SFC /CS | D6 | J1-49 | 69.44mm | 1 |
| SFC /RD | D9 | J1-23 | 74.08mm | 1 |

この7信号で、同じ外層の別信号と銅箔端間0.40mm以内で直線が平行に続く最長区間は、表面のSFC /RDと `EXP_WR_MCU` の6.25mm（端間0.25mm）だった。また、上表のパッド間経路を最大0.10mm刻みで隣接GND面に投影したところ、パッドやビアの逃げを含め、直下にGND銅箔がない連続区間は最長約1.24mmだった。

## 層構成と帰路

- F.CuとB.Cuに信号0.20mm、5V幹線0.80mm・分岐0.50mmを配線した。貫通ビアはすべてランド0.60mm・穴0.30mm。H1～H4の周囲は各層とも8×8mmの銅箔禁止領域とした。[採用ルール](fc_sfc_routing_rules.md)
- In1.CuとIn2.CuはGND専用とし、再充填後は各層1つの連続した銅箔領域となった。全17個のGNDパッドを両内層へサーマル接続した。ギャップ0.25mm、スポーク幅0.30mm、最小2本の設定でDRCを通過した。
- 信号用貫通ビア172個に加え、30個の部品スルーホールで表裏の配線が接続する。帰路用に両内層を結ぶGNDビアを121個配置した。202箇所の層替えのうち197箇所は両内層に接続するGNDパッドまたはGNDビアの中心まで2.5mm以内。最遠はFC PPU A11の3.03mm。これはPCB上の平面距離で、波形の実測は組立後に行う。

## 再検査と次の確認

リポジトリのルートで実行する。PythonはKiCadの `pcbnew` を読み込める環境を使う。独立検査は配置表、回路図ネットリスト、実際の銅箔、DRC結果を読み込む。基板と設計ルールのSHA-256も集計に記録する。

```sh
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --exit-code-violations --format json -o hardware/fc_sfc/reports/routed_drc.json hardware/fc_sfc/fc_sfc_dumper.kicad_pcb
python3 scripts/validate_fc_sfc_routing.py --output hardware/fc_sfc/reports/routing_summary.json
python3 scripts/export_fc_sfc_routing.py
```

製造前は配線図・シルク・穴加工をレビューする。組立後は無給電で両方の挿入順について、2本目が電気接点に触れる前に筐体で止まることを確認する。負荷をつないだUSB-A→C給電、FC『ドンキーコングJr.』とSFC『スーパーマリオワールド』の繰り返し読出しも実機での確認項目。[配線前レビュー](pre_routing_review.md)・[USB給電の確認範囲](mega_usb_power_review.md)
