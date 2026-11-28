# The Heavenly Dipper Formation
This repository contains the code for simulating and analyzing the Heavenly Dipper Formation from Jin Yong's _Legend of the Condor Heroes_.

## Running the simulation
To run the simulation on your device, you will need to install the latest version of mesa and all accompanying packages, as well as the solara package for visualization. You can then run the simulation by running `solara run visual.py` in your command prompt.

## Key Files
`beidouzhen.py` - the primary formation simulation code

`visual.py` - the code for visualizing the simulation in browswer

`run_sims.py` - runs 200 simulations per formation mode to analyze formation results

`results.csv` - results from `run_sims.py`


## Math Analysis
`saddle_point.py` - used in mathematical analysis of formation, identifies formation saddle point in an adaptive scenario

`cap_test.py` - used in mathematical analysis of formation

`saddle_table.json` - table from `saddle_point.py`

`cap_table.json` - table from `cap_test.py`
