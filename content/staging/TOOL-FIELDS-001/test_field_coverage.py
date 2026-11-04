import copy
import unittest
from field_coverage import check_assets, discover_fields


def ann(path, text):
    return {'path': path, 'text': text, 'offset_convention': 'UTF-16-half-open',
            'tokens': [{'start': 0, 'end': len(text.encode('utf-16-le')) // 2, 'surface': text}] if text else []}


def codes(asset):
    return [i['code'] for i in check_assets([asset])]


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.asset = {'id': 's', 'type': 'speaking', 'text': '', 'instructions': {'zh': '说'},
                      'payload': {'acceptable_patterns': ['你好', 'hello'],
                                  'acceptable_pattern_examples': [{'zh': '你好', 'en': 'hello'}],
                                  'situation_cards': [{'nested': {'zh': '朋友', 'meaning_zh': '人'}}],
                                  'common_mistakes': [{'mistake': '错', 'correction': '对'},
                                                      {'mistake': 'wrong', 'correction': 'right'}]}}
        self.asset['field_annotations'] = [ann(p, t) for p, t in discover_fields(self.asset)]

    def test_complete_empty_canonical_and_distinct_repeated_text(self):
        self.assertEqual([], codes(self.asset))
        self.assertEqual(7, len(discover_fields(self.asset)))
        self.assertIn(['payload', 'acceptable_patterns', 0], [p for p, _ in discover_fields(self.asset)])

    def test_nonempty_annotations_do_not_hide_omission(self):
        self.asset['field_annotations'].pop(1)
        self.assertIn('field_path_missing', codes(self.asset))

    def test_skipped_example(self):
        self.asset['field_annotations'] = [a for a in self.asset['field_annotations'] if 'acceptable_pattern_examples' not in a['path']]
        self.assertIn('field_path_missing', codes(self.asset))

    def test_mixed_models_require_repair(self):
        self.asset['payload']['acceptable_patterns'].append('你好 (hello)')
        self.assertIn('mixed_model_text', codes(self.asset))
        self.assertIn('field_path_missing', codes(self.asset))

    def test_duplicate_stale_and_unknown_paths(self):
        self.asset['field_annotations'].append(copy.deepcopy(self.asset['field_annotations'][0]))
        self.asset['field_annotations'][1]['text'] = 'stale'
        self.asset['field_annotations'].append(ann(['payload', 'missing'], '错'))
        self.assertTrue({'field_path_duplicate', 'field_text_mismatch', 'field_path_unknown'} <= set(codes(self.asset)))

    def test_utf16_emoji_and_invalid_boundaries(self):
        a = {'id': 'x', 'payload': {'zh': '你😀好'}, 'field_annotations': [ann(['payload', 'zh'], '你😀好')]}
        self.assertEqual([], codes(a))
        a['field_annotations'][0]['tokens'] = [{'start': 0, 'end': 2, 'surface': '你😀'}]
        self.assertIn('field_tokens', codes(a))
        a['field_annotations'][0]['tokens'] = [{'start': 0, 'end': 1, 'surface': '你'}, {'start': 3, 'end': 4, 'surface': '好'}]
        self.assertIn('field_tokens', codes(a))

    def test_overlap_and_bad_path_types(self):
        self.asset['field_annotations'][0]['tokens'].append({'start': 0, 'end': 1, 'surface': '说'})
        self.asset['field_annotations'].append({'path': ['payload', True]})
        self.assertTrue({'field_tokens', 'field_path_invalid'} <= set(codes(self.asset)))


if __name__ == '__main__':
    unittest.main()
