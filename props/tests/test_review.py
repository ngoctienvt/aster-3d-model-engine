"""Rules of the picture reviewer. The AI itself is replaced by written replies; tests/damage.py checks the real one."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / 'judge')]
import review                                    # noqa: E402

ROWS = [{'id': 'hole', 'view': 'side', 'where': 'skin', 'ask': 'Is there a hole?', 'pass': 'no', 'severity': 'block', 'lever': 'creature.py'},
        {'id': 'tuft', 'view': 'side', 'where': 'tail', 'ask': 'Is there a tuft?', 'pass': 'yes', 'severity': 'fix', 'lever': 'creature.py'}]


def reply(**answers):
    return json.dumps([{'id': k, 'seen': f'{k} looks {v}', 'answer': v, 'picture': 'A', 'cell': 'top-left'} for k, v in answers.items()])


class Reviewer(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.picture = Path(self.folder.name) / 'a.png'
        Image.new('RGB', (90, 90), 'white').save(self.picture)

    def tearDown(self):
        self.folder.cleanup()

    def run_with(self, *texts):
        left = list(texts)
        return review.twice([('one', self.picture)], ROWS, runner=lambda content, model: left.pop(0))

    def test_review_fault_seen_twice_blocks(self):
        r = self.run_with(reply(hole='yes', tuft='yes'), reply(hole='yes', tuft='yes'))
        self.assertEqual([(c['id'], c['severity']) for c in r['cards']], [('review-hole', 'block')])
        self.assertFalse(r['verdict']['passed'])

    def test_review_split_answer_is_only_a_note(self):
        r = self.run_with(reply(hole='yes', tuft='yes'), reply(hole='no', tuft='yes'))
        self.assertEqual([(c['id'], c['severity']) for c in r['cards']], [('review-hole', 'note')])
        self.assertEqual(r['agreement'], .5)

    def test_review_unsure_twice_is_never_a_pass(self):
        r = self.run_with(reply(hole='no', tuft='unsure'), reply(hole='no', tuft='unsure'))
        self.assertEqual([(c['id'], c['severity']) for c in r['cards']], [('review-tuft', 'note')])

    def test_review_skipped_or_unknown_answers_are_refused(self):
        for text in (reply(hole='no'), reply(hole='no', tuft='maybe'), 'looks good', reply(hole='no', tuft='yes', extra='yes')):
            with self.assertRaises(ValueError):
                review.read_answers(text, ['hole', 'tuft'], ['A'])

    def test_review_choice_must_survive_swapping_the_sets(self):
        traits = [{'id': 'trim', 'where': 'trim', 'ask': 'Which shows more?'}]
        for texts, choice in (((reply(trim='yes'), reply(trim='yes')), 'undecided'), ((reply(trim='unsure'), reply(trim='unsure')), 'same')):
            left = list(texts)
            self.assertEqual(review.compare([('x', self.picture)], [('y', self.picture)], traits, runner=lambda content, model: left.pop(0))['trim']['choice'], choice)

    def test_review_questions_of_every_character_are_complete(self):
        for folder in (ROOT / 'characters').iterdir():
            if (folder / 'creature.py').is_file():
                self.assertGreaterEqual(len(review.questions(folder.name)), 10, folder.name)


if __name__ == '__main__':
    unittest.main()
