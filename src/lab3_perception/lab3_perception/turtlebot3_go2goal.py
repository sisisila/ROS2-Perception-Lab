import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

# Node definition
class GoToGoal(Node):
	# Initialize object
	def __init__(self):
		# Initialize ROS node with its name 
		# (so GoToGoal can be a ros 2 node communicating with other nodes)
		super().__init__('turtlebot3_go2goal')

		self.declare_parameter('goal_x', 1.0)
		self.declare_parameter('goal_y', 1.0)

		self.goal_x = self.get_parameter('goal_x').value
		self.goal_y = self.get_parameter('goal_y').value

		# Create publisher sending Twist message to /cmd_vel with message queue depth of 10
		self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
		# Node subscribes to /odom so whenever a new odometry message arrives, self.odomo_callback is called
		# (that callback receives robot's position and orientation)
		self.subscription = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

		self.reached = False


	def odom_callback(self, msg):
		if self.reached:
			return

		# Reading robot's position
		x = msg.pose.pose.position.x
		y = msg.pose.pose.position.y

		# Convert quaternion to yaw (to know which way robot is facing currently)
		q = msg.pose.pose.orientation
		siny = 2 * (q.w * q.z + q.z * q.y)
		cosy = 1 - 2 * (q.y * q.y + q.z * q.z)
		yaw = math.atan2(siny, cosy)

		# Distance to goal (by calculating the difference) d = ((x2 - x1)^2 + (y2 - y1)^2)^(1/2)
		dx = self.goal_x - x
		dy = self.goal_y - y
		distance = math.hypot(dx, dy)

		cmd = Twist()

		if distance < 0.1:
			self.reached = True
			self.publisher.publish(cmd)
			self.get_logger().info('Goal reached!')
			return

		# Find the direction towards goal
		# (calculates angle from robot's current position towards destination)
		desired_angle = math.atan2(dy, dx)
		# Shortest signed rotation towards the goal
		angle_error = math.atan2(math.sin(desired_angle - yaw), math.cos(desired_angle - yaw))

		# Turn toward goal, then drive
		cmd.angular.z = max(-1.0, min(1.0, 1.5 * angle_error))
		if abs(angle_error) < 0.3:
			cmd.linear.x = min(0.18, 0.5 * distance)
		# Publish to cmd_vel
		self.publisher.publish(cmd)


def main(args=None):
	rclpy.init(args=args)
	# Create node
	node = GoToGoal()

	try:
		# Function to keep node alive, listen to incoming events and execute callbacks
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		if rclpy.ok():
			node.publisher.publish(Twist())
		node.destroy_node()
		if rclpy.ok():
			rclpy.shutdown()

if __name__ == '__main__':
	main()
