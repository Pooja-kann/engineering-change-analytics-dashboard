"""Run with: streamlit run src/dashboard.py"""
from __future__ import annotations
import sys
from datetime import date
from pathlib import Path
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from metrics import connection, filters_sql, summary, table

st.set_page_config(page_title='Engineering Change | Analytics', page_icon='📊', layout='wide')
st.markdown('''<style>
.block-container {padding-top:1.8rem; max-width:1550px;}
[data-testid="stMetric"] {background:#f3f6fb;border:1px solid #e2e8f0;padding:15px;border-radius:12px;}
[data-testid="stMetricLabel"]{color:#46556b;}
</style>''', unsafe_allow_html=True)
st.title('Engineering Change Analytics')
st.caption('Synthetic PLM-inspired portfolio data · Snapshot-based analysis · Not affiliated with Mitsubishi Heavy Industries')
if not (ROOT / 'data/engineering_changes.sqlite').exists():
    st.error('Database missing. Run: python src/generate_data.py')
    st.stop()
conn = connection()
with st.sidebar:
    st.header('Filters')
    as_of = st.date_input('As-of date', value=date(2026, 11, 29), max_value=date(2026, 11, 29))
    plants = st.multiselect('Plant', ['Orion', 'Atlas', 'Summit'])
    priorities = st.multiselect('Priority', ['Low', 'Medium', 'High', 'Critical'])
    categories = st.multiselect('Change category', sorted(table(conn, 'SELECT DISTINCT category FROM changes')['category']))
    st.divider()
    st.caption('Review duration = assigned → approved. Closure rate = closed / submitted. Overdue = action still open at as-of with due date strictly before as-of.')
where, params = filters_sql(plants, priorities, categories)
where += ' AND c.submitted_at <= ?'
cutoff = as_of.isoformat()+'T23:59:59'
params.append(cutoff)
metrics = summary(conn, as_of, plants, priorities, categories)
a,b,c,d,e = st.columns(5)
a.metric('Submitted changes', f"{metrics['total_changes']:,}")
b.metric('Closure rate', f"{metrics['closure_rate']:.1%}")
c.metric('Avg approval cycle', f"{metrics['avg_approval_days']:.1f} d" if metrics['avg_approval_days'] is not None else 'N/A')
d.metric('Open actions', f"{metrics['open_actions']:,}")
e.metric('Overdue actions', f"{metrics['overdue_actions']:,}")
selected_ids = f'SELECT c.change_id FROM changes c WHERE {where}'
monthly = table(conn, f'''SELECT strftime('%Y-%m',c.submitted_at) month, COUNT(*) submitted,
 SUM(CASE WHEN c.closed_at <= ? THEN 1 ELSE 0 END) closed
 FROM changes c WHERE {where} GROUP BY 1 ORDER BY 1''', [cutoff]+params)
status = table(conn, f'''SELECT CASE WHEN c.closed_at <= ? THEN 'Closed'
 WHEN c.approved_at <= ? THEN 'Approved (open)' WHEN c.status='Rejected' THEN 'Rejected'
 ELSE 'In review' END state, COUNT(*) count
 FROM changes c WHERE {where} GROUP BY 1''', [cutoff,cutoff]+params)
left,right=st.columns([1.55,1])
with left:
    st.subheader('Submission and closure volume')
    if len(monthly):
        long = monthly.melt('month', value_vars=['submitted','closed'], var_name='Measure', value_name='Changes')
        st.plotly_chart(px.line(long,x='month',y='Changes',color='Measure',markers=True,
                                color_discrete_sequence=['#316ac5','#16a085']), use_container_width=True)
with right:
    st.subheader('Lifecycle status distribution')
    if len(status):
        st.plotly_chart(px.pie(status,values='count',names='state',hole=.58,
                               color_discrete_sequence=['#316ac5','#16a085','#f4b942','#dd6b62']),use_container_width=True)
review = table(conn, f'''SELECT a.department,
 ROUND(AVG(CASE WHEN a.decision='Approved' AND a.decided_at <= ? THEN julianday(a.decided_at)-julianday(a.assigned_at) END),1) avg_review_days,
 SUM(CASE WHEN a.assigned_at <= ? AND (a.decided_at IS NULL OR a.decided_at > ?) THEN 1 ELSE 0 END) pending_reviews
 FROM approvals a WHERE a.change_id IN ({selected_ids}) GROUP BY a.department''',
 [cutoff,cutoff,cutoff]+params)
open_actions = table(conn, f'''SELECT a.department,
 SUM(CASE WHEN a.opened_at <= ? AND (a.completed_at IS NULL OR a.completed_at > ?) THEN 1 ELSE 0 END) open_actions,
 SUM(CASE WHEN a.opened_at <= ? AND (a.completed_at IS NULL OR a.completed_at > ?) AND a.due_at < ? THEN 1 ELSE 0 END) overdue_actions
 FROM actions a WHERE a.change_id IN ({selected_ids}) GROUP BY a.department''',
 [cutoff,cutoff,cutoff,cutoff,as_of.isoformat()+'T00:00:00']+params)
left,right=st.columns(2)
with left:
    st.subheader('Approval bottlenecks by department')
    plot=review.dropna(subset=['avg_review_days']).sort_values('avg_review_days')
    if len(plot):
        st.plotly_chart(px.bar(plot,x='avg_review_days',y='department',orientation='h',
                               labels={'avg_review_days':'Avg approved review days','department':''},
                               color='avg_review_days',color_continuous_scale='Blues'),use_container_width=True)
with right:
    st.subheader('Open / overdue actions by department')
    if len(open_actions):
        long=open_actions.melt('department',var_name='Type',value_name='Actions')
        st.plotly_chart(px.bar(long,x='department',y='Actions',color='Type',barmode='group',
                               color_discrete_sequence=['#316ac5','#e89839']),use_container_width=True)
st.subheader('Department workload detail')
if len(review):
    st.dataframe(review.merge(open_actions,on='department',how='outer').fillna(0).sort_values('pending_reviews',ascending=False),
                 use_container_width=True,hide_index=True)
st.subheader('Engineering change register')
changes=table(conn, f'''SELECT c.change_id,c.title,c.plant,c.priority,c.category,c.lead_department,c.status,
 substr(c.submitted_at,1,10) submitted_date,
 substr(c.approved_at,1,10) approved_date,
 substr(c.closed_at,1,10) closed_date
 FROM changes c WHERE {where} ORDER BY c.submitted_at DESC''', params)
st.dataframe(changes,use_container_width=True,hide_index=True)
st.download_button('Download filtered change register (CSV)',changes.to_csv(index=False).encode('utf-8'),
                   'engineering_change_register.csv','text/csv')
st.caption('All names, facilities, records, and identifiers are fictional. Rates depend on the selected snapshot and cohort.')
