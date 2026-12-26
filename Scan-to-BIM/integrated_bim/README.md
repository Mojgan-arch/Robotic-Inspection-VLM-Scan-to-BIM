# Integrated VLM and Scan-to-BIM | P-01

From the repository root in PowerShell, run one command with the original resumed archive, including spaces in quotes. The same bytes may be named onboard.zip. This is a fixed-episode reproducer. It rejects different or repacked archives because all downstream geometry stages pin the same digest. Backup 04B includes a copy under lab.

~~~powershell
.venv/Scripts/python.exe -Bu src/scan_bim/integrated_bim/run.py "$HOME/Downloads/Telegram Desktop/onboard (8).zip"
~~~

The default path runs local qwen3-vl:4b through the existing Ollama runtime and model directory under weights/pump_vlm. It targets loopback port 11542. The runner starts the server if needed and shuts down only its own server. Use Python 3.11+ with NumPy and IfcOpenShell. The tested laptop used Python 3.12.10. No Gazebo, ROS daemon, previous geometry output or external inference service is required. Keep industrial_environment/reference_ifc/hall_v07.ifc available for the registration shell and subsequent assessment.

Append --recorded to explicitly reuse the archived inspection decision. Both modes rebuild local pump geometry, hall placement, pipe envelopes, refined supports and elbow tangent. The archived completion and identity are also required by the original geometry module. Fresh inference never silently switches to replay.

## Delivery and failure handling

Each command prints a unique directory under outputs/integrated_bim. Open index.html or extract delivery.zip to preserve its relative links. P01.ifc is the registered refined delivery. inspection.json records tag observations and component support. The status includes the archive digest and, after reconstruction, the IFC digest. Intermediate geometry and logs stay in the run folder.

Only use FINISHED deliveries. REVIEW_REQUIRED exits with code 2 and a review page without an IFC. Exceptions mark the attempt FAILED. A killed process may leave INCOMPLETE. Never substitute another run's model. Tests can check a finished ZIP by setting BIM_DELIVERY to its path before running .venv/Scripts/python.exe -B src/scan_bim/integrated_bim/test_run.py.

This is a resumed Gazebo simulation. A was retained from the parent and B and C came from recovery. The wall shell supplies placement controls, and the same scene motivated refinement. This is not a blind benchmark, an engineering sign-off or evidence of hydraulic flow. The next protocol should validate new captures and different scene geometry before generalizing the fixed gates.

## Laptop results

Fresh run fresh_v3819m66 finished with TAG_MATCH and COMPLETE. The strict reader accepted one of three trials for A and all trials for B and C. Only B and C supplied accepted view tags. All six components passed the visual and geometric gates. Recorded run recorded_n9sooprv also finished. The two paths produced 3.110 mm centre RMSE on 16 solids, 2.839 mm dimension MAE on 37 measurements and five matched internal links. Six tests passed with each finished delivery including the archived IFC checksum. Model responses may vary on subsequent runs.
