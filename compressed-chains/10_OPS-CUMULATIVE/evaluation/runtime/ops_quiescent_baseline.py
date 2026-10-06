"""Wait for ordinary workers and durable state stability; never mutate the store."""
import time
from provision_late_fed_bindings import FixtureBlocked

def quiescent_snapshot(fetch,budget=20,stable_seconds=3,interval=.25,clock=time.monotonic,pause=time.sleep):
    started=clock();deadline=started+budget;stable_since=None;previous=None;attempts=0;pending=None
    while clock()<deadline:
        attempts+=1
        snapshot=fetch(min(2,max(.001,deadline-clock())))
        values=snapshot.get('business',{}).get('values') if isinstance(snapshot,dict) else None
        if not isinstance(values,dict):raise FixtureBlocked('quiescence requires actual durable business values')
        pending=sum(str(key).startswith('aut.event.') for key in values)
        now=clock()
        if now>deadline:break
        if pending or snapshot!=previous:stable_since=None
        if not pending:
            if stable_since is None:stable_since=now
            if now-stable_since>=stable_seconds:
                return snapshot,{'ready':True,'attempts':attempts,'elapsed_seconds':round(now-started,3),'stable_seconds':round(now-stable_since,3),'pending_aut_event_count':0,'budget_seconds':budget,'minimum_stable_seconds':stable_seconds,'single_sql_timeout_max_seconds':2,'poll_seconds':interval,'normal_workers_used':True,'state_modified_by_observer':False,'coverage_credit':False}
        previous=snapshot
        remaining=deadline-clock()
        if remaining>0:pause(min(interval,remaining))
    raise FixtureBlocked('ordinary AUT events/state did not reach quiescent baseline within bounded observation')
