import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ObstacleAvoider(Node):
    def _init_(self):
        super()._init_('obstacle_avoider')
        # Listen to laser scanner data
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        # Send movement commands
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info('Robot started!')

    def scan_callback(self, msg):
        cmd = Twist()
        # Look at the front 30 degrees (indices 0-15 and 345-360)
        front = msg.ranges[0:15] + msg.ranges[345:360]
        # Filter out bad readings (inf, nan, 0)
        front = [r for r in front if 0.1 < r < 10.0]

        if not front:
            # No valid readings — just go forward
            cmd.linear.x = 0.2
        elif min(front) < 0.5:
            # Obstacle within 0.5 m — turn left
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5
            self.get_logger().info(f'Obstacle! Turning. Closest: {min(front):.2f}m')
        else:
            # Path clear — go forward
            cmd.linear.x = 0.2
            cmd.angular.z = 0.0

        self.cmd_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if _name_ == '_main_':
    main()
