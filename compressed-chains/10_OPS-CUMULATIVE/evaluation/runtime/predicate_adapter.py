#!/usr/bin/env python3
"""Bind typed saved values into jq predicates without interpolating executable jq text."""
import argparse,json,re
from pathlib import Path
PATTERN=re.compile(r'"\{\{(saved|generated)\.([A-Za-z0-9_-]+)\}\}"')
def bind(predicate, directory, generated):
    values={}
    def replace(match):
        kind,key=match.groups();name='__c311_template_'+str(len(values))
        if kind=='saved':
            path=directory/('save-'+key)
            if not path.is_file():raise ValueError('Required saved observation unavailable: '+key)
            value=json.loads(path.read_text())
            if value is None:raise ValueError('Required saved observation null: '+key)
        else:
            if key not in generated:raise ValueError('Unsupported generated binding: '+key)
            value=generated[key]
        values[name]=value
        return '$'+name
    adapted=PATTERN.sub(replace,predicate)
    if '{{' in adapted:raise ValueError('Unsupported predicate template; use a typed relational reference')
    prefix=''.join('($bindings[0]['+json.dumps(k)+']) as $'+k+' | ' for k in values)
    return prefix+adapted,values
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--predicate',required=True);p.add_argument('--saved-dir',type=Path,required=True);p.add_argument('--generated',type=Path,required=True);p.add_argument('--bindings-file',type=Path,required=True);a=p.parse_args()
    expr,values=bind(a.predicate,a.saved_dir,json.loads(a.generated.read_text()));a.bindings_file.write_text(json.dumps(values));print(expr)
