"""Generate disposable ROS overlay and a separate simulated contact world."""
import os
import sys
import subprocess
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import terrain_overlay as base
from flat_check import ROOT, OUT
from gait_v2 import LEGS

HEADER = """
    rclcpp::Subscription<geometry_msgs::msg::Polygon>::SharedPtr v2sub_;
    geometry_msgs::msg::Polygon feet_v2_;
    double reach_v2_[4]{}, lift_v2_[4]{}, x_v2_[4]{}, prior_v2_[4]{};
    std::chrono::steady_clock::time_point terrain_at_{}, velocity_at_{};
"""
SUB = """
    v2sub_ = this->create_subscription<geometry_msgs::msg::Polygon>(
        "/m01/v2/feet", 1, [this](geometry_msgs::msg::Polygon::SharedPtr msg) {
            if (msg->points.size()!=5) return;
            for (const auto &p: msg->points)
                if (!std::isfinite(p.x+p.y+p.z) || std::abs(p.x)>.096 ||
                    std::abs(p.y)>.086 || std::abs(p.z)>.037) return;
            feet_v2_ = *msg;
            terrain_at_ = std::chrono::steady_clock::now();
        });
"""
ADJUST = """
    for (int i=0; i<4; ++i) {
        const double s = leg_controller_.phase_generator.swing_phase_signal[i];
        if (feet_v2_.points.size()!=5) {
            reach_v2_[i]=lift_v2_[i]=x_v2_[i]=prior_v2_[i]=0.;
            continue;
        }
        const auto &f = feet_v2_.points[i];
        const auto &shift = feet_v2_.points[4];
        if (s>0 && (prior_v2_[i]<=0 || s<prior_v2_[i])) {
            reach_v2_[i]=f.x;
            lift_v2_[i]=f.y;
        }
        if (s>0 && s<=1 && req_vel_.linear.x>0) {
            const double u = std::min(1.,std::max(0.,(s-.2)/.6));
            x_v2_[i]=reach_v2_[i]*u*u*(3.-2.*u);
            const double wave=std::sin(3.141592653589793*s);
            target_foot_positions[i].Z() += lift_v2_[i]*wave*wave;
        } else {
            const double a = leg_controller_.phase_generator.stance_phase_signal[i];
            x_v2_[i] = req_vel_.linear.x>0 ? reach_v2_[i]*(1.-a) : 0.;
        }
        prior_v2_[i]=s;
        target_foot_positions[i].X() += x_v2_[i]-shift.x;
        target_foot_positions[i].Y() -= shift.y;
        target_foot_positions[i].Z() += f.z;
    }
"""


def build(repo,stage):
    base.prepare(repo,stage)
    folder = stage/"src/champ_base"
    h = folder/"include/quadruped_controller.h"
    c = folder/"src/quadruped_controller.cpp"
    h.write_text("#include <algorithm>\n#include <geometry_msgs/msg/polygon.hpp>\n"+
                 base.patch(h.read_text(),base.MEMBERS,HEADER))
    s = base.patch(c.read_text(),base.SUB,SUB)
    s = base.patch(s,base.ADJUST,ADJUST)
    s = base.patch(s,'"/m01/sim_velocity"','"/m01/v2/velocity"')
    c.write_text(base.patch(s,"lift_ = geometry_msgs::msg::Vector3();","feet_v2_.points.clear();"))


def wrapper(model):
    root = ET.Element("robot",{"name":"go2","xmlns:xacro":"http://www.ros.org/wiki/xacro"})
    ET.SubElement(root,"xacro:include",filename=str(model))
    for leg in LEGS:
        foot = leg+"_foot"
        j = ET.SubElement(root,"gazebo",reference=foot+"_joint")
        ET.SubElement(j,"preserveFixedJoint").text = "true"
        g = ET.SubElement(root,"gazebo",reference=foot+"_link")
        sensor = ET.SubElement(g,"sensor",name=leg+"_touch",type="contact")
        ET.SubElement(sensor,"always_on").text = "true"
        contact = ET.SubElement(sensor,"contact")
        ET.SubElement(contact,"collision").text = foot+"_link_collision"
        ET.SubElement(contact,"topic").text = "/m01/v2/"+leg
    return ET.tostring(root,encoding="unicode")


def validate(xml):
    parsed = ET.fromstring(xml)
    for leg in LEGS:
        link = parsed.find(".//link[@name='"+leg+"_foot_link']")
        if link is None:
            raise RuntimeError("Missing preserved foot "+leg)
        ref = link.findtext("sensor[@name='"+leg+"_touch']/contact/collision")
        if not ref or ref not in [c.get("name") for c in link.findall("collision")]:
            raise RuntimeError("Invalid collision binding "+leg+" "+str(ref))


def launch():
    from ament_index_python.packages import get_package_share_directory as share
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from prepare_go2 import adapt
    sim = Path(share("unitree_go2_sim"))
    desc = Path(share("unitree_go2_description"))
    stage = Path(tempfile.mkdtemp(dir=OUT,prefix="v2_run_"))
    robot = stage/"sensor.xacro"
    robot.write_text(wrapper(desc/"urdf/unitree_go2_robot.xacro"))
    urdf = stage/"sensor.urdf"
    subprocess.run(["xacro",str(robot),"robot_controllers:="+str(sim/"config/ros_control/ros_control.yaml"),
                    "-o",str(urdf)],check=True)
    validate(subprocess.check_output(["gz","sdf","-p",str(urdf)],text=True))
    hall = ROOT/"industrial_environment/gazebo_world/hall_v07"
    world = ET.parse(hall/"hall_v07_open.sdf")
    w = world.find("world")
    if not any(t.get("name","").endswith("::Contact") for t in w.findall("plugin")):
        ET.SubElement(w,"plugin",filename="gz-sim-contact-system",name="gz::sim::systems::Contact")
    path = stage/"v2.sdf"
    world.write(path)
    (stage/"meshes").symlink_to(hall/"meshes",target_is_directory=True)
    os.environ["GZ_SIM_RESOURCE_PATH"] = str(hall)+":"+os.getenv("GZ_SIM_RESOURCE_PATH","")
    code = adapt((sim/"launch/unitree_go2_launch.py").read_text())
    code = base.patch(code,'"urdf/unitree_go2_robot.xacro"',repr(str(robot)))
    topics = ["/m01/v2/"+k+"@ros_gz_interfaces/msg/Contacts[gz.msgs.Contacts" for k in LEGS]
    code = base.patch(code,"            gazebo_bridge,","            gazebo_bridge,\n            Node(package='ros_gz_bridge',executable='parameter_bridge',name='foot_bridge',arguments="+repr(topics)+"),")
    compile(code,"v2.launch.py","exec")
    file = stage/"v2.launch.py"
    file.write_text(code)
    (OUT/"active_v2").write_text(str(os.getpid())+" v2")
    os.execvp("ros2",["ros2","launch",str(file),"world:="+str(path),"world_init_x:=19.85",
                    "world_init_y:=17.1","world_init_z:=0.375","world_init_heading:=-1.570796327",
                    "rviz:=false","gui:=true","use_sim_time:=true"])


if __name__=="__main__":
    if sys.argv[1:]==["start"]:
        launch()
    else:
        build(Path(sys.argv[1]),Path(sys.argv[2]))
