# Trust-aware industrial sensor agents

A self-contained Python simulation of redundant temperature sensors and an autonomous monitoring agent. The agent combines historical sensor reliability with agreement among current readings, then flags unusual temperatures for review. It does not control equipment.

## Dashboard

From this directory, run `python dashboard.py`, then open `http://127.0.0.1:8765` in your browser. The dashboard provides simulation controls, a temperature trend, sensor trust weights, evaluation metrics and a paginated decision log. Press Ctrl+C in the terminal to stop the server. Use `python dashboard.py --port 8766` to choose another port.

In VS Code, select **Tasks: Run Task** and then **Open sensor dashboard** to start the server using the configured local Python interpreter.

## Run

Requires Python 3.10 or later. No external packages are needed. From this directory:

```powershell
python -m unittest -v
python sensor_agents.py --samples 2000 --seed 42 --output results
```

The command creates `results/report.json` and `results/decisions.csv`. The report contains the learned reliability weights, selected threshold, confusion counts, accuracy, precision, recall, false-positive rate, and measured mean and 95th-percentile decision time in microseconds. The CSV records each simulated reading and decision. Timing varies by machine.

## Design

1. The simulator generates normal temperatures around 20 and occasional shared temperature shifts. Sensors have different noise and independent fault probabilities.
2. A calibration set supplies known sensor health labels. The agent estimates each sensor's reliability from its healthy fraction.
3. For each observation the agent downweights readings far from the median and combines them using reliability weights.
4. A separate validation set selects a threshold by balanced accuracy. A held-out test set supplies the reported metrics.

False-positive rate is FP / (FP + TN). Accuracy is (TP + TN) / all samples. Decision time measures the agent computation only, excluding data acquisition and alert delivery.

## Limitations

Results describe synthetic data only. The simulation assumes a fixed baseline, independently faulty sensors, and access to verified calibration labels. Correlated faults, drift, missing readings and real-world operating conditions require further validation. A single process implements the sensor-fusion decision agent; sensors are simulated sources rather than independently deployed agents.
