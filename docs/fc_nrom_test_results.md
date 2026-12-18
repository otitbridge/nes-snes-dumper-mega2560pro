# C100 FC NROM-128 実機試験結果

FCスロット（J3）でドンキーコングJr.とベースボールを1本ずつ検証した。[FC診断スケッチ](../firmware/fc_nrom_test/fc_nrom_test.ino)を使用し、250,000 bpsで4 KiBずつ転送した。PC側で各ブロックの番号・長さ・CRC-16/XMODEMを照合した。

各作品でCPU $8000～$BFFFとPPU $0000～$1FFFを独立に2回読み出した。両回ともCPU $C000～$FFFFを別に読み、PRGの16 KiBミラーと一致することを確認した。

| 作品 | PRG・CHRの2回比較 | PRGのミラー | リセットベクタ | 再試行 |
|---|---|---|---|---:|
| ドンキーコングJr. | 全バイト一致 | 一致 | 0xC66E | 0 |
| ベースボール | 全バイト一致 | 一致 | 0xC3C5 | 0 |

| 作品 | データ | バイト数 | SHA-256 |
|---|---|---:|---|
| ドンキーコングJr. | PRG | 16,384 | `44ec688be459cc88c25d103e8db2dc3edbdd9ae46b448eb3642d3c5899f3f85b` |
| ドンキーコングJr. | CHR | 8,192 | `7764f9828e56e11d2f8c3d5e57ddc844a6f3f807421acb0fa0506e9fafe88281` |
| ドンキーコングJr. | PRG＋CHR | 24,576 | `950ebe68e7f74219b9e5e104200b03165d59c24264f02e32c12be967fd311ac2` |
| ベースボール | PRG | 16,384 | `57fbe34a399835cf052a2fdaeafcf000bf44666ae4d3e1facf9d22eb7912cede` |
| ベースボール | CHR | 8,192 | `4ca3b4d9de373f2428b354d7f60a9ce0dfcdb56a9c3c563ea448aafb66b645ad` |
| ベースボール | PRG＋CHR | 24,576 | `a0fe077a6f0babf27b691e42db79cb4fc580a2f358f679b996fb17c2b0a68f59` |

PRG＋CHRはiNESヘッダなしの生データ。既知版のハッシュとの比較は未実施。

## テニス

同じFC診断スケッチで独立に2回読み出した。各回でPRGは16,384バイト、CHRは8,192バイト。全バイトがそれぞれ一致し、PRGミラーも両回で一致。リセットベクタは `0xC000`。4 KiBごとのブロック番号・長さ・CRC-16/XMODEMの検査を通過し、再試行は0件。

| データ | バイト数 | SHA-256 |
|---|---:|---|
| PRG | 16,384 | `d503cf78e6684954f1eb07ee159865e779b16a783187a43fa4786b114ef841fb` |
| CHR | 8,192 | `35315802207127ed317af604f2c80c5681807c8e5e7695916f017389b34f62f8` |
| PRG＋CHR | 24,576 | `8da7129bba8c61a5ba1cd7ce02932ea4cefbb12db75c517c14d96819fc57f299` |

PRG・CHR・結合データのCRC32はそれぞれ `8B2E3E81`、`3A34C45B`、`D4D9E21A` で、日本版HVC-TEの公開基板記録と一致した。[NesCartDBの実基板記録](https://nescartdb.com/profile/view/2218/tennis)

ローカル保存先は生データが `output/tennis/tennis-prg-chr.bin`、Delta取り込み用が `output/tennis/tennis.nes`。iNESヘッダはマッパー0、PRG 16 KiB、CHR 8 KiB、水平ミラーリングとした。変換後は24,592バイトで、ヘッダ以降は元データと全バイト一致。Deltaでの実起動は未確認。
