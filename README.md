<div align="center">

# SegmentIQ

**Find out who's actually shopping with you.**

![Python](https://img.shields.io/badge/Python-2e5339?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-495f41?style=for-the-badge&logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ff5666?style=for-the-badge&logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-00fddc?style=for-the-badge)

Made by **Crystelle Villanueva**

[What it does](#what-it-does) | [Run it](#run-it) | [Your data](#your-data) | [Credits](#credits)

</div>

---

## What it does

Drop in a customer spreadsheet and SegmentIQ sorts people into groups that shop alike, using k-means clustering. No code needed once it's running.

- Imports `.xlsx` or `.csv`
- Marks the best-scoring number of groups for you
- Shows 13 chart types, from simple bars to radar and map
- Suggests what to do for each group
- Lets you search customers and download the results

## Why it matters

Sending everyone the same promo is a waste. Knowing your groups helps a local store stock the right things, a co-op time its sales, or a library plan programs people will actually show up to.

## Run it

You'll need Python installed. On Windows:

```bash
py -m pip install -r requirements.txt
py app.py
```

Then open `http://127.0.0.1:5000`. On macOS or Linux, use `python3` instead of `py`.

**Quick tour:** open the dashboard, import `customers_1000_filipino.csv`, pick a group count, and explore the tabs.

## Your data

Your file needs these columns:

| Column | Meaning |
|---|---|
| `Age` | Customer age |
| `Annual Income (PHP thousands)` | 450 means PHP 450,000 |
| `Spending Score (1-100)` | Higher means they spend more freely |
| `Purchases per Year` | How often they buy |
| `Average Basket (PHP)` | Typical spend per visit |
| `Online Share (%)` | How much they buy online |
| `Days Since Last Purchase` | How long since they bought |

`Gender`, `City` and `Region` are optional. The map only knows the cities in the sample data.

## How it works

| File | Job |
|---|---|
| `app.py` | Web server, landing page and dashboard |
| `segmentation.py` | Scaling, k-means, silhouette score and group names |
| `data_generator.py` | Makes the synthetic sample data |

## Heads up

- All sample customers are **made up**. Don't read them as real facts about anyone.
- Sales figures in the charts are estimates (purchases x average basket).
- This is built to run on your own computer.
- Charts run locally, but the map needs internet.

## Interface

Figure 1. Landing Page
<img width="1366" height="768" alt="Screenshot (291)" src="https://github.com/user-attachments/assets/16a6f5f1-0a25-4a76-a879-ef2e83961c66" />

Figure 2. Groups and Actions
<img width="1366" height="768" alt="Screenshot (295)" src="https://github.com/user-attachments/assets/20a846dd-3a33-469a-b75c-33f705d282f1" />

Figure 3. Customer List
<img width="1366" height="768" alt="Screenshot (295)" src="https://github.com/user-attachments/assets/5294468a-df8d-417c-8e6e-540c59cfe0c4" />

Figure 4. Chart Part One
<img width="1366" height="768" alt="Screenshot (294)" src="https://github.com/user-attachments/assets/83511254-240c-451c-9ec0-eae6e6e009ba" />

Figure 5. Chart Part Two
<img width="1366" height="768" alt="Screenshot (297)" src="https://github.com/user-attachments/assets/14a6cd76-d6da-4981-8d2f-acd45d5856f8" />

Figure 6. Chart Part Three
<img width="1366" height="768" alt="Screenshot (298)" src="https://github.com/user-attachments/assets/edd51436-6929-42fc-a79d-3a8bfdf8abce" />

Figure 7. Chart Part Four
<img width="1366" height="768" alt="Screenshot (299)" src="https://github.com/user-attachments/assets/5f5ad27d-657d-4353-b69f-311fe5632988" />


## Credits

Project by **Crystelle Villanueva**.

Built with [Flask](https://flask.palletsprojects.com), [pandas](https://pandas.pydata.org), [NumPy](https://numpy.org), [scikit-learn](https://scikit-learn.org), [openpyxl](https://openpyxl.readthedocs.io) and [Plotly](https://plotly.com/python/).

## License

[MIT](LICENSE). Use it and learn from it, just keep my name on it.
