import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32, String

from zefiro_demo_filter.filter_core import vote_clearance


class ClearanceFilterNode(Node):
    def __init__(self):
        super().__init__('clearance_filter_node')

        self.declare_parameter('tolerance_m', 0.15)
        self.tolerance_m = float(self.get_parameter('tolerance_m').value)

        self.latest_readings = [None, None, None]
        self._last_log_signature = None

        self.create_subscription(
            Float32,
            '/zefiro/perception/sensor_1/front_clearance',
            lambda msg: self._sensor_callback(0, msg),
            10,
        )
        self.create_subscription(
            Float32,
            '/zefiro/perception/sensor_2/front_clearance',
            lambda msg: self._sensor_callback(1, msg),
            10,
        )
        self.create_subscription(
            Float32,
            '/zefiro/perception/sensor_3/front_clearance',
            lambda msg: self._sensor_callback(2, msg),
            10,
        )

        self.publisher = self.create_publisher(
            Float32,
            '/zefiro/perception/front_clearance',
            10,
        )

        self.status_publisher = self.create_publisher(
            String,
            '/zefiro/perception/filter_status',
            10,
        )

        self.timer = self.create_timer(0.1, self.publish_filtered)

    def _sensor_callback(self, index: int, msg: Float32):
        self.latest_readings[index] = float(msg.data)

    def publish_filtered(self):
        filtered_val, agreeing, total, reason = vote_clearance(
            self.latest_readings,
            tolerance_m=self.tolerance_m,
        )

        clearance_msg = Float32()
        clearance_msg.data = float(filtered_val)
        self.publisher.publish(clearance_msg)

        status_msg = String()
        status_msg.data = (
            f"{agreeing}/{total} sensori d'accordo | "
            f"output={filtered_val} m | stato={reason}"
        )
        self.status_publisher.publish(status_msg)

        signature = (round(filtered_val, 2), agreeing, total, reason)
        if signature != self._last_log_signature:
            self._last_log_signature = signature
            self.get_logger().info(
                f"Sensori d'accordo: {agreeing}/{total} | "
                f"Letture={self.latest_readings} -> Output={filtered_val} m ({reason})"
            )


def main(args=None):
    rclpy.init(args=args)
    node = ClearanceFilterNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()