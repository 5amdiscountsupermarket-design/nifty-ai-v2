def analyze_market(nifty,nifty_change,ce,ce_change,pe,pe_change,trend,nv,coi,poi,cv,pv,s1,s2,r1,r2,rsi,vwap,iv,expiry_days):
    bull=0; bear=0; reasons=[]
    if trend=="Up": bull+=2; reasons.append("NIFTY 5-minute trend is Up.")
    elif trend=="Down": bear+=2; reasons.append("NIFTY 5-minute trend is Down.")
    else: reasons.append("NIFTY trend is sideways.")
    if nifty_change>0: bull+=1; reasons.append("NIFTY day change is positive.")
    elif nifty_change<0: bear+=1; reasons.append("NIFTY day change is negative.")
    if ce_change>1 and pe_change<-1:
        bull+=2; reasons.append("CE rising and PE falling: bullish premium confirmation.")
    elif ce_change<-1 and pe_change>1:
        bear+=2; reasons.append("CE falling and PE rising: bearish premium confirmation.")
    else: reasons.append("CE/PE premium confirmation is mixed.")
    if nv=="Higher":
        if trend=="Up": bull+=1
        elif trend=="Down": bear+=1
        reasons.append("NIFTY volume is above its recent average.")
    if cv=="Higher" and ce_change>0: bull+=1
    if pv=="Higher" and pe_change>0: bear+=1
    if coi>5 and ce_change<0:
        bear+=1; reasons.append("CE OI up while CE premium down may indicate call writing; confirm with context.")
    elif coi<-5 and ce_change>0:
        bull+=1; reasons.append("CE OI down while CE premium up may indicate short covering.")
    if poi>5 and pe_change<0:
        bull+=1; reasons.append("PE OI up while PE premium down may indicate put writing; confirm with context.")
    elif poi<-5 and pe_change>0:
        bear+=1; reasons.append("PE OI down while PE premium up may indicate put short covering.")
    if vwap=="Above": bull+=1
    elif vwap=="Below": bear+=1
    if rsi>=55: bull+=1
    elif rsi<=45: bear+=1
    if iv=="Falling": reasons.append("IV falling can pressure both CE and PE premiums.")
    elif iv=="Rising": reasons.append("IV rising can support both premiums; spot direction still matters.")
    near_s=min(abs(nifty-s1),abs(nifty-s2))<=10
    near_r=min(abs(nifty-r1),abs(nifty-r2))<=10
    if near_s: reasons.append("NIFTY is near support; wait for bounce or breakdown confirmation.")
    if near_r: reasons.append("NIFTY is near resistance; wait for breakout or rejection confirmation.")
    bull=min(10,bull); bear=min(10,bear)
    if expiry_days==0: reasons.append("Expiry day: theta and intraday volatility risk are elevated.")
    if abs(bull-bear)<=1 or max(bull,bear)<4:
        signal="HOLD"; agreement="Low / mixed"
    elif bull>bear and bull>=5 and not near_r:
        signal="BUY CE"; agreement="Bullish alignment"
    elif bear>bull and bear>=5 and not near_s:
        signal="BUY PE"; agreement="Bearish alignment"
    else:
        signal="HOLD"; agreement="Needs confirmation near key level"
    return {"signal":signal,"bull":bull,"bear":bear,"agreement":agreement,"reasons":reasons}

def simulate_trailing(prices,entry,initial_distance=10.0,step=10.0):
    if not prices: raise ValueError("Enter at least one premium.")
    sl=max(0.0,entry-initial_distance); peak=entry; exited=False; rows=[]
    for i,p in enumerate(prices,1):
        if not exited:
            peak=max(peak,p)
            n=int(max(0.0,peak-entry)//step)
            sl=max(sl,max(0.0,entry-initial_distance+n*step))
            status="OPEN"
            if p<=sl: status="STOP HIT"; exited=True
        else: status="AFTER EXIT"
        rows.append({"step":i,"premium":p,"peak":peak,"trailing_sl":sl,"status":status})
    return rows

def backtest_csv(df):
    required={"timestamp","nifty","ce_ltp","pe_ltp"}
    missing=required-set(df.columns)
    if missing: raise ValueError("Missing columns: "+", ".join(sorted(missing)))
    out=df.copy()
    out["nifty_change"]=out["nifty"].diff()
    out["ce_change_pct"]=out["ce_ltp"].pct_change()*100
    out["pe_change_pct"]=out["pe_ltp"].pct_change()*100
    out["educational_bias"]="HOLD / mixed"
    out.loc[(out.nifty_change>0)&(out.ce_change_pct>0)&(out.pe_change_pct<0),"educational_bias"]="Bullish alignment"
    out.loc[(out.nifty_change<0)&(out.ce_change_pct<0)&(out.pe_change_pct>0),"educational_bias"]="Bearish alignment"
    counts=out.educational_bias.value_counts().to_dict()
    return {"rows":int(len(out)),"alignment_counts":counts,"warning":"Not a profitability backtest; excludes fills, fees, slippage, IV history and Greeks."},out
