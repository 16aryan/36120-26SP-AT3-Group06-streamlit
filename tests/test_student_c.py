"""Student C HTTP, freshness, rendering and full navigation acceptance tests."""
import ast
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import urllib.request

import numpy as np
import pandas as pd
import pytest
import requests
from streamlit.testing.v1 import AppTest

from students import student_c as c

ROOT=Path(__file__).resolve().parents[1]
NOW=datetime(2026,10,25,4,tzinfo=timezone.utc)


def prediction(token="BTC"):
    return {"token":token,"prediction":"Downtrend","confidence":.39,"forecast_horizon":7,
            "as_of_date":"2026-10-24","prediction_date":"2026-10-31","generated_at":NOW.isoformat(),
            "current_trend":"Sideways","features":{"MA5":82240.,"MA20":82827.,"Return20":-.04},
            "feature_sources":{"MA5":"Student B /features","MA20":"Student B /features","Return20":"Student A /features"},
            "peer_services":{"student_a":{"status":"available","peer_date":"2026-10-24"},"student_b":{"status":"available","peer_date":"2026-10-24"}},
            "degraded":False,"feature_coverage":1.,"missing_features":[],"warnings":["Confidence is uncalibrated."]}


def metadata():
    return {"features":c.FEATURES,"labels":c.LABELS,"feature_importance":{"MA5":.1,"MA20":.2,"Return20":.7}}


def market():
    dates=pd.date_range(end=pd.Timestamp(NOW).normalize(),periods=65,freq="D")
    close=np.arange(65,dtype=float)+100
    return pd.DataFrame({"time":dates.astype('int64')//10**9,"date":dates,"open":close-.5,"high":close+1,"low":close-1,"close":close,"vwap":close,"volume":1000.,"count":1})


class Response:
    def __init__(self,body,status=200):self.body,self.status_code=body,status
    def raise_for_status(self):
        if self.status_code>=400:raise requests.HTTPError(response=self)
    def json(self):
        if isinstance(self.body,Exception):raise self.body
        return deepcopy(self.body)


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    # Teammate view tests also cache the shared market loader. Each C test must
    # use its own candles rather than a prior test's live or fallback response.
    c.st.cache_data.clear()
    monkeypatch.setattr(c,"utc_now",lambda:NOW)
    monkeypatch.delenv("STUDENT_C_API_URL",raising=False)
    monkeypatch.delenv("STUDENT_C_REQUEST_TIMEOUT_SECONDS",raising=False)
    yield
    c.st.cache_data.clear()


def mock_http(monkeypatch,body=None):
    calls=[]
    def post(url,json,timeout):
        calls.append((url,json,timeout))
        return Response(body if body is not None else prediction(json['token']))
    def get(url,timeout):
        calls.append((url,None,timeout))
        return Response(metadata())
    monkeypatch.setattr(c.requests,"post",post)
    monkeypatch.setattr(c.requests,"get",get)
    return calls


def page():
    return AppTest.from_string("from students.student_c import render_student_c_page\nrender_student_c_page('BTC')").run(timeout=30)


def test_prediction_http_contract_and_cache(monkeypatch):
    calls=mock_http(monkeypatch)
    first=c.load_prediction('BTC')
    assert c.load_prediction('BTC')==first
    assert calls==[(c.DEFAULT_API_URL+'/predict',{'token':'BTC','forecast_horizon':7},(5,150))]
    c.load_prediction('ETH')
    c.load_prediction('BTC',1)
    assert len(calls)==3


def test_url_and_timeout_configuration(monkeypatch):
    calls=mock_http(monkeypatch)
    monkeypatch.setenv('STUDENT_C_API_URL','https://configured.example/')
    monkeypatch.setenv('STUDENT_C_REQUEST_TIMEOUT_SECONDS','110')
    c.load_prediction('BTC')
    assert calls[0]==('https://configured.example/predict',{'token':'BTC','forecast_horizon':7},(5,110))


@pytest.mark.parametrize('value',['0','NaN','inf','181','invalid'])
def test_invalid_timeout(value,monkeypatch):
    monkeypatch.setenv('STUDENT_C_REQUEST_TIMEOUT_SECONDS',value)
    with pytest.raises(c.APIError):c.request_timeout()


@pytest.mark.parametrize('missing',[['Return20'],['MA5','MA20'],c.FEATURES])
def test_degraded_not_cached_or_presented_healthy(monkeypatch,missing):
    body=prediction()
    for n in missing:body['features'][n]=None
    # Intentionally contradictory server status must not override actual missingness.
    calls=mock_http(monkeypatch,body)
    c.load_prediction('BTC');c.load_prediction('BTC')
    assert len(calls)==2
    app=page()
    assert not app.exception
    assert any('DEGRADED' in x.value for x in app.warning)
    assert next(m.value for m in app.metric if m.label=='Feature coverage')==f'{(3-len(missing))/3:.0%}'
    if 'Return20' in missing:assert any('SEVERE' in x.value for x in app.error)
    if len(missing)==3:assert any('FEATURELESS' in x.value for x in app.error)


def test_healthy_page_and_actual_metadata_importance(monkeypatch):
    calls=mock_http(monkeypatch)
    app=page()
    assert not app.exception
    assert any(m.label=='Observed trend at t' and m.value=='Sideways' for m in app.metric)
    assert any(m.label=='Predicted trend at t+7' and m.value=='Downtrend' for m in app.metric)
    assert any(m.label=='Forecast date (UTC)' and m.value=='2026-10-31' for m in app.metric)
    assert any('underperformed' in m.value and 'uncalibrated' in m.value for m in app.info)
    chart=json.loads(app.get('plotly_chart')[0].proto.spec)
    assert chart['data'][0]['x']==[.1,.2,.7]
    assert chart['data'][0]['y']==['MA5','MA20','Return20']
    assert any(x[0].endswith('/model-metadata') for x in calls)
    assert '2026-10-24' in app.dataframe[0].value.to_string()


@pytest.mark.parametrize('error',[requests.Timeout(),requests.ConnectionError(),ValueError('bad JSON')])
def test_outage_page_no_crash_no_cached_error(monkeypatch,error):
    calls=mock_http(monkeypatch)
    def post(*args,**kwargs):raise error
    if isinstance(error,ValueError):
        monkeypatch.setattr(c.requests,'post',lambda *args,**kwargs:Response(error))
    else:monkeypatch.setattr(c.requests,'post',post)
    app=page()
    assert not app.exception and app.error
    assert not any('Predicted trend' in x.label for x in app.metric)
    mock_http(monkeypatch)
    assert c.load_prediction('BTC')['prediction']=='Downtrend'


@pytest.mark.parametrize('status',[429,500,503])
def test_http_error(monkeypatch,status):
    monkeypatch.setattr(c.requests,'post',lambda *args,**kwargs:Response({},status))
    with pytest.raises(c.APIError,match=str(status)):c.load_prediction('BTC')


@pytest.mark.parametrize('change',[{'prediction':'Buy'},{'token':'ETH'},{'confidence':True},{'confidence':float('nan')},{'confidence':1.2},{'forecast_horizon':1},{'prediction_date':'2026-10-30'},{'generated_at':'bad'},{'generated_at':'2026-10-25T04:00:00'},{'features':None},{'features':{'MA5':0}},{'warnings':'not a list'},{'peer_services':[]},{'peer_services':{'a':[]}}])
def test_invalid_responses_rejected(change):
    body=prediction();body.update(change)
    with pytest.raises(c.APIError):c.validate_prediction(body,'BTC')


@pytest.mark.parametrize('change',[{'generated_at':(NOW-timedelta(minutes=6)).isoformat()}, {'as_of_date':'2026-10-23','prediction_date':'2026-10-30'}, {'generated_at':(NOW+timedelta(minutes=2)).isoformat()}])
def test_stale_hidden(change,monkeypatch):
    body=prediction();body.update(change)
    mock_http(monkeypatch,body)
    app=page()
    assert not app.exception
    assert any('STALE' in x.value for x in app.error)
    assert not app.metric


def test_day_rollover_changes_cache_key(monkeypatch):
    calls=mock_http(monkeypatch)
    c.load_prediction('BTC')
    monkeypatch.setattr(c,'utc_now',lambda:NOW+timedelta(days=1))
    c.load_prediction('BTC')
    assert len(calls)==2


def test_misaligned_peer_date_degraded():
    body=prediction();body['peer_services']['student_a']['peer_date']='2026-10-23'
    assert c.quality(body)['degraded']


def test_stale_response_is_not_cached(monkeypatch):
    body=prediction();body['generated_at']=(NOW-timedelta(minutes=10)).isoformat()
    calls=mock_http(monkeypatch,body)
    c.load_prediction('BTC');c.load_prediction('BTC')
    assert len(calls)==2


def test_metadata_cache_and_refresh(monkeypatch):
    calls=mock_http(monkeypatch)
    c.load_metadata(c.DEFAULT_API_URL);c.load_metadata(c.DEFAULT_API_URL)
    assert len(calls)==1
    c.load_metadata.clear()
    c.load_metadata(c.DEFAULT_API_URL)
    assert len(calls)==2


def test_unknown_token_and_nonobject_json(monkeypatch):
    mock_http(monkeypatch)
    with pytest.raises(c.APIError,match='Unsupported'):c.load_prediction('INVALID')
    monkeypatch.setattr(c.requests,'post',lambda *args,**kwargs:Response([]))
    with pytest.raises(c.APIError,match='schema'):c.load_prediction('BTC')


def test_metadata_errors_do_not_replace_with_invented_values(monkeypatch):
    mock_http(monkeypatch)
    monkeypatch.setattr(c.requests,'get',lambda *args,**kwargs:Response({'feature_importance':{'invented':1}}))
    app=page()
    assert not app.exception
    assert any('Feature importance unavailable' in x.value for x in app.info)
    assert not app.get('plotly_chart')


def test_closed_history_sample_std_no_future_no_mutation():
    raw=market();before=raw.copy(deep=True)
    result=c.historical_context(raw,NOW)
    assert result.date.max().date()==(NOW-timedelta(days=1)).date()
    close=raw.close.iloc[:-1]
    expected=(close/close.shift(1)-1).tail(20).std(ddof=1)*100
    assert result.Volatility20.iloc[-1]==pytest.approx(expected)
    pd.testing.assert_frame_equal(raw,before)
    changed=raw.copy();changed.loc[changed.index[-1],'close']=999999.
    pd.testing.assert_frame_equal(result,c.historical_context(changed,NOW))


def test_missing_history_and_simulated_buffer_are_rejected():
    assert c.historical_context(None).empty
    assert c.historical_context(market().drop(columns='vwap')).empty
    gap=market().drop(60)
    assert pd.isna(c.historical_context(gap,NOW).Volatility20.iloc[-1])


def root_app(monkeypatch, offline_c=False):
    candles=market()
    rows=[[int(r.time),str(r.open),str(r.high),str(r.low),str(r.close),str(r.vwap),str(r.volume),1] for r in candles.itertuples()]
    payload=json.dumps({'error':[],'result':{'XXBTZUSD':rows,'last':0}}).encode()
    class MarketResponse:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self):return payload
    monkeypatch.setattr(urllib.request,'urlopen',lambda *args,**kwargs:MarketResponse())
    calls=mock_http(monkeypatch)
    if offline_c:
        monkeypatch.setattr(c.requests,'post',lambda *args,**kwargs:(_ for _ in ()).throw(requests.ConnectionError()))
    from students import student_a as a, student_b as b, student_d as d
    monkeypatch.setattr(a,'check_api_health',lambda *args:(False,None,{}))
    monkeypatch.setattr(b,'check_health',lambda:(False,None,'offline test'))
    monkeypatch.setattr(d,'load_prediction',lambda token:{'prediction':'Hold','confidence':.5,'prediction_date':'2026-10-24','forecast_date':'2026-10-31','features':{},'feature_sources':{},'class_probabilities':{},'degraded':False})
    monkeypatch.setattr(d,'load_owned_features',lambda token:{'features':{'SMA20Volume':100.,'RelativeVolume':1.2}})
    monkeypatch.setattr(d,'load_metadata',lambda:{'feature_importance_gain':{},'test_metrics':{}})
    return AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30),calls


def test_homepage_four_visuals_and_no_c_network_request(monkeypatch):
    app,calls=root_app(monkeypatch)
    assert not app.exception
    assert len(app.radio[0].options)==5
    assert len(app.get('plotly_chart'))==4
    assert not calls
    titles=[json.loads(x.proto.spec)['layout']['title']['text'] for x in app.get('plotly_chart')]
    assert any('trailing 20-day return volatility' in x for x in titles)
    assert not any('High Volatility Threshold' in x for x in titles)


def test_c_page_through_current_navigation_and_token_switch(monkeypatch):
    app,calls=root_app(monkeypatch)
    app.radio[0].set_value('🟣 Trend Category (Student C)').run(timeout=30)
    assert not app.exception
    assert any(m.label=='Predicted trend at t+7' for m in app.metric)
    assert len(app.get('plotly_chart'))==3
    assert app.session_state['df_market_token']=='BTC'
    app.selectbox(key='main_crypto_token_selector').set_value('ETH').run(timeout=30)
    assert not app.exception
    assert app.session_state['df_market_token']=='ETH'
    assert any(h.value=='🟣 Trend Category — ETH' for h in app.header)
    assert any(payload=={'token':'ETH','forecast_horizon':7} for _,payload,_ in calls)


def test_homepage_market_outage_hides_c_simulated_volatility(monkeypatch):
    import streamlit as st
    st.cache_data.clear()
    app,_=root_app(monkeypatch)
    st.cache_data.clear()
    def offline(*args,**kwargs):
        raise OSError('offline test market')
    monkeypatch.setattr(urllib.request,'urlopen',offline)
    app.run(timeout=30)
    assert not app.exception
    assert len(app.get('plotly_chart'))==3
    assert any('No simulated values are plotted' in x.value for x in app.info)
    assert len(app.radio[0].options)==5
    st.cache_data.clear()


def test_b_healthy_view_preserved_with_c_integration(monkeypatch):
    from students import student_b as b
    app,_=root_app(monkeypatch)
    monkeypatch.setattr(b,'check_health',lambda:(True,12.0,'ok'))
    monkeypatch.setattr(b,'fetch_prediction',lambda token:({
        'prediction':35.,'current_mri':32.,'prediction_date':'2026-10-31',
        'as_of_date':'2026-10-24',
        'prediction_interval':{'coverage':.8,'lower':30.,'upper':40.},
        'explanation':{'anchor_value':32.,'base_value':1.,'contributions':{'Return20':2.}},
        'features':{'Return20':-.04},'feature_sources':{'Return20':'student_a_api'},
        'peer_services':{'student_a':{'status':'available','peer_date':'2026-10-24'}},
    },None))
    monkeypatch.setattr(b,'fetch_metadata',lambda:{'feature_importance':{'Return20':1.}})
    monkeypatch.setattr(b,'fetch_features',lambda token:{
        'features':{'MA5':150.,'MA20':145.,'TrendStrength':.034},'date':'2026-10-24'})
    app.radio[0].set_value('🔴 Market Risk Index (Student B)').run(timeout=30)
    assert not app.exception
    assert any('Market Risk Analytics' in h.value for h in app.header)
    assert len(app.get('plotly_chart'))==4


def test_all_four_tabs_accessible_even_when_c_api_down(monkeypatch):
    app,_=root_app(monkeypatch,offline_c=True)
    options=list(app.radio[0].options)
    for view in options[1:]+options[:1]:
        app.radio[0].set_value(view).run(timeout=30)
        assert not app.exception,view
    app.radio[0].set_value('🟣 Trend Category (Student C)').run(timeout=30)
    assert app.error and not app.exception
    app.radio[0].set_value(options[-1]).run(timeout=30)
    assert any('Trading Opportunity' in h.value for h in app.header)


def test_refresh_retries_healthy_prediction(monkeypatch):
    calls=mock_http(monkeypatch)
    app=page()
    assert len([x for x in calls if x[1] is not None])==1
    app.button(key='student_c_refresh').click().run(timeout=30)
    assert not app.exception
    assert len([x for x in calls if x[1] is not None])==2


def test_no_model_inference_anywhere_in_frontend():
    banned={'xgboost','lightgbm','optuna','joblib','pickle'}
    for path in list((ROOT/'students').glob('*.py'))+list((ROOT/'app').glob('*.py')):
        tree=ast.parse(path.read_text(encoding='utf-8-sig'))
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):assert not any(x.name.split('.')[0] in banned for x in node.names)
            if isinstance(node,ast.ImportFrom):assert (node.module or '').split('.')[0] not in banned
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
                assert node.func.attr not in {'predict','predict_proba','load_model','fit'},str(path)
    assert 'xgboost' not in sys.modules and 'lightgbm' not in sys.modules
