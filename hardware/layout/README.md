# 配置・配線図の索引

下側120穴とMega右側のQR・URLを本PCBへ反映済み。現行の[配置図](fc_sfc_c100.svg)・[配線図](routed_c100.svg)・[シルク図](c100_mask_silk_review.svg)を更新した。[配置検討図](c100_proto_area_proposal.svg)は採用位置の検討記録。[配置検証](../../docs/c100_proto_area_review.md)

[変更対象配線だけの図](c100_proto_reroute.svg)はFC PPU A13の全経路を表示し、変更した下辺の3区間を橙色で示す。右側は追加ランドとの間隔の拡大図。`scripts/export_c100_proto_reroute.py` で本PCBから生成する。

[シルクとレジスト開口の確認図](c100_mask_silk_review.svg)は製造前レビュー用。実装面から見た表面の開口とシルクを表示する。[レビュー結果](../../docs/c100_preproduction_review.md)

確認図のMega右側にGitHubのQRとURLを掲載。濃緑はレジスト色の仮表示で、淡色の円は開口位置を示す。

FC／SFC兼用C100の現行配線図は **[routed_c100.svg](routed_c100.svg)** です。表裏を部品面から同じ向きで表示し、下段で5Vの分配とGND面を確認できます。部品位置の照合には配置図を使用します。[配置図](fc_sfc_c100.svg)・[KiCad基板](../fc_sfc/fc_sfc_dumper.kicad_pcb)・[配線レビュー](../../docs/fc_sfc_routing_review.md)

## SFC専用C85の配線図と比較案

| 図 | 状態・用途 |
|---|---|
| [routed_c85](routed_c85.svg) | 現行。配線済み、C1/C2移動反映済み |
| routed_layers/*.svg | 現行の各銅箔層。リンクは[配線レビュー](../../docs/routing_review.md) |
| [pcb_c85](pcb_c85.svg) | 配線前の配置記録。最新C1/C2位置を含まない |
| [pcb_c80](pcb_c80.svg)、[pcb_c65](pcb_c65.svg) | 旧外形の配置。採用外形ではない |
| [placement_c65](placement_c65.svg)、[orientation_c65](orientation_c65.svg) | C65の配置・直線結線比較、実配線ではない |
| [placement_c](placement_c.svg)、[orientation_c](orientation_c.svg) | 旧C案。Mega左・他部品右の発案記録 |
| [placement_a](placement_a.svg)、[orientation_a](orientation_a.svg)、[orientation_b](orientation_b.svg) | ラベル向き比較の旧案 |
| [clearance_options](clearance_options.svg) | 外形拡張検討の履歴 |
| [orientation_metrics](orientation_metrics.txt) | 旧直線結線案の評価。現行配線の長さ・DRCではない |

## U1下への条件付き部品配置（ユーザー承認）

成立性が難しい場合はU1下へ低背部品を置けます。ソケット・下面部品との高さ、絶縁、組立と点検性を確認します。ソケット高さ8.5mmから装着後の基板間隔を断定しません。現在は右側集約を維持しています。

生成スクリプトの旧A/C/C65図を再生成しても現行PCBにはなりません。配線済みPCBを配置生成で上書きしないでください。SVG標準、明示指示なしにPNGは生成しません。

[整理前の検討記録](../../docs/history/hardware/layout/README.md)

既存のA4実寸PDFは120穴追加前の配置記録。現行位置の照合には上記の配置SVGまたは本PCBを使用する。
