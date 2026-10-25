"""Read-only live C API integration plus rendering of its actual response."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from streamlit.testing.v1 import AppTest
from students import student_c as c


def main():
    report={"checked_at_utc":datetime.now(timezone.utc).isoformat(),"api_url":c.api_url(),"network":"real deployed Student C API; no frontend inference"}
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
    if body is not None and meta is not None:
        # Rendering uses exactly the bodies retrieved above, without extra API load.
        with patch.object(c,'load_prediction',return_value=body),patch.object(c,'load_metadata',return_value=meta):
            app=AppTest.from_string("from students.student_c import render_student_c_page\nrender_student_c_page('BTC')").run(timeout=30)
            report['render']={"exceptions":[str(x.value) for x in app.exception],"metrics":[{"label":m.label,"value":m.value} for m in app.metric],"warnings":[w.value for w in app.warning],"errors":[x.value for x in app.error],"plot_count":len(app.get('plotly_chart'))}
            assert not app.exception, report['render']['exceptions']
    (ROOT/'reports/stage4-live.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('prediction','metadata')},indent=2))


if __name__=='__main__':main()
