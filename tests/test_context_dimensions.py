"""Mixed-context coverage regression using synthetic evidence and the shared auditor."""
import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from shared.scripts import review_coverage
from test_integrity_gate import bind_fixture, load
from test_task_contract import whole_fixture


class ContextDimensions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.tools = load('motion')
        # Exercise the shared source before scene copies are synchronized.
        self.module = patch.object(self.tools, 'coverage_tools', review_coverage)
        self.module.start()
        self.addCleanup(self.module.stop)
        self.journal, self.profile = whole_fixture(self.tools, self.root, 'distill', ['interactive'])
        self.scope = self.journal['review_scope']
        self.mapping = {}
        for context in self.scope['contexts']:
            self.mapping[context] = {}
            for loop, dims in self.scope['dimensions'].items():
                active = list(dims)
                if (loop, context) in [('distillation', 'phone'), ('feedback', 'wide')]:
                    active = []
                if loop == 'design' and context == 'phone':
                    active.remove('interaction')
                self.mapping[context][loop] = {'dimensions': active, 'reason': 'Synthetic source/editor at wide; transfer movie at phone.'}
        self.scope['context_dimensions'] = self.mapping
        self.journal['review_plan'] = [p for p in self.journal['review_plan']
                                      if p['dimension'] in self.mapping[p['context']][p['loop']]['dimensions']]
        kept = {p['id'] for p in self.journal['review_plan']}
        for e in self.journal['evidence']:
            e['coverage_ids'] = [pid for pid in e['coverage_ids'] if pid in kept]
        bind_fixture(self.journal, self.tools)

    def audit(self):
        return review_coverage.audit(self.journal, self.tools.checklist(), self.root)

    def test_explicit_scope_and_legacy_full_matrix(self):
        self.assertTrue(self.audit()['complete'], self.audit()['gaps'])
        self.journal['exit_assessment']['review_sha256'] = self.tools.review_fingerprint(self.journal)
        result = self.tools.validate(self.journal, self.tools.checklist(), self.profile, self.root)
        self.assertEqual(result['loop_exit']['state'], 'PASS', result['loop_exit']['reasons'])
        del self.scope['context_dimensions']
        default = self.audit()
        self.assertTrue(default['valid'])
        self.assertIn('Unplanned dimension/context: design/interaction/phone', default['gaps'])
        self.assertIn('Unplanned whole review: feedback/wide', default['gaps'])

    def test_rejects_ambiguous_or_out_of_scope_declarations(self):
        invalid_maps = [None, {'wide': self.mapping['wide']}, dict(self.mapping, unexpected={})]
        invalid_rows = [[], {'design': self.mapping['phone']['design']}, dict(self.mapping['phone'], unknown={})]
        invalid_maps.extend(dict(self.mapping, phone=row) for row in invalid_rows)
        invalid_cells = [
            [], {}, {'dimensions': [], 'reason': ' '}, {'reason': 'missing dimensions'},
            {'dimensions': 'integrity', 'reason': 'wrong value type'},
            {'dimensions': ['typo'], 'reason': 'unknown dimension'},
            {'dimensions': ['integrity', 'integrity'], 'reason': 'duplicate'},
            {'dimensions': [{}], 'reason': 'non-string, unhashable dimension'},
            {'dimensions': [[]], 'reason': 'non-string, unhashable dimension'},
            {'dimensions': [], 'reason': 7},
            {'dimensions': [], 'reason': 'unknown field', 'typo': True},
        ]
        for cell in invalid_cells:
            mapping = copy.deepcopy(self.mapping)
            mapping['phone']['distillation'] = cell
            invalid_maps.append(mapping)
        for value in invalid_maps:
            with self.subTest(value=value):
                self.scope['context_dimensions'] = value
                self.assertFalse(self.audit()['valid'])

    def test_changed_reason_invalidates_the_prior_exit_binding(self):
        self.journal['exit_assessment']['review_sha256'] = self.tools.review_fingerprint(self.journal)
        self.mapping['phone']['distillation']['reason'] = 'Changed transfer delivery context.'
        result = self.tools.validate(self.journal, self.tools.checklist(), self.profile, self.root)
        self.assertTrue(result['coverage_review']['complete'])
        self.assertNotEqual(result['loop_exit']['state'], 'PASS')
        self.assertTrue(any('stale' in r.lower() for r in result['loop_exit']['reasons']))

    def test_rejects_stranded_dimension_and_plan_in_empty_cell(self):
        self.mapping['wide']['design']['dimensions'].remove('interaction')
        self.assertTrue(any('no applicable context' in e for e in self.audit()['errors']))
        plan = next(p for p in self.journal['review_plan'] if p['loop'] == 'feedback')
        plan['context'] = 'wide'
        self.assertTrue(any(plan['id'] in e and 'context_dimensions' in e for e in self.audit()['errors']))

    def test_keeps_active_levels_and_all_context_integrity(self):
        self.journal['review_plan'] = [p for p in self.journal['review_plan'] if not
                                       (p['context'] == 'phone' and p['loop'] == 'feedback' and p['level'] == 'relation')]
        self.assertIn('Unplanned relation review: feedback/phone', self.audit()['gaps'])
        self.mapping['phone']['design']['dimensions'].remove('integrity')
        self.assertTrue(any('integrity' in e and 'every context' in e for e in self.audit()['errors']))

    def test_required_loop_and_dimension_and_not_applicable_still_rejected(self):
        self.scope['dimensions']['design'].remove('interaction')
        self.mapping['wide']['design']['dimensions'].remove('interaction')
        self.assertTrue(any('omitted required dimensions' in e for e in self.audit()['errors']))
        del self.scope['dimensions']['feedback']
        for row in self.mapping.values():
            row.pop('feedback')
        self.assertTrue(any('omitted required loops' in e for e in self.audit()['errors']))
        check = next(c for r in self.journal['rounds'] if r['loop'] == 'design' for c in r['checks'] if c['dimension'] == 'interaction')
        check['status'] = 'not_applicable'
        result = self.tools.validate(self.journal, self.tools.checklist(), self.profile, self.root)
        self.assertTrue(any('Required check cannot be not_applicable: interaction' in e for e in result['errors']))
