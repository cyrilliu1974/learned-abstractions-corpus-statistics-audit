#!/usr/bin/env python3
"""Round 21 (2026-12-21, iterations 706-709), continuing the attack: replication
of multi-source cross-task dictionary PASS under shared-component conditions.
Literature positioning: in library learning (DreamCoder/Stitch) dictionaries
compress shared subexpressions from solved tasks, and transfer depends on the
shared components of the task distribution; in AlphaTensor-style bilinear
search, the matrix-family k=7 floor is a slack/proposer problem.
706 task expansion + titration (pilot seeds, 71000 block, non-overlapping with
 the formal runs): poly full/truncated/cyclic/
 negacyclic + graded trunc_le4(t<=4)/trunc_le5(t<=5); mat222/T/R.
 Preregistered k_ref rule: pilot bias, 20 seeds, budget 8000; the smallest
 candidate k with success rate >=0.20; if none, take the highest-rate k and
 declare the floor. Free budget ladder [1000,2000,4000,8000], selecting the
 smallest tier with free>=0.10.
707 cheap measures + prediction freeze: single-source dictionaries (slack
 +1/+2, 20 seeds each, 72000 block, bias mining, top 40, weight x10)
 and multi-source (remaining same-family tasks merged, top 40 by frequency).
 Sol = union of target pilot bias solutions (72100 block).
 c=|D and Sol|/|Sol|, enrichment=(|D and Sol|/|D|)/(|Sol|/pool).
 Predict PASS iff c>=0.25 (lowered from 0.30 using round20 as the calibration
 set, declared; tested here on new pairings with new seeds)
  and enrichment>=3 and free<=0.50 and pilot_bias>=0.20 (correction after 706
  and before the 707 freeze: the C3 lower bound is changed to bias
  reachability, since a free floor is not unreachability, declared). Target:
  predicted PASS >=4 pairs.
708 transfer: 40 fresh seeds, 73000 block, dict_bias vs 3 random dictionaries
 of the same usage and size (random seeds, 9200 block).
 Actual PASS iff specificity>=0.20 and bootstrap CI lower bound >0.
 Primary endpoint: accuracy >=0.80 and > majority class and > similarity
 (cosine>=0.5) and predicted PASS >=4 and counterexamples >=4;
 secondary: Spearman(c, specificity), multi-source vs single-source mean
 specificity.
709 budget-scan usage selection: poly tasks at budgets [640,1280,2560], probe
 seeds in the 74000 block, 20 seeds, selecting the best of
 grammar/bias/free; formal validation on 40 fresh seeds in the 75000 block at
 the same budgets;
 PASS iff discriminating cells (best - second-best >=0.15) >=3 and the selector
 hits the best in >=2/3 of discriminating cells.
Seeds 71000-75999 confirmed fresh by grep (pilot exploration in the 70000
block declared, not part of the formal runs). Negative results go in the main
text.
Prior accounting: symmetric forms / ternary matrix pool / top 40 / weight x10 /
the graded tasks are this round's designed task distribution."""
import sys, os, random, json, statistics, math, itertools
from multiprocessing import Pool
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_round19 import make_pool, FULL4
from run_round20 import mat_target, mat_pool, boot_lo
from stats_helpers import wilson

POLY_CAND = {'full':[9],'truncated':[8],'cyclic':[5],'negacyclic':[9],
             'trunc_le4':[6,7,8],'trunc_le5':[7,8,9]}
MAT_CAND = {'mat222':[7,8,9],'mat222T':[7,8,9],'mat222R':[7,8,9]}
CAND = {**POLY_CAND, **MAT_CAND}

def poly_target(name):
    h=4
    if name=='full':
        return np.array([[1.0 if i+j==t else 0 for t in range(2*h-1)] for i in range(h) for j in range(h)])
    if name in ('trunc_le4','trunc_le5'):
        lim=4 if name=='trunc_le4' else 5
        T=np.zeros((16,lim+1))
        for i in range(h):
            for j in range(h):
                if i+j<=lim: T[i*h+j,i+j]=1.0
        return T
    T=np.zeros((16,h))
    for i in range(h):
        for j in range(h):
            if name=='truncated':
                if i+j<h: T[i*h+j,i+j]=1.0
            elif name=='cyclic': T[i*h+j,(i+j)%h]=1.0
            elif name=='negacyclic': T[i*h+j,(i+j)%h]=1.0 if i+j<h else -1.0
    return T

_CACHE={}
def task_data(name,grammar=False):
    key=(name,grammar)
    if key not in _CACHE:
        if name in POLY_CAND:
            alpha=(-1,0,1) if grammar else FULL4
            prods,OUT,form,nonunit=make_pool(4,alpha)
            _CACHE[key]=(prods,OUT,form,nonunit,poly_target(name))
        else:
            prods,OUT,form,nonunit=mat_pool()
            _CACHE[key]=(prods,OUT,form,nonunit,mat_target(name))
    return _CACHE[key]

def evo(args):
    name,k,seed,budget,mode,dict_idx=args
    prods,OUT,form,nonunit,T=task_data(name,mode=='grammar')
    P=len(prods); rng=np.random.default_rng(seed); popn,elite=40,8; cum=None
    if mode=='bias':
        w=np.exp(-nonunit); cum=np.cumsum(w/w.sum())
    elif mode in ('dict_bias','random_dict_bias'):
        w=np.ones(P)
        if len(dict_idx): w[list(dict_idx)]*=10.0
        cum=np.cumsum(w/w.sum())
    def samp(n):
        return np.searchsorted(cum,rng.random(n)) if cum is not None else rng.integers(0,P,n)
    def fitbatch(pop):
        A=np.transpose(OUT[pop],(0,2,1))
        G=np.matmul(np.transpose(A,(0,2,1)),A)
        B=np.matmul(np.transpose(A,(0,2,1)),np.broadcast_to(T,(len(pop),OUT.shape[1],T.shape[1])))
        coef=np.matmul(np.linalg.pinv(G),B); R=np.matmul(A,coef)-T
        resid=(R**2).sum(axis=(1,2))
        return 100*resid+form[pop].sum(axis=1),resid
    pop=samp(popn*k).reshape(popn,k); fit,resid=fitbatch(pop); nodes=popn
    while True:
        for i in range(popn):
            if resid[i]<1e-9: return True,nodes,[int(x) for x in pop[i]]
        if nodes>=budget: return False,budget,None
        elites=pop[np.argsort(fit)[:elite]]
        children=elites[rng.integers(0,elite,popn-elite)].copy()
        for i in range(len(children)):
            for _ in range(int(rng.choice([1,1,2]))):
                children[i,rng.integers(0,k)]=samp(1)[0]
        pop=np.vstack([elites,children]); fit,resid=fitbatch(pop); nodes+=popn

def run_cell(name,k,seeds,budget,mode='free',dict_idx=()):
    args=[(name,k,s,budget,mode,tuple(dict_idx)) for s in seeds]
    with Pool(4) as p: res=p.map(evo,args)
    rows=[(int(ok),n) for ok,n,sol in res]
    return {'rate':sum(o for o,_ in rows)/len(rows),'ci':wilson(sum(o for o,_ in rows),len(rows)),
            'per_seed':[o for o,_ in rows],'nodes_per_seed':[n for _,n in rows],
            'sols':[sol for ok,n,sol in res if ok]},res

def stage706():
    out={}
    for i,name in enumerate(CAND):
        rates={}
        for k in CAND[name]:
            c,_=run_cell(name,k,range(71000+i*100,71020+i*100),8000,'bias')
            rates[k]=c['rate']; print('706',name,'k',k,'bias',c['rate'],flush=True)
        chosen=next((k for k in CAND[name] if rates[k]>=0.20),max(rates,key=rates.get))
        ladder={}
        for b in (1000,2000,4000,8000):
            c,_=run_cell(name,chosen,range(71100+i*100,71120+i*100),b,'free')
            ladder[b]=c['rate']
        budget=next((b for b in (1000,2000,4000,8000) if ladder[b]>=0.10),8000)
        out[name]={'k_ref':chosen,'bias_rates':rates,'free_ladder':ladder,
                   'budget':budget,'free_rate':ladder[budget],
                   'family':'poly' if name in POLY_CAND else 'matrix'}
        print('706 chosen',name,out[name],flush=True)
    return {'tasks':out,'verdict':'706 titration done'}

def mine(name,kref,seed0):
    cnt=Counter(); ns=0; nodes=0
    for dk in (1,2):
        cell,res=run_cell(name,kref+dk,range(seed0,seed0+20),8000,'bias')
        nodes+=sum(cell['nodes_per_seed'])
        for ok,n,sol in res:
            if ok and sol: ns+=1; cnt.update(set(sol))
    return cnt,ns,nodes

def cosine(a,b):
    if a.shape!=b.shape: return 0.0
    a,b=a.ravel(),b.ravel(); return float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))

def stage707():
    tasks=json.load(open('results/round21_706.json'))['tasks']
    counters={}; mining={}
    for i,name in enumerate(tasks):
        cnt,ns,nodes=mine(name,tasks[name]['k_ref'],72000+i*100)
        counters[name]=cnt; mining[name]={'n_solutions':ns,'mining_nodes':nodes,
            'dictionary_idx':[x for x,_ in cnt.most_common(40)]}
        print('707 mined',name,ns,flush=True)
    sol_union={}
    for i,name in enumerate(tasks):
        cell,res=run_cell(name,tasks[name]['k_ref'],range(72100+i*100,72140+i*100),8000,'bias')
        u=set()
        for ok,n,sol in res:
            if ok and sol: u.update(sol)
        sol_union[name]=sorted(u); tasks[name]['pilot_bias_rate']=cell['rate']; print('707 sol',name,len(u),cell['rate'],flush=True)
    pairs=[]
    for fam in ('poly','matrix'):
        names=[n for n in tasks if tasks[n]['family']==fam]
        for X in names:
            sources=[(S,[x for x,_ in counters[S].most_common(40)]) for S in names if S!=X]
            multi=Counter()
            for S in names:
                if S!=X: multi.update(counters[S])
            sources.append(('multi:'+'+'.join(s for s in names if s!=X),
                            [x for x,_ in multi.most_common(40)]))
            for S,Dlist in sources:
                D,Sol=set(Dlist),set(sol_union[X]); P=len(task_data(X)[0])
                c=len(D&Sol)/max(1,len(Sol)); J=len(D&Sol)/max(1,len(D))
                enrich=J/(len(Sol)/P) if Sol else 0.0
                cos=cosine(task_data(S.split(':')[-1].split('+')[0])[4],task_data(X)[4]) if not S.startswith('multi') else 0.0
                pred=bool(c>=0.25 and enrich>=3 and tasks[X]['free_rate']<=0.50 and tasks[X].get('pilot_bias_rate',0)>=0.20)
                pairs.append({'source':S,'test':X,'family':fam,'dict_idx':Dlist,
                    'c_coverage':c,'J':J,'enrichment':enrich,'free_rate':tasks[X]['free_rate'],
                    'budget':tasks[X]['budget'],'k_ref':tasks[X]['k_ref'],'cosine':cos,
                    'similarity_pred_pass':bool(cos>=0.5),'pred_pass':pred,
                    'multi':S.startswith('multi')})
                print('707 pair',S,'->',X,'c',round(c,3),'pred',pred,flush=True)
    return {'mining':mining,'sol_union':sol_union,'pairs':pairs,
            'n_pred_pass':sum(p['pred_pass'] for p in pairs),
            'verdict':'PREDICTIONS FROZEN before migration'}

def spearman(x,y):
    def rank(v):
        order=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
        for pos,i in enumerate(order): r[i]=pos
        return np.array(r,float)
    if len(set(x))<2 or len(set(y))<2: return None
    return float(np.corrcoef(rank(x),rank(y))[0,1])

def stage708():
    s=json.load(open('results/round21_707.json')); out=[]; rand_cache={}
    for p in s['pairs']:
        X=p['test']
        if X not in rand_cache:
            P=len(task_data(X)[0])
            rand_cache[X]=[random.Random(9200+r).sample(range(P),40) for r in range(3)]
        seeds=range(73000,73040)
        cell,_=run_cell(X,p['k_ref'],seeds,p['budget'],'dict_bias',p['dict_idx'])
        rcs=[run_cell(X,p['k_ref'],seeds,p['budget'],'random_dict_bias',rd)[0] for rd in rand_cache[X]]
        rand_rate=statistics.mean([c['rate'] for c in rcs])
        rand_ps=[round(statistics.mean([c['per_seed'][i] for c in rcs])) for i in range(40)]
        spec=cell['rate']-rand_rate; lo=boot_lo(cell['per_seed'],rand_ps)
        actual=bool(spec>=0.20 and lo>0)
        out.append({k:v for k,v in p.items() if k!='dict_idx'}|{
            'dict_rate':cell['rate'],'random_rate':rand_rate,'specificity':spec,
            'ci_lo':lo,'actual_pass':actual,'correct':bool(actual==p['pred_pass']),
            'similarity_correct':bool(actual==p['similarity_pred_pass'])})
        print('708',p['source'],'->',X,'spec',round(spec,3),'actual',actual,'pred',p['pred_pass'],flush=True)
    acc=statistics.mean([o['correct'] for o in out])
    sim=statistics.mean([o['similarity_correct'] for o in out])
    npass=sum(o['actual_pass'] for o in out); maj=max(npass,len(out)-npass)/len(out)
    npred=sum(o['pred_pass'] for o in out); nfail=len(out)-npred
    verdict=('PASS predictive condition map' if acc>=0.80 and acc>maj and acc>sim and npred>=4 and nfail>=4
             else 'FAIL predictive condition map')
    return {'pairs':out,'accuracy':acc,'similarity_accuracy':sim,'majority_accuracy':maj,
            'n_actual_pass':npass,'n_pred_pass':npred,'n_pred_fail':nfail,
            'spearman_c_specificity':spearman([o['c_coverage'] for o in out],[o['specificity'] for o in out]),
            'multi_mean_spec':statistics.mean([o['specificity'] for o in out if o['multi']]),
            'single_mean_spec':statistics.mean([o['specificity'] for o in out if not o['multi']]),
            'verdict':verdict}

def stage709():
    tasks=json.load(open('results/round21_706.json'))['tasks']
    cells=[]
    for name in POLY_CAND:
        for budget in (640,1280,2560):
            probe={}
            for mode in ('grammar','bias','free'):
                c,_=run_cell(name,tasks[name]['k_ref'],range(74000,74020),budget,mode)
                probe[mode]=c['rate']
            chosen=max(probe,key=probe.get)
            formal={}
            for mode in ('grammar','bias','free'):
                c,_=run_cell(name,tasks[name]['k_ref'],range(75000,75040),budget,mode)
                formal[mode]=c['rate']
            best=max(formal,key=formal.get)
            srt=sorted(formal.values(),reverse=True)
            disc=bool(srt[0]-srt[1]>=0.15)
            cells.append({'task':name,'budget':budget,'probe':probe,'chosen':chosen,
                          'formal':formal,'best':best,'discriminative':disc,
                          'hit':bool(chosen==best)})
            print('709',name,budget,probe,chosen,formal,best,disc,flush=True)
    d=[c for c in cells if c['discriminative']]
    verdict=('PASS usage selection' if len(d)>=3 and sum(c['hit'] for c in d)>=math.ceil(2*len(d)/3)
             else 'FAIL/INDETERMINATE usage selection')
    return {'cells':cells,'n_discriminative':len(d),
            'n_hit_discriminative':sum(c['hit'] for c in d),'verdict':verdict}

if __name__=='__main__':
    stage=sys.argv[1]
    fn={'706':stage706,'707':stage707,'708':stage708,'709':stage709}[stage]
    res=fn()
    json.dump(res,open(f'results/round21_{stage}.json','w'),ensure_ascii=False,indent=1,default=str)
    print(stage,'DONE',res['verdict'])
