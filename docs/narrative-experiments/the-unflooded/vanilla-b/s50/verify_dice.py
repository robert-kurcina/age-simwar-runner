import json, pathlib, random
p=pathlib.Path(__file__).resolve().parent
r=random.Random(int((p/'seed.txt').read_text()))
for line in (p/'dice.jsonl').read_text().splitlines():
    x=json.loads(line)
    dice=[r.randint(1,6) for _ in range(2)]
    assert dice==x['dice']
    score=sum(dice)+x['attribute_dm']+x['skill_dm']+x['other_dm']
    assert score==x['score'] and (score>=x['tn'])==x['passed']
    print('S%s: %s -> %s (%s)'%(x['spotlight'],dice,score,'pass' if x['passed'] else 'fail'))
