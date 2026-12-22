import argparse
from pathlib import Path
from .jobs import create,work,read,folder
from .doctor import doctor
from .draw import STYLES

def main():
    p=argparse.ArgumentParser(prog='python -m engine')
    sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('doctor')
    serve=sub.add_parser('serve')
    serve.add_argument('--port',type=int,default=8765)
    for name in ('resume','worker'): sub.add_parser(name).add_argument('id')
    redo=sub.add_parser('regenerate');redo.add_argument('id');redo.add_argument('scene',type=int)
    episode=sub.add_parser('episode', help='Render one or more scripted cartoon episodes')
    episode.add_argument('scripts',type=Path,nargs='+')
    episode.add_argument('--preview',action='store_true')
    episode.add_argument('--check',action='store_true',help='Validate episode files without rendering')
    gen=sub.add_parser('generate')
    g=gen.add_mutually_exclusive_group()
    g.add_argument('--auto',action='store_true')
    g.add_argument('--topic')
    g.add_argument('--script',type=Path)
    gen.add_argument('--style',choices=STYLES,default='clay_stopmotion')
    gen.add_argument('--duration',type=int,choices=(30,35,40),default=35)
    gen.add_argument('--provider',choices=('baseline','ollama','gemini'),default='baseline')
    gen.add_argument('--preview',action='store_true')
    gen.add_argument('--no-voice',action='store_true')
    gen.add_argument('--music',action='store_true')
    gen.add_argument('--profile',choices=('fast','balanced','quality'),default='fast')
    gen.add_argument('--seed',type=int)
    a=p.parse_args()
    if a.cmd=='serve':
        from .web import serve
        return serve(a.port)
    if a.cmd=='doctor': return doctor()
    if a.cmd=='episode':
        from series.story import read as load_episode
        from .jobs import create_episode
        batch=[load_episode(path) for path in a.scripts]
        for spec in batch:
            print(spec['title'],len(spec['scenes']),'shots',flush=True)
            if a.check: continue
            d=create_episode(spec,a.preview)
            print(d,flush=True)
            work(d)
            print(read(d/'state.json'),flush=True)
        return
    if a.cmd=='generate':
        mode='script' if a.script else 'topic' if a.topic else 'auto'
        d=create(mode,a.script.read_text(encoding='utf8') if a.script else a.topic or '',a.style,a.duration,not a.no_voice,a.preview,a.music,a.provider,a.seed,a.profile)
    else:
        d=folder(a.id)
        if a.cmd=='resume': (d/'cancel').unlink(missing_ok=True)
    print(d,flush=True)
    work(d,a.scene if a.cmd=='regenerate' else None)
    print(read(d/'state.json'),flush=True)

if __name__=='__main__': main()
