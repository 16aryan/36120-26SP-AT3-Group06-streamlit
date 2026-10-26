"""Read-only live C API integration plus rendering of its actual response."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.request
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from streamlit.testing.v1 import AppTest
from students import student_c as c


def main():
    report={"checked_at_utc":datetime.now(timezone.utc).isoformat(),"api_url":c.api_url(),"network":"real deployed Student C API; no frontend inference"}
    print('Requesting the deployed Student C BTC forecast...',flush=True)
    try:
        body=c.load_prediction('BTC')
        report['prediction']=body
        report['quality']=c.quality(body)
    except c.APIError as exc:
        report['prediction_error']=str(exc)
        body=None
    try:
        meta=c.load_metadata(c.api_url())
        report['metadata']=meta
    except c.APIError as exc:
        report['metadata_error']=str(exc)
        meta=None
    print('Retrieving real Kraken BTC candles for the shared homepage...',flush=True)
    candles=None
    try:
        req=urllib.request.Request('https://api.kraken.com/0/public/OHLC?pair=XXBTZUSD&interval=1440',headers={'User-Agent':'Group06-StudentC-integration-verification'})
        with urllib.request.urlopen(req,timeout=20) as response:
            candles=response.read()
        data=json.loads(candles)
        if data.get('error'):
            raise ValueError(str(data['error']))
        report['market']={'source':'Kraken public OHLC','candles':len(data['result']['XXBTZUSD'])}
    except (OSError,ValueError,KeyError) as exc:
        report['market_error']=str(exc)
        candles=None
    if body is not None and meta is not None:
        # Rendering uses exactly the bodies retrieved above, without extra API load.
        with patch.object(c,'load_prediction',return_value=body),patch.object(c,'load_metadata',return_value=meta):
            app=AppTest.from_string("from students.student_c import render_student_c_page\nrender_student_c_page('BTC')").run(timeout=30)
            report['render']={"exceptions":[str(x.value) for x in app.exception],"metrics":[{"label":m.label,"value":m.value} for m in app.metric],"warnings":[w.value for w in app.warning],"errors":[x.value for x in app.error],"plot_count":len(app.get('plotly_chart'))}
            assert not app.exception, report['render']['exceptions']
        if candles is not None:
            class MarketResponse:
                def __enter__(self):return self
                def __exit__(self,*args):pass
                def read(self):return candles
            # Replay the exact live responses in the real entrypoint; avoid duplicate calls.
            c.st.cache_data.clear()
            with patch.object(urllib.request,'urlopen',return_value=MarketResponse()),patch.object(c,'load_prediction',return_value=body),patch.object(c,'load_metadata',return_value=meta):
                app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
                report['homepage']={'exceptions':[str(x.value) for x in app.exception],'navigation':list(app.radio[0].options),'chart_titles':[json.loads(x.proto.spec)['layout']['title']['text'] for x in app.get('plotly_chart')]}
                assert not app.exception and len(app.radio[0].options)==5
                assert len(app.get('plotly_chart'))==4
                assert any('trailing 20-day return volatility' in title for title in report['homepage']['chart_titles'])
                app.radio[0].set_value('🟣 Trend Category (Student C)').run(timeout=30)
                report['integrated_page']={'exceptions':[str(x.value) for x in app.exception],'metrics':[{'label':m.label,'value':m.value} for m in app.metric],'plot_count':len(app.get('plotly_chart')),'errors':[x.value for x in app.error]}
                assert not app.exception and len(app.get('plotly_chart'))==3
    (ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/student-c-main-live.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('prediction','metadata')},indent=2))


if __name__=='__main__':main()
