"""Generate a separate SLAM-compatible launch from the installed lab package."""
import ast
from pathlib import Path


def adapt(source):
    tree = ast.parse(source)
    key = "map_to_odom_tf_node"
    assignments = [n for n in ast.walk(tree) if isinstance(n, ast.Assign)
                   and any(getattr(t, "id", None) == key for t in n.targets)]
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name)
            and n.id == key and isinstance(n.ctx, ast.Load)]
    if len(assignments) != 1 or len(uses) != 1:
        raise ValueError("Unexpected launch structure")
    call = assignments[0].value
    fields = {k.arg: k.value for k in call.keywords}
    args = ast.literal_eval(fields["arguments"])
    if (ast.literal_eval(fields["executable"]) != "static_transform_publisher"
            or args[args.index("--frame-id")+1] != "map"
            or args[args.index("--child-frame-id")+1] != "odom"):
        raise ValueError("Unexpected transform")
    lines = source.splitlines(keepends=True)
    i = uses[0].lineno - 1
    if lines[i].strip() != key + ",":
        raise ValueError("Expected standalone action in the launch list")
    lines[i] = "            # SLAM Toolbox owns map to odom.\n"
    result = "".join(lines)
    compile(result, "<hall_slam>", "exec")
    return result


if __name__ == "__main__":
    from ament_index_python.packages import get_package_share_directory
    root = Path(get_package_share_directory("unitree_go2_sim"))
    text = adapt((root / "launch/unitree_go2_launch.py").read_text())
    target = Path(__file__).with_name("go2_slam.launch.py")
    if target.exists():
        if target.read_text() != text:
            raise SystemExit("Existing launch differs. No overwrite.")
    else:
        with target.open("x") as stream:
            stream.write(text)
    print("Ready:", target)
