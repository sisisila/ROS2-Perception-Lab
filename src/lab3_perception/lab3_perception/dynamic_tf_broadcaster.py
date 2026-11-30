import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

class DynamicTFBroadcaster(Node):
	def __init__(self):
		super().__init__('dynamic_tf_broadcaster')
		self.broadcaster = TransformBroadcaster(self)
		self.timer = self.create_timer(0.1, self.broadcast_transform)
		self.start_time = self.get_clock().now()

	def broadcast_transform(self):
		elapsed = ( self.get_clock().now() - self.start_time).nanoseconds / 1e9
		
		t = TransformStamped()
		t.header.stamp = self.get_clock().now().to_msg()
		t.header.frame_id = 'world'
		t.child_frame_id = 'virtual_robot'

		# Move the virtual robot in a circle
		t.transform.translation.x = 2.0 * math.cos(elapsed)
		t.transform.translation.y = 2.0 * math.sin(elapsed)
		t.transform.translation.z = 0.0

		# Rotate the robot to face its direction of motion
		yaw = elapsed + math.pi / 2
		t.transform.rotation.z = math.sin(yaw / 2) 
		t.transform.rotation.w = math.cos(yaw / 2)

		self.broadcaster.sendTransform(t)

def main(args=None):
	rclpy.init(args=args)
	node = DynamicTFBroadcaster()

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
