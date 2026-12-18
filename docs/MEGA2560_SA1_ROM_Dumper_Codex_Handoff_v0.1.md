# Mega2560 Pro単体によるSFC SA-1 ROM吸い出し — 調査・実験計画

- Version: 0.1
- 作成日: 2026-12-18
- プロジェクト: レトロゲームハック / FC・SFC・GB兼用ROMダンパー
- ステータス: 公開資料調査済み・実機未検証
- 対象: ATmega2560搭載の既存Mega2560 Proダンパー、所有済みの「ミニ四駆 シャイニングスコーピオン レッツ＆ゴー!!」
- 引き継ぎ先: Codex（既存リポジトリ、回路図、ネットリスト、実機にアクセスできる開発エージェント）

## 0. 結論・最優先の指示

**外部クロック生成ICとCIC用PICを省略する構成には、試す価値のある具体的根拠がある。**

1. OSCRの公開ソースの `setup_Snes()` は、SA-1初期認識時にマスタークロック4 MHz、CICクロック1 MHzを使用する。その後、通常周波数に変更する。[R1]
2. 16 MHz動作のATmega2560は、別々のハードウェアタイマーの比較一致トグル出力で4 MHzと1 MHzを生成できる。[R4]
3. OSCR開発者は、カートリッジ側CIC Data 1/2（スロット24/55番）の接続で専用snesCICを省略し、SA-1の認識に成功したと報告している。[R2]
4. ただし、この二つの手法を組み合わせ、**4 MHzのまま全ROMを正しく読み切れることは確認されていない**。現時点では実現可能性のある仮説であり、成功実績ではない。
5. 既存基板の回路・GPIO割付は本報告では未確認。下記のピン割付は候補に過ぎない。実機接続・書き込み前に確定すること。

まず、CIC用PICなし・Si5351なしで、4 MHz/1 MHzを維持した状態のシャイニングスコーピオンのROM読み出しを試験する。ROMのみを対象とし、セーブ領域への書き込みは一切行わない。

## 1. 要件

### 1.1 必須

- MCUは既存のMega2560 Pro（ATmega2560、5 V、16 MHzを想定。実物確認を優先）。
- Si5351、外部発振器、CIC用PIC、FPGA、追加ロジックICを常設しない。
- 既存PCB・ソケット・電源・USBシリアル構成を最大限活用する。
- PC側にUSBシリアルで生のROMを保存する。SDカードやLCDは追加しない。
- 自己所有カートリッジの計測・保存だけを行い、ROM本体やセーブデータを公開しない。
- 現行FC/SFC/GB通常カートリッジ読み出しを壊さない。
- SA-1のSRAM/BW-RAM/RTC対応、ゲームの実行、SPC7110対応は本フェーズの対象外。

### 1.2 「外付け回路なし」の定義

厳密には、追加配線もなしの構成と、IC等を追加せずジャンパー配線のみを認める構成は別物である。

| レベル | 条件 | 判定 |
|---|---|---|
| A | 既存PCBのみ、ファームウェア変更のみ | 最優先。ただし必要信号がすでに適切なピンへ接続されている場合に限る |
| B | 既存PCB＋単純な導線・ジャンパーのみ | 開発検証用。ユーザー承認のうえで採用し、Aとは区別して記録 |
| C | 新規IC、能動・受動部品を必要とする | 今回の目標外。必要性が判明したら別提案とする |

CICループバックには物理的な接続が必要である。2つのAVR入力端子をソフトウェア上で同時に読み取っても、電気的なループバックにはならない。単純なデータ転送でCIC通信を中継できるとも仮定しない。既存PCBに接続がなければレベルBの検討となる。

## 2. 先行研究と差分

### 2.1 OSCRの低速クロック初期化（最重要）

[R1] 旧公式リポジトリ `Cart_Reader/SNES.ino` の `setup_Snes()` を参照。調査時点のmasterでは、次の順序が確認できる。

| 段階 | EXT / MCLK (CLK0) | CPU / PHI2 (CLK1) | CIC (CLK2) |
|---|---:|---|---:|
| 初期認識 | 4 MHz | 1 MHzを設定するが出力停止 | 1 MHz |
| 初期認識後 | 約21.477272 MHzに設定変更 | 約3.579545 MHzに設定変更 | 約3.072 MHzに設定変更 |

初期化はCICクロックを先に開始してからEXTを開始し、約500 ms待機、ホスト側CICの制御信号を変化させ、さらに約500 ms待ってカートリッジ情報を取得する。周波数変更のコメントはSA-1 SRAM書き込みに関係するが、これだけで低速ROM全域読み出しが成功するとは言えない。

※ Si5351ライブラリの周波数引数は1/100 Hz単位。数値をHzとして読み違えないこと。
※ CPUクロックを再設定することと、実際に出力を有効にすることは別。現行コードと基板のクロック経路を確認する。
※ OSCRのホストPIC向け制御端子と直接カートリッジを結ぶ端子は異なるので、リセット手順は丸写ししない。

### 2.2 CICループバック

[R2]の2021-11-04のOSCR開発者コメントでは、スロット24番と55番を接続することで、カートリッジ内CICが自身と通信する構成でSA-1の認識が可能と報告されている。専用PICを省略する手法自体は既知であり、新規性としない。

PIC実装ランド6/7の接続はOSCR特定基板に限る説明である。本ダンパーはスロット番号の実配線を確認する。信号の方向と既存回路を確認せずに短絡しない。AVRの2つのプッシュプル出力で同一ネットを駆動しない。

### 2.3 歴史的な実験報告

- [R3] 2016年のArduino Megaダンパー実験では、通常に近いMCLK/CICクロック、REFRESH=L、CPUクロックなし、RESET解除で安定したSA-1アクセスが報告されている。
- [R6] 2023年のOSCR Issue #734では、タイトルごとの認識難易度の差や電源状態、クロックの開始タイミング、CIC回路の違いが検討されている。別実装の5,000回試験で失敗率1%未満が報告されたが、本構成とは異なる。
- [R6] OSCR開発者がAVRと外部クロックの非同期性に言及している。内蔵タイマー方式には同一発振源を用いる利点がある可能性があるが、実機SFCのバス位相は自動的には再現されない。
- [R7] OSCR公式WikiはSA-1の全ROM CRC32照合を推奨している。ヘッダ認識・内部チェックサムだけでは不十分。
- [R8] OSCR標準構成のSi5351とsnesCICの用途が説明されている。

本調査の検索範囲（GitHub、nesdev、技術資料）では、16 MHz ATmega2560単体＋CICループバックで、外部クロックなしにSA-1の全ROMハッシュ一致を確認した公開例は特定できなかった。網羅的な先行技術調査ではなく、世界初とは主張しない。

## 3. 既存ハードウェアの監査（直ちに実施）

Codexは対象リポジトリを調べ、次を表として `docs/sa1_pin_audit.md` に保存する。

- 基板rev、回路図/netlist、Mega2560 Pro実物のピン表示、電源経路、クロック源、F_CPU、USB-UARTチップを確認。
- SFCスロットが全62接点を利用可能か、特殊チップ用の端の接点まで実装されているか確認。
- 以下の各信号について、既存スロット端子 → PCBネット → AVRポート → Arduino番号 → 共有先（FC/GBなど）を照合。
- 既存ファームのDDRx/PORTx一括代入、タイマー、PWM、UART、ISR、アセンブリ、ライブラリを検索。
- タイマー出力の物理接続・空きピンが確認できない場合は実装を保留し、配線候補を提示。

### 3.1 SFC側の必須信号・候補信号

番号はSNESdev Wikiのカートリッジコネクタ定義 [R5]。コネクタメーカー独自の端子番号と同一とは限らない。

| スロット端子 | 信号 | 役割／注意 |
|---:|---|---|
| 1 | SYSTEM CLK（MCLK/EXT） | 4 MHz候補。CPUクロックと混同しない |
| 56 | CIC CLK | 1 MHz候補 |
| 24, 55 | CIC Data 1/2 | ループバック候補、AVRによる競合駆動禁止 |
| 25 | Key CIC reset | カートリッジ用リセット。26番とは別 |
| 26 | /RESET | 本体側リセット。方向・駆動方式を実物で確認 |
| 33 | REFRESH | Lを優先する |
| 57 | PHI2 | 初期は動的クロックなし。静的Lまたは安全な入力状態を検討 |
| 49 | /ROMSEL | ROM選択 |
| 23 | /RD | 読出し |
| 54 | /WR | 初回実験は常にH（書込禁止） |
| 18 | /IRQ | 入力として扱い、出力駆動しない |
| 6–17, 37–48 | A0–A23 | 読み出しアドレス。実物の順序を確認 |
| 19–22, 50–53 | D0–D7 | AVRは入力、プルアップなしを優先 |
| 27, 58 | +5 V | 既存電源経路で給電 |
| 5, 36 | GND | 共通GND |

### 3.2 クロック出力候補

| 用途 | AVR端子 | Arduino Mega番号 | タイマー | 備考 |
|---|---|---:|---|---|
| MCLK | PB5 / OC1A | D11 | Timer1 | 第一候補 |
| CIC CLK | PE3 / OC3A | D5 | Timer3 | 第一候補 |
| 代替 | PH3 / OC4A | D6 | Timer4 | OSCR標準割付では /ROMSEL と競合 |
| 代替 | PL3 / OC5A | D46 | Timer5 | OSCR標準割付ではバンクアドレスと競合 |

Arduino公式Megaの対応表 [R9] に基づく。Pro基板の実装や既存PCBの割付は未確認。Timer3の他チャンネル（PE4/PE5等）は通常GPIOとして使用可能だが、COM3B/COM3Cを無効にし、既存タイマー用途や割込との競合を確認。PORTレジスタの一括操作でクロック端子を上書きしないこと。

## 4. タイマー設計

CTCの比較一致トグル（COMnA0=1）を使う。通常のPWM APIやISR内のdigitalWriteは使用しない。ハードウェア出力なのでUSB転送等のCPU処理中も継続する。

```text
f_OCnA = F_CPU / (2 * N * (1 + OCRnA))
F_CPU = 16,000,000 Hz
N = 1
```

| 出力周波数 | OCRnA | 用途 |
|---:|---:|---|
| 8 MHz | 0 | AVRの通常タイマー出力での上限 |
| 4 MHz | 1 | MCLK初回 |
| 約2.667 MHz | 2 | 周波数探索候補 |
| 2 MHz | 3 | 探索候補 |
| 約1.333 MHz | 5 | 探索候補 |
| 1 MHz | 7 | CIC初回 |
| 0.5 MHz | 15 | 探索候補 |

3.072 MHz、21.477 MHzは16 MHzのこの方式で正確に生成できない。特に21.477 MHzを生成できるという前提を置いてはならない。CLKOヒューズの変更、MCUのオーバークロック、クロック多重化等は初回の範囲外。

### 4.1 AVRレジスタ最小試験コード（新規作成した参考断片）

以下は独立した波形試験のための骨格であり、既存ファームへ無条件に追加してはならない。ピンとタイマーの所有権が確認され、カートリッジを装着していない状態で先に試験すること。

```cpp
#include <avr/io.h>
#include <util/atomic.h>

#if F_CPU != 16000000UL
#error "This experimental profile assumes 16 MHz."
#endif

// Example only: OC1A/PB5 = MCLK, OC3A/PE3 = CIC CLK.
static void prepareClocks() {
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    TCCR1B = 0; TCCR3B = 0;            // timers stopped
    TCCR1A = 0; TCCR3A = 0;            // disconnect compare pins
    TIMSK1 = 0; TIMSK3 = 0;            // exclusive ownership required
    PORTB &= ~_BV(PB5);
    PORTE &= ~_BV(PE3);
    DDRB |= _BV(PB5);
    DDRE |= _BV(PE3);
    TCNT1 = 0; OCR1A = 1;              // 4 MHz
    TCNT3 = 0; OCR3A = 7;              // 1 MHz
    TCCR1A = _BV(COM1A0);
    TCCR3A = _BV(COM3A0);
    TCCR1B = _BV(WGM12);              // CTC, still stopped
    TCCR3B = _BV(WGM32);
  }
}
static void startCicClock() {
  TCCR3B = _BV(WGM32) | _BV(CS30);    // prescaler 1
}
static void startMasterClock() {
  TCCR1B = _BV(WGM12) | _BV(CS10);
}
static void stopClocks() {
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    TCCR1B = 0; TCCR3B = 0;
    TCCR1A = 0; TCCR3A = 0;
    PORTB &= ~_BV(PB5);
    PORTE &= ~_BV(PE3);
  }
}
```

CTCの開始位相、初回パルス幅、停止時の出力状態は実測する。周波数変更は停止中に行う。同期プリスケーラのリセットはTimer0などにも影響する可能性があるので、初回はGTCCR/TSM/PSRSYNCに触れない。既存ファームのタイマー状態・ピン状態を必要に応じて保存／復元し、通常モードへの復帰試験を行う。

## 5. 電気的安全・初期化

- カートリッジの抜き差し・配線変更はUSBを外し完全に無電源で行う。
- 電源投入前に短絡・コネクタ向き・5 V/GNDの対応を確認。電流制限された電源や既存保護回路を利用し、5 V系を過電圧にしない。
- クロックを他の出力端子や既存回路と競合させない。リセット系が両方向／他デバイス駆動なら直接プッシュプルでH駆動しない。
- カートリッジ無電源時にAVR信号から逆給電しない。電源OFF時はAVR信号も無電源または安全な高インピーダンスにする。
- 既存の電源・デカップリングが十分か確認する。追加部品禁止は異常を無視する理由にならない。
- ロジアナ用WeAct RP2350Bを使う際は5 V入力許容の実装条件・GND・サンプル速度を確認。許容不明なら直接接続しない。安全な計測器による波形観測を優先（計測器は完成品に含めない）。

### 5.1 推奨状態機械

```mermaid
flowchart TD
    A[既存基板とGPIO監査] --> B[空スロットで4MHz / 1MHz測定]
    B --> C[無電源でカート装着・必要な配線確認]
    C --> D[安全なバス状態・リセット設定]
    D --> E[CIC CLK開始]
    E --> F[MCLK開始]
    F --> G[待機・CICリセット解除]
    G --> H[ヘッダと複数バンク読取]
    H --> I{正しいデータか}
    I -- Yes --> J[全ROM読出し・ハッシュ照合]
    I -- No --> K[失敗ログ記録・安全停止]
    K --> L[条件を1つ変更して再試験]
    L --> D
    J --> M[反復試験・通常機能回帰試験]
```

初期状態では /WR=/RD=/ROMSEL=H、データバス入力、REFRESH=L、PHI2動的出力停止を優先。リセットをアサートした状態からCIC→MCLKを開始し、約500 ms後にリセット解除、さらに約500 ms待つ案を初回候補とする。

**重要:** OSCRがPG1で制御するのはホスト側snesCIC/PICのリセットである。直接接続時のスロット25番はカートリッジCIC自身のリセットであり、同じ極性・タイミングが保証されない。[R11]には25番を正論理リセット（立下り解除）とする報告があるが、対象個体の回路で確認する。26番の /RESET は別途扱い、必要ならL駆動／解放方式を検討する。正しい極性や駆動方式が確定しない場合は実機波形または回路調査で確定してから駆動する。

## 6. 対象カートリッジと読出しマッピング

| 項目 | 参考値 |
|---|---|
| タイトル | ミニ四駆 シャイニングスコーピオン レッツ＆ゴー!! |
| 型番 | SHVC-A4WJ-JPN |
| 発売日 | 1996-12-20 |
| 特殊チップ | SA-1、電池バックアップあり |
| ROM容量 | 32 Mbit = 4 MiB = 4,194,304 bytes |
| 内部タイトル | SHINING SCORPION（空白パディングあり） |
| BW-RAM | 256 Kbit = 32 KiB（参考DB値） |
| CRC32 | B17E95D4 |
| SHA-1 | B1F27592546E5D6029843CBE8CD6F09FC3752106 |
| SHA-256 | 2298D92ACDFECC7270A6C9A57A6DDC55D7FA841FE9C0E7C0D64E33682FFFA429 |

出典 [R10]。CRC32と容量は[R12]でも一致。実物のPCB・マスクROMリビジョンは未確認。ハッシュは参考DBの日本版の値であり、実物が別revisionの場合は別の正規データと照合すること。ROMダウンロードによる照合は不要。

### 6.1 SA-1 ROMマップ（初期値・既存コードを確認）

SA-1はSuper MMCを内蔵し、ホストCPUからの直接アクセスとROMの物理オフセットが一致するとは限らない。[R13–R15]
ヘッダのファイルオフセットは0x7FC0付近。バスアドレスでは00:FFC0付近になる。ヘッダ0x7FD5/0x7FD6のmap/typeはSA-1の典型例として0x23/0x34または0x23/0x35。

| ファイル範囲（物理ROMオフセット） | ホストCPU・ROMウィンドウ候補 |
|---|---|
| 0x000000–0x0FFFFF | 00–1F:8000–FFFF または C0–CF:0000–FFFF |
| 0x100000–0x1FFFFF | 20–3F:8000–FFFF または D0–DF:0000–FFFF |
| 0x200000–0x2FFFFF | 80–9F:8000–FFFF または E0–EF:0000–FFFF |
| 0x300000–0x3FFFFF | A0–BF:8000–FFFF または F0–FF:0000–FFFF |

まず読み出し専用の2種類のアクセス経路で、ヘッダおよび境界周辺のミラーを比較する。C0–FF連続64 KiB方式は初期MMC値が0,1,2,3の前提。16ビットAVRの整数オーバーフローに注意して、ファイルオフセットはuint32_tで管理する。

OSCRの `readROM_SNES()` のSA-1/LoROM判定およびバンク走査、`readBank_SNES()` のGPIO・待機実装を実際の使用commitで精査する。特殊チップを通常4 MiB LoROMとして単純に走査しない。マッピングレジスタ（00:2220–2223等）の書き込みは初回には不要と考える。どうしても必要な場合は今回の読出し専用方針の例外として別レビューし、セーブ領域に書かないことを確認する。

### 6.2 バス読み出し

最初は低速かつ確実なストローブ方式：選択解除、アドレス確定、/ROMSELアサート、/RDアサート、待機後にPINx読取、/RDと/ROMSEL解除。/WRはHを維持する。待機は既存ファームの固定NOPから独立させ、例えば1、2、5、10 µsで比較する（値は実験候補で仕様保証値ではない）。いつデータが安定するかロジアナで確認する。1回のROM読み出し中はクロックを止めない。

## 7. 段階的検証計画

| ID | 試験 | 条件／合格 |
|---|---|---|
| T0 | 既存ダンパー回帰ベースライン | 通常SFC ROM、既存FC/GB（利用可能なもの）の長さ・ハッシュと現在のcommitを記録 |
| T1 | タイマー単体 | 空スロット。MCLK 4 MHz、CIC 1 MHz、約50% duty、UART動作中も安定 |
| T2 | 配線検証 | 電源OFFで導通・CICネット・リセットの信号方向・ピン競合確認 |
| T3 | 初期化 | CIC→MCLK、PHI2停止、REFRESH=L。500 ms/500 ms候補でヘッダ取得 |
| T4 | 診断読み | 00:FFC0周辺を複数回、各1 MiB領域の境界周辺を読んで一致・非空・非鏡像を確認 |
| T5 | クロック維持で全ROM | 4 MHz/1 MHzのまま4 MiB読出し、CRC32/SHA-256一致 |
| T6 | 冷間反復 | 少なくとも3回、完全電源断からT5に成功。成功率の基礎評価 |
| T7 | 条件最適化 | 20回以上の冷間ヘッダ認識試験。成功回数/総試行数を記録 |
| T8 | 回帰 | SFC通常、FC、GBを再検証。SA-1以外ではクロック停止・安全状態へ復帰 |

T3/T4に成功しT5に失敗した場合は単なる認識成功と区別。全ROMのダンプ同士が一致しても、既知ハッシュとの一致なしには完全成功としない。

### 7.1 失敗時の探索順序

原則1条件のみ変更する。初回設定ではCIC 1 MHz、MCLK 4 MHz固定。

1. ピン番号・配線・クロック有無・VCC・GND・電源残留を再確認。
2. CICリセット信号とループバックの波形を確認。
3. バス読み出し待機時間とストローブ長を増やす。
4. クロック開始順・開始間隔、リセット解除待機を調整（CIC先行を基本、間隔0相当/1/10/100 ms等、無理のない範囲で）。
5. クロックの組を探索（4/1 → 8/1 → 8/2 → 2/0.5 MHz等）。各値は仕様保証ではない。まず数回ずつヘッダと離れたROMブロックを比較し、有望条件だけ全量試験する。
6. 全量不一致の場合は最初の相違バンク、0x00/0xFFの比率、周期的反復、パケット欠損を分析し、CIC認識問題・バスタイミング問題・マッピング問題・転送問題を切り分ける。
7. 完全電源断を必要とする実験は手動で行う。MCUリセットとカートリッジ電源断は同一ではない。残留電圧は計測可能なら記録する。無人で繰り返し抜き差しや電源操作を行わせない。

実験はまず最大10条件程度で打ち切り、観測結果を整理して次の実験を提案する。発熱、電圧異常、出力競合、セーブ破損の疑いがあれば即停止する。

## 8. PC側の検証

既存プロトコルを維持する。診断コマンドとバイナリ転送は分離し、余計なログ文字列をROMへ混入させない。ATmega2560のSRAMは8 KiBなので4 MiBを保持せず、256–512 byte程度のチャンクを逐次送る。ホスト側で受信長・順序・タイムアウトを検証する。

115200 baud、8N1なら4 MiBの純粋転送だけで約364秒（約6.1分）、1 Mbaudなら約42秒。実時間は既存プロトコル、MCU読出し速度、USB-UARTとPC側の能力で増える。高速化はハッシュ一致後に行う。

```python
# verify_sa1.py — 自分でダンプしたファイルの検査
import argparse
import hashlib
import zlib
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("rom", type=Path)
args = p.parse_args()
b = args.rom.read_bytes()
crc = f"{zlib.crc32(b) & 0xffffffff:08X}"
sha = hashlib.sha256(b).hexdigest().upper()
print("size:", len(b))
print("CRC32:", crc)
print("SHA256:", sha)
print("header:", b[0x7FC0:0x7FE0].hex(" "))
reference_match = (
    len(b) == 4194304
    and crc == "B17E95D4"
    and sha == "2298D92ACDFECC7270A6C9A57A6DDC55D7FA841FE9C0E7C0D64E33682FFFA429"
)
print("reference match:", reference_match)
raise SystemExit(0 if reference_match else 1)
```

対象はヘッダなしの生データ（.sfc）。512 byteのコピーヘッダや独自メタデータを付加しない。長さ不一致時に切り捨て・パディング・推測による補正をして合格扱いにしない。別revisionの可能性は切り分ける。

## 9. 実装と成果物

- 既存リポジトリを調査し、実際の構造に合わせて実験ブランチを作る（例: `experiment/sa1-avr-clocks`）。
- タイマーとピン所有権を専用モジュールに集約。SA-1実験機能は明示的なモードまたはビルドフラグ（例: `ENABLE_SA1_AVR_EXPERIMENT`）で有効化。
- 既存読み出し処理を再利用する。通常SFC/FC/GBの経路は変更を最小化。
- 実装と調整値を分離し、周波数、リセット待機、アドレス待機、読出しストローブ長を設定可能にする。
- シリアル診断コマンド例（既存仕様に合わせて設計）: SA1_STATUS、SA1_CLOCK_TEST（空スロット専用）、SA1_PROBE、SA1_READ_BLOCK、SA1_DUMP、SA1_STOP。
- ビルド結果、Git commit ID、実装差分、配線図、ファームバージョン、測定波形、試験結果を保存。外部実装の引用・流用時はGPL-3.0等のライセンスと帰属表示を確認。
- 自動化可能なのはビルド・書込み・既存セッションのシリアル操作・ログ・ハッシュ確認まで。配線変更、未確認のピン出力、機器の電源断・再接続は実機所有者確認のうえで行う。
- 成功後も、ROMバイナリやセーブをGitに追加しない。除外設定を行う。

ログ項目（CSV/JSONL推奨）:

```text
timestamp,git_commit,board_rev,cart_id,cart_pcb,clock_profile,
mclk_hz,cic_hz,clock_start_order,clock_gap_ms,reset_profile,
reset_wait_ms,read_wait_us,vcc_v,cold_boot,header_ok,rom_size,
crc32,sha256,first_bad_offset,elapsed_ms,result,notes
```

公開用に整理する場合、表現は「外部クロック生成IC・CIC用PICなしで実測成功（条件・タイトル・基板・試行数）」とし、追加導線の有無を明記。未検証タイトル・SRAM書き込み・SPC7110まで対応済みとしない。

## 10. Go / No-go判定

- **Go:** 4 MiB全域の正規ハッシュ一致、3回以上の独立電源投入から再現、通常機能の回帰合格。既存PCBと配線変更の条件を記録。
- **Partial:** ヘッダまたは一部ROMのみ正しい、既知ハッシュ未確認、冷間成功率が低い。研究成果として記録するが正式対応としない。
- **No-go:** 必須信号が未配線でジャンパーが許可されない、電気的安全を確保できない、低速条件では全域読み出しが成立しない等。原因と次の候補を提示し、無理に外付けなしに固執しない。

## 11. 参考資料（URLはCodexで再確認し、使用したcommitを固定）

| ID | 資料 | 参照箇所・用途 |
|---|---|---|
| R1 | [sanni/cartreader — SNES.ino](https://github.com/sanni/cartreader/blob/master/Cart_Reader/SNES.ino) | setup_Snes、4 MHz/1 MHz初期化、読出し、タイミング。調査時の表示行3278–3332付近 |
| R2 | [OSCR Discussion #284 — V4 Hardware](https://github.com/sanni/cartreader/discussions/284) | 2021-11-04のsanniコメント、CIC 24/55ブリッジ |
| R3 | [nesdev — Need help dumping SA1 Chip games, page 3](https://forums.nesdev.org/viewtopic.php?start=30&t=14096) | 2016-05-11、Tamanegi_taroとsanniの信号条件 |
| R4 | [Microchip ATmega2560公式ページ](https://www.microchip.com/en-us/product/ATMEGA2560) / [データシート](https://www.microchip.com/bin/mchp/product-ds.ATmega2560.pdf) | 8/16-bit Timer/CounterのCTC、OCnA、比較一致出力、電気仕様 |
| R5 | [SNESdev — Cartridge connector](https://snes.nesdev.org/wiki/Cartridge_connector) / [SA-1 Pinout](https://snes.nesdev.org/wiki/SA-1_Pinout) / [CIC Pinout](https://snes.nesdev.org/wiki/CIC_Pinout) | 物理端子番号と方向 |
| R6 | [OSCR Issue #734 — Issue dumping SA1 games](https://github.com/sanni/cartreader/issues/734) | SA-1認識の不安定性、電源、周波数、タイミング、反復試験 |
| R7 | [OSCR Wiki — Reading SNES SFC carts](https://github.com/sanni/cartreader/wiki/Reading-SNES-SFC-carts) | 電源とクロック、全ROM CRC照合。閲覧できない場合は[公開ミラー](https://github-wiki-see.page/m/sanni/cartreader/wiki/Reading-SNES-SFC-carts) |
| R8 | [OSCR Discussion #173 — Troubleshooting SA1 clock](https://github.com/sanni/cartreader/discussions/173) | Si5351、snesCIC、キャリブレーションの用途 |
| R9 | [Arduino Mega 2560 pin mapping](https://docs.arduino.cc/de/retired/hacking/hardware/PinMapping2560/) / [公式ピンアウトPDF](https://docs.arduino.cc/resources/pinouts/A000067-full-pinout.pdf) | OC1A/OC3A/OC4A/OC5Aの端子 |
| R10 | [superfamicom.org — Shining Scorpion](https://superfamicom.org/info/mini-shiku-shining-scorpion-ready-and-go) | 対象製品型番、容量、ROMマップ、ハッシュリファレンス |
| R11 | [nesdev — Minimum hookups for interfacing with SNES carts](https://forums.nesdev.org/viewtopic.php?p=182952) / [CIC reset polarity discussion](https://forums.nesdev.org/viewtopic.php?start=15&t=19395) | ホスト側CIC制御とカートリッジ側リセットの違い |
| R12 | [Retronian GameDB — Shining Scorpion](https://gamedb.retronian.com/games/sfc/mini-yonku-shining-scorpion-let-s-and-go.html) | 4,194,304 B、CRC32の照合用 |
| R13 | [Super Famicom Development Wiki — SA-1](https://wiki.superfamicom.org/sa-1) | SA-1、BW-RAM、ROMヘッダ |
| R14 | [SNES Development Manual Book 2](https://www.backoldgaming.com/data/medias/files/documents/book2.pdf#page=20) | Super MMC、ROMのバンクとミラー対応 |
| R15 | [SnesLab — SA-1/SAS](https://www.sneslab.net/wiki/SAS) | ROMマッピングレジスタ、既定ページ |
| R16 | [OSCR新公式組織](https://github.com/oscartreader) / [新ファーム](https://github.com/oscartreader/oscr-firmware) | 旧sanniリポジトリは2026-06にarchive。新ファームは実験的との記載あり。初回は既知の旧実装と既存コードを優先 |

## 12. Codexへの開始指示

> 現行のFC/SFC/GB兼用Mega2560 Proダンパーのリポジトリを調べ、本書のレベルA（配線変更なし）が成立するかを最初に判定してください。現行基板のネットリスト・回路図とファームウェアのピン割付を照合し、SFCスロット1/56番にハードウェアタイマー出力を割り当てられるか、24/55番がループバック可能か、25/26/33/57番が安全に制御できるかを報告してください。成立しない場合はレベルBの最小ジャンパー案を提示し、所有者の確認を待ってください。成立すれば、空スロットでのタイマー出力検証を実装し、続いてシャイニングスコーピオンの読出し専用の初期化・ヘッダ・複数バンク試験を段階的に実施してください。初回はMCLK 4 MHz、CIC 1 MHzでROM全域まで読み出す仮説を検証し、ハッシュ一致の成否を判定してください。既存機器機能、所有カートリッジのデータ、ハードウェアの安全性を優先し、無断の配線改造・セーブ書き込み・過電圧印加を行わないでください。

