import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent))

from analytics import apply_filters, build_customer_segments
from app import app, init_db
import models
from recommendations import build_recommendations


class RetailAnalyticsAppTests(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        with app.app_context():
            init_db()

    def test_home_redirects_to_login(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 302)

    def test_login_page_loads(self):
        response = self.app.get('/login')
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_auth(self):
        response = self.app.get('/dashboard')
        self.assertEqual(response.status_code, 302)

    def test_customer_segments_handles_small_data(self):
        df = {
            'customerid': [1001],
            'invoicedate': ['2024-01-01'],
            'invoiceno': ['A1'],
            'revenue': [120.0],
        }
        frame = pd.DataFrame(df)
        frame['invoicedate'] = pd.to_datetime(frame['invoicedate'])
        result = build_customer_segments(frame)
        self.assertIn('segments', result)

    def test_apply_filters_handles_invalid_dates(self):
        df = pd.DataFrame(
            {
                'invoicedate': pd.to_datetime(['2024-01-01', '2024-02-01']),
                'country': ['United Kingdom', 'France'],
                'description': ['Widget', 'Gadget'],
                'quantity': [1, 1],
                'unitprice': [10.0, 20.0],
                'customerid': [1, 2],
                'invoiceno': ['A1', 'A2'],
                'revenue': [10.0, 20.0],
            }
        )
        request_args = {'date_from': 'not-a-date', 'date_to': '', 'country': 'United Kingdom', 'product': 'Widget'}
        filtered = apply_filters(df, request_args)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered.iloc[0]['country'], 'United Kingdom')

    def test_build_recommendations_returns_items(self):
        df = pd.DataFrame(
            {
                'customerid': [1, 1, 2, 2, 3, 3],
                'description': ['Widget', 'Gadget', 'Widget', 'Gizmo', 'Gadget', 'Gizmo'],
                'quantity': [2, 1, 1, 2, 3, 1],
                'revenue': [20.0, 10.0, 10.0, 20.0, 30.0, 10.0],
            }
        )
        recommendations = build_recommendations(df, 'Widget')
        self.assertTrue(recommendations)
        self.assertTrue(any(item['product'] == 'Gadget' for item in recommendations))

    def test_load_data_uses_pickled_cache_when_available(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            cache_path = Path(tmp_dir) / 'retail_data.pkl'
            expected = pd.DataFrame(
                {
                    'invoicedate': [pd.Timestamp('2024-01-01')],
                    'quantity': [1],
                    'unitprice': [10.0],
                    'country': ['United Kingdom'],
                    'description': ['Widget'],
                    'customerid': [1],
                    'stockcode': ['A1'],
                    'invoiceno': ['INV-1'],
                }
            )
            expected.to_pickle(cache_path)

            models._load_data_cached.cache_clear()
            with patch.object(models, 'CACHE_PATH', cache_path), patch.object(models, 'DATASET_PATH', Path(tmp_dir) / 'missing.xlsx'), patch.object(models.pd, 'read_excel', side_effect=AssertionError('should not read excel')):
                loaded = models.load_data()

            self.assertFalse(loaded.empty)
            self.assertEqual(loaded.iloc[0]['description'], 'Widget')


if __name__ == '__main__':
    unittest.main()
