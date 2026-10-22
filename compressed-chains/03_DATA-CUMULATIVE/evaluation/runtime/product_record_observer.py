"""Locate complete records within SQL rows or bounded JSON collections.

Public identity/content anchors select records. An aggregate is supported only
when its selectors separate into complete child objects; anchors scattered
across sibling objects require an explicit adapter, never an inferred PASS.
"""
import json


def partition_records(row, selectors, contains):
    def walk(value, path):
        if isinstance(value,str) and value[:1] in '{[':
            try:
                value=json.loads(value)
            except ValueError:
                return {}
        matched=[name for name,anchors in selectors.items() if all(contains(value,anchor) for anchor in anchors)]
        if not matched:
            return {}
        if len(matched)==1 and isinstance(value,dict):
            return {matched[0]:[(path,value)]}
        children=value.items() if isinstance(value,dict) else enumerate(value) if isinstance(value,list) else []
        found={name:[] for name in matched}
        for key,child in children:
            if not isinstance(child,(dict,list,str)):
                continue
            # Physical array order need not be a record's identity. Dictionary
            # keys can carry identities, so retain their complete hashed path.
            next_path=path+([key] if isinstance(key,str) else ['[]'])
            for name,records in walk(child,next_path).items():
                found[name].extend(records)
        if any(not found[name] for name in matched):
            raise ValueError('public anchors do not separate into complete JSON product records; explicit field adapter required')
        return found
    return walk(row,[])
