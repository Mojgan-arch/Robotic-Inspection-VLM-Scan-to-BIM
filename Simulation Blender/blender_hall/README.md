# Stage 1 | Industrial hall import

Recreate the simulated inspection environment in Blender while retaining the Gazebo coordinate system for future robot playback. This visualization is separate from reconstruction and evaluation. Never use the reference scene or plate labels as inspection evidence.

## Run
Extract this package under a writable directory in your home folder. From the directory containing hall.py, run

    archive=/media/tidop/Data/Robotic_VLM/Final_Lab_Backup/Go2_Final_Lab_Backup_20261225_183116.zip
    python3 -B hall.py --check -- "$archive"
    blender -b --factory-startup --python-exit-code 1 -P hall.py -- "$archive"

The first command after assignment needs only Python 3. The second requires Blender with Cycles and read access to the mounted Data drive. Copy the original ZIP to your home directory and adjust the path if Snap cannot read the mount. No ROS runtime is required.

Each build creates a fresh Hall_* directory beside the script. Open Hall.blend and inspect Overview.png and Pump 01.png. Check that the open roof reveals the interior and inspect plate alignment in the close view. verified.json records input counts after both renders return. It does not certify visual quality.

## Evidence and scope
Laptop parsing of the pinned V3.1 archive yielded 20 building meshes, 201 plate boxes in four groups, 25,212 vertices and 46,302 faces. Three point lights were found. Blender execution remains pending on the lab machine. The open scene omits part10. Colors come from SDF. Light power, viewpoints and four-sample previews are presentation choices. Physics, custom OBJ normals, robot motion and photorealistic finishes are outside this stage. Next, register the robot in the same frame.
