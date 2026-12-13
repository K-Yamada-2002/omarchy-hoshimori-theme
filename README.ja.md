# Hoshimori ― 星守

[![Install Theme](media/install.svg)](#テーマを導入する) [![Enable Dynamic Wallpaper](media/enable.svg)](#動的壁紙を追加する) [![Watch Timelapse](media/watch.svg)](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/hoshimori-24h.mp4)

[English](README.md)

動的壁紙エンジンは Kasane（重ね）です。

星守宮で過ごす巫女型アンドロイドと黒猫の一日。空は観測地点と時刻に合わせて変わります。バーや端末は夜の濃紺、枠には鳥居の朱赤と石灯籠の深紅を使います。

![星守宮](preview.png)

## テーマを導入する

[Kasane 同梱版](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/omarchy-hoshimori-theme.tar.gz) を展開し、フォルダー内で `bash install.sh` を実行します。設定を保存したら `omarchy theme set Hoshimori` でテーマを選択します。静的テーマだけを使う場合は `bash install.sh --static` で導入できます。

## 動的壁紙を追加する

マーケットプレイス版や Kasane 1.0 を導入済みの場合は、[Kasane 同梱版](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/omarchy-hoshimori-theme.tar.gz) の展開先で次のコマンドを実行します。既存のテーマはそのまま残ります。

```bash
bash install.sh --engine-only
```

矢印キーで項目を選び、Enter で変更します。**Apply settings** で保存し、**Cancel** で変更を破棄します。`gum` がない場合や `--no-setup` を付けた場合は設定画面を省略し、既存値または東京の初期値を使います。

| コマンド | 機能 |
| --- | --- |
| `kasane setup` | 地点、景色、空の自動更新、時計、天候、システム連動を設定 |
| `kasane status` | 太陽と月の位置、月の輝面比を表示 |
| `kasane preview` | オフラインで描画して画像ビューアーで開く |
| `kasane refresh` | 使用中の動的壁紙を即時更新 |
| `kasane update --check` | GitHub の最新版を確認 |
| `kasane update` | GitHub が示す SHA-256 と照合し、Kasane だけを更新 |
| `kasane uninstall` | 確認後にエンジン、コマンド、サービス、フックを削除。テーマ、設定、画像キャッシュは保持 |

コマンドの場所は `~/.local/bin/kasane` です。静的背景で時計を使うには **Dynamic sky** だけオフにします。ファイルで `dynamic` を直接変更した場合はテーマを選び直してください。

## 境内版「星守宮」

[夜の境内](previews/courtyard/night.jpg) ・ [実機デスクトップ](previews/courtyard/desktop/night.jpg) ・ [扁額と社紋](previews/courtyard/detail.png) ・ [朱赤と深紅の灯り](previews/courtyard/inlays.png) ・ [月のない時間](previews/courtyard/midnight.jpg) ・ [朝昼夕夜の比較](previews/courtyard/all.jpg)

星守宮が既定です。境内版では、手前の鳥居から星守宮を望みます。格子戸の奥の灯りが、雨上がりの参道をほのかに照らします。実際の天体の計算には湖上版と同じ観測地点・時刻を使います。建物や右上から張り出す枝葉の後ろに回った天体は、その部分だけ隠れます。

[四季](previews/courtyard/calendar/seasons.jpg) ・ [天候と深夜](previews/courtyard/calendar/weather.jpg) ・ [年中行事](previews/courtyard/calendar/events.jpg) ・ [回廊の縁台](previews/courtyard/bench.png) ・ [黒猫](previews/courtyard/cat.png)

日付と太陽高度で仕草が変わります。朝はお辞儀や掃き掃除、昼は花びら拾いや猫との休憩、夕暮れは提灯の点検、夜は星の観測。正座は右手の屋根下の縁台に敷いた座布団の上だけです。深夜1〜3時台は原則、黒猫だけが残ります。季節は月単位で、南半球では半年ずらします。元日・七夕・大晦日は端末の日付、十五夜は[国立天文台の解説](https://eco.mtk.nao.ac.jp/koyomi/wiki/C3E6BDA9A4CECCBEB7EEA4C8A4CF.html)に沿い、秋分を含む陰暦月の15日を日本時間で計算します。[ペルセウス座流星群](https://science.nasa.gov/solar-system/meteors-meteorites/meteor-showers/)と[ふたご座流星群](https://science.nasa.gov/solar-system/meteors-meteorites/geminids/)をイメージして8月・12月11〜15日の暗い空に時々流星を描きます。軌道や極大の正確な予報は行いません。

このフォルダーで次のコマンドを実行すると壁紙を切り替えずにプレビューできます。

```bash
python3 -B sky/kasane.py preview --scene courtyard --output /tmp/hoshimori.jpg
```

## 設定と湖上版

`~/.config/kasane/location.toml` の設定例です。未指定の項目は次の値になります。既存の項目は重複させずに編集します。

```toml
scene = "courtyard"
weather = "seasonal"
system_effects = true
clock = true
dynamic = true
```

- `clock = true` で各モニターのデスクトップ右下に時刻と日付を表示します。非表示は `clock = false` です。設定の変更は次の更新時（最長約2分）に反映されます。すぐ反映するには `systemctl --user start kasane.service` を実行します。時計は壁紙とは独立して毎分更新されます。
- 通常の壁紙更新は1.4秒、巫女や猫の配置変更は2.4秒、天候の変更は4秒かけて切り替えます。人物が移動するときは、一度誰もいない風景に戻してから次の姿を表示します。時計とフェードには Quickshell（`qs`）を使います。`kasane-layer.service` はタイマーの停止やテーマ変更で終了します。
- `scene = "lake"` で[湖上版](previews/kasane.jpg)になります。天体計算は共通です。
- `seasonal` はオフラインの季節演出です。冬の雪は演出です。固定指定は `clear`、`cloud`、`fog`、`rain`、`snow`。プレビューは常にオフラインで、例として `--weather rain` を指定できます。
- `weather = "auto"` を選んだ場合のみ、境内版の更新時に緯度・経度を小数第2位まで丸めて [Open-Meteo](https://open-meteo.com/en/docs) に送ります。接続元IPも相手に伝わります。[利用条件とプライバシー](https://open-meteo.com/en/terms)を確認してください。個人・非商用向けの無料APIで、天気コードを30分キャッシュします。取得失敗時は季節演出に戻ります。気象データ提供は [Open-Meteo](https://open-meteo.com/)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）です。
- `system_effects` はPCの状態を端末内で読みます。高負荷と充電で鳥居の赤、残量20%以下で灯籠、全ネットワーク機器のリンク断で遠景の電飾、夜間のアイドルで全体の明るさが変化します。充電中の明暗は2分ごとの変化です。機器やセッションが通知しない状態には反応しません。`false` で停止します。

背景4枚は同梱済みです。[courtyard.py](courtyard.py) から再描画する場合のみ Noto Serif CJK Bold が必要です。神社名は架空の設定です。[建築の参考資料と創作上のアレンジ](ART.ja.md)も参照できます。

## 観測地点を変える

`~/.config/kasane/location.toml` の次の2行を編集してください。初期値は東京の例です。北緯・東経は正、南緯・西経は負の十進度です。

```toml
latitude = 35.6544
longitude = 139.7447
```

保存すると2分以内に反映します。すぐ更新する場合は `systemctl --user start kasane.service` を実行できます。位置情報を自動取得しません。既定では外部送信しません。地点を移動したときは設定を変更してください。時刻は端末の時計から取得します。

## テーマを切り替える

- `omarchy theme set Hoshimori` で Kasane 導入済みなら自動更新を開始します。ログイン後も、選択中なら更新を再開します。
- `omarchy theme set "Tokyo Night"` で以前のテーマに戻ります。別テーマに替えると更新は停止します。
- Hoshimori のまま壁紙を固定する場合は `systemctl --user stop kasane.timer` を実行してから壁紙を選びます。再開は `systemctl --user start kasane.timer` です。タイマー作動中に手動で選んだ壁紙は次の更新で置き換わります。
- ブラウザや起動画面の色だけが変わらない場合は、通常の Omarchy セッションの端末で `omarchy theme set browser` と `omarchy theme set splash` を実行します。これらの配色にはシステムへの書き込み権限が必要です。

## 描画の仕組み

朝・昼・夕・夜の4枚を、太陽高度と昇降方向に応じて合成します。太陽と月の方位・高度、月の輝面比、明るい側の向き、恒星の位置を計算し、地平線よりも上にある天体を重ねます。夜に月が沈んでいるときは星と星座線だけになります。星座線は見やすさのため星表に付属する図形のうち優先度の高い2段階を表示します。

画面は北半球で南向き、南半球で北向きの広角です。天頂付近を縦に圧縮し、太陽と月は見やすく拡大しています。画角の外や鳥居に隠れる天体があります。月面模様は正面を固定しています。天候にかかわらず薄い霞を残しています。

## 再インストールと確認
 
通常版のみなら `bash install.sh --static`、Hoshimori を導入済みでエンジンだけ足す場合は、ソース一式を展開して `bash install.sh --engine-only` を実行します。以下は両方を一緒に入れる手順です。

Omarchy 4.6.1、1920×1080、システムの Python 3.14 と Pillow 13 で確認しました。実行には Python 3.12 以上と Pillow 10.4 以上を使います。Omarchy 付属の Quickshell が必要です。Omarchy のセッションでこのフォルダーから実行します。

```bash
bash install.sh
omarchy theme set Hoshimori
```

インストール先は `~/.config/omarchy/themes/hoshimori/` と `~/.local/share/kasane/` です。個人用の地点設定は再インストールしても保持します。Omarchy の `theme-set` と `post-boot` に `50-kasane` フックを追加します。ユーザー用の `kasane.timer` が `kasane.service` を呼び出し、`~/.local/state/kasane/` の2枚の JPEG を交互に更新します。テーマ自体の再適用は行いません。

次のコマンドで、壁紙を変えずに位置計算と描画を確認できます。プレビュー時刻のタイムゾーンを省くと端末のローカル時刻になります。

```bash
python3 -B sky/kasane.py status
python3 -B sky/kasane.py preview --at 2026-12-24T20:00+09:00 --output /tmp/kasane-night.jpg
/usr/bin/python3 -B -m unittest discover -v -s tests
omarchy agent look theme ~/.config/omarchy/themes/hoshimori
systemctl --user list-timers kasane.timer
journalctl --user -u kasane.service -n 10
```

## 制作とデータ

- [コードによる風景の描画と調整方法](ART.ja.md)。背景4枚は Python と Pillow で描画します。
- 天体計算は Don Cross の [Astronomy Engine 2.1.19](https://pypi.org/project/astronomy-engine/2.1.19/) を使用。[MIT ライセンス](sky/astronomy/LICENSE)。
- 5,044個の恒星と星座線は Olaf Frohn の [D3-Celestial](https://github.com/ofrohn/d3-celestial#data) に収録された XHIP 星表（Anderson & Francis, 2012）と IAU に基づく星座線データを使用。[BSD ライセンス](sky/data/D3-Celestial-LICENSE)。
- 月面は [NASA Scientific Visualization Studio の CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/) の LROC カラーマップを使用。NASA/GSFC, Arizona State University, Ernie Wright。

## ライセンス

独自コードと設定は MIT、独自の壁紙・視覚素材・動画は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) です。クレジットは「Hoshimori by Hoshimori contributors」です。変更がある場合はその旨を明記してください。第三者のデータやコードについては元の条件を維持します。[詳細](LICENSE)
