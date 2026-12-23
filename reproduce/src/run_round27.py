#!/usr/bin/env python3
"""Round27 stages 730 (721 per-task CI rerun) and 731 (724 to 40 seeds).
Prereg ROUND27_PREREG.md."""
import sys, os, json, random, statistics, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from run_round21 import task_data
from run_round22 import sparse_matched
from run_round23 import run_w, dict_weights, multi_dicts, permuted_dict
from run_round25 import coevolve_one
from multiprocessing import Pool

def boot_ci(vals, seed=999, n=4000):
    rng = random.Random(seed); m=len(vals)
    means=sorted(statistics.mean(vals[rng.randrange(m)] for _ in range(m)) for _ in range(n))
    return [means[int(.025*n)], means[int(.975*n)]]

def stage730():
    md=multi_dicts(); rows=[]
    for name,p in md.items():
        seeds=list(range(93000,93040))
        prods,OUT,form,nonunit,T=task_data(name); P=len(prods)
        cell=run_w(name,p['k_ref'],seeds,p['budget'],dict_weights(name,p['dict_idx']))
        plain=[random.Random(21000+r).sample(range(P),40) for r in range(3)]
        sparse=[sparse_matched(name,p['dict_idx'],21100+r) for r in range(3)]
        perms=[permuted_dict(name,p['dict_idx'],21200+r) for r in range(3)]
        def per_seed_mean(dicts):
            cs=[run_w(name,p['k_ref'],seeds,p['budget'],dict_weights(name,d)) for d in dicts]
            return [statistics.mean([c['per_seed'][i] for c in cs]) for i in range(40)], statistics.mean([c['rate'] for c in cs])
        row={'task':name,'dict_rate':cell['rate'],'dict_per_seed':cell['per_seed']}
        for label,dicts in [('plain',plain),('sparse',sparse),('perm',perms)]:
            ps,rate=per_seed_mean(dicts)
            diffs=[cell['per_seed'][i]-ps[i] for i in range(40)]
            row[label+'_rate']=rate; row[label+'_per_seed']=ps
            row['spec_'+label]=statistics.mean(diffs)
            row['spec_'+label+'_ci95']=boot_ci(diffs)
        lam=run_w(name,p['k_ref'],seeds,p['budget'],np.exp(-form))
        row['lambda1_rate']=lam['rate']
        row['ladder_monotone']=bool(row['spec_plain']>=row['spec_sparse']>=row['spec_perm'])
        rows.append(row); print('730',name,{k:round(row[k],3) for k in ('dict_rate','spec_plain','spec_sparse','spec_perm')},row['ladder_monotone'],flush=True)
    hier={}
    for label in ('plain','sparse','perm'):
        vals=[r['spec_'+label] for r in rows]
        hier[label]={'mean':statistics.mean(vals),'task_bootstrap_ci95':boot_ci(vals,seed=555)}
    collapse=(hier['plain']['mean']-hier['sparse']['mean'])/hier['plain']['mean'] if hier['plain']['mean'] else None
    verdict=('PASS collapse per-task CI' if hier['plain']['task_bootstrap_ci95'][0]>hier['sparse']['mean']
             else 'MIDDLE/FAIL collapse per-task CI')
    return {'rows':rows,'hierarchical':hier,'collapse_fraction':collapse,
            'n_monotone_tasks':sum(r['ladder_monotone'] for r in rows),'verdict':verdict}

def stage731():
    old=json.load(open('results/round25_724.json'))['conditions']
    conds=['mined','random_marg','random_unif','empty']
    args=[(c,s) for c in conds for s in range(90020,90040)]
    with Pool(4) as p: res=p.map(coevolve_one,args)
    out={}
    for c in conds:
        new=[r[2] for r in res if r[0]==c]
        costs=old[c]['costs']+new
        out[c]={'mean_cost':statistics.mean(costs),'costs':costs,'n':len(costs)}
        print('731',c,out[c]['mean_cost'],flush=True)
    pairs={}
    for a,b in [('mined','random_marg'),('random_marg','random_unif'),('mined','empty')]:
        diffs=[out[a]['costs'][i]-out[b]['costs'][i] for i in range(40)]
        # sign test
        nz=[d for d in diffs if d!=0]; k=sum(d<0 for d in nz)
        # two-sided binomial p
        from math import comb
        pval=min(1.0,2*sum(comb(len(nz),i) for i in range(min(k,len(nz)-k)+1))/2**len(nz)) if nz else 1.0
        pairs[f'{a}_minus_{b}']={'mean_diff':statistics.mean(diffs),'ci95':boot_ci(diffs),
                                  'n_negative':k,'n_nonzero':len(nz),'sign_test_p':pval,'diffs':diffs}
    verdict=('PASS graded null addchain 40 seeds'
             if all(v['mean_diff']<0 for v in pairs.values())
             and pairs['mined_minus_random_marg']['ci95'][1]<0
             else 'FAIL graded null addchain 40 seeds')
    return {'conditions':out,'paired':pairs,'verdict':verdict}

if __name__=='__main__':
    stage=sys.argv[1]
    fn={'730':stage730,'731':stage731}[stage]
    res=fn()
    json.dump(res,open(f'results/round27_{stage}.json','w'),ensure_ascii=False,indent=1)
    print(stage,'DONE',res['verdict'])
