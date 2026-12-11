import importlib.util
from pathlib import Path
from fractions import Fraction
import json, sys, unittest
root=Path(__file__).resolve().parents[1]/'papers'/'freshretailnet-demand-recovery'
spec=importlib.util.spec_from_file_location('freshretail',root/'run.py')
m=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=m
spec.loader.exec_module(m)

class Recovery(unittest.TestCase):
    def setUp(self):
        self.train=[m.Hour(9,True,6),m.Hour(9,True,8),m.Hour(9,True,1,False),m.Hour(9,False,2)]

    def test_uses_only_available_peers_with_same_slot_and_promo(self):
        self.assertEqual(m.estimate(self.train,m.Hour(9,True,0,False)),7)

    def test_observed_zero_stays_zero(self):
        self.assertEqual(m.recover(m.Hour(9,True,0),self.train),0)

    def test_mask_uses_label_to_score_but_not_predict(self):
        a=m.Hour(9,True,4); b=m.Hour(9,True,10)
        self.assertEqual(m.recover(a,self.train,True),m.recover(b,self.train,True))
        self.assertNotEqual(m.score_hidden([a],[0],self.train),m.score_hidden([b],[0],self.train))

    def test_true_stockout_rejected_from_recovery_scoring(self):
        with self.assertRaisesRegex(ValueError,'no observed'):
            m.score_hidden([m.Hour(9,True,0,False)],[0],self.train)

    def test_undefined_denominator_is_not_zero_error(self):
        with self.assertRaises(ValueError):
            m.errors([Fraction(0)],[Fraction(0)])

    def test_negative_denominator_cannot_be_scored(self):
        with self.assertRaisesRegex(ValueError,'positive denominator'):
            m.errors([Fraction(-1)],[Fraction(0)])

    def test_forecast_compares_same_observed_targets(self):
        r=m.artificial()
        self.assertEqual((r['future_days'],r['future_days_scored']),(7,6))
        self.assertEqual(r['scored_daily_targets'],[13,13,11,12,12,13])
        self.assertGreater(r['raw_forecast_wape_wpe'][0],r['filled_forecast_wape_wpe'][0])
        self.assertIsNone(r['true_stockout_target'])

    def test_absolute_error_can_hide_systematic_bias(self):
        self.assertEqual(m.artificial()['same_wape_different_signs'],[[30.0,0.0],[30.0,-30.0]])

    def test_saved_result_matches_run(self):
        self.assertEqual(json.loads((root/'results.json').read_text()),m.artificial())

    def test_paper_boundary_and_curated_figures(self):
        from paper_lab.models import load_lab
        lab=load_lab(root)
        assert lab.status=='published'
        overview=lab.sections['overview']
        for text in ('元の個数や売上金額ではありません','6時から22時までの欠品時間数が0','24時間','31.75%','29.02%','37.04%','37.33%'):
            assert text in overview
        assert 'Lab' not in overview and '人工例' not in overview
        assert [x['id'] for x in lab.teaching_figures]==['two-tasks','tft-figure']
        method=(root/'method.md').read_text()
        for text in ('2024年6月26日','予測期間の販売を入力から外し','時までの欠品時間数','863品目','865品目','再現できるかは検証していません'):
            assert text in method
        for text in ('hours_stock_status` が1の時間の販売値を欠損',
                     '1を欠品、0を在庫あり','論文の式とは1と0の意味が逆',
                     '6時台から21時台までの16時間で、22時台は含みません',
                     'この処理で論文の表2を計算したかは確認していません',
                     '/latent_demand_recovery/exp/data/generate_data.py#L58-L74'):
            assert text in method
        assert 'GPVAE' in lab.sections['evidence'] and '56.08%' in lab.sections['evidence'] and '55.36%' in lab.sections['evidence']

    def test_explorer_separates_author_tables_and_artificial_frames(self):
        r=m.artificial()
        f=r['explorer']['frames']
        assert r['explorer']['default']==0 and r['explorer']['unit']==''
        assert [len(x['bars']) for x in f]==[1,2,2]
        assert f[1]['bars'][0]['value']==r['raw_forecast_wape_wpe'][0]
        assert f[1]['bars'][1]['value']==r['filled_forecast_wape_wpe'][0]
        assert '架空の日中2点' in f[1]['note']
        # Same WAPE can hide different signs; neither bar is a paper result.
        assert f[2]['bars'][0]['value']==f[2]['bars'][1]['value']==30.0

if __name__=='__main__':
    unittest.main()
