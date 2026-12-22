#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Takehiro Marumo
# SPDX-License-Identifier: BSD-3-Clause

import subprocess

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger


class FocusShieldNode(Node):
    def __init__(self):
        super().__init__('focus_shield')

        # パラメータ定義
        self.declare_parameter('focus_duration_sec', 1500)
        self.declare_parameter('break_duration_sec', 600)
        self.declare_parameter('enable_desktop_notification', False)

        self.focus_duration = int(self.get_parameter('focus_duration_sec').value)
        self.break_duration = int(self.get_parameter('break_duration_sec').value)
        self.enable_notify = bool(
            self.get_parameter('enable_desktop_notification').value
        )

        # 状態管理
        self.mode = 'IDLE'
        self.remaining = 0
        self.distractions = 0

        # Publisher
        self.status_pub = self.create_publisher(String, '/focus_shield/status', 10)
        self.alert_pub = self.create_publisher(String, '/focus_shield/alert', 10)

        # Service
        self.toggle_srv = self.create_service(
            Trigger, '/focus_shield/toggle_mode', self.handle_toggle_mode
        )
        self.reset_srv = self.create_service(
            Trigger, '/focus_shield/reset', self.handle_reset
        )

        # 1秒ごとのタイマー
        self.timer = self.create_timer(1.0, self.on_timer)
        self.get_logger().info('FocusShield node started.')

    def send_alert(self, message: str):
        msg = String()
        msg.data = message
        self.alert_pub.publish(msg)
        self.get_logger().info(f'ALERT: {message}')

        if self.enable_notify:
            try:
                subprocess.run(
                    ['notify-send', 'FocusShield', message],
                    check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except FileNotFoundError:
                self.get_logger().warn('notify-send command not found.')

    def on_timer(self):
        if self.mode in ('FOCUS', 'BREAK'):
            self.remaining -= 1
            if self.remaining <= 0:
                if self.mode == 'FOCUS':
                    self.mode = 'BREAK'
                    self.remaining = self.break_duration
                    self.send_alert(
                        'Focus session complete! Starting break. '
                        f'(distractions: {self.distractions})'
                    )
                else:
                    self.mode = 'FOCUS'
                    self.remaining = self.focus_duration
                    self.send_alert('Break is over! Back to focus.')

        status_msg = String()
        status_msg.data = (
            f'mode={self.mode}, remaining={self.remaining}s, '
            f'distractions={self.distractions}'
        )
        self.status_pub.publish(status_msg)

    def handle_toggle_mode(self, request, response):
        if self.mode == 'IDLE':
            self.mode = 'FOCUS'
            self.remaining = self.focus_duration
            msg = 'Started FOCUS mode.'
            self.send_alert(msg)
        elif self.mode == 'FOCUS':
            self.distractions += 1
            self.mode = 'BREAK'
            self.remaining = self.break_duration
            msg = (
                f'Switched to BREAK mode early. '
                f'(distractions: {self.distractions})'
            )
            self.send_alert(msg)
        else:
            self.mode = 'FOCUS'
            self.remaining = self.focus_duration
            msg = 'Switched to FOCUS mode.'
            self.send_alert(msg)

        response.success = True
        response.message = msg
        return response

    def handle_reset(self, request, response):
        self.mode = 'IDLE'
        self.remaining = 0
        self.distractions = 0
        response.success = True
        response.message = 'FocusShield reset to IDLE.'
        self.get_logger().info(response.message)
        return response


def main(args=None):
    rclpy.init(args=args)
    node = FocusShieldNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
