# Go2 acquisition and recovery

[Project](../README.md) · [Evidence](onboard.zip) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Start with [the mission](scan_bim_bringup/mission01/) and [resume logic](scan_bim_bringup/mission01/inspection_resume/). The archive contains three captures across two sessions. B and C agreed on P-01. The gate rejects conflicting tags and checks separate images, camera displacement and pedestal consistency. Live operation requires the original ROS 2 Jazzy and Gazebo setup. Test interruption recovery in additional layouts before deployment.

## Calculation

$$
\|c_i-c_j\|_2\ge0.35\,\mathrm{m},\quad\|p_i-p_j\|_2\le0.30\,\mathrm{m}
$$

For positions in a shared metric frame, a 0.4 m camera baseline and 0.1 m pedestal disagreement pass the distance checks alone.

~~~python
0.4 >= .35 and .1 <= .30
~~~

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.
