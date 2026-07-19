import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ObstacleAvoider(Node):
    def __init__(self):
        super().__init__('obstacle_avoider')
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info('Robot started!')

    def scan_callback(self, msg):
        cmd = Twist()
        ranges = msg.ranges
        total = len(ranges)

        # In Gazebo, index 0 = back, index total/2 = front
        mid = total // 2
        spread = 20  # check 40 degrees total in front

        front_indices = list(range(mid - spread, mid + spread))
        front = [ranges[i] for i in front_indices
                 if 0.1 < ranges[i] < 10.0]

        # Also check slightly left and right to decide turn direction
        left_indices = list(range(mid + spread, mid + spread + 30))
        right_indices = list(range(mid - spread - 30, mid - spread))

        left = [ranges[i] for i in left_indices if 0.1 < ranges[i] < 10.0]
        right = [ranges[i] for i in right_indices if 0.1 < ranges[i] < 10.0]

        left_avg = sum(left) / len(left) if left else 10.0
        right_avg = sum(right) / len(right) if right else 10.0

        if not front:
            cmd.linear.x = 0.2
            self.get_logger().info('No valid front readings, moving forward')
        elif min(front) < 0.5:
            cmd.linear.x = 0.0
            # Turn toward whichever side has more space
            if left_avg >= right_avg:
                cmd.angular.z = 0.5
                self.get_logger().info(f'Obstacle at {min(front):.2f}m — turning LEFT')
            else:
                cmd.angular.z = -0.5
                self.get_logger().info(f'Obstacle at {min(front):.2f}m — turning RIGHT')
        else:
            cmd.linear.x = 0.2
            cmd.angular.z = 0.0
            self.get_logger().info(f'Clear! Front min={min(front):.2f}m, moving forward')

        self.cmd_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
