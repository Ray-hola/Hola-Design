"""Synthetic library fixtures only; no private corpus or creator data is needed."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_task_contract import whole_fixture
from test_integrity_gate import load

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('library_tools', ROOT / 'scripts/library_tools.py')
tools = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(tools)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


class AssetLibrary(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name); self.library = self.root / 'library'; self.package = self.root / 'package'
        self.package.mkdir(); self.library.mkdir()
        for name, body in {'module.mjs': 'export function mountFixture() {}', 'style.css': 'button {color: blue}',
                           'guide.md': 'Synthetic API description', 'preview.html': '<div id="fixture">Synthetic</div>',
                           'acceptance.json': '{"browser_review":"UNVERIFIED"}'}.items():
            (self.package / name).write_text(body)
        write(self.package / 'profile.json', {'visual_rules': [{'id': 'rule', 'owner': 'ui.visual', 'status': 'declared'}]})
        write(self.package / 'manifest.json', {'files': [{'path': p.name, 'sha256': sha(p)} for p in sorted(self.package.iterdir()) if p.is_file()]})
        ref = lambda name: {'package_id': 'fixture', 'file': name}
        self.provenance = {'format': 'design-library/1',
            'packages': [{'id': 'fixture', 'root': '../package', 'manifest': 'manifest.json', 'manifest_sha256': sha(self.package / 'manifest.json')}],
            'authors': [{'id': 'source-author', 'name': 'Synthetic author'}],
            'sources': [{'id': 'docs', 'author_ids': ['source-author'], 'rights': 'Synthetic fixture only', 'ref': ref('guide.md')}],
            'evidence': [{'id': 'api', 'source_id': 'docs', 'method': 'documentation', 'status': 'declared',
                          'value': 'Synthetic statement', 'ref': ref('guide.md')}]}
        self.asset = {'id': 'component.fixture', 'name': '示例组件', 'scenes': ['ui'], 'what': 'Synthetic component',
            'when': ['Synthetic task'], 'avoid': ['Do not treat this fixture as production evidence'],
            'how': {'steps': ['Read the guide', 'Connect actual task data'], 'export': 'mountFixture',
                    'guide': ref('guide.md'), 'implementation': ref('module.mjs'), 'styles': ref('style.css')},
            'effects': [{'value': 'Synthetic expected effect', 'status': 'declared', 'evidence_ids': ['api']}],
            'preview': {**ref('preview.html'), 'fragment': 'fixture'}, 'acceptance': ref('acceptance.json'),
            'sources': ['docs'], 'rules': [{**ref('profile.json'), 'collection': 'visual_rules', 'record_id': 'rule', 'owner': 'ui.visual'}]}
        self.save()

    def save(self):
        write(self.library / 'provenance.json', self.provenance)
        write(self.library / 'assets/component.fixture/asset.json', self.asset)

    def build(self):
        result = tools.run('build', self.library)
        self.assertTrue(result['valid'], result['errors'])
        return result

    def test_build_generates_catalog_and_check_is_read_only(self):
        self.build()
        catalog = self.library / 'catalog.md'; original = catalog.read_bytes()
        self.assertIn('什么时候用', original.decode())
        self.assertIn('preview.html#fixture', original.decode())
        before = {str(p): sha(p) for p in self.root.rglob('*') if p.is_file()}
        self.assertTrue(tools.run('check', self.library)['valid'])
        self.assertEqual(before, {str(p): sha(p) for p in self.root.rglob('*') if p.is_file()})
        self.build(); self.assertEqual(catalog.read_bytes(), original)

    def test_check_detects_catalog_drift_without_repairing_it(self):
        self.build(); catalog = self.library / 'catalog.md'
        catalog.write_text(catalog.read_text() + '\nManual change\n'); before = catalog.read_bytes()
        result = tools.run('check', self.library)
        self.assertFalse(result['valid']); self.assertIn('drifted', ' '.join(result['errors']))
        self.assertEqual(catalog.read_bytes(), before)

    def test_missing_core_fields_and_empty_effects_are_rejected(self):
        original = copy.deepcopy(self.asset)
        for field, value in [('what', ''), ('when', []), ('how', {}), ('effects', []), ('name', ' ')]:
            with self.subTest(field=field):
                self.asset = {**original, field: value}; self.save()
                self.assertFalse(tools.run('build', self.library)['valid'])

    def test_superseded_acceptance_is_retained_and_history_refs_are_checked(self):
        old={'package_id':'fixture','file':'acceptance.json'}
        self.asset['acceptance_history']=[old];self.save();self.build()
        self.asset['acceptance_history'][0]['file']='missing-prior.json';self.save()
        self.assertFalse(tools.run('check',self.library)['valid'])

    def test_optional_effect_role_distinguishes_technical_results_from_benefits(self):
        self.asset['effects'][0]['claim_kind']='technical';self.save();self.build()
        self.assertIn('技术事实',(self.library/'catalog.md').read_text())
        self.asset['effects'][0]['claim_kind']='automatically-beautiful';self.save()
        self.assertFalse(tools.run('check',self.library)['valid'])

    def test_malformed_top_level_records_return_validation_errors(self):
        write(self.library / 'assets/component.fixture/asset.json', [])
        self.assertIn('asset object required', ' '.join(tools.run('build', self.library)['errors']))
        write(self.library / 'provenance.json', [])
        self.assertIn('provenance object required', ' '.join(tools.run('build', self.library)['errors']))

    def test_unknown_evidence_also_requires_explicit_null(self):
        self.provenance['evidence'][0].update(status='unknown', value=None)
        self.asset['effects'][0].update(status='unknown', value=None)
        self.save(); self.build()
        del self.provenance['evidence'][0]['value']; self.save()
        self.assertIn('explicit null', ' '.join(tools.run('build', self.library)['errors']))

    def test_duplicate_ids_and_unmatched_asset_directory_are_rejected(self):
        self.provenance['authors'].append(copy.deepcopy(self.provenance['authors'][0])); self.save()
        self.assertIn('duplicate ID', ' '.join(tools.run('build', self.library)['errors']))
        self.provenance['authors'].pop(); self.save()
        write(self.library / 'assets/component.other/asset.json', self.asset)
        self.assertIn('ID must match', ' '.join(tools.run('build', self.library)['errors']))

    def test_changed_implementation_and_changed_manifest_are_rejected(self):
        self.build(); (self.package / 'module.mjs').write_text('Changed code')
        self.assertIn('hash mismatch', ' '.join(tools.run('check', self.library)['errors']))
        (self.package / 'manifest.json').write_text('{"files":[]}')
        self.assertIn('manifest hash mismatch', ' '.join(tools.run('check', self.library)['errors']))

    def test_missing_files_and_dangling_rules_are_rejected(self):
        self.asset['how']['guide']['file'] = 'absent.md'; self.save()
        self.assertIn('missing file', ' '.join(tools.run('build', self.library)['errors']))
        self.asset['how']['guide']['file'] = 'guide.md'; self.asset['rules'][0]['record_id'] = 'absent'; self.save()
        self.assertIn('referenced record', ' '.join(tools.run('build', self.library)['errors']))

    def test_rule_owner_cannot_be_relabelled(self):
        self.asset['rules'][0]['owner'] = 'motion'; self.save()
        self.assertIn('rule owner mismatch', ' '.join(tools.run('build', self.library)['errors']))

    def test_motion_usage_is_optional_and_does_not_create_acceptance(self):
        self.build()
        self.asset['scenes'].append('motion')
        for usages in [['ux'], ['video'], ['ux', 'video']]:
            self.asset['motion_usage'] = usages; self.save(); self.build()
            catalog = (self.library / 'catalog.md').read_text()
            self.assertIn('Motion', catalog)
            self.assertEqual(self.asset['effects'][0]['status'], 'declared')

    def test_motion_usage_requires_a_known_branch_and_motion_scene(self):
        self.asset['motion_usage'] = ['ux']; self.save()
        self.assertIn('requires the motion scene', ' '.join(tools.run('build', self.library)['errors']))
        self.asset['scenes'].append('motion')
        for usages in [[], ['unknown'], ['ux', 'ux']]:
            self.asset['motion_usage'] = usages; self.save()
            self.assertFalse(tools.run('build', self.library)['valid'])

    def test_observed_effect_cannot_upgrade_declared_evidence(self):
        self.asset['effects'][0]['status'] = 'observed'; self.save()
        self.assertIn('cannot upgrade', ' '.join(tools.run('build', self.library)['errors']))
        self.provenance['evidence'][0]['status'] = 'observed'; self.save()
        self.build()

    def test_unknown_and_proposed_effects_keep_existing_evidence_semantics(self):
        self.asset['effects'] = [{'value': None, 'status': 'unknown', 'evidence_ids': []},
                                {'value': 'Try another arrangement', 'status': 'proposed', 'evidence_ids': []}]
        self.save(); self.build()
        self.asset['effects'][0]['value'] = 'Invented observation'; self.save()
        self.assertIn('explicit null', ' '.join(tools.run('build', self.library)['errors']))

    def test_status_vocabulary_matches_the_existing_profile_contract(self):
        tree = ast.parse((ROOT / 'shared/scripts/profile_tools.py').read_text())
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'STATUSES' for t in n.targets))
        self.assertEqual(tools.STATUSES, ast.literal_eval(assignment.value))

    def test_authors_live_in_source_metadata_and_unknown_evidence_is_rejected(self):
        self.asset['creator'] = 'Move this to provenance'; self.save()
        self.assertIn('authors belong in provenance', ' '.join(tools.run('build', self.library)['errors']))
        del self.asset['creator']; self.asset['effects'][0]['evidence_ids'] = ['missing']; self.save()
        self.assertIn('unknown effect evidence', ' '.join(tools.run('build', self.library)['errors']))

    def test_reference_cannot_escape_its_registered_package(self):
        self.asset['how']['implementation']['file'] = '../outside.txt'; self.save()
        self.assertIn('escapes package', ' '.join(tools.run('build', self.library)['errors']))

    def test_symlinked_catalog_is_not_overwritten(self):
        target = self.root / 'target.md'; target.write_text('Keep')
        (self.library / 'catalog.md').symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'symlinked catalog'):
            tools.run('build', self.library)
        self.assertEqual(target.read_text(), 'Keep')

    def test_missing_library_is_a_check_error_but_does_not_block_original_work(self):
        missing = self.root / 'new-project/private/design-library'
        self.assertFalse(tools.run('check', missing)['valid']); self.assertFalse(missing.exists())
        task = self.root / 'original-task'
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'skills/ui-design-distill/scripts/kit.py'),
                              'init', '--out', str(task)], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertTrue((task / 'preview.html').is_file()); self.assertFalse(missing.exists())
        gate = load('ui'); journal, profile = whole_fixture(gate, self.root)
        result = gate.validate(journal, gate.checklist(), profile, self.root)
        self.assertEqual(result['loop_exit']['state'], 'PASS', result)
        self.assertEqual(result['loop_exit']['task_kind'], 'original')

    def test_cli_check_reports_missing_library_without_creating_it(self):
        missing = self.root / 'missing'
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/library_tools.py'), 'check', '--library', str(missing)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertFalse(json.loads(run.stdout)['valid']); self.assertFalse(missing.exists())


if __name__ == '__main__':
    unittest.main()
