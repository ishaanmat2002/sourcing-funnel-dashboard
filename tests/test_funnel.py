import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from funnel import Lead, dedupe, funnel_counts, novelty_score, rank, structure_gate


def lead(name, **kwargs):
    defaults = dict(source="example")
    defaults.update(kwargs)
    return Lead(name=name, **defaults)


class TestDedupe(unittest.TestCase):
    def test_name_variants_collide(self):
        leads = [lead("Acme AI"), lead("acme.ai"), lead("Other Co")]
        self.assertEqual([l.name for l in dedupe(leads)], ["Acme AI", "Other Co"])

    def test_url_variants_collide(self):
        leads = [
            lead("One", url="https://www.example.com/app/"),
            lead("Two", url="example.com/app"),
        ]
        self.assertEqual(len(dedupe(leads)), 1)

    def test_empty_urls_do_not_collide(self):
        self.assertEqual(len(dedupe([lead("A"), lead("B")])), 2)


class TestStructureGate(unittest.TestCase):
    def test_team_plus_evidence_passes(self):
        self.assertEqual(
            structure_gate(lead("A", founder_or_team="Jane", has_live_product=True)),
            "pass",
        )

    def test_team_only_is_unknown(self):
        self.assertEqual(structure_gate(lead("A", founder_or_team="Jane")), "unknown")

    def test_nothing_fails_but_is_kept(self):
        leads = [lead("A")]
        self.assertEqual(structure_gate(leads[0]), "fail")
        self.assertEqual(funnel_counts(leads)["pool"], 1)


class TestScoring(unittest.TestCase):
    def test_novelty_capped_at_15(self):
        self.assertEqual(
            novelty_score(lead("A", idea_novelty=9, sourcing_difficulty=5, category_fit=5)),
            15.0,
        )

    def test_low_traction_does_not_bury_novel_idea(self):
        novel = lead(
            "Novel", founder_or_team="Jane", has_live_product=True,
            idea_novelty=5, sourcing_difficulty=5, category_fit=5, traction=0,
        )
        known = lead(
            "Known", founder_or_team="John", has_live_product=True,
            idea_novelty=1, sourcing_difficulty=0, category_fit=3, traction=5,
        )
        ranked = rank([known, novel], novelty_weight=1.0, traction_weight=0.5)
        self.assertEqual(ranked[0][0].name, "Novel")

    def test_rank_excludes_structure_failures_by_default(self):
        ghost = lead("Ghost", idea_novelty=5, sourcing_difficulty=5, category_fit=5)
        self.assertEqual(rank([ghost]), [])


if __name__ == "__main__":
    unittest.main()
