# Script for sending the same movement instructions over and over

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# Node definiton
class CircleController(Node):
	def __init__(self):
		super().__init__('turtlebot3_circle')
		# Make it a publisher
		self.publisher = self.create_publisher(
			Twist, '/cmd_vel', 10
		)

		self.timer = self.create_timer(0.1, self.move_circle)
		self.get_logger().info('Starting circular motion!')

	def move_circle(self):
		# Using formula v = wr (linear velocity = angularvelocity * circle radius)
		# metres/second = radians/second * metres
		# Create ROS message storing velocity commands
		msg = Twist()
		# Move forward at 0.2m/s
		msg.linear.x = 0.2
		# Rotate counterclockwise 0.04rad/s while moving
		msg.angular.z = 0.04
		# Send message to topic cmd_vel (topic carrying movement commands)
		self.publisher.publish(msg)

def main(args=None):
	rclpy.init(args=args)
	# Create the node
	node = CircleController()
	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		stop = Twist()
		for _ in range(10):
			node.publisher.publish(stop)
			rclpy.spin_once(node, timeout_sec=0.1)
		node.destroy_node()
		rclpy.shutdown()

if __name__ == '__main__':
	main()
