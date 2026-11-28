from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='RBI Policy Impact Monitor', page_icon='📊', layout='wide')
@st.cache_data
def load():
    return (pd.read_csv(ROOT/'events.csv',parse_dates=['date']), pd.read_csv(ROOT/'event_returns.csv',parse_dates=['date']), pd.read_csv(ROOT/'tests.csv'))
e,d,t=load()
colors={'Public':'#B58A48','Private':'#167D83','Cut':'#B85C62','Hike':'#167D83','Hold':'#8795A5'}
def chart(fig):
    fig.update_layout(template='plotly_white',margin=dict(l=15,r=15,t=45,b=15),legend_title_text='',font=dict(color='#26374A'))
    st.plotly_chart(fig,use_container_width=True)
def table(df):
    st.dataframe(df,hide_index=True,use_container_width=True)
st.title('RBI Policy Impact Monitor')
st.caption('THE RBI RIPPLE EFFECT  /  INDIA  /  2020–2025')
st.sidebar.header('Research explorer')
page=st.sidebar.radio('Section',['Policy overview','Return & risk','Statistical research lab','Bank comparison','Methodology & sources'])
w=st.sidebar.selectbox('Event window',[1,0,3],format_func=lambda x:f'{2*x+1} trading day(s) · [{-x}, +{x}]')
metric=st.sidebar.selectbox('Return measure',['car_pct','compounded_difference_pct'],format_func=lambda x:'Sum of daily adjusted returns' if x=='car_pct' else 'Compounded return difference')
years=st.sidebar.slider('Announcement years',2020,2025,(2020,2025))
decisions=st.sidebar.multiselect('Policy decisions',['Cut','Hike','Hold'],default=['Cut','Hike','Hold'])
banks=st.sidebar.multiselect('Banks',sorted(d.bank.unique()),default=sorted(d.bank.unique()))
f=d[(d.window==w)&d.date.dt.year.between(*years)&d.decision.isin(decisions)&d.bank.isin(banks)].copy()
f['Return (pp)']=f[metric]
calendar=e[e.date.dt.year.between(*years)&e.decision.isin(decisions)]
st.caption('Returns in percentage points (pp) relative to Nifty 50; not causal estimates. Primary window: −1 to +1 trading days.')
if page=='Methodology & sources':
    st.markdown((ROOT/'abstract.md').read_text())
    st.subheader('Method and limitations')
    st.markdown('Daily adjusted stock-price returns minus Nifty 50 price-index returns are summed across each event window. The alternative measure subtracts compounded benchmark returns from compounded stock returns. Inference uses equal-weight event-level means and paired public/private differences; Pearson correlation uses signed repo changes. Nominal 95% intervals and 5% significance; sensitivity tests are exploratory. Events are assumed independent; small samples, outliers and overlapping news may affect inference. Stock prices were supplied from Yahoo Finance and not independently exchange-verified. Dividend-adjusted stock prices versus a price-only benchmark create a consistency limitation. Policy expectations are not observed. Six selected banks are not representative of the entire sector. No causal or market-efficiency claim is made.')
    table(e[['date','repo_rate','change_bps','decision','source_url']])
    st.download_button('Download event calendar',e.to_csv(index=False),'events.csv','text/csv')
    st.stop()
if page=='Statistical research lab':
    st.info('Inference uses the full six-bank sample, independent of year, bank and decision filters. Window and return measure filters apply.')
    sample=st.radio('Sensitivity sample',['all','exclude_2020'],format_func=lambda x:'All announcements' if x=='all' else 'Exclude 2020',horizontal=True)
    q=t[(t.window==w)&(t.metric==metric)&(t['sample']==sample)].copy()
    for row in q.itertuples():
        st.subheader(row.test)
        a,b,c=st.columns(3); a.metric('Estimate (r)' if row.test=='Correlation' else 'Estimate (pp)',f'{row.estimate:.3f}'); b.metric('p-value',f'{row.p:.3f}'); c.metric('Events',row.n)
        st.write(f'95% confidence interval: [{row.ci_low:.3f}, {row.ci_high:.3f}]. '+('Reject null at nominal 5%.' if row.p<.05 else 'Fail to reject null at 5%; this does not prove no effect.'))
        fig=go.Figure(go.Scatter(x=[row.estimate],y=[row.test],mode='markers',error_x=dict(type='data',symmetric=False,array=[row.ci_high-row.estimate],arrayminus=[row.estimate-row.ci_low]),marker=dict(size=12,color='#167D83')));fig.add_vline(x=0,line_dash='dash');fig.update_layout(height=150,xaxis_title='Correlation r' if row.test=='Correlation' else 'Percentage points');chart(fig)
    z=d[(d.window==w)].copy();z=z if sample=='all' else z[z.date.dt.year!=2020];z=z.groupby(['date','change_bps','decision'],as_index=False)[metric].mean();chart(px.scatter(z,x='change_bps',y=metric,color='decision',color_discrete_map=colors,hover_data=['date'],labels={'change_bps':'Repo change (bps)',metric:'Event mean (pp)'},title='Policy change vs event-level return'))
    table(q.round(4));st.stop()
if f.empty:
    st.warning('No observations match these filters. Select at least one bank and decision.');st.stop()
a,b,c,h=st.columns(4);a.metric('Policy events',f.date.nunique());b.metric('Banks',f.bank.nunique());c.metric('Bank-event rows',len(f));h.metric('Mean return',f'{f[metric].mean():+.3f} pp')
if page=='Policy overview':
    chart(px.line(e,x='date',y='repo_rate',line_shape='hv',markers=True,title='Full policy timeline (all events)',labels={'repo_rate':'Repo rate (%)','date':'Announcement'}))
    counts=calendar.decision.value_counts().rename_axis('decision').reset_index(name='Events');chart(px.bar(counts,x='decision',y='Events',color='decision',color_discrete_map=colors,title='Selected policy decisions'))
    z=f.groupby('decision',as_index=False)[metric].mean();chart(px.bar(z,x='decision',y=metric,color='decision',color_discrete_map=colors,title='Mean market-adjusted return by decision',labels={metric:'Return (pp)'}));table(calendar[['date','repo_rate','change_bps','decision']])
elif page=='Return & risk':
    chart(px.histogram(f,x='Return (pp)',color='sector',color_discrete_map=colors,barmode='overlay',opacity=.65,title='Return distribution'))
    chart(px.box(f,x='sector',y='Return (pp)',color='sector',color_discrete_map=colors,points='outliers',title='Ownership-group return spread'))
    summary=f.groupby('sector')[metric].agg(['count','mean','std','var','skew',pd.Series.kurt]).reset_index().rename(columns={'kurt':'excess kurtosis'});table(summary.round(4));st.caption('Variance in pp²; standard deviation in pp. Descriptive statistics pool bank-event observations, not independent inferential samples.')
elif page=='Bank comparison':
    z=f.groupby(['bank','sector'],as_index=False)[metric].agg(['mean','std']).reset_index();chart(px.bar(z,x='bank',y='mean',color='sector',color_discrete_map=colors,title='Mean return by bank',labels={'mean':'Return (pp)'}));chart(px.bar(z,x='bank',y='std',color='sector',color_discrete_map=colors,title='Return variability by bank',labels={'std':'Standard deviation (pp)'}))
    pivot=f.pivot(index='bank',columns='date',values=metric);fig=go.Figure(go.Heatmap(z=pivot.values,x=pivot.columns.strftime('%Y-%m-%d'),y=pivot.index,colorscale='RdBu',reversescale=True,zmid=0,colorbar=dict(title='pp')));fig.update_layout(title='Bank × announcement heatmap',height=400);chart(fig)
    table(f[['date','bank','sector','decision','Return (pp)']].round(4))
st.download_button('Download filtered event returns',f.to_csv(index=False),'filtered_returns.csv','text/csv')
st.caption('Research dataset • exploratory analysis • see Methodology & sources for limitations.')
