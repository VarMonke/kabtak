"""Run with: python -m unittest"""
import unittest

from backend.app.match import class_numbers, match_persona, match_schemes, persona_cues, score_persona

# real names from the notices we hold
HELD = {
    "csss": ["PM-USP – Central Sector Scheme Of Scholarship For College And University Students (CSSS) (Merit Based Scheme)"],
    "nmmss": ["National Means-cum-Merit Scholarship Scheme (NMMSS)"],
    "beedi pre matric": ["Pre-Matric Scholarship Scheme"],
}
BEEDI_PRE, BEEDI_POST = (f"Financial Assistance For Education To The Wards Of Beedi/Cine/Iomc/Lsdm- {m} Matric (Welfare Based Scheme)"
                         for m in ("Pre", "Post"))
# real names from the portal's full list that are easy to mix up
PORTAL = {**HELD, **{n.lower(): [n] for n in (
    "PM YASASVI Central Sector Scheme Of Top Class Education In Schools For OBC, EBC And DNT Students (Merit Based Scheme)",
    "PM YASASVI Central Sector Scheme Of Top Class Education In College For OBC, EBC And DNT Students (Merit Based Scheme)",
    "Central Sector Scholarship Of Top Class Education For SC Students (Merit Based Scheme)",
    "National Scholarship For Post Graduate Studies (Merit Based Scheme)",
    "Post Matric Scholarship For Students With Disabilities (Welfare Based Scheme)",
    "Prime Minister'S Scholarship Scheme For Central Armed Police Forces And Assam Rifles (Merit Based Scheme)",
    "Prime Minister'S Scholarship Scheme For Ministry Of Railways (Merit Based Scheme)",
)}}


class Matching(unittest.TestCase):
    def test_finds_the_scheme(self):
        for q, key in {
            "Is the Central Sector Scholarship still open?": "csss",
            "csss form kab tak bhar sakte hain": "csss",
            "Did the NMMSS date move again?": "nmmss",
            "nmms last date": "nmmss",
            "national means cum merit scholarship": "nmmss",
        }.items():
            for names in (HELD, PORTAL):
                self.assertEqual(match_schemes(q, names), [key], q)
        self.assertEqual(match_schemes("scholarship for disabled students", PORTAL),
                         ["post matric scholarship for students with disabilities (welfare based scheme)"])
        for q in ("pre-matric scholarship", "prematric", "beedi workers scholarship"):
            self.assertEqual(match_schemes(q, HELD), ["beedi pre matric"], q)

    def test_says_nothing_about_schemes_we_do_not_hold(self):
        for q in ("post matric scholarship last date", "UP scholarship post-matric students 2026-27"):
            self.assertEqual(match_schemes(q, HELD), [], q)
        for q in ("National Overseas Scholarship", "PM Kisan for students", "driving licence last date 2026",
                  "when is the NEET exam for class 12 students", "passport renewal national portal",
                  "scholarships closing in november", "assam scholarship", "a friend of mine", "छात्रवृत्ति"):
            for names in (HELD, PORTAL):
                self.assertEqual(match_schemes(q, names), [], q)

    def test_a_tie_returns_every_candidate(self):
        for q in ("post matric scholarship", "UP scholarship post-matric students 2026-27"):
            self.assertEqual(len(match_schemes(q, {**PORTAL, "beedi post matric": [BEEDI_POST]})), 2, q)
        self.assertEqual(len(match_schemes("yasasvi last date", PORTAL)), 2)
        self.assertEqual(len(match_schemes("prime minister's scholarship", PORTAL)), 2)

        both = {"pre": ["Pre-Matric Scholarship Scheme", BEEDI_PRE], "post": [BEEDI_POST]}
        for q in ("cine worker scholarship", "cinema scholarship", "beedi"):
            self.assertEqual(match_schemes(q, both), ["post", "pre"], q)

    def test_distinctive_words_beat_shared_ones(self):
        sc = "central sector scholarship of top class education for sc students (merit based scheme)"
        self.assertEqual(match_schemes("central sector scholarship for sc students", PORTAL), [sc])

    def test_job_questions_find_nothing(self):
        for q in ("railway recruitment last date", "railway jobs", "police bharti", "exam schedule"):
            self.assertEqual(match_schemes(q, PORTAL), [], q)

    def test_a_full_name_finds_only_itself(self):
        for key, names in PORTAL.items():
            self.assertEqual(match_schemes(names[0], PORTAL), [key])


NMMSS = ["meritorious students from economically weaker sections", "eligible Class IX students"]
BEEDI = ["wards of Beedi, Cinema, and Iron Ore/Manganese/Chrome/Limestone & Dolomite Mine workers"]


class Persona(unittest.TestCase):
    def points(self, q, phrases):
        return score_persona(persona_cues(q), phrases)[0]

    def test_class_numbers(self):
        self.assertEqual(class_numbers("from Classes X to XII"), {10, 11, 12})
        self.assertEqual(class_numbers("i'm in grade 11"), {11})
        self.assertEqual(class_numbers("class of students"), set())
        for q in ("class 1 to 99999999999", "class ²", "class 1 to ²", "class 0", "class 13"):
            self.assertLessEqual(class_numbers(q), {1}, q)

    def test_matches_the_situation(self):
        self.assertGreater(self.points("i'm in grade 11 and can't pay my fees", NMMSS), 0)
        self.assertGreater(self.points("i’m in class 9 and can’t pay", NMMSS), 0)
        self.assertGreater(self.points("my father works in a mine", BEEDI), 0)
        self.assertGreater(self.points("my father is a miner", BEEDI), 0)

    def test_offers_every_scheme_for_the_same_families(self):
        held = {"pre": [*BEEDI, BEEDI_PRE], "post": [BEEDI_POST], "nmmss": NMMSS}
        for q in ("my father works in a mine", "my father is a cinema worker"):
            self.assertEqual(match_persona(persona_cues(q), held), ["post", "pre"], q)
        self.assertEqual(match_persona(persona_cues("i'm in grade 11 and can't pay my fees"), held), ["nmmss"])
        self.assertEqual(match_persona(persona_cues("what is this"), held), [])

    def test_ignores_lookalikes(self):
        for q in ("i am in class 1", "i am in class 5 and my family is poor", "passport fees"):
            self.assertEqual(self.points(q, NMMSS), 0, q)
        for q in ("i study medicine", "a friend of mine", "how do they determine it"):
            self.assertEqual(self.points(q, BEEDI), 0, q)


if __name__ == "__main__":
    unittest.main()
