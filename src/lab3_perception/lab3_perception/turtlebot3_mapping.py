import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class TurtleBotMapping(Node):
	def __init__(self):
		super().__init__('turtlebot3_mapping')

		self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

		self.subscription = self.create_subscription(LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data)

		self.target_distance = 0.8
		self.state = 'APPROACH'

	def scan_callback(self, msg):
		if not msg.ranges:
			return

		# Calculate front
		front_index = round((0.0 - msg.angle_min) / msg.angle_increment)
		if 0 <= front_index < len(msg.ranges):
			indices = [
				(front_index + offset) % len(msg.ranges)
				for offset in range(-10, 11)
			]
			valid = [
				msg.ranges[i] for i in indices
				if math.isfinite(msg.ranges[i])
				and msg.range_min <= msg.ranges[i] <= msg.range_max
			]
			front = min(valid) if valid else float('inf')
		else:
			self.get_logger().warn("Front angle outside LiDAR scan")
			return

		# Calculate right
		right_distances = []
		for angle_deg in range(-120, -59, 5):
			angle = math.radians(angle_deg)
			index = round( (angle - msg.angle_min) / msg.angle_increment) % len(msg.ranges)

			distance = msg.ranges[index]
			if (math.isfinite(distance) and msg.range_min <= distance <= msg.range_max):
				right_distances.append(distance)

		right = min(right_distances) if right_distances else float('inf')

		self.get_logger().info(f"Front LiDAR distance: {front}")

		cmd = Twist()

		if self.state == 'APPROACH':
			if not math.isfinite(front):
				cmd.linear.x = 0.0
			elif front > self.target_distance:
				cmd.linear.x = 0.08
			else:
				self.state = 'ALIGN'
				self.get_logger().info("Reached sphere! Switching to ALIGN.")

		elif self.state == 'ALIGN':
			# Rotate counterclockwise so the sphere moves toward the robot's right side
			cmd.angular.z = 0.3
			
			if math.isfinite(right) and right < 1.2:
				cmd.angular.z = 0.0
				self.state = 'FOLLOW'
				self.get_logger().info("Sphere detected on right! Switching to FOLLOW.")

		elif self.state == 'FOLLOW':
			# Continuously adjust steering based on LiDAR measurements
			target = self.target_distance
			kp = 0.8

			if math.isfinite(front) and front < 0.55:
				cmd.linear.x = 0.0
				cmd.angular.z = 0.15
				self.get_logger().warn("Too close! Turning away")

			elif math.isfinite(right):
				error = right - target
				cmd.linear.x = 0.04
				cmd.angular.z = -0.03 - kp * error

				cmd.angular.z = max(-0.35, min(0.35, cmd.angular.z))

			else:
				cmd.linear.x = 0.0
				cmd.angular.z = 0.15
				self.get_logger().warn("Searching for sphere")

		self.publisher.publish(cmd)

def main(args=None):
	rclpy.init(args=args)
	node = TurtleBotMapping()

	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		node.publisher.publish(Twist())
		node.destroy_node()
		if rclpy.ok():
			rclpy.shutdown()

if __name__ == '__main__':
	main()
