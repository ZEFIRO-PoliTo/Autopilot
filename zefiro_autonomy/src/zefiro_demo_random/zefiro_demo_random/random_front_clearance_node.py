import random

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32


class RandomFrontClearanceNode(Node):
    def __init__(self):
        super().__init__('random_front_clearance_node')

        self.declare_parameter('min_clearance_m', 0.4)
        self.declare_parameter('max_clearance_m', 6.0)
        self.declare_parameter('invalid_probability', 0.15)
        self.declare_parameter('hold_duration_s', 2.0)
        self.declare_parameter('seed', -1)

        raw_min = float(self.get_parameter('min_clearance_m').value)
        raw_max = float(self.get_parameter('max_clearance_m').value)
        self.min_clearance = min(raw_min, raw_max)
        self.max_clearance = max(raw_min, raw_max)
        self.invalid_prob = max(0.0, min(1.0, float(self.get_parameter('invalid_probability').value)))
        self.hold_duration = max(0.1, float(self.get_parameter('hold_duration_s').value))
        seed = int(self.get_parameter('seed').value)

        self.rng = random.Random(seed) if seed >= 0 else random.Random()

        self.publisher = self.create_publisher(
            Float32,
            '/zefiro/perception/front_clearance',
            10,
        )

        self.current_clearance = self._sample_clearance()
        self.last_sample_time = self.get_clock().now()
        self.timer = self.create_timer(0.1, self.publish_clearance)

        self.get_logger().info(
            f'Random clearance started: range=[{self.min_clearance}, {self.max_clearance}] m, '
            f'invalid_prob={self.invalid_prob}, hold={self.hold_duration}s, seed={seed}'
        )

    def _sample_clearance(self) -> float:
        if self.rng.random() < self.invalid_prob:
            return -1.0
        return round(self.rng.uniform(self.min_clearance, self.max_clearance), 2)

    def publish_clearance(self):
        now = self.get_clock().now()
        elapsed_since_sample = (now - self.last_sample_time).nanoseconds / 1e9

        if elapsed_since_sample >= self.hold_duration:
            self.current_clearance = self._sample_clearance()
            self.last_sample_time = now

        msg = Float32()
        msg.data = float(self.current_clearance)
        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = RandomFrontClearanceNode()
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