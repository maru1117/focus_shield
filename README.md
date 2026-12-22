# focus_shield

ポモドーロタイマーと休憩チケット、SNS等の見すぎを防ぐためのアラート機能を備えたROS 2パッケージです。

## 概要

1秒ごとに状態を管理するノードを起動し、集中（`FOCUS`）と休憩（`BREAK`）の切り替えを行います。
`FOCUS` セッションを最後まで完了すると休憩チケットが1枚付与され、そのチケットを使って `BREAK` モードに入ることができます。休憩の終了が近づくとアラートメッセージが配信されます。

## トピック

| トピック名 | 型 | 内容 |
| --- | --- | --- |
| `/focus_shield/status` | `std_msgs/msg/String` | 現在のモード、残り時間（秒）、所持チケット数を1秒ごとに配信 |
| `/focus_shield/alert` | `std_msgs/msg/String` | セッション終了時や休憩終了間近のアラートを配信 |

## サービス

| サービス名 | 型 | 内容 |
| --- | --- | --- |
| `/focus_shield/toggle_mode` | `std_srvs/srv/Trigger` | `FOCUS` モードの開始、またはチケットを1枚消費して `FOCUS` から `BREAK` へ切り替え |
| `/focus_shield/reset` | `std_srvs/srv/Trigger` | モード、残り時間、チケット数を初期状態（`IDLE`）にリセット |

## パラメータ

| パラメータ名 | デフォルト値 | 内容 |
| --- | --- | --- |
| `focus_duration_sec` | `1500` | 集中モードの時間（秒） |
| `break_duration_sec` | `300` | 休憩モードの時間（秒） |
| `alert_threshold_sec` | `60` | 休憩終了前にアラートを出す残り時間（秒） |

## ビルドと実行方法

```bash
cd ~/ros2_ws
colcon build --packages-select focus_shield
source install/setup.bash
ros2 run focus_shield focus_shield
```

動作確認などで時間を短くして実行する場合の例：

```bash
ros2 run focus_shield focus_shield --ros-args -p focus_duration_sec:=10 -p break_duration_sec:=8 -p alert_threshold_sec:=4
```

### 動作確認用コマンド例

別ターミナルで状態やアラートを確認：

```bash
ros2 topic echo /focus_shield/status
ros2 topic echo /focus_shield/alert
```

モードの切り替え・リセット：

```bash
ros2 service call /focus_shield/toggle_mode std_srvs/srv/Trigger "{}"
ros2 service call /focus_shield/reset std_srvs/srv/Trigger "{}"
```

## 必要な環境

- Ubuntu 24.04
- ROS 2 Jazzy

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- © 2026 Takehiro Marumo
