"""Run with: python -m unittest"""
import unittest

from backend.app.match import class_numbers, match_schemes, persona_cues, score_persona

# real names and titles from the notices we hold
HELD = {
    "csss": ["PM-USP – Central Sector Scheme Of Scholarship For College And University Students (CSSS) (Merit Based Scheme)",
             "The PM-USP – Central Sector Scheme Of Scholarship For College And University Students (CSSS) scheme is now open for fresh"],
    "nmmss": ["National Means-cum-Merit Scholarship Scheme (NMMSS)",
              "Ministry of Education extends deadline for NMMSS 2026-27 scholarship applications to  September 30, 2026"],
    "prematric scholarship scheme": ["Pre-Matric Scholarship Scheme",
              "Extension of Timelines for Pre-Matric Scholarship Scheme for Wards of Beedi, Cinema, and Mine Workers for AY 2026-27"],
}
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
            self.assertEqual(match_schemes(q, HELD), ["prematric scholarship scheme"], q)

    def test_says_nothing_about_schemes_we_do_not_hold(self):
        for q in ("post matric scholarship last date", "UP scholarship post-matric students 2026-27"):
            self.assertEqual(match_schemes(q, HELD), [], q)
        for q in ("National Overseas Scholarship", "PM Kisan for students", "driving licence last date 2026",
                  "when is the NEET exam for class 12 students", "passport renewal national portal",
                  "scholarships closing in november", "assam scholarship", "a friend of mine", "छात्रवृत्ति"):
            for names in (HELD, PORTAL):
                self.assertEqual(match_schemes(q, names), [], q)

    def test_a_tie_returns_every_candidate(self):
        beedi = "Financial Assistance For Education To The Wards Of Beedi/Cine/Iomc/Lsdm- Post Matric (Welfare Based Scheme)"
        for q in ("post matric scholarship", "UP scholarship post-matric students 2026-27"):
            self.assertEqual(len(match_schemes(q, {**PORTAL, "beedi post matric": [beedi]})), 2, q)
        self.assertEqual(len(match_schemes("yasasvi last date", PORTAL)), 2)
        self.assertEqual(len(match_schemes("prime minister's scholarship", PORTAL)), 2)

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

    def test_matches_the_situation(self):
        self.assertGreater(self.points("i'm in grade 11 and can't pay my fees", NMMSS), 0)
        self.assertGreater(self.points("i’m in class 9 and can’t pay", NMMSS), 0)
        self.assertGreater(self.points("my father works in a mine", BEEDI), 0)
        self.assertGreater(self.points("my father is a miner", BEEDI), 0)

    def test_ignores_lookalikes(self):
        for q in ("i am in class 1", "i am in class 5 and my family is poor", "passport fees"):
            self.assertEqual(self.points(q, NMMSS), 0, q)
        for q in ("i study medicine", "a friend of mine", "how do they determine it"):
            self.assertEqual(self.points(q, BEEDI), 0, q)


if __name__ == "__main__":
    unittest.main()
