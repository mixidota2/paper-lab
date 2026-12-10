"""FreshRetailNet reading example; only artificial data, not paper models."""
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import mean
import json

@dataclass(frozen=True)
class Hour:
    slot: int
    promo: bool
    sold: int
    available: bool = True


def estimate(train, row):
    peers = [x.sold for x in train if x.available and (x.slot,x.promo)==(row.slot,row.promo)]
    if not peers:
        raise ValueError("no matching available training hour")
    return Fraction(mean(map(Fraction,peers)))


def recover(row, train, artificially_hidden=False):
    return estimate(train,row) if artificially_hidden or not row.available else Fraction(row.sold)


def errors(reference,predicted):
    if len(reference)!=len(predicted) or not reference or sum(reference)<=0:
        raise ValueError("need aligned observations and a positive denominator")
    residual=[p-y for y,p in zip(reference,predicted,strict=True)]
    return (sum(map(abs,residual))/sum(reference), sum(residual)/sum(reference))


def score_hidden(rows, selected, train):
    # Reject an incorrect validation split instead of inventing a label.
    if any(not rows[i].available for i in selected):
        raise ValueError("real stockout has no observed latent-demand target")
    ref=[Fraction(rows[i].sold) for i in selected]
    pred=[recover(rows[i],train,artificially_hidden=True) for i in selected]
    return errors(ref,pred)


def percent(pair):
    return [round(float(x*100),4) for x in pair]


def artificial():
    # Strictly earlier days; both pipelines use the same observation dates.
    train=[Hour(9,False,2),Hour(16,False,2),Hour(9,True,7),Hour(16,True,5)]
    audit=[Hour(9,True,8),Hour(16,True,6),Hour(16,False,0),Hour(9,True,1,False)]
    hidden=(0,1)
    hiding=percent(score_hidden(audit,hidden,train))
    # In reality sold=1 can mean one sold before the stock ran out; demand is absent.
    past=[(Hour(9,True,1,False),Hour(16,True,5)),(Hour(9,True,2,False),Hour(16,True,5))]
    # Both sampled slots (09:00, 16:00) represent the daytime scoring window.
    # Subsequent seven days: one day with an outage is excluded from scoring.
    future=[(Hour(9,True,8),Hour(16,True,5)),
            (Hour(9,True,7),Hour(16,True,6)),
            (Hour(9,True,1,False),Hour(16,True,5)),
            (Hour(9,True,6),Hour(16,True,5)),
            (Hour(9,True,8),Hour(16,True,4)),
            (Hour(9,True,7),Hour(16,True,5)),
            (Hour(9,True,6),Hour(16,True,7))]
    raw=Fraction(mean([sum(r.sold for r in d) for d in past]))
    filled=mean([sum(recover(r,train) for r in d) for d in past])
    measured=[Fraction(sum(r.sold for r in d)) for d in future if all(r.available for r in d)]
    raw_eval=percent(errors(measured,[raw]*len(measured)))
    fill_eval=percent(errors(measured,[filled]*len(measured)))
    same=([Fraction(10)]*2,[Fraction(7),Fraction(13)],[Fraction(7)]*2)
    explorer={'default':0,'unit':'','label':'1は隠した時間、2は将来の比較、3は偏りの違い',
              'metric':'絶対誤差を合計して実績の合計で割った割合（%）',
              'frames':[
                {'value':1,'bars':[{'label':'隠した2時間の推定','value':hiding[0]}],
                 'note':f'隠す前の販売が分かる2時間を採点しました。符号付きの誤差の割合は{hiding[1]:.2f}%です。'},
                {'value':2,'bars':[{'label':'販売をそのまま使う','value':raw_eval[0]},
                                  {'label':'欠品した時間の値を補う','value':fill_eval[0]}],
                 'note':f'翌日から7日先までのうち、架空の日中2点で欠品しなかった同じ{len(measured)}日を採点しました。'},
                {'value':3,'bars':[{'label':'過大と過小が半々','value':percent(errors(same[0],same[1]))[0]},
                                  {'label':'両方とも過小','value':percent(errors(same[0],same[2]))[0]}],
                 'note':'2条件とも絶対誤差の割合は30%です。符号を残すと、一方は0%、もう一方は−30%です。'}
                ]}
    return {'kind':'synthetic','explorer':explorer,'mask_hidden_hours':list(hidden),'mask_observed_targets':[8,6],
            'mask_wape_wpe':hiding,'true_stockout_target':None,
            'zero_at_available_kept':int(recover(audit[2],train)),
            'estimate_at_stockout':int(recover(audit[3],train)),
            'future_days':len(future),'future_days_scored':len(measured),
            'scored_daily_targets':[int(x) for x in measured],
            'raw_daily_forecast':float(raw),'filled_daily_forecast':float(filled),
            'raw_forecast_wape_wpe':raw_eval,'filled_forecast_wape_wpe':fill_eval,
            'same_wape_different_signs':[percent(errors(same[0],x)) for x in same[1:]],
            'hours_per_day_in_example':2}


if __name__=='__main__':
    p=Path(__file__).with_name('results.json')
    p.write_text(json.dumps(artificial(),ensure_ascii=False,indent=2)+'\n')
    print(p.read_text(),end='')
