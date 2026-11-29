# 現行フットプリント

> 更新（2026-11-29）：[FCスロット実測仕様・番号・検査](../../docs/fc_slot_physical.md)を反映し、J3のフットプリント作成・割当を完了。寸法回答保留は解除。以下の約80mm・参照外形・フットプリント未割当は更新前の記録。C100図は旧仮配置であり、次は両方向の配線距離比較と配置・干渉検査。短手方向の樹脂位置は脚列中央でユーザー確認済み。

[現行設計](../../docs/current_design.md)：C85・100×85mm・4層。回路図31要素すべてに割当済み。PCBのみの固定穴4要素を含め35要素です。割当完了と現物適合・製造承認は別です。

| 対象 | Dumperライブラリ名 | ピッチ・穴径／ランド径（mm） |
|---|---|---|
| U1 | MegaPro86_FHU | 2.54、通常80穴1.02／1.8、ICSP6穴1.016／1.8 |
| J1 | SFC62_Label_PosY | 2.5・群間7.5・列間5、0.762／1.524 |
| R1～R7 | R_MFS25_P7.62 | 7.62、0.8／1.8 |
| C1/C2 | C_Murata_RDER71H104 | 2.5、0.8／1.8 |
| C3 | C_Murata_RDEC71H475 | 5、0.8／1.8 |
| JP1/JP2 | OpenPads_P2.54 | 2.54、1.0／1.8、開放・BOM対象外 |
| TP1～17 | TP_Plated_D0.8 | 0.8／1.8、部品なし、占有径3 |
| H1～4 | MountingHole_M3_D3.2_Keepout8 | NPTH3.2、金具領域径8、4層銅箔禁止 |

`scripts/create_footprints.py`はライブラリ生成用です。現行PCBの配置・配線を再作成するものではありません。穴径等は設計採用値であり、すべてがメーカー指定値ではありません。R/Cはリード成形と実装適合を確認します。

U1は通常80穴に分割ソケットを実装し、ICSP6穴には実装しません。未使用端子も穴・ランドを保持します。53×37mmモジュール外形と55.5×40mm占有領域は参考基準。8.5mmソケット高さは嵌合後の間隔ではありません。

J1のラベル面は+Y・Mega側。[番号と向き](../../docs/slot_orientation_review.md)。TYPE-Cと金具の現物適合は[台帳](../../docs/board_verification.md)を参照。

SVGを標準とし、PNGは指示時のみ生成します。[元ライブラリ帰属](../reference/ALARM_SIREN_ATTRIBUTION.md)、[OSCRライセンス](../reference/OSCR_HARDWARE_LICENSE.md)、[整理前の仕様・出典詳細](../../docs/history/hardware/footprints/README.md)。
