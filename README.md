# Snakes & Ladders

A classic Snakes and Ladders board game built with [Streamlit](https://streamlit.io/).

## Features

- 10×10 board with boustrophedon numbering (1 starts bottom-left, snaking up)
- 2–4 player support
- Standard snake and ladder positions
- Dice roll with large emoji display
- Bonus turn on rolling a 6 (toggleable)
- Win detection with overshoot rule (stay put if you'd go past 100)
- Game log for every roll, snake slide, and ladder climb
- Sidebar player tracker and new-game reset

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

## Board Layout

| Type    | Positions                                                  |
|---------|------------------------------------------------------------|
| Snakes  | 16→6, 47→26, 49→11, 56→53, 62→19, 64→60, 87→24, 93→73, 95→75, 98→78 |
| Ladders | 1→38, 4→14, 9→31, 21→42, 28→84, 36→44, 51→67, 71→91, 80→100 |
