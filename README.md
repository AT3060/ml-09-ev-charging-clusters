# EV Charging Stations in Germany: Clustering and Anomaly Detection

![tests](https://github.com/AT3060/ml-09-ev-charging-clusters/actions/workflows/ci.yml/badge.svg)

What can we learn from 120,000 charging stations **without labels**? This project finds types of stations, charging hubs, good places for maintenance bases and suspicious entries in the official register.

![Map](images/01_map.png)

## Results

| Question | Method | Result |
|---|---|---|
| Are the coordinates correct? | distance to the postcode region | about 370 stations contradict their postcode, some lie in the North Sea |
| Where to place maintenance bases? | K-means | 20 bases: about 40 km to a station on average; 40 bases: about 27 km |
| Which types of stations exist? | K-means, silhouette | 2 to 5 types are all reasonable (silhouette about 0.46), no clear winner |
| Where are the large hubs? | DBSCAN | about 4,200 hubs, but 60 % of the stations stand outside of a hub |
| Which labels are worth their cost? | semi-supervised learning | 100 chosen labels (accuracy 0.90) are slightly better than 200 random labels (0.89) |
| Can we find wrong technical data? | Gaussian mixture, Isolation Forest, rules | **two simple rules beat the models** |

### Simple rules against models

Share of artificial errors that each method finds:

| Method | Power 10x too high or low | Wrong station type | False alarms |
|---|---|---|---|
| Two rules from domain knowledge | 100 % | 100 % | 0.3 % |
| Gaussian mixture | 100 % | about 53 % | 1.0 % |
| Isolation Forest | about 1 % | about 2 % | 0.2 % |

The artificial errors break exactly these rules, so the comparison favours them a little. Models are still useful when the rules are not known.

## Run it

```bash
git clone https://github.com/AT3060/ml-09-ev-charging-clusters.git
cd ml-09-ev-charging-clusters
python -m venv .venv
source .venv/Scripts/activate      # Linux and Mac: source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
pytest
jupyter notebook notebooks/09_unsupervised_learning.ipynb
```

The small table `data/stations.csv.gz` is part of the repository. `python -m chargers.data` creates it again from the original register.

## Structure

```
src/chargers/data.py   download and clean the register
src/chargers/geo.py    distances, hubs (DBSCAN), coordinate check
tests/                 tests for both modules
notebooks/             the analysis, step by step
```

## Limits

Distances are straight lines, not driving times. The anomaly test uses errors that I made myself. The marked stations are candidates for a check, not proven errors.

## Sources

* Data: Bundesnetzagentur.de, [Ladesäulenregister](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/Ladesaeulenkarte/start.html), 8 December 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de). Changed: selected columns, cleaned numbers and dates.
* Topics: Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras & TensorFlow* (3rd ed.), Chapter 9.

The code is under the MIT License.
