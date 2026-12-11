"""Badanie skala. 001: realny PKB za rządów (1995–2026).
Cztery etapy oryginalnego kodu połączone w jeden plik. Zmiany techniczne:
ścieżki względem pliku, oddzielny katalog wyników, przenośny wybór fontu.
Dane i algorytmy obliczeń pozostają bez zmian. Zob. README.md.
"""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
CHARTS = ROOT / "charts"

def poland():
    import pandas as pd
    import numpy as np
    from scipy.stats import pearsonr, spearmanr
    q=pd.read_csv(DATA/'gdp_poland.csv')
    starts=pd.to_datetime(q.quarter_start)
    ends=starts+pd.offsets.QuarterBegin(startingMonth=1)
    # The quarterly flow is represented by its midpoint; dates rounded down to whole days.
    mid=starts+(ends-starts)//2
    mid=mid.dt.floor('D')
    g=pd.read_csv(DATA/'governments.csv',parse_dates=['start','end'])
    def fit(anchor):
        x=anchor.astype('int64').to_numpy()/86400e9
        def level(d):
            t=d.value/86400e9
            if not x[0]<=t<=x[-1]: return np.nan
            return np.exp(np.interp(t,x,np.log(q.real_gdp)))
        out=g.copy()
        out['days']=(out.end-out.start).dt.days
        out['gdp_start']=out.start.map(level);out['gdp_end']=out.end.map(level)
        ratio=out.gdp_end/out.gdp_start
        out['growth_pct']=100*(ratio-1)
        out['cagr_pct']=100*(ratio**(365.2425/out.days)-1)
        out['main_sample']=(out.status=='completed')&(out.days>=180)&out.cagr_pct.notna()
        return out
    out=fit(mid)
    out.to_csv(RESULTS/'results.csv',index=False,float_format='%.8f')
    print(out[['government','start','end','days','growth_pct','cagr_pct','main_sample']].to_string(index=False))
    for label,sub in [('main',out[out.main_sample]),('all completed',out[(out.status=='completed')&out.cagr_pct.notna()])]:
        print(label,len(sub),'Pearson',pearsonr(sub.days,sub.cagr_pct),'Spearman',spearmanr(sub.days,sub.cagr_pct))
    # Sensitivity: shift the anchor to end of quarter, no extrapolation.
    alt=fit(ends-pd.Timedelta(days=1))
    alt.to_csv(RESULTS/'sensitivity_quarter_end.csv',index=False,float_format='%.8f')
    print('alternative',alt[['government','cagr_pct']].to_string(index=False))
    main=out[out.main_sample]
    checks=[]
    for label,sub in [('main',main),('all_completed',out[(out.status=='completed')&out.cagr_pct.notna()]),('min_365_days',main[main.days>=365]),('without_oleksy',main[main.government!='Józef Oleksy']),('quarter_end',alt[alt.main_sample])]:
        checks.append(dict(test=label,n=len(sub),pearson=pearsonr(sub.days,sub.cagr_pct).statistic,spearman=spearmanr(sub.days,sub.cagr_pct).statistic))
    pd.DataFrame(checks).to_csv(RESULTS/'correlation_checks.csv',index=False)
    loo=[dict(excluded=main.loc[i,'government'],pearson=pearsonr(main.drop(i).days,main.drop(i).cagr_pct).statistic) for i in main.index]
    pd.DataFrame(loo).to_csv(RESULTS/'leave_one_out.csv',index=False)

def benchmarks():
    import pandas as pd, numpy as np
    from scipy.stats import pearsonr,spearmanr
    P=DATA
    g=pd.read_csv(RESULTS/'results.csv',parse_dates=['start','end'])
    def interp(dates, vals, target):
        x=np.asarray(dates,dtype='datetime64[ns]').astype('int64')/86400e9
        t=np.asarray(target,dtype='datetime64[ns]').astype('int64')/86400e9
        return np.interp(t,x,np.log(vals),left=np.nan,right=np.nan)
    def calc(dates,vals,start,end):
        return 100*np.expm1((interp(dates,vals,end)-interp(dates,vals,start))*365.2425/((end-start).dt.days))
    def quarter(file):
        q=pd.read_csv(P/file,parse_dates=['quarter_start']); s=q.quarter_start
        return (s+(s+pd.offsets.QuarterBegin(startingMonth=1)-s)//2).dt.floor('D'),q.real_gdp
    pld,plv=quarter('gdp_poland.csv'); eud,euv=quarter('gdp_eu.csv')
    w=pd.read_csv(P/'gdp_world_annual.csv'); ws=pd.to_datetime(w.year.astype(str)+'-01-01'); we=ws+pd.offsets.YearBegin(); wm=(ws+(we-ws)//2).dt.floor('D'); wv=(1+w.growth_pct/100).cumprod()
    for name,dates,values in [('eu',eud,euv),('world',wm,wv),('world_alt',we,wv)]:
        g[name+'_cagr']=calc(dates,values,g.start,g.end)
        g['delta_'+name]=g.cagr_pct-g[name+'_cagr']
    # ongoing world comparison only on same overlapping dates, no extrapolation
    ongoing=g.status.eq('ongoing'); common_end=g.end.where(~ongoing,wm.iloc[-1]); g['world_common_end']=common_end
    for name,dates,values in [('pl',pld,plv),('eu',eud,euv),('world',wm,wv)]:
        g[name+'_common_cagr']=calc(dates,values,g.start,common_end)
    g['mid_year']=((g.start+(g.end-g.start)/2)-pd.Timestamp('1995-01-01')).dt.total_seconds()/86400/365.2425+1995
    def partial(x,y,z):
        Z=np.column_stack([np.ones(len(x)),np.asarray(z).reshape(len(x),-1)]); x=x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]; y=y-Z@np.linalg.lstsq(Z,y,rcond=None)[0];return pearsonr(x,y).statistic
    rows=[]
    for label,sub in [('main',g[g.main_sample]),('all_completed',g[g.status.eq('completed')]),('min_365',g[g.main_sample & (g.days>=365)]),('without_oleksy',g[g.main_sample & ~g.government.eq('Józef Oleksy')])]:
        for metric in ['cagr_pct','delta_eu','delta_world','delta_world_alt']:
            a=sub.dropna(subset=[metric]); rows.append(dict(sample=label,metric=metric,n=len(a),pearson=pearsonr(a.days,a[metric]).statistic,spearman=spearmanr(a.days,a[metric]).statistic))
        for control in [['eu_cagr'],['world_cagr'],['mid_year'],['eu_cagr','mid_year'],['world_cagr','mid_year']]:
            a=sub.dropna(subset=control);rows.append(dict(sample=label,metric='partial:'+ '+'.join(control),n=len(a),pearson=partial(a.days,a.cagr_pct,a[control]),spearman=np.nan))
    g.to_csv(RESULTS/'benchmark_results.csv',index=False,float_format='%.8f'); r=pd.DataFrame(rows);r.to_csv(RESULTS/'benchmark_correlations.csv',index=False)
    print(g[['government','cagr_pct','eu_cagr','world_cagr','delta_eu','delta_world','pl_common_cagr','world_common_cagr']].round(2).to_string(index=False)); print(r.round(3).to_string(index=False))

def robustness():
    import numpy as np
    import pandas as pd
    from scipy.stats import pearsonr, spearmanr, binomtest

    P = DATA
    DAY = 86400e9
    YEAR = 365.2425

    def as_days(x):
        return np.asarray(x, dtype='datetime64[ns]').astype('int64') / DAY

    def quarter(file):
        q = pd.read_csv(P/file, parse_dates=['quarter_start'])
        s = q.quarter_start
        anchor = (s + (s + pd.offsets.QuarterBegin(startingMonth=1) - s)//2).dt.floor('D')
        assert s.is_monotonic_increasing and s.is_unique and (q.real_gdp > 0).all()
        return as_days(anchor), np.log(q.real_gdp.to_numpy())

    w = pd.read_csv(P/'gdp_world_annual.csv')
    ws = pd.to_datetime(w.year.astype(str)+'-01-01'); we=ws+pd.offsets.YearBegin()
    wm=(ws+(we-ws)//2).dt.floor('D')
    series = {'pl':quarter('gdp_poland.csv'), 'eu':quarter('gdp_eu.csv'),
              'world':(as_days(wm), np.log1p(w.growth_pct.to_numpy()/100).cumsum())}

    def cagr(name, start, end):
        x,y=series[name]
        return 100*np.expm1((np.interp(end,x,y,left=np.nan,right=np.nan)-np.interp(start,x,y,left=np.nan,right=np.nan))*YEAR/(end-start))

    def metrics(start,end):
        pl,eu,world=(cagr(k,start,end) for k in ['pl','eu','world'])
        return {'pl':pl,'eu':eu,'world':world,'delta_eu':pl-eu,'delta_world':pl-world}

    g=pd.read_csv(P/'governments.csv',parse_dates=['start','end'])
    assert (g.start.iloc[1:].to_numpy()==g.end.iloc[:-1].to_numpy()).all()
    g=g[g.status.eq('completed')].copy()
    s,e=as_days(g.start),as_days(g.end); d=e-s
    main=d>=180
    base=metrics(s,e)
    old=pd.read_csv(RESULTS/'benchmark_results.csv').query("status=='completed'")
    for m,old_col in [('pl','cagr_pct'),('eu','eu_cagr'),('world','world_cagr'),('delta_eu','delta_eu'),('delta_world','delta_world')]:
        np.testing.assert_allclose(base[m],old[old_col],atol=1e-6)

    # First/second halves: exact midpoint, including half-days. Positive difference = second half faster.
    h=(s+e)/2
    first,second=metrics(s,h),metrics(h,e)
    halves=g.copy();halves['days']=d.astype(int)
    for k in first:
        halves[k+'_first']=first[k];halves[k+'_second']=second[k];halves[k+'_change']=second[k]-first[k]
    halves.to_csv(RESULTS/'halves_results.csv',index=False,float_format='%.8f')
    summary=[]
    for label,mask in [('main',main),('all_completed',d>0),('min_365',d>=365)]:
        for k in ['pl','delta_eu','delta_world']:
            a=(second[k]-first[k])[mask]; a=a[np.isfinite(a)]
            faster=int((a>1e-10).sum()); slower=int((a< -1e-10).sum()); ties=len(a)-faster-slower
            summary.append(dict(sample=label,metric=k,n=len(a),second_faster=faster,first_faster=slower,ties=ties,mean_second_minus_first=np.mean(a),median_second_minus_first=np.median(a),sign_test_p_descriptive=binomtest(faster,faster+slower).pvalue if faster+slower else np.nan))
    pd.DataFrame(summary).to_csv(RESULTS/'halves_summary.csv',index=False)

    # Shift both endpoints by fixed days, preserving the length of each cabinet exactly.
    # Negative shifts are a placebo/lead, not a policy lag. Compare a common sample too.
    lags=[-365,-183,-91,0,91,183,365]
    shifted={lag:metrics(s+lag,e+lag) for lag in lags}
    rows=[];details=[]
    for lag,ms in shifted.items():
        for i,name in enumerate(g.government):
            details.append(dict(lag_days=lag,government=name,days=int(d[i]),**{k:v[i] for k,v in ms.items()}))
    for label,mask in [('main',main),('all_completed',d>0),('min_365',d>=365)]:
        for k in ['pl','delta_eu','delta_world']:
            common=mask & np.logical_and.reduce([np.isfinite(shifted[lag][k]) for lag in lags])
            for lag,ms in shifted.items():
                for sample_type,a in [('available',mask & np.isfinite(ms[k])),('common',common)]:
                    rows.append(dict(sample=label,metric=k,lag_days=lag,sample_type=sample_type,n=int(a.sum()),pearson=pearsonr(d[a],ms[k][a]).statistic,spearman=spearmanr(d[a],ms[k][a]).statistic))
    pd.DataFrame(details).to_csv(RESULTS/'lag_results.csv',index=False)
    pd.DataFrame(rows).to_csv(RESULTS/'lag_correlations.csv',index=False)

    # Threshold sensitivity, no selection based on result.
    rows=[]
    for threshold in [0,30,90,180,270,365,540,730]:
        for k in ['pl','delta_eu','delta_world']:
            a=(d>=threshold)&np.isfinite(base[k]); rows.append(dict(min_days=threshold,metric=k,n=int(a.sum()),pearson=pearsonr(d[a],base[k][a]).statistic,spearman=spearmanr(d[a],base[k][a]).statistic))
    pd.DataFrame(rows).to_csv(RESULTS/'threshold_correlations.csv',index=False)

    # Monte Carlo diagnostic: permute the actual 15 durations, retaining the complete historical window.
    # This conditions on the observed duration distribution, not on a causal null/exchangeability.
    # One-sided fraction as negative as observed, not a formal causal p-value.
    N=100_000;seed=20261211;rng=np.random.default_rng(seed)
    lengths=d[np.argsort(rng.random((N,len(d))),axis=1)]
    ends=s[0]+np.cumsum(lengths,axis=1); starts=ends-lengths
    assert np.all(ends[:,-1]==e[-1])
    null=metrics(starts,ends)

    def corr_rows(x,y,mask):
        n=mask.sum(axis=1,keepdims=True)
        xc=np.where(mask,x-np.where(mask,x,0).sum(axis=1,keepdims=True)/n,0)
        yc=np.where(mask,y-np.where(mask,y,0).sum(axis=1,keepdims=True)/n,0)
        return (xc*yc).sum(axis=1)/np.sqrt((xc**2).sum(axis=1)*(yc**2).sum(axis=1))
    rows=[];samples={}
    for label,th in [('main',180),('all_completed',0),('min_365',365)]:
        for k in ['pl','delta_eu','delta_world']:
            a=d>=th; observed=pearsonr(d[a],base[k][a]).statistic
            simulated=corr_rows(lengths,null[k],lengths>=th)
            q=np.quantile(simulated,[.025,.05,.5,.95,.975]); freq=np.mean(simulated<=observed)
            rows.append(dict(sample=label,metric=k,n=int(a.sum()),simulations=N,seed=seed,observed=observed,mean=simulated.mean(),q025=q[0],q05=q[1],median=q[2],q95=q[3],q975=q[4],fraction_at_least_as_negative=freq,mc_se=np.sqrt(freq*(1-freq)/N)))
            samples[label+'_'+k]=simulated
    pd.DataFrame(rows).to_csv(RESULTS/'permutation_summary.csv',index=False)
    np.savez_compressed(RESULTS/'permutation_samples.npz',**samples)

    for f in ['halves_summary.csv','lag_correlations.csv','threshold_correlations.csv','permutation_summary.csv']:
        a=pd.read_csv(RESULTS/f)
        if f=='lag_correlations.csv': a=a.query("sample=='main' and sample_type=='available'")
        print('\n'+f+'\n'+a.round(4).to_string(index=False))

def charts():
    import pandas as pd, numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    from matplotlib.ticker import FuncFormatter
    from matplotlib.patches import Rectangle
    # Inter is optional; use the installed system font, not a local absolute path.
    try:
        fm.findfont('Inter', fallback_to_default=False)
        family = 'Inter'
    except ValueError:
        family = 'DejaVu Sans'
        print('Brak fontu Inter; wykresy zostaną wygenerowane w DejaVu Sans.')
    plt.rcParams.update({'font.family':family,'svg.fonttype':'none','axes.unicode_minus':False,'savefig.dpi':100})
    BG='#FAF9F6'; INK='#171717'; MUT='#555555'; GRID='#DEDDD8'; BLUE='#456B80'; DARK='#193C50'; GRAY='#A5A49D'; LIME='#91B62B'
    g=pd.read_csv(RESULTS/'benchmark_results.csv',parse_dates=['start','end'])
    r=pd.read_csv(RESULTS/'threshold_correlations.csv')

    def fmt(v,n=2,plus=False):
        return (('+' if plus and v>0 else '')+f'{v:.{n}f}').replace('.',',').replace('-','−')

    def base(title,sub,h=16):
        f=plt.figure(figsize=(16,h),dpi=100,facecolor=BG)
        f.text(.05,1-.045*16/h,title,fontsize=36 if h==16 else 34,weight='bold',color=INK,va='top')
        f.text(.05,1-.105*16/h,sub,fontsize=22,color=MUT,va='top',linespacing=1.35)
        f.text(.95,.04*16/h,'skala',ha='right',va='baseline',fontsize=33,weight='bold',color=INK)
        f.text(.95,.04*16/h,'.',ha='left',va='baseline',fontsize=33,weight='bold',color=LIME)
        return f

    def save(f,name):
        for ext in ['png','svg']: f.savefig(CHARTS/f'{name}.{ext}',facecolor=BG,dpi=100)
        plt.close(f)

    def ranking(metric,name,title,sub,lim,ticks):
        f=base(title,sub)
        a=f.add_axes([.46,.235,.46,.59],facecolor=BG)
        main=g[g.main_sample].sort_values(metric,ascending=False)
        extra=g[~g.main_sample].sort_values('start')
        a.set_ylim(16.55,-.7); a.set_xlim(*lim)
        a.set_xticks(ticks); a.set_yticks([]); a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,0)))
        a.tick_params(axis='x',labelsize=19,colors=MUT,length=0,pad=12); a.set_axisbelow(True); a.grid(axis='x',color=GRID,linewidth=1)
        for sp in a.spines.values(): sp.set_visible(False)
        a.axvline(0,color=GRAY,lw=1.4,zorder=1)
        def row(y,row,main=True):
            val=row[metric]; color=BLUE if main else GRAY
            a.barh(y,val,height=.59,color=color,zorder=2)
            suffix='%' if metric=='cagr_pct' else ''
            a.text(val+(.12 if val>=0 else -.12),y,fmt(val,2,metric!='cagr_pct')+suffix,ha='left' if val>=0 else 'right',va='center',color=INK,fontsize=21,weight='medium')
            label=row.government
            if row.status=='ongoing': label+='*'
            yf=a.transData.transform((0,y))[1]/f.bbox.height
            f.text(.05,yf,label,ha='left',va='center',fontsize=22 if len(label)<23 else 20,color=INK)
            years=f'{row.start.year}–{row.end.year}' if row.start.year!=row.end.year else str(row.start.year)
            f.text(.285,yf,years,ha='left',va='center',fontsize=18,color=MUT)
            f.text(.435,yf,f'{row.days:,}'.replace(',',' '),ha='right',va='center',fontsize=19,color=MUT)
        f.text(.05,.845,'Gabinet',fontsize=17,color=MUT,weight='medium'); f.text(.285,.845,'Lata',fontsize=17,color=MUT,weight='medium'); f.text(.435,.845,'Dni',ha='right',fontsize=17,color=MUT,weight='medium')
        for i,(_,rr) in enumerate(main.iterrows()): row(i,rr)
        ysep=12.95
        yf=a.transData.transform((0,ysep))[1]/f.bbox.height
        f.add_artist(plt.Line2D([.05,.95],[yf,yf],transform=f.transFigure,color=GRID,lw=1))
        # Separate rows below a rule; short cabinets and ongoing cabinet not ranked.
        for i,(_,rr) in enumerate(extra.iterrows()): row(14+i,rr,False)
        f.text(.05,.16,'Szare słupki: gabinety poniżej 180 dni i obecny rząd (poza rankingiem).',fontsize=20,color=MUT)
        f.text(.05,.135,'* Tusk III: wynik częściowy do umownego środka III kw. 2026 (16.08.2026).',fontsize=20,color=MUT)
        f.text(.05,.087,'Źródło: Eurostat przez FRED (wersja z 13.11.2026), obliczenia własne.',fontsize=18,color=MUT)
        f.text(.05,.061,'PKB wyrównany sezonowo; interpolacja geometryczna. Bez wnioskowania przyczynowego.',fontsize=17,color=MUT)
        save(f,name)

    ranking('cagr_pct','01-ranking-pkb','Za których rządów Polska rosła najszybciej?', 'Średnioroczny realny wzrost PKB, 1995–2026 · %', (0,9.5),[0,2,4,6,8])
    ranking('delta_eu','02-ranking-ue','Kiedy Polska najbardziej wyprzedzała UE?', 'Różnica średniorocznego wzrostu realnego PKB Polski i UE-27, 1995–2026 · pkt proc.', (-1.6,7.8),[-1,0,2,4,6])

    f=base('Czy dłuższe rządy wiążą się z wolniejszym wzrostem?', 'Korelacja Pearsona między liczbą dni rządzenia a średniorocznym wzrostem',10)
    a=f.add_axes([.25,.25,.68,.49],facecolor=BG)
    a.set_xlim(-1,0.12); a.set_ylim(8.7,-.85)
    a.set_yticks([]); a.set_xticks([-1,-.75,-.5,-.25,0]); a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
    a.grid(axis='x',color=GRID); a.set_axisbelow(True); a.axvline(0,color=GRAY,lw=1.5)
    a.tick_params(axis='x',labelsize=18,length=0,pad=10,colors=MUT)
    for sp in a.spines.values(): sp.set_visible(False)
    colors=[DARK,BLUE,GRAY]
    for j,(th,lab) in enumerate([(180,'Min. 180 dni (13)'),(365,'Min. 365 dni (11)'),(0,'Wszystkie (15)')]):
        for i,(m,ml) in enumerate([('pl','Polska'),('delta_world','PL ponad świat'),('delta_eu','PL ponad UE')]):
            val=r[(r.min_days==th)&(r.metric==m)].pearson.iloc[0]; y=j*3.1+i*.7
            a.barh(y,val,height=.51,color=colors[i]); a.text(val-.018,y,fmt(val,2),ha='right',va='center',fontsize=20,color=INK)
        yf=a.transData.transform((0,j*3.1+.7))[1]/f.bbox.height
        f.text(.05,yf,lab,fontsize=23,color=INK,va='center')
    for i,(c,t) in enumerate(zip(colors,['Polska','Polska minus świat','Polska minus UE'])):
        x=[.25,.43,.70][i]; f.add_artist(Rectangle((x,.772),.017,.020,transform=f.transFigure,color=c)); f.text(x+.024,.782,t,va='center',fontsize=19,color=MUT)
    f.text(.05,.13,'Im bliżej −1, tym silniejsza ujemna zależność. Wartość bliska 0 oznacza słabą zależność liniową.',fontsize=20,color=MUT)
    f.text(.05,.085,'Źródło: Eurostat (FRED, 13.11.2026), Bank Światowy (WDI przez Groundfact), obliczenia własne.',fontsize=17,color=MUT)
    f.text(.05,.058,'Tylko zakończone gabinety. Dane światowe roczne; zależność nie oznacza przyczynowości.',fontsize=17,color=MUT)
    save(f,'03-korelacje')

def main():
    parser = argparse.ArgumentParser(description="Odtwórz badanie skala. 001 na zapisanej wersji danych.")
    parser.add_argument("--no-charts", action="store_true", help="Przelicz wyniki bez nadpisywania załączonych grafik.")
    args = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)
    poland()
    benchmarks()
    robustness()
    if not args.no_charts:
        charts()


if __name__ == "__main__":
    main()
