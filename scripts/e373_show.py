import json
d = json.load(open('runs/builder/e373/summary.json'))
for w in d['worst10']:
    print(w['board'][9:22], w['bundle'], w['nets'], w['designer_mm'], w['after_lay_mm'], w['final_mm'],
          {k: v for k, v in w['lost'].items() if v}, w['causes'])
