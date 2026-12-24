#!/usr/bin/env python3
"""Inventory img alt attributes in returned HTML without judging image meaning."""
import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from common import dump,observations,write_csv


class Images(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.images=[]
    def handle_starttag(self,tag,attrs):
        if tag!='img':return
        counts=Counter(key for key,value in attrs);value={}
        for key,item in attrs:
            if key not in value:value[key]=item
        alt=value.get('alt')
        if any(counts[key]>1 for key in ('alt','src','srcset')):status='ambiguous_attributes_review'
        elif 'alt' not in value:status='missing'
        elif alt is None or alt=='':status='empty_review'
        elif not alt.strip():status='whitespace_review'
        else:status='text_present'
        self.images.append({'image':len(self.images)+1,'source_line':self.getpos()[0],
            'src':value.get('src'),'srcset':value.get('srcset'),'data_src':value.get('data-src'),
            'alt_present':'alt' in value,'alt':alt,'status':status,'role':value.get('role'),
            'aria_hidden':value.get('aria-hidden'),'loading':value.get('loading')})


def inspect_html(text):
    parser=Images();parser.feed(text);parser.close();return parser.images


def run(manifest,out):
    mode,pages=observations(manifest);rows=[];ledger=[]
    for source,text in pages:
        if text is None:ledger.append(dict(source,status='not_checked'));continue
        images=inspect_html(text)
        rows.extend(dict(source,**image) for image in images)
        ledger.append(dict(source,status='images_observed' if images else 'none_observed',images=len(images)))
    summary={'images':len(rows),'image_statuses':dict(Counter(r['status'] for r in rows)),
             'page_statuses':dict(Counter(r['status'] for r in ledger))}
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',{'mode':mode,'summary':summary,'images':rows,'pages':ledger,
        'scope':'img attributes in supplied HTML only. No computed visibility, image meaning, currentSrc, alternative-text quality or WCAG conformance judgment.'})
    write_csv(out/'images.csv',['page','url','image','source_line','status','alt_present','alt','src','srcset','data_src','role','aria_hidden'],rows)
    (out/'report.md').write_text('# Image alternative-text inventory\n\nMode: '+mode+'. Observed images: '+str(len(rows))+'.\n\n'
        +'| Page | Image | Source line | Alt state |\n|---|---|---|---|\n'
        +''.join(f"| {r['page']} | {r['image']} | {r['source_line']} | {r['status']} |\n" for r in rows)
        +'\nReview empty alt in context: decorative images can appropriately have an empty alt attribute. Use report.json for source URLs and raw attribute values.\n',encoding='utf-8')
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    for name in ('demo','audit'):
        command=sub.add_parser(name);command.add_argument('--out',type=Path,required=True)
        if name=='audit':command.add_argument('--manifest',type=Path,required=True)
    args=parser.parse_args()
    try:summary=run(Path(__file__).parent/'fixtures/manifest.json' if args.command=='demo' else args.manifest,args.out)
    except (OSError,ValueError,KeyError,TypeError) as error:parser.exit(1,str(error)+'\n')
    print(__import__('json').dumps(summary,sort_keys=True));print('Report: '+str(args.out/'report.md'))
    reviewed=any(key!='text_present' and value for key,value in summary['image_statuses'].items()) or summary['page_statuses'].get('not_checked')
    return 0 if args.command=='demo' else (2 if reviewed else 0)
if __name__=='__main__':raise SystemExit(main())
