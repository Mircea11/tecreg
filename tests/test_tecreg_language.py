"""Offline boundary tests; no model, database or network required."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import tecreg_language as lang


def record(language, **changes):
    row = {'legal_id': 'AI:art_4', 'language': language, 'document_id': '32024R1689',
           'legal_role': 'operative', 'level': 'article', 'source_anchor': 'art_4',
           'source_file': 'ai_' + language + '.xhtml',
           'text': 'Article 4 English' if language == 'en' else 'Article 4 français'}
    return {**row, **changes}


class Response:
    def __init__(self, value): self.value = value
    def raise_for_status(self): pass
    def json(self): return self.value


class Client:
    def __init__(self, translation, finish='stop'): self.translation, self.finish = translation, finish
    def post(self, url, json=None):
        if url.endswith('/tokenize'): return Response({'tokens': [1]*100})
        return Response({'choices': [{'finish_reason': self.finish,
                         'message': {'content': self.translation}}]})


class Engine:
    records = [record('en')]
    def answer(self, question, selector_mode='llm'):
        assert question == 'Article 4'
        return {'status': 'evidence_selected', 'route': 'reference',
                'evidence': [lang.ga.citation({'record': self.records[0], 'excerpt': 'Article 4'})]}


class LanguageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'data/processed/ai_act_fr_extended.json'
        self.path.parent.mkdir(parents=True)
        self.path.write_text(json.dumps([record('fr')]), encoding='utf-8')

    def test_exact_french_source(self):
        result = lang.ask_french(None, Engine(), self.root, 'Article 4', False)
        self.assertEqual(result['language'], 'fr')
        e = result['evidence'][0]
        self.assertEqual(e['excerpt'], 'Article 4 français')
        self.assertIn('/FR/', e['url'])
        self.assertEqual(e['canonical_excerpt'], 'Article 4')
        self.assertEqual(e['evidence_id'], 'E1')

    def test_mismatch_refused(self):
        self.path.write_text(json.dumps([record('fr', document_id='wrong')]))
        with self.assertRaises(lang.LanguageUnavailable):
            lang.ask_french(None, Engine(), self.root, 'Article 4', False)

    def test_duplicate_refused(self):
        self.path.write_text(json.dumps([record('fr'), record('fr')]))
        with self.assertRaises(lang.LanguageUnavailable):
            lang.french_index(Engine.records, self.path)

    def test_translation_numbers_and_keys(self):
        self.assertEqual(lang.translate(Client('{"0":"Article 4"}'), ['Article 4'], 'French'), ['Article 4'])
        for raw in ('{"0":"Article 5"}', '{"1":"Article 4"}', 'garbage', '{"0":""}'):
            with self.assertRaises(lang.LanguageUnavailable):
                lang.translate(Client(raw), ['Article 4'], 'French')

    def test_truncation(self):
        with self.assertRaises(lang.LanguageUnavailable):
            lang.translate(Client('{"0":"Article 4"}', 'length'), ['Article 4'], 'French')

    def test_citation_preservation_and_fallback(self):
        def generated(client, question, result):
            result['generated_answer'] = {'status': 'generated', 'points': [
                {'text': 'Article 4 requires training.', 'sources': ['E1'], 'legal_role': 'operative'}]}
            return result
        with patch.object(lang.ga, 'add_explanation', generated):
            r = lang.ask_french(Client('{"0":"L’article 4 exige une formation."}'), Engine(), self.root, '4', True)
            self.assertEqual(r['generated_answer']['points'][0]['sources'], ['E1'])
            self.assertEqual(r['generated_answer']['points'][0]['original'], 'Article 4 requires training.')
            r = lang.ask_french(Client('{"0":"L’article 5 exige une formation."}'), Engine(), self.root, '4', True)
            self.assertEqual(r['generated_answer']['status'], 'extractive_fallback')
            self.assertTrue(r['evidence'])
            self.assertFalse(r['generated_answer']['points'])

    def test_wrong_english_version(self):
        e = Engine().answer('Article 4')['evidence'][0]
        e['url'] = e['url'].replace('32024R1689', '32024R1111')
        with self.assertRaises(lang.LanguageUnavailable):
            lang.french_evidence([e], {'AI:art_4': record('fr')})

if __name__ == '__main__': unittest.main()
