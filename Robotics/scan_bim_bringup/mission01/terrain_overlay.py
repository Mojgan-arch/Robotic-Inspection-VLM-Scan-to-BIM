"""Build a disposable, pinned CHAMP overlay for the simulated Go2 only."""
from pathlib import Path
import shutil
import subprocess
import sys

REV = "3f25da71c59a37c96ab7631855962f76d02eff9c"
SUB = """
    terrain_sub_ = this->create_subscription<geometry_msgs::msg::Vector3>(
        "/m01/terrain", 1, [this](geometry_msgs::msg::Vector3::SharedPtr msg) {
            lift_ = *msg;
            terrain_at_ = std::chrono::steady_clock::now();
        });
"""
MEMBERS = """
    rclcpp::Subscription<geometry_msgs::msg::Vector3>::SharedPtr terrain_sub_;
    geometry_msgs::msg::Vector3 lift_;
    std::chrono::steady_clock::time_point terrain_at_{}, velocity_at_{};
"""
GUARD = """
    const auto now_wall = std::chrono::steady_clock::now();
    if (now_wall - velocity_at_ > std::chrono::milliseconds(350) ||
        now_wall - terrain_at_ > std::chrono::milliseconds(350)) {
        req_vel_.linear.x = req_vel_.linear.y = req_vel_.angular.z = 0;
        lift_ = geometry_msgs::msg::Vector3();
    }
"""
ADJUST = """
    for (int i=0; i<4; ++i) {
        const double s = leg_controller_.phase_generator.swing_phase_signal[i];
        const double lift = i<2 ? lift_.x : lift_.y;
        if (s>0 && s<1 && lift>0 && lift<=0.086 && req_vel_.linear.x>0) {
            const double wave = std::sin(3.141592653589793*s);
            target_foot_positions[i].Z() += lift*wave*wave;
            target_foot_positions[i].X() += 0.38*lift*wave*wave*s;
        }
        if (std::abs(lift_.z)<=0.035)
            target_foot_positions[i].Z() += (i<2 ? -1 : 1)*lift_.z;
    }
"""


def patch(text, old, new):
    if text.count(old)!=1:
        raise ValueError("Unexpected upstream source: "+old)
    return text.replace(old,new)


def prepare(repo, stage):
    def git(*args):
        return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
    if git("rev-parse","HEAD")!=REV or git("status","--porcelain","--","champ_base","champ"):
        raise ValueError("Need clean pinned CHAMP sources")
    folder = stage/"src/champ_base"
    shutil.copytree(repo/"champ_base",folder)
    h = folder/"include/quadruped_controller.h"
    c = folder/"src/quadruped_controller.cpp"
    h.write_text("#include <chrono>\n#include <cmath>\n#include <geometry_msgs/msg/vector3.hpp>\n"+
                 patch(h.read_text(),"void controlLoop_();",MEMBERS+"    void controlLoop_();"))
    s = patch(c.read_text(),'"cmd_vel/smooth"', '"/m01/sim_velocity"')
    for key, prefix in [("cmd_vel_subscription_ =",SUB),
                        ("geometry::Transformation target_foot_positions[4];",GUARD),
                        ("kinematics_.inverse(target_joint_positions, target_foot_positions);",ADJUST),
                        ("req_vel_.linear.x = msg->linear.x;","velocity_at_ = std::chrono::steady_clock::now();\n    ")]:
        s = patch(s,key,prefix+key)
    c.write_text(s)


if __name__=="__main__":
    prepare(Path(sys.argv[1]),Path(sys.argv[2]))
