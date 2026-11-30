import math
import csv 
import rclpy
import matplotlib.pyplot as plt

from rclpy.node import Node
from rclpy.time import Time
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener, TransformException

class TurtleBotRecorder(Node):
	def __init__(self):
		super().__init__('turtlebot_recorder')

		self.tf_buffer = Buffer()
		self.tf_listener = TransformListener(self.tf_buffer, self)

		self.create_subscription(LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data)

		self.points = []
		self.last_record = 0.0
		self.get_logger().info("Recording sphere points...")

	def scan_callback(self, msg):
		now = self.get_clock().now().nanoseconds / 1e9

		if now - self.last_record < 0.2:
			return

		try:
			tf = self.tf_buffer.lookup_transform('odom', msg.header.frame_id, Time())
		except TransformException:
			return

		t = tf.transform.translation
		q = tf.transform.rotation

		yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))

		for i, d in enumerate(msg.ranges):
			angle = msg.angle_min + i * msg.angle_increment

			if angle > math.pi:
				angle -= 2 * math.pi
			if not (-110 <= math.degrees(angle) <= -70):
				continue
			if not (math.isfinite(d) and msg.range_min <= d <= msg.range_max and d < 1.3):
				continue

			x = d * math.cos(angle)
			y = d * math.sin(angle)

			world_x = t.x + x * math.cos(yaw) - y * math.sin(yaw)
			world_y = t.y + x * math.sin(yaw) + y * math.cos(yaw)

			self.points.append((world_x, world_y))

		self.last_record = now

	def save_map(self):
		if not self.points:
			print("No points recorded!")
			return

		with open('task4_points.csv', 'w', newline='') as f:
			writer = csv.writer(f)
			writer.writerow(['x', 'y'])
			writer.writerows(self.points)

		x, y = zip(*self.points)

		plt.scatter(x, y, s=2)
		plt.axis('equal')
		plt.xlabel('X (m)')
		plt.ylabel('Y (m)')
		plt.title('TurtleBot3 Object Map')
		plt.grid(True)
		plt.savefig('task4_map.png')
		plt.close()

		print("Saved task4_map.png and task4_points.csv")

def main(args = None):
	rclpy.init(args=args)
	node = TurtleBotRecorder()

	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		node.save_map()
		node.destroy_node()
		if rclpy.ok():
			rclpy.shutdown()

if __name__ == '__main__':
	main()
