"""Task-defined types, exact criteria and evidence roles; synthetic fixtures only."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_integrity_gate import build, load, bind_fixture, SCENES, REPO
from test_task_contract import whole_fixture


class AssessmentContract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def result(self, scene, change):
        tools = load(scene); j, profile = build(tools, self.root)
        change(j, tools)
        j['exit_assessment']['review_sha256'] = tools.review_fingerprint(j)
        return tools.validate(j, tools.checklist(), profile, self.root)

    def test_task_specific_types_can_be_renamed_split_or_merged_after_reinspection(self):
        for scene in SCENES:
            def change(j, tools):
                for i,p in enumerate(j['review_plan']):
                    p['assessment_type'] = ['留白作为叙事', 'Identity and ambiguity', 'Task-specific new lens'][i % 3]
                # Test data stands for fresh inspection of the changed questions.
                bind_fixture(j, tools)
            out = self.result(scene, change)
            self.assertEqual(out['loop_exit']['state'], 'PASS', out)
            self.assertEqual(len(out['coverage_review']['assessment']['types']), 3)

    def test_criterion_or_type_or_parts_edit_cannot_reuse_an_old_observation(self):
        for key,value in [('criterion','A different criterion'),('assessment_type','New grouping'),('parts',['new','relation'])]:
            def change(j, _):j['review_plan'][0][key] = value
            out = self.result('motion', change)
            self.assertEqual(out['loop_exit']['state'], 'UNVERIFIED')
            self.assertIn('criterion_changed_or_unbound', out['coverage_review']['cells'][0]['reasons'])

    def test_technical_green_cannot_support_design_or_effect_claims(self):
        for kind in ['design', 'effect']:
            def change(j, tools):
                for p in j['review_plan']:p['claim_kind'] = kind
                for e in j['evidence']:
                    e['claim_kind'] = 'technical'
                    e['criteria_sha256'] = {p['id']:tools.coverage_tools.criterion_fingerprint(p) for p in j['review_plan']}
            out = self.result('motion', change)
            self.assertEqual(out['loop_exit']['state'], 'UNVERIFIED')
            self.assertTrue(any('claim_kind_mismatch' in c['reasons'] for c in out['coverage_review']['cells']))

    def add_synthetic_effect(self,j,tools,dimension='integrity'):
        # This is an explicit synthetic interview fixture, not relabeled pixels.
        p={'id':'synthetic-interview','loop':'design','dimension':dimension,'assessment_type':'Situated comprehension',
            'claim_kind':'effect','subjects':['title'],'context':'wide','method':'semantic','level':'detail',
            'criterion':'Synthetic participant can name the title after the synthetic task.'}
        j['review_plan'].append(p);f=self.root/'interview.txt';f.write_text('SYNTHETIC ONLY: participant named fixture title without prompting.')
        e={'id':'interview','locator':'interview.txt','observed':True,'notes':'Synthetic test data, not a real user study.',
            'revision_id':j['delivery_revision'],'file':'interview.txt','sha256':tools.fingerprint('unused'),
            'method':'semantic','context':'wide','inspection':'inspected','claim_kind':'effect','coverage_ids':[p['id']],
            'criteria_sha256':{p['id']:tools.coverage_tools.criterion_fingerprint(p)},
            'observations':{p['id']:'Synthetic participant named the fixture title without prompting.'}}
        import hashlib
        e['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();j['evidence'].append(e)
        r=next(r for r in reversed(j['rounds']) if r['loop']=='design')
        next(c for c in r['checks'] if c['dimension']==dimension)['evidence_ids'].append('interview')

    def test_matching_effect_role_and_binding_are_structurally_accepted(self):
        out=self.result('ui',lambda j,t:self.add_synthetic_effect(j,t))
        self.assertEqual(out['loop_exit']['state'],'PASS',out)
        self.assertEqual(out['coverage_review']['assessment']['claim_kinds']['effect']['covered'],1)

    def test_interview_effect_can_share_a_visual_dimension_with_visual_design_questions(self):
        tools=load('ui');j,profile=whole_fixture(tools,self.root)
        self.add_synthetic_effect(j,tools,'visual')
        j['exit_assessment']['review_sha256']=tools.review_fingerprint(j)
        out=tools.validate(j,tools.checklist(),profile,self.root)
        self.assertEqual(out['loop_exit']['state'],'PASS',out)

    def test_no_effect_claim_does_not_require_an_audience_study(self):
        out = self.result('ui', lambda *_: None)
        self.assertEqual(out['loop_exit']['state'], 'PASS', out)
        self.assertEqual(out['coverage_review']['assessment']['claim_kinds']['effect']['planned'], 0)

    def test_reopen_preserves_the_previous_type_and_criterion_before_changes(self):
        tools = load('motion');j,_ = build(tools,self.root)
        old = copy.deepcopy(j['review_plan'][0])
        reopened = tools.reopen(j,tools.checklist(),'design','integrity',[old['id']],
            'The original criterion confused a file property with expression quality')
        reopened['review_plan'][0]['criterion'] = 'Inspect the expression relationship'
        self.assertEqual(reopened['rounds'][-1]['prior_criteria'], [old])
        self.assertEqual(j['review_plan'][0], old)
        self.assertIsNone(reopened['exit_assessment'])

    def test_unknown_claim_role_or_missing_task_type_is_rejected(self):
        for key,value in [('claim_kind','beauty-score'),('claim_kind',{}),('assessment_type','')]:
            out = self.result('motion', lambda j,_:j['review_plan'][0].update({key:value}))
            self.assertFalse(out['valid'],out)

    def test_cli_question_fingerprints_do_not_mutate_or_approve_the_journal(self):
        tools=load('motion');j,_=build(tools,self.root);p=self.root/'review.json'
        p.write_text(json.dumps(j));before=p.read_bytes()
        run=subprocess.run([sys.executable,'-B',str(REPO/'skills/motion-design-distill/scripts/loop_tools.py'),
            'criteria-template',str(p)],capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(json.loads(run.stdout)['criteria_sha256'][j['review_plan'][0]['id']],
                         tools.coverage_tools.criterion_fingerprint(j['review_plan'][0]))
        self.assertEqual(before,p.read_bytes())

    def test_whole_scope_cannot_pass_while_original_goal_is_incomplete(self):
        tools=load('motion');j,profile=whole_fixture(tools,self.root)
        j['exit_assessment']['gates']['intent']['objectives'][0]['result']='unmet'
        j['exit_assessment']['review_sha256']=tools.review_fingerprint(j)
        out=tools.validate(j,tools.checklist(),profile,self.root)
        self.assertEqual(out['task_completion']['state'],'HOLD')
        self.assertEqual(out['loop_exit']['state'],'HOLD')

    def test_missing_or_changed_original_goal_cannot_inherit_completion(self):
        tools=load('motion')
        for change in ['missing','changed','omitted']:
            j,profile=whole_fixture(tools,self.root)
            if change=='missing':del j['review_scope']['objectives']
            elif change=='changed':j['review_scope']['objectives'][0]['requirement']='A broader original task'
            else:j['exit_assessment']['gates']['intent']['objectives']=[]
            j['exit_assessment']['review_sha256']=tools.review_fingerprint(j)
            out=tools.validate(j,tools.checklist(),profile,self.root)
            self.assertEqual(out['task_completion']['state'],'UNVERIFIED')
            self.assertNotEqual(out['loop_exit']['state'],'PASS')

    def test_local_pass_reports_that_the_original_goal_is_still_incomplete(self):
        def change(j,_):j['exit_assessment']['gates']['intent']['objectives'][0]['result']='unmet'
        out=self.result('motion',change)
        self.assertEqual(out['loop_exit']['state'],'PASS')
        self.assertEqual(out['loop_exit']['scope'],'local')
        self.assertEqual(out['task_completion']['state'],'HOLD')

    def test_technical_only_questions_cannot_issue_a_design_quality_pass(self):
        tools=load('motion');j,profile=whole_fixture(tools,self.root)
        for p in j['review_plan']:p['claim_kind']='technical'
        for e in j['evidence']:
            e['claim_kind']='technical'
            e['criteria_sha256']={p['id']:tools.coverage_tools.criterion_fingerprint(p) for p in j['review_plan']}
        j['exit_assessment']['review_sha256']=tools.review_fingerprint(j)
        out=tools.validate(j,tools.checklist(),profile,self.root)
        self.assertEqual(out['loop_exit']['state'],'UNVERIFIED',out)
        self.assertNotEqual(out['task_completion']['state'],'PASS')
        self.assertTrue(any('Design quality requires design questions' in s for s in out['loop_exit']['reasons']))

    def test_changed_final_output_or_failed_intent_cannot_leave_task_completion_green(self):
        tools=load('motion')
        for mode in ['changed-output','failed-intent','missing-source']:
            j,profile=whole_fixture(tools,self.root)
            if mode=='changed-output':(self.root/'out.jpg').write_text('changed output')
            elif mode=='failed-intent':j['exit_assessment']['gates']['intent']['status']='fail'
            else:
                objective=j['review_scope']['objectives'][0];del objective['source']
                j['exit_assessment']['gates']['intent']['objectives'][0]['objective_sha256']=tools.fingerprint(objective)
            j['exit_assessment']['review_sha256']=tools.review_fingerprint(j)
            out=tools.validate(j,tools.checklist(),profile,self.root)
            self.assertNotEqual(out['task_completion']['state'],'PASS',out)
            self.assertFalse(out['task_completion']['objectives'][0]['verified'])

    def test_explicitly_approved_new_brief_preserves_unfinished_old_objective_as_history(self):
        tools=load('motion');old,profile=whole_fixture(tools,self.root)
        old['review_scope']['objectives'].append({'id':'cancelled-goal','requirement':'Synthetic B','source':'Synthetic original user brief'})
        old['exit_assessment']['gates']['intent']['objectives'].append({'id':'cancelled-goal','result':'unmet','observation':'Not done'})
        (self.root/'old-review.json').write_text(json.dumps(old))
        new,_=whole_fixture(tools,self.root)
        new['review_scope']['summary']='Synthetic user explicitly approved canceling B; prior record old-review.json retained.'
        new['review_scope']['objectives'][0]['source']='Synthetic user-approved revised brief: only A; cancel B'
        bind_fixture(new,tools);new['exit_assessment']['review_sha256']=tools.review_fingerprint(new)
        out=tools.validate(new,tools.checklist(),profile,self.root)
        self.assertEqual(out['loop_exit']['state'],'PASS',out)
        retained=json.loads((self.root/'old-review.json').read_text())
        self.assertEqual(retained['exit_assessment']['gates']['intent']['objectives'][-1]['result'],'unmet')

    def test_local_goal_completion_cannot_reuse_a_stale_assessment(self):
        tools=load('motion')
        for mode in ['revision','review-hash']:
            j,profile=build(tools,self.root)
            if mode=='revision':j['exit_assessment']['revision_id']='old-revision'
            else:j['review_scope']['summary']='Changed after assessment'
            out=tools.validate(j,tools.checklist(),profile,self.root)
            self.assertEqual(out['loop_exit']['state'],'UNVERIFIED',out)
            self.assertEqual(out['task_completion']['state'],'UNVERIFIED',out)
            self.assertFalse(out['task_completion']['objectives'][0]['verified'])
