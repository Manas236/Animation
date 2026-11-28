"""Evidence for a storyboard, with conservative checks for known mismatches."""
from .teaching import relation,teach

def review(story,model=False):
    records=[]
    for i,b in enumerate(story['beats']):
        rule=relation(b['text'])
        mapping={'branch':'branch','growth':'growth','accumulate':'layers','transfer':'flow'}
        repair=False
        if model and rule and b['action'] not in ('custom',mapping.get(rule[0])) and b['action'] in ('branch','flow','layers','growth'):
            repair=teach(b,story['topic'])
        represents=b.get('teaching',{}).get('relation',b['action'])
        if b['action']=='custom':
            visual=[a['type']+' '+a['target'] for a in b['scene']['actions']]
            if not visual:raise ValueError(f'Beat {i+1} has no demonstrable change')
        else:visual=[b['action']]
        records.append(dict(beat=i+1,concept=story['topic'],claim=b['text'],relationship=represents,goal=b.get('teaching',{}).get('goal',f"Explain the relationship between {b['labels'][0]} and {b['labels'][1]}"),visible_changes=visual,repaired=repair,requires_factual_review=story.get('evidence')!='Curated topic summary'))
    return records
