# FC／SFC兼用版の回路図

> 上辺余裕改善（2026-11-30）：TP18～27とC4～C6を1mm内側のy=4mmへ移動、TP文字の上端余裕を約1.15mmへ拡大。現行配置SVG・A4 PDF・PCBを同期。詳細は[配置レビュー](../../docs/passive_placement_review.md)。

> 最新（2026-11-30）：[配線条件設定](../../docs/fc_sfc_routing_rules.md)完了。内層2枚GND、Powerクラス・製造制約・サーマルを反映。DRC違反0、回路図不一致0、未配線152、トラック・ビア0。以下の168件はGND面設定前の記録。

> USB使用条件はUSB-A→C（2026-11-30ユーザー採用）。Megaの5V端子測定はA→Cで5V、C→Cで0V。今回の対象個体・接続条件でA→C給電を確認済み。C→C不給電の原因、保護・逆流防止回路、負荷接続時の電圧、USBデータ通信は未確認。C→C対応改修は行わない。

> 現行保存版（2026-11-30）：[R/C/TP近傍配置](../../docs/passive_placement_review.md)。抵抗をJ1/J3近傍へ移動、TP18～27を上辺左から連番化、J1文字位置を修正済み。55要素の配置と回路一致を検査済み、未配線168件。以下の工程完了記録・旧状態より本項と現行設計台帳を優先する。

> 現行更新（2026-11-30）：[C100全部品配置・方向比較](../../docs/fc_sfc_full_placement.md)を完了。FCラベル面はSFC側、中心間15mm。51回路要素＋固定穴4個を未配線PCBへ配置。DRC違反0・回路図不一致0・未配線168件。以下の「方向未選定」「追加部品未配置」「兼用PCB未作成」は更新前の状態。電気的同時接続防止は未検証。確認ポイントで停止し、配線は未着手。

> 更新（2026-11-29）：[FCスロット実測仕様・番号・検査](../../docs/fc_slot_physical.md)を反映し、J3のフットプリント作成・割当を完了。寸法回答保留は解除。以下の約80mm・参照外形・フットプリント未割当は更新前の記録。C100図は2026-11-30に実測寸法と採用中心間15mmを反映済み。FC中心(50,15)、SFC中心(50,30)。筐体による挿入阻止は現物確認済み、電気的同時接続防止は未検証。次はFC方向比較と追加部品配置。短手方向の樹脂位置は脚列中央でユーザー確認済み。

2026-11-28。**工程2「兼用回路図への反映」は完了**。採用GPIOを反映し、接続検査・ERC・ユーザーによる目視レビューが合格。PCB未作成・製造不可。旧SFC専用C85は`../schematic/`に比較基準として保持する。

| ファイル | 用途 |
|---|---|
| [閲覧用SVG](preview/fc_sfc_dumper.svg) | A1の全体回路図。PNGは生成しない |
| [KiCad回路図](fc_sfc_dumper.kicad_sch) | 編集用の兼用回路図 |
| [KiCadプロジェクト](fc_sfc_dumper.kicad_pro) | 兼用版プロジェクト |
| [BOM](bom.csv) / [配線表](pinmap.csv) | 兼用版の部品・J1/J3接続・JP予約。GPIO採用表とは信号名を対応付ける |
| [ネットリスト](reports/netlist.xml) / [ERC](reports/erc.json) | 接続の出力とERC結果 |

J1=SFC、J3=FC、U1=Mega。J2_GROUPはモジュールソケットの購入区分として既存BOMで使用しているため、FCスロットはJ3とした。CPU/PPU共有先は既存SFCネット名を使用し、FC専用ネットには`FC_`を付ける。配線表にはFC信号名と実ネット名の両方を記載する。

反映内容：FC60接点、R8～13（10kΩ）、C4/C5（100nF）、C6（4.7µF）、TP18～27、JP2のD3→D7変更。R/Cは既存秋月THT品とフットプリントを再利用。JP1/2は開放穴、TPは部品不要のメッキ穴。全51要素、U1は64端子接続・22NC。

兼用版BOMはコミット`0ba25ef`で保存済み。次表は基板1枚あたりの使用数で、購入袋数や所持在庫を表すものではない。

| 部品 | SFC専用基準 | FC追加分 | 兼用版合計 |
|---|---:|---:|---:|
| 10kΩ抵抗（R1～13） | 7本 | 6本 | 13本 |
| 100nF（C1/C2/C4/C5） | 2個 | 2個 | 4個 |
| 4.7µF（C3/C6） | 1個 | 1個 | 2個 |
| FC60スロット（J3、手持ち品） | 0個 | 1個 | 1個 |
| TP用メッキ穴（購入不要） | 17点 | 10点 | 27点 |

JP1/JP2は購入BOMに含めない。物理切替スイッチやMSC用部品の追加もない。その他のMega・SFCスロット・ソケット・ヘッダー・支持金具等はBOMに記載済み。FCスロットは割当済み。兼用PCBは未作成。

操作方針：給電を外してカートリッジを一方だけ挿入し、USB接続後にPC側でFC／SFCを選択して読出し、PCへ保存する。物理切替スイッチ・機種自動判別・USB MSCは採用しない。電源投入直後は機種指定待ちとする。PCツール・ファームウェアは未実装。詳細は[接続仕様の操作手順](../../docs/fc_stage1_connections.md)を参照。

J3は実測値に基づく Dumper:FC60_Label_PosY を割当済み。PCB上の回転方向は未選定。樹脂本体の短手方向位置は脚列中央でユーザー確認済み。回路図の上下順は物理配置を示さない。カートリッジデータ端子は三状態出力として表現するが、物理的な同時挿入防止をERCで保証するものではない。初期ファームウェアは両データバス入力固定。

検査：ERC **0件（エラー・警告・除外を含む全重大度）**。独立した接続検査は、検証済みSFCネットリストと採用FC60表を基に、全ネットの端子集合・NC・開放JP・部品値・BOM・フットプリントを比較して合格。既存試験を含む8テストメソッドが合格し、旧JP2接続、CPU/PPUデータ短絡、電源接点欠落、/WRプル抵抗欠落、音声端子接続、JP閉鎖、未承認FCフットプリントの7異常を検出した。

2026-11-28、ユーザーが閲覧用SVGの目視レビューについて「問題ない」と回答し、合格を記録した。これはユーザーによる図面確認であり、アシスタントによる画面確認や実機検証の結果ではない。[検証記録](reports/validation_summary.json)にも確認者と範囲を保存。

次工程はラベル面両方向の比較と配置・干渉確認。兼用PCB・ファームウェア・PCツールは未作成。実機・給電経路・波形・機械干渉・同時挿入防止の検証と製造承認も未実施。

再生成・検査（生成コマンドはこのフォルダーの回路・CSV・ライブラリを上書きする）：

```sh
python3 scripts/create_fc_slot_footprint.py
python3 scripts/validate_fc_slot_footprint.py
python3 scripts/create_fc_sfc_schematic.py
kicad-cli sch export netlist --format kicadxml -o hardware/fc_sfc/reports/netlist.xml hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch erc --format json --severity-all --exit-code-violations -o hardware/fc_sfc/reports/erc.json hardware/fc_sfc/fc_sfc_dumper.kicad_sch
kicad-cli sch export svg -o hardware/fc_sfc/preview hardware/fc_sfc/fc_sfc_dumper.kicad_sch
python3 scripts/validate_fc_sfc_schematic.py
python3 -m unittest discover -s tests
```

この環境のCLI実体は`$HOME/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`。
