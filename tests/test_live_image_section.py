from tools.image_benchmark_dashboard import render_section

def report(benchmark='phyeditbench', score=7.9):
    return {'image_benchmarks': {'updated_utc':'2026-12-04T08:21:00Z','benchmarks':[
        {'id':benchmark,'title':'image task','description':'description','full_cases':238,
         'models':[{'label':'Model <unsafe>','expected':238,'counts':{'complete':238},
                    'evaluation':{'state':'complete','score':score}}]}]}}

def test_completed_image_score_and_live_timestamp_are_visible():
    html=render_section(report())
    assert '7.9000' in html and '2026-12-04T08:21:00Z' in html
    assert 'image_benchmarks_live.js' in html and '官方评分待进行' not in html
    assert 'Model &lt;unsafe&gt;' in html

def test_omni_score_is_percent_and_missing_snapshot_can_load_live():
    assert '78.57%' in render_section(report('omniphys',.7857))
    assert 'id="image-benchmarks"' in render_section({})
    assert 'image_benchmarks_live.js' in render_section({})
