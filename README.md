# focus_shield

25分集中と10分休憩を自動で繰り返すポモドーロタイマーに、気が散った回数の可視化と選択式の通知機能を備えたROS 2パッケージです。

## 概要

1秒ごとに状態を管理するノードを起動し、集中（`FOCUS`）と休憩（`BREAK`）を自動で交互にループさせます。
`FOCUS` モード中に `/focus_shield/toggle_mode` サービスで途中切り替えを行うと、気が散った回数（`distractions`）としてカウントされ、`/focus_shield/status` や `/focus_shield/alert` で確認できます。

モードが切り替わるタイミングで `/focus_shield/alert` トピックに通知メッセージが配信されます。必要に応じてパラメータを有効にすることで、Ubuntuのデスクトップ通知（`notify-send`）も受け取れます。

## トピック

| トピック名 | 型 | 内容 |
| --- | --- | --- |
| `/focus_shield/status` | `std_msgs/msg/String` | 現在のモード、残り時間（秒）、気が散った回数（`distractions`）を1秒ごとに配信 |
| `/focus_shield/alert` | `std_msgs/msg/String` | モード開始・切り替え時の通知メッセージを配信 |

## サービス

| サービス名 | 型 | 内容 |
| --- | --- | --- |
| `/focus_shield/toggle_mode` | `std_srvs/srv/Trigger` | `FOCUS` モードの開始、または `FOCUS` と `BREAK` の手動切り替え（`FOCUS` 中に呼ぶと `distractions` を +1） |
| `/focus_shield/reset` | `std_srvs/srv/Trigger` | モード、残り時間、`distractions` を初期状態（`IDLE`）にリセット |

## パラメータ

| パラメータ名 | デフォルト値 | 内容 |
| --- | --- | --- |
| `focus_duration_sec` | `1500` | 集中モードの時間（秒） |
| `break_duration_sec` | `600` | 休憩モードの時間（秒） |
| `enable_desktop_notification` | `false` | デスクトップ通知（`notify-send`）を有効にするか |

## ビルドと実行方法

```bash
$ cd ~/ros2_ws
$ colcon build --packages-select focus_shield
$ source install/setup.bash
$ ros2 run focus_shield focus_shield
```

launchファイルを使って起動する場合：

```bash
$ ros2 launch focus_shield focus_shield.launch.py
```

launchファイルでパラメータを指定して起動する場合の例：

```bash
$ ros2 launch focus_shield focus_shield.launch.py focus_duration_sec:=10 break_duration_sec:=4 enable_desktop_notification:=true
```

デスクトップ通知を有効にして実行する場合：

```bash
$ ros2 run focus_shield focus_shield --ros-args -p enable_desktop_notification:=true
```

動作確認などで時間を短くして実行する場合の例：

```bash
$ ros2 run focus_shield focus_shield --ros-args -p focus_duration_sec:=10 -p break_duration_sec:=4
```

### 動作確認用コマンド例

別ターミナルで状態や通知を確認：

```bash
$ ros2 topic echo /focus_shield/status
$ ros2 topic echo /focus_shield/alert
```

モードの開始・切り替え・リセット：

```bash
$ ros2 service call /focus_shield/toggle_mode std_srvs/srv/Trigger "{}"
$ ros2 service call /focus_shield/reset std_srvs/srv/Trigger "{}"
```

## 必要な環境

- Ubuntu 24.04
- ROS 2 Jazzy

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- © 2026 Takehiro Marumo
