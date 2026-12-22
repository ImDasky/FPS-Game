"""Offline tests of the scale decision and package bounds only (no Unreal fixtures run)."""
import math
import unittest

from relay_f02_guard import BAD_CM, GOOD_CM, EvidenceError, axis_map, judge_pair, package_prefix, within

def bounds(size, start=(0,0,0), **updates):
    return {"min_cm": start, "max_cm": tuple(a+b for a,b in zip(start,size)),
            "negative_extension_cm": (0,0,0), "positive_extension_cm": (0,0,0),
            "lod0_vertices": 30000, "lod0_triangles": 59000, **updates}

class ScaleGuard(unittest.TestCase):
    def test_expected_pair_actual_extent_not_half_extent(self):
        result = judge_pair(bounds(GOOD_CM),bounds(BAD_CM),(1,2,3))
        self.assertTrue(result["passed"])
        self.assertEqual(result["positive"]["full_size_cm"], GOOD_CM)
        self.assertEqual(result["negative"]["positive_guard"], "REJECT_SCALE")

    def test_signed_axis_mapping_is_not_a_sorted_size(self):
        positive = bounds((6,12,4),(-6,0,0))
        negative = bounds((60,120,40),(-60,0,0))
        self.assertTrue(judge_pair(positive,negative,(2,-1,3))["passed"])
        self.assertFalse(judge_pair(positive,negative,(1,2,3))["passed"])
        self.assertFalse(judge_pair(positive,negative,(2,1,3))["passed"])

    def test_wrong_role_and_same_scale_are_not_positive_evidence(self):
        self.assertFalse(judge_pair(bounds(BAD_CM),bounds(GOOD_CM),(1,2,3))["passed"])
        self.assertFalse(judge_pair(bounds(GOOD_CM),bounds(GOOD_CM),(1,2,3))["passed"])

    def test_non_matching_error_does_not_credit_planted_failure(self):
        r = judge_pair(bounds(GOOD_CM),bounds((100,100,100)),(1,2,3))
        self.assertEqual(r["negative"]["positive_guard"], "REJECT_SCALE")
        self.assertFalse(r["passed"])

    def test_origin_shift_does_not_count_as_rejection_of_scale(self):
        r = judge_pair(bounds(GOOD_CM),bounds(BAD_CM,(0,1,0)),(1,2,3))
        self.assertEqual(r["negative"]["positive_guard"], "REJECT_ORIGIN")
        self.assertFalse(r["passed"])

    def test_tolerance_applies_per_axis_to_both_fixtures(self):
        self.assertTrue(judge_pair(bounds((12.009,5.991,4.009)),bounds((119.991,60,40)),(1,2,3))["passed"])
        self.assertFalse(judge_pair(bounds((12.011,6,4)),bounds(BAD_CM),(1,2,3))["passed"])
        self.assertFalse(judge_pair(bounds(GOOD_CM),bounds((120,60.011,40)),(1,2,3))["passed"])

    def test_decimal_endpoints_are_inclusive_on_all_axes(self):
        from decimal import Decimal
        cm = Decimal("0.01")
        for role, nominal in (("positive", GOOD_CM), ("negative", BAD_CM)):
            for axis, value in enumerate(nominal):
                for sign in (-1, 1):
                    with self.subTest(role=role, axis=axis, sign=sign):
                        probe = list(nominal)
                        probe[axis] = float(Decimal(str(value)) + sign * cm)
                        p = bounds(probe if role == "positive" else GOOD_CM)
                        n = bounds(probe if role == "negative" else BAD_CM)
                        result = judge_pair(p, n, (1, 2, 3))
                        self.assertTrue(result["passed"])
                        self.assertEqual(result["negative"]["positive_guard"], "REJECT_SCALE")

    def test_immediately_outside_each_representable_endpoint_is_rejected(self):
        from decimal import Decimal
        cm = Decimal("0.01")
        for role, nominal in (("positive", GOOD_CM), ("negative", BAD_CM)):
            for axis, value in enumerate(nominal):
                for sign in (-1, 1):
                    with self.subTest(role=role, axis=axis, sign=sign):
                        probe = list(nominal)
                        edge = float(Decimal(str(value)) + sign * cm)
                        probe[axis] = math.nextafter(edge, sign * math.inf)
                        p = bounds(probe if role == "positive" else GOOD_CM)
                        n = bounds(probe if role == "negative" else BAD_CM)
                        self.assertFalse(judge_pair(p, n, (1, 2, 3))["passed"])

    def test_nonfinite_endpoints_are_not_valid_evidence(self):
        for nonfinite in (math.nan, math.inf, -math.inf):
            with self.subTest(nonfinite=nonfinite):
                self.assertFalse(within((nonfinite,60.0,40.0), BAD_CM))
                with self.assertRaises(EvidenceError):
                    judge_pair(bounds(GOOD_CM), bounds(BAD_CM,max_cm=(nonfinite,60.0,40.0)), (1,2,3))

    def test_empty_or_invalid_mesh_cannot_count_as_negative(self):
        for bad in (bounds(BAD_CM,lod0_triangles=0), bounds(BAD_CM,lod0_vertices=True),
                    bounds(BAD_CM,max_cm=(math.inf,60,40)), bounds(BAD_CM,max_cm=(math.nan,60,40)),
                    bounds(BAD_CM,max_cm=(-1,60,40)), bounds(BAD_CM,max_cm=(0,60,40)),
                    bounds(BAD_CM,max_cm=(True,60,40)), bounds(BAD_CM,min_cm=(0,0))):
            with self.subTest(bad=bad), self.assertRaises(EvidenceError):
                judge_pair(bounds(GOOD_CM),bad,(1,2,3))

    def test_padding_cannot_fake_bounds_of_geometry(self):
        for field in ("negative_extension_cm","positive_extension_cm"):
            with self.subTest(field=field), self.assertRaises(EvidenceError):
                judge_pair(bounds(GOOD_CM),bounds(BAD_CM,**{field:(0,0.02,0)}),(1,2,3))

    def test_axis_permutation_rejects_duplicates_wrong_sign_type_and_length(self):
        for values in ([1,1,3], [0,1,2], [4,1,2], [True,2,3], [1,2], "1,2,3"):
            with self.subTest(values=values), self.assertRaises(EvidenceError):
                axis_map(values)

    def test_package_namespace_cannot_escape(self):
        self.assertEqual(package_prefix("run_001"),"/Game/RelayF02/run_001")
        for invalid in ("../run_001","run_/../../Test","run_","run_001\\Test","RUN_001","run_a.b",
                        "run_a\n", "/Game/Other", "run_"+("a"*25)):
            with self.subTest(invalid=invalid), self.assertRaises(EvidenceError):
                package_prefix(invalid)

if __name__ == "__main__":
    unittest.main()
