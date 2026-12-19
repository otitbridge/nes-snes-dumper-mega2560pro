# CheapDumperJPと発注済みC100の比較

初回照合：2026-11-30。議論の整理：2026-12-12。ユーザー提示のプロジェクトを発注後の参考資料として追加した。**C100のPCB・製造ZIP・採用GPIO・抵抗は変更しない。** 今回は静的な回路・コード照合であり、CheapDumperJPの実機試験やビルドは行っていない。

## 参照版と確認範囲

- [紹介記事](https://yamanekovillage.com/articles/dumper/)（記事表示：2026-02-10公開、2026-02-24更新）。材料表の抵抗は220Ω×1。著者はFC/SFC/GBの読出し実例を挙げるが、全ソフト・全マッパーの保証ではない。
- 固定コミット：`df74b2cf9c0d6646756988ffc171455afc442d1c`（2026-02-09、INIT）。以降のリンクはこの版に固定。
- [PCB](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/hardware/main.kicad_pcb)、[FC回路](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/hardware/cart/fc.kicad_sch)、[SFC回路](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/hardware/cart/sfc.kicad_sch)、[コア回路](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/hardware/core.kicad_sch)。
- [FCファームウェア NES.hpp](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/software/DEVICE/src/oscr/NES.hpp)、[SFCファームウェア SNES.hpp](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/software/DEVICE/src/oscr/SNES.hpp)、[main.cpp](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/software/DEVICE/src/main.cpp)、[IOShim.cpp](https://github.com/PepperCat-YamanekoVillage/CheapDumperJP/blob/df74b2cf9c0d6646756988ffc171455afc442d1c/software/DEVICE/src/IOShim.cpp)。

PCBのパッドネットをpcbnewで抽出し、KiCad 10.0.6で出力した回路図ネットリストとFC1全60端子・SNES1全62端子・R1両端を照合、一致した。[端子ごとの比較表](cheapdumperjp_pin_comparison.md)

CheapDumperJPはsanni/cartreader由来、改変者PepperCat。ハードウェアは同プロジェクトhardware/README.mdのCC BY 4.0表記、ソフトウェアはGPLv3を参照する。ここに保存するのは比較・分析資料であり、ファームウェア本体を取り込んだものではない。流用時はライセンス・依存物・対応範囲を別途確認する。

## 外付け抵抗が少ない理由

公開キャリアPCBにある抵抗は **R1=220Ωの1本だけ**。接続はVCC→LED D1→R1→Mega D38で、LED用の電流制限抵抗。Megaモジュール・Si5351等の内部部品数はこの集計に含めない。FC/SFCの制御線に外付けプルアップ／プルダウン抵抗は見つからない。

動作時の電位は次の方法で設定している。

| 根拠 | 実際の動作 |
|---|---|
| NES.hpp:625～650 `setup_NES()` | PF0/1/2/4/5/7を出力にし、PORTFを全ビットHighにする。M2、/ROMSEL、/WR、PPU /A13、/RD、CPU R/WをGPIOで駆動 |
| 同じ初期化のPF3/PF6 | 入力＋PORTビットHighなので、CIRAM /CEと/IRQには内蔵プルアップを使う |
| 同じ初期化のPC2、PK0～7 | CIRAM A10と共通データバスを入力＋内蔵プルアップにする |
| NES.hpp:973～1017 | 共通アドレスをPORTL/PORTAへ出力し、PRG/CHRの選択を制御線で切り替え、両方の読出しをPINKで受ける |
| SNES.hpp:591以降 `setup_Snes()` | アドレス・制御線を出力に設定。RESETと/WRをHigh、/CSと/RDをLowに設定する |
| SNES.hpp:627～641 | IRQ、EXPAND、データバスの内蔵プルアップを有効にする行はコメントアウト。SFCの全入力を内蔵抵抗で保持しているわけではない |

**「抵抗13本をすべて内蔵抵抗で代用した」とは言えない。** 外付け抵抗を設けず、出力による能動駆動と、一部の入力の内蔵プルアップを利用する設計である。

一方、C100のR1～R13はすべて10kΩで、LED用でも直列終端抵抗でもない。役割は次のとおり。

- R1/R2/R3：SFC /RD、/CS、/WRをHighへ。R4：SFC /RESETをLowへ。
- R5：CIC RESETをHighへ。R6/R7：CIC CLK、CPU CLKをLowへ。
- R8/R9/R10/R11：FC /ROMSEL、CPU R/W、PPU /RD、PPU /WRをHighへ。
- R12：FC M2をLowへ。R13：FC /IRQをHighへ。

C100ではMCUが入力・高インピーダンスの期間にもこれらの基準電位を与える。/WR・REFRESHの開放点や未駆動クロックを持つ初期設計とも整合する。GPIOを出力にした後の能動駆動を抵抗で上書きするものではなく、電源未供給時の保護を保証するものでもない。

CheapDumperJPの`main.cpp:175`の`setup()`はシリアル初期化のみで、機種別初期化はPCの開始コマンドから呼ばれる。内蔵プルアップはその設定後に働くため、起動直後・リセット中までC100の外付け抵抗と同じ状態を保証するものではない。初期化前の挙動やカートリッジ側の回路を含む実測は未実施。今回の比較を根拠にC100の抵抗を省略しない。

## FC：CPU/PPUバス共有とGPIOの違い

| 信号（ビット昇順） | CheapDumperJP | 発注済みC100 |
|---|---|---|
| CPU A0～7 | PL0～7：D49→D42 | PF0～7：A0～A7 |
| CPU A8～14 | PA0～6：D22～D28 | PK0～6：A8～A14 |
| PPU A0～7 | CPU A0～7と物理共通 | PL0～7：D49→D42 |
| PPU A8～13 | CPU A8～13と物理共通 | PB0～5：D53/D52/D51/D50/D10/D11 |
| CPU D0～7 | PK0～7：A8～A15 | PC0～7：D37→D30 |
| PPU D0～7 | CPU D0～7と物理共通 | PA0～7：D22～D29 |
| M2 | PF0：A0 | PE3：D5 |
| /ROMSEL | PF1：A1 | PE4：D2 |
| CPU R/W | PF7：A7 | PE5：D3 |
| PPU /RD | PF5：A5 | PG0：D41 |
| PPU /WR | PF2：A2 | PG1：D40 |
| PPU /A13 | PF4：A4 | PB6：D12 |
| /IRQ | PF6：A6 | PD3：D18 |
| CIRAM A10 | PC2：D35 | PD2：D19 |
| CIRAM /CE | PF3：A3 | PD7：D38 |

CheapDumperJPのFCスロットは32本の固有GPIO（15アドレス＋8データ＋9制御/監視）。C100は54本。差の22本はPPU独立アドレス14本＋PPU独立データ8本に相当する。CPU A15は専用端子として接続せず/ROMSEL生成に反映するため、この15本に含めない。

共有方式は、CPU/PPUを順番にアクセスし、読出し対象でない側がデータバスを駆動しないよう制御することでGPIOを節約する。NES.hppのPRG/CHR関数はこの前提で書かれている。全マッパーへの適合や両側同時操作を保証するものではない。C100は両バスを独立させる承認済みC案であり、CPU/PPUのアドレスやデータ方向を独立に制御できる。

CheapDumperJPの制御はPFに集約される。C100もM2・/ROMSEL・CPU R/WをPEに集約しているが、PPU側は別ポート。バス共有は抵抗削減の直接の理由ではなく、GPIO数とファームウェアの前提の違いである。

### 共用方式と独立方式の利点・制約

以下は確認した接続構成からの設計上の比較。速度・互換性・信号品質の実測比較ではない。

| 観点 | CheapDumperJP：共用 | C100：独立 |
|---|---|---|
| GPIOと配線 | 32GPIO。ネット数を減らせるが、CPU/PPU端子間の接続が必要 | 54GPIO。配線数・配線領域が増える |
| アドレス | 片側のアドレス変更が他方にも現れる | CPU/PPUを別々のアドレスに保てる |
| データ方向 | 共通データバス全体で切り替える | CPU/PPUを別々に入力・出力へ設定できる |
| バス衝突 | CPU/PPU側が同時に出力しないよう制御が必要 | CPU/PPU間のデータ衝突を配線構造で分離できる。Megaとカートリッジ間の衝突対策は依然必要 |
| ファームウェア | 共通のアドレス・データ処理を使える。相手側への影響を考慮する | CPU用・PPU用の低レベル処理が必要。片側固定・他方操作を表現しやすい |
| デバッグ・将来拡張 | 両バスが結び付いている前提で調査する | 片側ずつ刺激して調査しやすい |
| 性能・対応範囲 | 選択制御と対象マッパーに依存 | 独立にしただけで高速化・全マッパー対応が得られるわけではない |

例えばPPUアドレスを固定したままCPU側へマッパー設定を書き込む操作は、独立方式なら直接表現できる。共用方式ではCPUアドレスの変更がPPU側にも伝わるため、対象回路への影響を考慮する。初期対象ドンキーコングJr.の通常読出しでは独立バスは必須条件ではないが、C100では将来の制御・調査の自由度を維持する。

### 機種間のGPIO共用との区別

CheapDumperJPはFC内部のCPU/PPU共用に加え、FC・SFC・GB・MDなどのスロット間でも同じGPIOを共用する。「FCで空いた端子を他機種へ専用に割り当てた」だけの構成ではない。例えばMega A0はFCのM2、SFC/GBのA0、MDのA1へ接続され、選択した機種に合わせてファームウェアが役割を設定する。C100もFC/SFC間ではGPIOを共用するが、FC内部のCPU/PPUは独立している。

## SFC：基本バスはほぼ同じ、拡張信号は異なる

| 信号 | CheapDumperJP | 発注済みC100 |
|---|---|---|
| A0～7 | PF0～7：A0～A7 | 同じ |
| A8～15 | PK0～7：A8～A15 | 同じ |
| A16～23 | PL0～7：D49→D42 | 同じ |
| D0～7 | PC0～7：D37→D30 | 同じ |
| /CS、/RD、/RESET | D6/PH3、D9/PH6、D17/PH0 | 同じ |
| /WR | D8/PH5へ直接接続 | D8/PH5をJP1で予約、初期は開放＋10kΩプルアップ |
| REFRESH | D3/PE5へ直接接続 | D7/PH4をJP2で予約、初期は開放 |
| /IRQ | D7/PH4 | NC |
| PA0～7 | PA0～7：D22～D29 | NC |
| /PARD、/PAWR | D15/PJ0、D14/PJ1 | NC |
| /WRAM、EXPAND | D2/PE4、D4/PG5 | NC |
| MASTER/CPU/CICクロック | CLK0/CLK1/CLK2をSi5351用ヘッダーへ | TPへ引出し、CPU/CICは10kΩプルダウン |

C100の初期SFC通常読出しで使う35GPIO（アドレス24＋データ8＋制御3）はCheapDumperJPと同じ。SFC用コードは基本バス部分を参考にしやすい。ただし、追加のDDRA/DDRE/DDRJ設定やD3/D7の役割、/WR開放、クロック周辺は一致せず、`setup_Snes()`をそのまま実行しない。

注意点：公開回路図とPCBではSNES1のCIC DATA 0/1端子（24/55）が同一ネット`CIC DATA 0`に接続され、CIC RESETネットにはSNES1-25のみが存在する。PG0/PG1はこれらへ接続されていない。一方、ソフトウェアにはOSCR由来のPG0/PG1のCIC操作が残る。コード中に操作があるだけで、公開基板がその機能を実装しているとは扱えない。

## クロックジェネレーター（Si5351）

公開基板のSi5351用ヘッダーはSFCのクロック入力へ接続する。MegaがI²Cで設定し、クロックジェネレーターが連続クロックを生成する構成。Mega本体の動作クロックを変更するものではない。

| 出力 | SFC接続先 | SNES.hpp:688～693の設定値 |
|---|---|---|
| CLK0 | MASTER_CLK、接点1 | 21.477272MHz |
| CLK1 | CPU_CLK、接点57 | 3.579545MHz |
| CLK2 | CIC_CLK、接点56 | 3.072MHz |

初期化時はCLK0=4MHz、CLK1/2=1MHzを設定し、CLK1は無効、CLK2とCLK0を有効にする（SNES.hpp:653～693）。コメントはSA-1の初期化を目的としている。後で上表の周波数へ切り替え、CPUクロック出力は対象処理で有効・無効を制御する。ライブラリの`set_freq()`の単位は0.01Hzであるため、コードの整数値をHzとして読まない。[Etherkit Si5351Arduinoの説明](https://github.com/etherkit/Si5351Arduino#example)（可変の上流資料。今回ファームウェアの依存版は固定していない）

通常の非同期ROMはアドレスと読出し制御を与え、データ安定後に読む。一方、クロックを要するカートリッジ内の特殊回路を動作させる場合は、クロック供給と機種別の初期化・アクセス手順が必要になる。Si5351の追加だけで特殊チップ全般への対応が成立するわけではなく、前節のCIC接続とコードの差も考慮する。

C100はSi5351を実装せず、初期対象のスーパーマリオワールドの通常ROM読出しには追加を要求しない。将来はクロック用TPとユニバーサル領域を使った拡張を検討できるが、モジュールの電源・I²C・出力信号の電圧適合、配線、ファームウェアを別途設計する。FCのM2はCheapDumperJPでもMega GPIOで制御しており、このSi5351とは別系統。

## 昇圧DC/DCコンバータ（CKCS BS01）

公開基板の電源接続は **Megaの+5V → BS01 → カートリッジ用VCC**。クロック生成やGPIOのレベル変換ではない。IOShim.cpp:277の`setVoltage()`は成功値を返すだけで、実際の電圧切替は行っていない。

電圧が低下したUSB給電からカートリッジ用5Vを補う意図と解釈できるが、これは接続からの推定。BS01の精度、リップル、最大負荷、入力が設定出力以上の場合の挙動を今回測定・確定したものではない。昇圧しても入力側の供給可能電力は増えず、変換損失と入力電流を考慮する必要がある。

紹介記事には、指定ジャンパ抵抗を外さないとカートリッジへ12Vがかかるとの注意がある。記事の対象モジュールについての説明として記録し、同名製品すべての設定を保証するものとは扱わない。使用する場合は、対象個体の出力設定とカートリッジ接続前の電圧確認が必要。

C100はUSB-A→CからMegaの5V端子を経由して給電し、昇圧回路は採用していない。組立後にカートリッジ側の負荷時電圧を測定し、不足があればケーブル・接触抵抗・給電経路を調査する。昇圧回路の追加要否は測定結果に基づいて判断する。

## ファームウェア移植と今後の扱い

今回の開発へ参考にする範囲は、PCとのコマンド/転送方式、ROMヘッダー処理、マッパー処理の考え方。FC低レベルI/Oはポート置換だけでは不足し、CPU/PPU別のアドレス設定・データ方向・読出し関数へ対応させる必要がある。SFCも基本バス共通部分と拡張周辺を分けて検討する。

結論として、外付け抵抗の少なさだけを理由に発注済み基板を変更する根拠はない。C100の抵抗と独立バスを維持し、この比較を今後のファームウェア設計へ引き継ぐ。追加のハードウェア変更・部品削減・コード流用は未採用。
