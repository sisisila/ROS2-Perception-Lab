import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan

class LaserScanReader(Node):
	def __init__(self):
		super().__init__('turtlebot3_laserscan')

		qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)

		self.subscription = self.create_subscription(LaserScan, '/scan', self.scan_callback, qos)


	def scan_callback(self, msg):
		# Enumerate gves each measurement and its index
		# math.isfinite() filters out invalid values such as infinity
		valid = [
			(i, distance)
			for i, distance in enumerate(msg.ranges)
			if math.isfinite(distance)
			and msg.range_min <= distance <= msg.range_max
		]
		
		if not valid:
			self.get_logger().info("No valid LiDAR readings")
			return

		# min and max find the closest and farthest valid distances
		closest_index, closest_distance = min(valid, key=lambda x: x[1])
		farthest_index, farthest_distance = max(valid, key=lambda x: x[1])
	
		# Calculate the direction of each measurement
		closest_angle = msg.angle_min + closest_index * msg.angle_increment
		farthest_angle = msg.angle_min + farthest_index * msg.angle_increment

		# math.degrees converts the measurements from radians to degrees
		self.get_logger().info(
			f"Valid readings: {len(valid)} | "
			f"Closest: {closest_distance:.2f} m at {math.degrees(closest_angle):.1f}deg | "
			f"Farthest: {farthest_distance:.2f} m at {math.degrees(farthest_angle):.1f}deg"
		)


def main(args=None):
	rclpy.init(args=args)
	node = LaserScanReader()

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
