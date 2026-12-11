"""Rozszerzenie badania 001: układ polityczny prezydent–rząd."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
YEAR = 365.2425

def run(no_charts=False):
    data, results = ROOT/'data', ROOT/'results'
    results.mkdir(exist_ok=True)
    g = pd.read_csv(data/'governments.csv', parse_dates=['start','end']).merge(
        pd.read_csv(data/'government_camps.csv'), on='government', validate='one_to_one')
    p = pd.read_csv(data/'presidents.csv', parse_dates=['start','end'])
    rows = []
    for a in g.itertuples():
        for b in p.itertuples():
            start, end = max(a.start,b.start), min(a.end,b.end)
            if start < end:
                rows.append(dict(government=a.government,president=b.president,
                    government_camp=a.camp,president_camp=b.camp,start=start,end=end,
                    group='acting' if b.camp=='acting' else ('same' if a.camp==b.camp else 'different')))
    periods = pd.DataFrame(rows).sort_values('start').reset_index(drop=True)
    assert periods.start.iloc[0]==g.start.min() and periods.end.iloc[-1]==g.end.max()
    assert (periods.start.iloc[1:].to_numpy()==periods.end.iloc[:-1].to_numpy()).all()
    def loglevel(file, dates, anchor='mid'):
        q = pd.read_csv(data/file, parse_dates=['quarter_start'])
        s=q.quarter_start; e=s+pd.offsets.QuarterBegin(startingMonth=1)
        x=(s+(e-s)//2).dt.floor('D') if anchor=='mid' else e-pd.Timedelta(days=1)
        days=lambda t: np.asarray(t,dtype='datetime64[ns]').astype('int64')/86400e9
        return np.interp(days(dates),days(x),np.log(q.real_gdp),left=np.nan,right=np.nan)
    def measure(frame,anchor='mid'):
        f=frame.copy(); f['days']=(f.end-f.start).dt.days
        for name,file in [('pl','gdp_poland.csv'),('eu','gdp_eu.csv')]:
            f[name+'_log_growth']=loglevel(file,f.end,anchor)-loglevel(file,f.start,anchor)
            f[name+'_cagr']=100*np.expm1(f[name+'_log_growth']*YEAR/f.days)
        f['delta_eu']=f.pl_cagr-f.eu_cagr
        return f
    periods=measure(periods)
    periods.to_csv(results/'cohabitation_periods.csv',index=False,float_format='%.8f')
    # Kolejne przedziały o tym samym statusie tworzą jeden epizod.
    blocks=periods.groupby(periods.group.ne(periods.group.shift()).cumsum(),sort=False).agg(
        group=('group','first'),start=('start','first'),end=('end','last')).reset_index(drop=True)
    blocks=measure(blocks)
    blocks.to_csv(results/'cohabitation_episodes.csv',index=False,float_format='%.8f')
    def aggregate(label,f):
        out=[]
        for group in ['same','different','acting']:
            x=f[f.group.eq(group)].dropna(subset=['pl_log_growth','eu_log_growth'])
            d=x.days.sum()
            if d==0: continue
            pl,eu=[100*np.expm1(x[k+'_log_growth'].sum()*YEAR/d) for k in ['pl','eu']]
            out.append(dict(test=label,group=group,days=int(d),pl_cagr=pl,eu_cagr=eu,delta_eu=pl-eu))
        return out
    summary=[]
    summary+=aggregate('all',blocks)
    summary+=aggregate('without_ongoing',periods[periods.government.ne('Donald Tusk III')])
    summary+=aggregate('since_buzek',periods[periods.start.ge('1997-10-31')])
    summary+=aggregate('min_episode_180',blocks[blocks.days.ge(180)])
    summary+=aggregate('acting_as_same',blocks.assign(group=blocks.group.replace('acting','same')))
    summary+=aggregate('without_belka',periods[~periods.government.str.startswith('Marek Belka')])
    # Wspólny zakres dla obu konwencji kotwiczenia danych kwartalnych.
    f=blocks.copy(); f['start']=f.start.clip(lower=pd.Timestamp('1995-03-31'))
    summary+=aggregate('common_mid',measure(f))
    summary+=aggregate('common_quarter_end',measure(f,'end'))
    for i,b in blocks.iterrows():
        if b.group!='acting': summary+=aggregate('leave_out_'+str(b.start.date()),blocks.drop(i))
    summary=pd.DataFrame(summary)
    summary.to_csv(results/'cohabitation_summary.csv',index=False,float_format='%.8f')
    print(summary.to_string(index=False,float_format=lambda x:f'{x:.4f}'))
    if not no_charts:
        (ROOT/'charts').mkdir(exist_ok=True)
        chart(summary)

def chart(summary):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.ticker import FuncFormatter
    family='Inter' if any(f.name=='Inter' for f in font_manager.fontManager.ttflist) else 'DejaVu Sans'
    plt.rcParams.update({'font.family':family,'svg.fonttype':'none'})
    bg='#FAF9F6'; ink='#171717'; muted='#555555'
    fig=plt.figure(figsize=(16,10),dpi=100,facecolor=bg)
    fig.text(.05,.92,'Wzrost PKB przy zgodności i kohabitacji',fontsize=36,weight='bold',color=ink)
    fig.text(.05,.865,'Średnioroczny realny wzrost PKB, 7.03.1995–16.08.2026',fontsize=23,color=muted)
    a=fig.add_axes([.29,.29,.62,.44],facecolor=bg)
    a.set_xlim(0,4.7); a.set_ylim(3.0,-.7); a.set_yticks([]); a.set_xticks(range(5))
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{int(x)}%'))
    a.tick_params(axis='x',length=0,labelsize=19,colors=muted,pad=10)
    a.grid(axis='x',color='#DEDDD8');a.set_axisbelow(True)
    for s in a.spines.values():s.set_visible(False)
    for j,(group,label) in enumerate([('same','Ten sam obóz'),('different','Różne obozy')]):
        r=summary[(summary.test=='all')&(summary.group==group)].iloc[0]
        for i,(v,c) in enumerate([(r.pl_cagr,'#193C50'),(r.eu_cagr,'#A5A49D')]):
            y=j*2+i*.65; a.barh(y,v,height=.48,color=c)
            a.text(v+.06,y,f'{v:.2f}'.replace('.',',')+'%',va='center',fontsize=22,color=ink)
        yy=.29+.44*(3.0-(j*2+.325))/3.7
        fig.text(.05,yy+.018,label,fontsize=23,weight='medium',color=ink,va='center')
        fig.text(.05,yy-.022,f'{r.days:,.0f}'.replace(',',' ')+' dni',fontsize=20,color=muted,va='center')
    fig.text(.30,.78,'■  Polska',fontsize=22,color='#193C50')
    fig.text(.48,.78,'■',fontsize=22,color='#A5A49D')
    fig.text(.505,.78,'UE-27',fontsize=22,color=muted)
    delta=summary[summary.test.eq('all')].set_index('group').delta_eu
    fmt=lambda x:f'{x:+.2f}'.replace('.',',')
    fig.text(.05,.19,f'Przewaga Polski nad UE: {fmt(delta["same"])} pkt proc. przy zgodności i {fmt(delta["different"])} pkt proc. przy kohabitacji.',fontsize=20,color=ink)
    fig.text(.05,.105,'Źródło: Eurostat/FRED (13.11.2026), obliczenia własne. Wyłączono 118 dni p.o. prezydenta w 2010 r.',fontsize=16,color=muted)
    fig.text(.05,.065,'Klasyfikacja według zaplecza politycznego; porównanie opisowe, bez wnioskowania przyczynowego.',fontsize=16,color=muted)
    fig.text(.935,.061,'skala',fontsize=29,weight='bold',ha='right',color=ink)
    fig.text(.935,.061,'.',fontsize=29,weight='bold',ha='left',color='#91B62B')
    for ext in ['png','svg']: fig.savefig(ROOT/'charts'/('04-prezydent-rzad.'+ext),facecolor=bg)
    plt.close(fig)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-charts',action='store_true')
    run(parser.parse_args().no_charts)
