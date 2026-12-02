"""Deterministic tests for v0.8.0 Typography Library & 3-Axis Poster Fusion."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_aix import PROJECT, SCRIPT, SKILL_SRC, aix, clone_skill, read_json, write_json, write_request


def poster_prepare_request(
    style_id="0012",
    typography_id="T001",
    headline="山野秋茶",
    subheadline="AUTUMN TEA",
    kicker="甲辰秋日",
    seal_or_badge="茗",
    layout=None,
    use_specimen_reference=False,
    target="generic-text-v1",
    strength="balanced",
    typography_strength=None,
):
    return {
        "api_version": "1.0",
        "operation": "prepare",
        "style_id": style_id,
        "style_version": None,
        "mode": "generate",
        "target": target,
        "strength": strength,
        "intent": {
            "description": "粗陶茶碗立于云雾山石之上，远处层峦留白。",
            "aspect_ratio": "3:4",
            "text_literals": [],
            "must_preserve": ["粗陶茶碗"],
        },
        "poster": {
            "typography_id": typography_id,
            "typography_version": None,
            "typography_strength": typography_strength,
            "layout": layout,
            "use_specimen_reference": use_specimen_reference,
            "copy": {
                "headline": headline,
                "subheadline": subheadline,
                "kicker": kicker,
                "seal_or_badge": seal_or_badge,
            },
        },
        "resolution": {
            "exclude_features": [],
            "exclude_avoid": [],
            "exclude_type_features": [],
            "exclude_type_avoid": [],
        },
    }


class TypographyIdNormalizationTest(unittest.TestCase):
    def test_valid_typography_ids(self):
        cases = {
            "1": "T001",
            "01": "T001",
            "001": "T001",
            "T1": "T001",
            "t001": "T001",
            "T-001": "T001",
            "type-12": "T012",
            "AixT036": "T036",
            "aixt-5": "T005",
            "\uff34\uff10\uff10\uff18": "T008",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(aix.normalize_typography_id(raw), expected)

    def test_invalid_typography_ids(self):
        for raw in ["0", "T000", "Aix0001", "../T001", "", "T", "T1234567", "-1"]:
            with self.subTest(raw=raw):
                with self.assertRaises(aix.AixError) as ctx:
                    aix.normalize_typography_id(raw)
                self.assertEqual(ctx.exception.code, "INVALID_TYPOGRAPHY_ID")


class TypographyCatalogAndSchemaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="aix-typo-full-")
        cls.root = Path(cls._tmp) / "aix-style-library"
        shutil.copytree(SKILL_SRC, cls.root)
        aix.run(["build-index"], root=cls.root)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def test_all_36_typographies_valid_and_complete(self):
        type_files = sorted((self.root / "typography").glob("*/type.json"))
        self.assertEqual(len(type_files), 36)
        try:
            import jsonschema
            from PIL import Image
        except ImportError:
            jsonschema = None
            Image = None

        schema = read_json(self.root / "references/schemas/typography.schema.json")
        validator = jsonschema.Draft202012Validator(schema) if jsonschema else None

        seen_names = set()
        for tf in type_files:
            obj = read_json(tf)
            tid = obj["id"]
            with self.subTest(typography=tid):
                aix.validate_typography_obj(obj, tid)
                if validator is not None:
                    self.assertEqual(list(validator.iter_errors(obj)), [])
                self.assertNotIn(obj["name"], seen_names)
                seen_names.add(obj["name"])
                tiers = {f["tier"] for f in obj["features"]}
                self.assertEqual(tiers, {"core", "support", "accent"})
                for f in obj["features"]:
                    self.assertFalse(f["text"].endswith("。"))
                spec = tf.parent / "specimen.webp"
                self.assertTrue(spec.is_file())
                self.assertLessEqual(spec.stat().st_size, aix.THUMB_LIMIT_BYTES)
                if Image is not None:
                    with Image.open(spec) as im:
                        self.assertEqual(im.format, "WEBP")
                        self.assertEqual(im.size, (640, 480))

        if jsonschema is not None:
            cat_schema = read_json(self.root / "references/schemas/typography_catalog.schema.json")
            cat_data = read_json(self.root / "catalog/typography.json")
            jsonschema.Draft202012Validator(cat_schema).validate(cat_data)

    def test_type_get_search_list_facets_and_layouts(self):
        env, code = aix.run(["type-get", "--id", "t1"], root=self.root)
        self.assertEqual(code, 0)
        self.assertEqual(env["data"]["typography"]["id"], "T001")
        self.assertEqual(env["data"]["specimen_path"], "typography/T001/specimen.webp")

        env_nf, code_nf = aix.run(["type-get", "--id", "T999"], root=self.root)
        self.assertEqual(code_nf, 3)
        self.assertEqual(env_nf["code"], "TYPOGRAPHY_NOT_FOUND")

        env_f, code_f = aix.run(["type-facets"], root=self.root)
        self.assertEqual(code_f, 0)
        self.assertEqual(env_f["data"]["total_active"], 36)
        self.assertEqual(len(env_f["data"]["categories"]), 6)

        env_l, code_l = aix.run(["type-list", "--category", "calligraphy"], root=self.root)
        self.assertEqual(code_l, 0)
        self.assertEqual(env_l["data"]["total"], 6)

        for term, expected in [
            ("书法,飞白", {"T001", "T002"}),
            ("故宫,飞檐", {"T018"}),
            ("科技,刀锋", {"T025"}),
            ("泡泡字,甜美", {"T033"}),
            ("丁达尔,光影", {"T036"}),
        ]:
            env_s, code_s = aix.run(["type-search", "--terms", term, "--limit", "3"], root=self.root)
            self.assertEqual(code_s, 0)
            got_ids = {c["id"] for c in env_s["data"]["candidates"]}
            self.assertTrue(got_ids & expected, (term, got_ids))

        env_lay, code_lay = aix.run(["layouts"], root=self.root)
        self.assertEqual(code_lay, 0)
        self.assertEqual(len(env_lay["data"]["layouts"]), 6)


class PairingAndPosterFusionTest(unittest.TestCase):
    def setUp(self):
        self.root = clone_skill(self, style_ids=["Aix0002", "Aix0003", "Aix0008", "Aix0012"])

    def test_bidirectional_pairing(self):
        # Zen ink style -> recommends oriental calligraphy / zen geometric, never cyberpunk/pop clash
        env_s2t, code = aix.run(["pair", "--style", "0012", "--limit", "3"], root=self.root)
        self.assertEqual(code, 0)
        self.assertEqual(env_s2t["data"]["direction"], "style_to_typography")
        recs = env_s2t["data"]["recommendations"]
        self.assertEqual(len(recs), 3)
        rec_ids = {r["id"] for r in recs}
        self.assertNotIn("T026", rec_ids)
        self.assertTrue(all(r["recommended_layout"] in aix.POSTER_LAYOUTS for r in recs))

        # Tech heavy display -> recommends cyberpunk / graphic styles over soft watercolor
        env_t2s, code2 = aix.run(["pair", "--type", "T025", "--limit", "3"], root=self.root)
        self.assertEqual(code2, 0)
        self.assertEqual(env_t2s["data"]["direction"], "typography_to_style")
        style_ids = [r["id"] for r in env_t2s["data"]["recommendations"]]
        self.assertIn("Aix0008", style_ids)
        self.assertNotIn("Aix0002", style_ids)

    def test_poster_prepare_all_targets_and_specimen_reference(self):
        for target in ("generic-text-v1", "structured-v1", "generic-en-v1"):
            req = poster_prepare_request(
                style_id="0012",
                typography_id="T001",
                target=target,
                use_specimen_reference=True,
                typography_strength="strong",
            )
            path = write_request(self.root, req)
            env, code = aix.run(["prepare", "--input", str(path)], root=self.root)
            self.assertEqual(code, 0, env)
            data = env["data"]
            self.assertEqual(data["style_id"], "Aix0012")
            self.assertEqual(data["poster"]["typography_id"], "T001")
            self.assertEqual(data["poster"]["layout_id"], "negative_space")
            self.assertTrue(data["poster"]["specimen_reference"]["enabled"])
            self.assertEqual(
                data["poster"]["applied_type_feature_ids"],
                ["F01", "F02", "F03", "F04", "F05"],
            )
            self.assertIn("山野秋茶", data["final_prompt"])
            self.assertIn("AUTUMN TEA", data["final_prompt"])
            warn_codes = {w["code"] for w in env["warnings"]}
            self.assertIn("SPECIMEN_REFERENCE_ENABLED", warn_codes)
            if target == "generic-text-v1":
                self.assertIsNone(data["negative_prompt"])
                self.assertIn("伪造设计师签名水印", data["final_prompt"])
            else:
                self.assertIsNotNone(data["negative_prompt"])

    def test_headline_length_and_clash_warnings(self):
        # Aix0002 (柔光水彩, 儿童绘本) clashes with T026 (闪电折角机能潮玩), plus >8 chars headline
        req = poster_prepare_request(
            style_id="0002",
            typography_id="T026",
            headline="这是一句非常非常长以至于超过潮玩字体推荐上限的主标题测试",
        )
        path = write_request(self.root, req)
        env, code = aix.run(["prepare", "--input", str(path)], root=self.root)
        self.assertEqual(code, 0, env)
        warn_codes = {w["code"] for w in env["warnings"]}
        self.assertIn("HEADLINE_LENGTH_WARNING", warn_codes)
        self.assertIn("STYLE_TYPE_CLASH", warn_codes)

    def test_pair_exclude_styles_and_types_deduplication(self):
        # Reverse pairing T025 returns Aix0008 first in miniature clone; excluding it returns next style
        env1, c1 = aix.run(["pair", "--type", "T025", "--limit", "3"], root=self.root)
        self.assertEqual(c1, 0)
        first_ids = [r["id"] for r in env1["data"]["recommendations"]]
        self.assertIn("Aix0008", first_ids)

        env2, c2 = aix.run(
            ["pair", "--type", "T025", "--limit", "3", "--exclude-styles", "8,0012"],
            root=self.root,
        )
        self.assertEqual(c2, 0)
        ids2 = [r["id"] for r in env2["data"]["recommendations"]]
        self.assertNotIn("Aix0008", ids2)
        self.assertNotIn("Aix0012", ids2)

        # Forward pairing style -> typography with --exclude-types
        env_s1, cs1 = aix.run(["pair", "--style", "0012", "--limit", "3"], root=self.root)
        self.assertEqual(cs1, 0)
        top_type = env_s1["data"]["recommendations"][0]["id"]
        env_s2, cs2 = aix.run(
            ["pair", "--style", "0012", "--limit", "3", "--exclude-types", top_type],
            root=self.root,
        )
        self.assertEqual(cs2, 0)
        self.assertNotIn(top_type, [r["id"] for r in env_s2["data"]["recommendations"]])

        # JSON input and schema validation for pair exclusion
        pair_req = {
            "api_version": "1.0",
            "operation": "pair",
            "style_id": "0012",
            "typography_id": None,
            "limit": 2,
            "exclude_types": [top_type],
        }
        try:
            import jsonschema
        except ImportError:
            jsonschema = None
        if jsonschema is not None:
            req_schema = read_json(self.root / "references/schemas/request.schema.json")
            jsonschema.Draft202012Validator(req_schema).validate(pair_req)
        req_path = write_request(self.root, pair_req)
        env_json, c_json = aix.run(["pair", "--input", str(req_path)], root=self.root)
        self.assertEqual(c_json, 0)
        self.assertNotIn(top_type, [r["id"] for r in env_json["data"]["recommendations"]])

        # Invalid exclusion ID fails explicitly
        _, c_bad = aix.run(
            ["pair", "--type", "T025", "--exclude-styles", "Aix0000"],
            root=self.root,
        )
        self.assertEqual(c_bad, 2)

    def test_non_native_aspect_ratio_warning_and_bleed_guidance(self):
        for raw_ratio, norm_expected, host_expected in [
            ("21:9", "7:3", "16:9"),
            ("9:21", "3:7", "9:16"),
            ("5:4", "5:4", "4:3"),
        ]:
            for target in ("generic-text-v1", "generic-en-v1"):
                req = poster_prepare_request(style_id="0012", typography_id="T001", target=target)
                req["intent"]["aspect_ratio"] = raw_ratio
                path = write_request(self.root, req)
                env, code = aix.run(["prepare", "--input", str(path)], root=self.root)
                self.assertEqual(code, 0, env)
                self.assertEqual(env["data"]["requested_parameters"]["aspect_ratio"], norm_expected)
                warns = [w for w in env["warnings"] if w["code"] == "RATIO_APPROXIMATED"]
                self.assertEqual(len(warns), 1, (raw_ratio, env["warnings"]))
                self.assertEqual(warns[0]["related_ids"], [norm_expected, host_expected])
                self.assertIn(host_expected, env["data"]["final_prompt"])

        # Standard 7 ratios produce NO RATIO_APPROXIMATED warning
        req_std = poster_prepare_request(style_id="0012", typography_id="T001")
        req_std["intent"]["aspect_ratio"] = "18:32"
        path_std = write_request(self.root, req_std)
        env_std, code_std = aix.run(["prepare", "--input", str(path_std)], root=self.root)
        self.assertEqual(code_std, 0)
        self.assertNotIn("RATIO_APPROXIMATED", [w["code"] for w in env_std["warnings"]])

    def test_structural_and_flourish_poster_safety_guards(self):
        # Structural geometry/negative-space type (T020) gets stroke topology + boundary contrast rules
        req_struct = poster_prepare_request(
            style_id="0003", typography_id="T020", headline="光之谷", subheadline="VALLEY OF LIGHT"
        )
        p1 = write_request(self.root, req_struct)
        env1, c1 = aix.run(["prepare", "--input", str(p1)], root=self.root)
        self.assertEqual(c1, 0)
        self.assertIn("单字横跨明暗突变边界", env1["data"]["final_prompt"])
        self.assertIn("严禁穿过、交叉或遮挡副标题英文", env1["data"]["final_prompt"])

        # Swash serif (T007) in English target gets flourish separation without structural stencil noise
        req_swash = poster_prepare_request(
            style_id="0002", typography_id="T007", headline="听雨记", subheadline="NOTES IN THE RAIN",
            target="generic-en-v1",
        )
        p2 = write_request(self.root, req_swash)
        env2, c2 = aix.run(["prepare", "--input", str(p2)], root=self.root)
        self.assertEqual(c2, 0)
        self.assertIn("Keep decorative swashes, ribbons", env2["data"]["final_prompt"])
        self.assertNotIn("abrupt dark/bright edge", env2["data"]["final_prompt"])
        self.assertIn("flourishes crossing subtitle text", env2["data"]["negative_prompt"])
        self.assertNotIn("dropped or morphed Chinese strokes", env2["data"]["negative_prompt"])

        # Heavy display blade sans (T025) with secondary copy must NOT false-trigger structural or flourish boilerplate
        req_t025 = poster_prepare_request(
            style_id="0008",
            typography_id="T025",
            headline="破界造物",
            subheadline="AI HACKATHON 2026",
            kicker="SHENZHEN",
            seal_or_badge=None,
        )
        p3 = write_request(self.root, req_t025)
        env3, c3 = aix.run(["prepare", "--input", str(p3)], root=self.root)
        self.assertEqual(c3, 0)
        self.assertNotIn("单字横跨明暗突变边界", env3["data"]["final_prompt"])
        self.assertNotIn("延展游丝、飘带", env3["data"]["final_prompt"])
        self.assertNotIn("汉字减笔变形", env3["data"]["final_prompt"])
        self.assertNotIn("装饰弧线穿过英文副标题", env3["data"]["final_prompt"])

        # Stencil heavy display (T027) gets structural protection only, without flourish rules
        req_t027 = poster_prepare_request(
            style_id="0008",
            typography_id="T027",
            headline="零号协议",
            subheadline="ZERO PROTOCOL",
            kicker=None,
            seal_or_badge=None,
        )
        p4 = write_request(self.root, req_t027)
        env4, c4 = aix.run(["prepare", "--input", str(p4)], root=self.root)
        self.assertEqual(c4, 0)
        self.assertIn("单字横跨明暗突变边界", env4["data"]["final_prompt"])
        self.assertIn("汉字减笔变形", env4["data"]["final_prompt"])
        self.assertNotIn("延展游丝、飘带", env4["data"]["final_prompt"])
        self.assertNotIn("装饰弧线穿过英文副标题", env4["data"]["final_prompt"])

        # Calligraphy without subheadline/kicker omits nonexistent subtitle-crossing warning
        req_no_sec = poster_prepare_request(
            style_id="0012",
            typography_id="T001",
            headline="听松看云",
            subheadline=None,
            kicker=None,
            seal_or_badge="云",
        )
        p5 = write_request(self.root, req_no_sec)
        env5, c5 = aix.run(["prepare", "--input", str(p5)], root=self.root)
        self.assertEqual(c5, 0)
        self.assertIn("不可在汉字笔画上方叠加易被误读的假笔画", env5["data"]["final_prompt"])
        self.assertNotIn("副标题英文", env5["data"]["final_prompt"])
        self.assertNotIn("装饰弧线穿过英文副标题", env5["data"]["final_prompt"])

        # Safety notes inspect selected features (T016 light omits F04 回环, balanced includes it)
        req_t016_light = poster_prepare_request(
            style_id="0012", typography_id="T016", headline="双生", subheadline="TWINS",
            kicker=None, seal_or_badge=None, typography_strength="light",
        )
        p6 = write_request(self.root, req_t016_light)
        env6, c6 = aix.run(["prepare", "--input", str(p6)], root=self.root)
        self.assertEqual(c6, 0)
        self.assertIn("单字横跨明暗突变边界", env6["data"]["final_prompt"])
        self.assertNotIn("延展游丝、飘带", env6["data"]["final_prompt"])

        req_t016_bal = poster_prepare_request(
            style_id="0012", typography_id="T016", headline="双生", subheadline="TWINS",
            kicker=None, seal_or_badge=None, typography_strength="balanced",
        )
        p7 = write_request(self.root, req_t016_bal)
        env7, c7 = aix.run(["prepare", "--input", str(p7)], root=self.root)
        self.assertEqual(c7, 0)
        self.assertIn("延展游丝、飘带", env7["data"]["final_prompt"])

    def test_pure_typography_lockup_without_style(self):
        req = poster_prepare_request(style_id=None, typography_id="T018", headline="紫禁秋色")
        path = write_request(self.root, req)
        env, code = aix.run(["prepare", "--input", str(path)], root=self.root)
        self.assertEqual(code, 0, env)
        self.assertIsNone(env["data"]["style_id"])
        self.assertEqual(env["data"]["applied_feature_ids"], [])
        self.assertEqual(env["data"]["poster"]["typography_id"], "T018")
        self.assertIn("紫禁秋色", env["data"]["final_prompt"])

    def test_stdlib_only_no_site_packages_poster_commands(self):
        req = poster_prepare_request(style_id="0003", typography_id="T019")
        path = write_request(self.root, req)
        for args in [
            ["type-get", "--id", "T019"],
            ["type-search", "--terms", "几何,户外"],
            ["pair", "--style", "0003"],
            ["layouts"],
            ["prepare", "--input", str(path)],
        ]:
            res = subprocess.run(
                [sys.executable, "-B", "-S", str(self.root / "scripts/aix.py"), *args],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["status"], "ok")


if __name__ == "__main__":
    unittest.main()
