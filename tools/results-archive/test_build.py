import copy, json, pathlib, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser

BUILD = pathlib.Path(__file__).with_name('build.py')
def event(slug, date):
    match = {'players':['Player A','Player B'], 'winner':'Player A', 'score':'11-4', 'kind':'played', 'note':''}
    return {'slug':slug, 'title':slug+' & friends', 'date':date, 'summary':'Synthetic example', 'venue':'Example venue', 'statistics':[{'value':'8', 'label':'Players'}], 'highlights':[], 'brackets':[{'name':'Singles', 'rounds':[{'name':'Final','matches':[match]}]}], 'doubles':'Not played.', 'substituted_places':['Player B']}

class BuilderTest(unittest.TestCase):
    def test_multiple_events_and_classification_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            p = pathlib.Path(temp); out = p/'site'
            a, b = event('one','2025-01-01'), event('two','2026-01-01')
            for name, data in [('a',a),('b',b)]: (p/name).write_text(json.dumps(data))
            def run(): return subprocess.run([sys.executable,str(BUILD),str(p/'a'),str(out),str(p/'b')], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            index=(out/'results/index.html').read_text()
            self.assertLess(index.index('/results/two/'), index.index('/results/one/'))
            self.assertIn('one &amp; friends', index)
            self.assertIn('https://fftt-staff.clslifestyle.com/app/staff', index)
            self.assertIn('target="_blank" rel="noopener noreferrer"', index)
            page=(out/'results/one/index.html').read_text()
            self.assertIn('registered place · substitute represented', page)
            self.assertIn('https://fftt-staff.clslifestyle.com/app/staff', page)
            self.assertIn('target="_blank" rel="noopener noreferrer"', page)
            self.assertIn('href="#singles"', page)
            self.assertIn('Example venue', page)
            self.assertIn('Tournament statistics', page)
            self.assertNotIn('hero-image', page)
            self.assertIn('hero-image', index)
            b['brackets'][0]['rounds'][0]['matches'][0]['kind']='score-unavailable'
            (p/'b').write_text(json.dumps(b))
            self.assertNotEqual(run().returncode, 0)
            self.assertEqual(index, (out/'results/index.html').read_text())
            (p/'b').write_text(json.dumps(a))
            self.assertNotEqual(run().returncode, 0)

if __name__ == '__main__': unittest.main()
