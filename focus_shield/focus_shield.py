# SPDX-FileCopyrightText: 2026 maru17
# SPDX-License-Identifier: BSD-3-Clause

"""Pomodoro timer and screen-time intervention node."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger


class FocusShieldNode(Node):
    """Manage focus sessions, break tickets, and scrolling alerts."""

    def __init__(self):
        super().__init__('focus_shield')

        # テストやデモでも使いやすいようパラメータ化（デフォルトは25分集中・5分休憩）
        self.declare_parameter('focus_duration_sec', 1500)
        self.declare_parameter('break_duration_sec', 300)
        self.declare_parameter('alert_threshold_sec', 60)

        self.focus_duration = int(self.get_parameter('focus_duration_sec').value)
        self.break_duration = int(self.get_parameter('break_duration_sec').value)
        self.alert_threshold = int(self.get_parameter('alert_threshold_sec').value)

        self.mode = 'IDLE'
        self.remaining_sec = 0
        self.tickets = 0
        self.alert_sent = False

        self.status_pub = self.create_publisher(String, '/focus_shield/status', 10)
        self.alert_pub = self.create_publisher(String, '/focus_shield/alert', 10)

        self.toggle_srv = self.create_service(
            Trigger, '/focus_shield/toggle_mode', self.toggle_mode_callback
        )
        self.reset_srv = self.create_service(
            Trigger, '/focus_shield/reset', self.reset_callback
        )

        self.timer = self.create_timer(1.0, self.timer_callback)
        self.publish_status()

    def publish_status(self):
        """Publish current mode, remaining time, and tickets."""
        msg = String()
        msg.data = (
            f'mode={self.mode}, '
            f'remaining={self.remaining_sec}s, '
            f'tickets={self.tickets}'
        )
        self.status_pub.publish(msg)

    def publish_alert(self, text):
        """Publish an intervention alert message."""
        msg = String()
        msg.data = text
        self.alert_pub.publish(msg)

    def toggle_mode_callback(self, request, response):
        """Toggle between FOCUS and BREAK modes."""
        del request
        self.alert_sent = False

        if self.mode == 'FOCUS':
            if self.tickets > 0:
                self.tickets -= 1
                self.mode = 'BREAK'
                self.remaining_sec = self.break_duration
                response.success = True
                response.message = 'Switched to BREAK mode using 1 ticket.'
            else:
                response.success = False
                response.message = 'No tickets available. Finish a FOCUS session first.'
        else:
            self.mode = 'FOCUS'
            self.remaining_sec = self.focus_duration
            response.success = True
            response.message = 'Switched to FOCUS mode.'

        self.publish_status()
        return response

    def reset_callback(self, request, response):
        """Reset timer, mode, and tickets to initial state."""
        del request
        self.mode = 'IDLE'
        self.remaining_sec = 0
        self.tickets = 0
        self.alert_sent = False

        self.publish_status()
        response.success = True
        response.message = 'FocusShield reset to IDLE.'
        return response

    def timer_callback(self):
        """Update timer every second and trigger alerts when needed."""
        if self.mode == 'IDLE':
            self.publish_status()
            return

        if self.remaining_sec > 0:
            self.remaining_sec -= 1

        if self.mode == 'FOCUS' and self.remaining_sec == 0:
            self.tickets += 1
            self.mode = 'IDLE'
            self.publish_alert('FOCUS complete! Earned 1 break ticket.')
        elif self.mode == 'BREAK':
            if 0 < self.remaining_sec <= self.alert_threshold and not self.alert_sent:
                self.alert_sent = True
                self.publish_alert(
                    'Break ending soon! Avoid endless scrolling and prepare to focus.'
                )
            elif self.remaining_sec == 0:
                self.mode = 'IDLE'
                self.publish_alert('Break finished! Return to FOCUS mode.')

        self.publish_status()


def main(args=None):
    """Run the focus_shield node."""
    rclpy.init(args=args)
    node = FocusShieldNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
