"""Lab-only, read-only capture from eight simulated RGB topics."""
import time
from pathlib import Path
import numpy as np


def main():
    import rclpy
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image
    rclpy.init()
    node = rclpy.create_node("plate_observer")
    frames = {}
    def receive(i, msg):
        if msg.encoding not in ("rgb8","bgr8") or (msg.height,msg.width) != (720,1280):
            return
        a = np.frombuffer(msg.data,np.uint8).reshape(720,msg.step)[:,:3840].reshape(720,1280,3)
        if msg.encoding == "bgr8":
            a = a[:,:,::-1]
        if np.ptp(a) > 40 and i not in frames:
            frames[i] = a.copy()
            print("Received",i,flush=True)
    try:
        for i in range(8):
            node.create_subscription(Image,f"/inspection/view{i}",
                lambda msg,k=i: receive(k,msg),qos_profile_sensor_data)
        deadline = time.monotonic()+120
        while len(frames)<8 and time.monotonic()<deadline:
            rclpy.spin_once(node,timeout_sec=.2)
        if len(frames)!=8:
            raise RuntimeError(f"Missing stations {set(range(8))-frames.keys()}")
        dest = Path.cwd()/f"plate_views_{time.time_ns()}.npz"
        np.savez_compressed(dest,**{f"view{i}":frames[i] for i in range(8)})
        print(dest)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
