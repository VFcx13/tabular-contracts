import io
import unittest
from tabular_contracts import validate, ContractError


class ValidationTests(unittest.TestCase):
    def check(self, data, rule=None, **kwargs):
        return validate(io.StringIO(data), {"columns": {"id": rule or {}}}, **kwargs)

    def test_valid(self):
        self.assertTrue(self.check("id\n1\n2\n", {"type": "integer"})["valid"])

    def test_required(self):
        self.assertEqual(self.check('id\n""\n', {"required": True})['errors'][0]['code'], 'required')

    def test_duplicate(self):
        self.assertEqual(self.check("id\na\na\n", {"unique": True})['errors'][0]['code'], 'duplicate_value')

    def test_type(self):
        for kind, value in [('integer', '1.5'), ('decimal', 'NaN'), ('date', '2025-02-29'), ('boolean', 'yes')]:
            with self.subTest(kind=kind):
                self.assertFalse(self.check(f'id\n{value}\n', {'type': kind})['valid'])

    def test_enum(self):
        self.assertFalse(self.check('id\nb\n', {'enum': ['a']})['valid'])

    def test_missing_header(self):
        self.assertFalse(self.check('')['valid'])

    def test_duplicate_header(self):
        self.assertFalse(self.check('id,id\na,b\n')['valid'])

    def test_width(self):
        self.assertEqual(self.check('id\na,b\n')['errors'][0]['code'], 'wrong_width')

    def test_truncated(self):
        r = self.check('id\na\nb\n', {'type': 'integer'}, max_errors=1)
        self.assertEqual(r['error_count'], 2)
        self.assertTrue(r['truncated'])

    def test_multiline(self):
        self.assertTrue(self.check('id\n"a\nb"\n')['valid'])

    def test_bad_csv(self):
        self.assertEqual(self.check('id\n"abc')['errors'][0]['code'], 'malformed_csv')

    def test_bad_contract(self):
        with self.assertRaises(ContractError):
            self.check('id\na\n', {'type': 'unknown'})

    def test_extra_column(self):
        self.assertTrue(validate(io.StringIO('id,x\na,b\n'), {'columns': {'id': {}}, 'allow_extra': True})['valid'])

    def test_delimiter(self):
        r = validate(io.StringIO('id;x\na;b\n'), {'columns': {'id': {}, 'x': {}}}, delimiter=';')
        self.assertTrue(r['valid'])

    def test_missing_column(self):
        self.assertIn('missing_column', [e['code'] for e in self.check('other\na\n')['errors']])
