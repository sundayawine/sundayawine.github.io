#!/usr/bin/env python3
"""Fast CLI for updates to the academic portfolio."""
import argparse, json, re, sys
from pathlib import Path
from urllib.parse import urlparse
from datetime import date
from build import ROOT

FILE = ROOT / 'content/site.json'

def url(value):
    if value and not value.startswith('https://'):
        raise argparse.ArgumentTypeError('Please provide a complete https:// URL, or leave empty.')
    return value

def slugify(s):
    result = re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
    if not result: raise ValueError('Title needs at least one letter or digit')
    return result[:75]

def execute():
    parser = argparse.ArgumentParser(description='Add papers, projects, achievements, or profile links; rebuild automatically.')
    subs = parser.add_subparsers(dest='command',required=True)
    paper = subs.add_parser('add-paper',help='Add a paper to publications and homepage')
    for flag,required in [('title',True),('venue',True),('authors',True),('year',True),('status',False),('topic',False),('summary',False),('url',False),('pdf',False)]:
        opts={'required':required};
        if flag=='year':opts['type']=int
        if flag in ('url','pdf'):opts['type']=url
        if flag=='status':opts['default']='Accepted'
        if flag=='topic':opts['default']='Cloud Systems'
        if flag=='summary':opts['default']=''
        if flag in ('url','pdf'):opts['default']=''
        paper.add_argument('--'+flag,**opts)
    paper.add_argument('--featured',action='store_true')
    project = subs.add_parser('add-project',help='Add a detailed project page and listing')
    for flag,required in [('name',True),('subtitle',True),('category',True),('summary',True),('problem',True),('approach',True),('outcome',True),('technologies',True),('year',False),('status',False),('paper-id',False),('repo',False),('theme',False)]:
        opts={'required':required}
        if flag=='year':opts.update(type=int,default=date.today().year)
        if flag=='status':opts['default']='Research prototype'
        if flag=='paper-id':opts['default']=''
        if flag=='repo':opts.update(default='',type=url)
        if flag=='theme':opts.update(default='sage',choices=['sage','sand','blue','lilac','rose'])
        project.add_argument('--'+flag,**opts)
    project.add_argument('--featured',action='store_true')
    achievement=subs.add_parser('add-achievement',help='Add a dated achievement to the timeline')
    achievement.add_argument('--title',required=True)
    achievement.add_argument('--description',required=True)
    achievement.add_argument('--date',default=date.today().strftime('%Y-%m'))
    achievement.add_argument('--type',default='Research',choices=['Research','Award','Education','Service','Talk','Other'])
    achievement.add_argument('--url',default='',type=url)
    links=subs.add_parser('set-link',help='Update a public profile URL or professional email')
    links.add_argument('--field',required=True,choices=['github','linkedin','scholar','orcid','email','cv','photo'])
    links.add_argument('--value',required=True)
    args=parser.parse_args()
    data=json.loads(FILE.read_text(encoding='utf-8'))
    if args.command=='add-paper':
        item={'id':slugify(args.title),'title':args.title,'authors':args.authors,'venue':args.venue,'year':args.year,'status':args.status,'topic':args.topic,'summary':args.summary,'url':args.url,'pdf':args.pdf,'featured':args.featured}
        if any(p['id']==item['id'] for p in data['publications']):parser.error('Publication already exists.')
        data['publications'].insert(0,item)
        print('Added paper:',item['title'])
    elif args.command=='add-project':
        item={'slug':slugify(args.name),'name':args.name,'subtitle':args.subtitle,'category':args.category,'status':args.status,'year':args.year,'featured':args.featured,'theme':args.theme,'technologies':[t.strip() for t in args.technologies.split(',') if t.strip()],'summary':args.summary,'challenge':args.problem,'approach':args.approach,'outcome':args.outcome,'paper_id':args.paper_id,'repo':args.repo}
        if any(p['slug']==item['slug'] for p in data['projects']):parser.error('Project slug already exists.')
        if item['paper_id'] and not any(p['id']==item['paper_id'] for p in data['publications']):parser.error('Unknown paper-id; use an ID from content/site.json')
        data['projects'].insert(0,item)
        print('Added project:',item['name'])
    elif args.command=='add-achievement':
        if not re.fullmatch(r'\d{4}-\d{2}',args.date):parser.error('--date must be YYYY-MM')
        data['achievements'].insert(0,{'date':args.date,'type':args.type,'title':args.title,'description':args.description,'url':args.url})
        print('Added achievement:',args.title)
    elif args.command=='set-link':
        val=args.value.strip()
        if args.field in ('github','linkedin','scholar','orcid') and not val.startswith('https://'):parser.error('Link must begin with https://')
        if args.field=='photo' and not (ROOT/val).exists():parser.error('Photo not found inside the website folder: '+val)
        data['profile'][args.field]=val
        print('Updated',args.field)
    FILE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    import importlib, build
    importlib.reload(build)  # re-render after writing the updated content
    print('Site rebuilt. Review changes, then publish with: bash scripts/publish.sh "Update portfolio"')

if __name__=='__main__':execute()
