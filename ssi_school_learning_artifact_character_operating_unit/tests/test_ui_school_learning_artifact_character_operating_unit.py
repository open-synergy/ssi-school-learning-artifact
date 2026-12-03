# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolLearningArtifactCharacterOperatingUnit(HttpSavepointCase):
    """Tour test for the out of profile character tag work instruction."""

    @classmethod
    def setUpClass(cls):
        """Create the Pre-Condition fixtures of the find tour.

        One artifact carries a sub-construct of a profile that was
        limited to another operating unit afterwards, and a second
        artifact carries a tag of a profile of its own unit. The
        artifacts get ``user_id`` ``base.user_admin`` because
        ``cls.env`` runs as SUPERUSER and the internal user record rule
        would otherwise hide them from the tour session.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        obj_partner = cls.env["res.partner"]
        obj_unit = cls.env["operating.unit"]
        company = cls.env.ref("base.main_company")
        unit_a = obj_unit.create(
            {
                "name": "TOUR CO Unit A",
                "code": "TOURCOUA",
                "company_id": company.id,
                "partner_id": obj_partner.create({"name": "TOUR CO Partner A"}).id,
            }
        )
        unit_b = obj_unit.create(
            {
                "name": "TOUR CO Unit B",
                "code": "TOURCOUB",
                "company_id": company.id,
                "partner_id": obj_partner.create({"name": "TOUR CO Partner B"}).id,
            }
        )
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR CO Grade Type", "code": "TOURCOGT", "sequence": 10}
        )
        school = cls.env["school"].create(
            {
                "name": "TOUR CO School",
                "code": "TOURCOSC",
                "grade_type_id": grade_type.id,
                "operating_unit_ids": [(6, 0, unit_a.ids)],
            }
        )
        grade = cls.env["school_grade"].create(
            {
                "name": "TOUR CO Grade",
                "code": "TOURCOGR",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR CO Class",
                "code": "TOURCOCL",
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR CO Year",
                "code": "TOURCOAY",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        obj_profile = cls.env["school_character_profile"]
        obj_construct = cls.env["school_character_construct"]
        obj_subconstruct = cls.env["school_character_subconstruct"]
        profile_old = obj_profile.create(
            {"name": "TOUR CO Profile Old", "code": "TCO-P1"}
        )
        profile_own = obj_profile.create(
            {
                "name": "TOUR CO Profile Own",
                "code": "TCO-P2",
                "operating_unit_ids": [(6, 0, unit_a.ids)],
            }
        )
        tag_old = obj_subconstruct.create(
            {
                "name": "TOUR CO Old Tag",
                "code": "TCO-S1",
                "construct_id": obj_construct.create(
                    {
                        "name": "TOUR CO Construct Old",
                        "code": "TCO-C1",
                        "profile_id": profile_old.id,
                    }
                ).id,
            }
        )
        tag_own = obj_subconstruct.create(
            {
                "name": "TOUR CO Own Tag",
                "code": "TCO-S2",
                "construct_id": obj_construct.create(
                    {
                        "name": "TOUR CO Construct Own",
                        "code": "TCO-C2",
                        "profile_id": profile_own.id,
                    }
                ).id,
            }
        )
        values = {
            "school_id": school.id,
            "academic_year_id": year.id,
            "grade_class_id": grade_class.id,
            "media_type": "photo",
            "user_id": cls.admin.id,
        }
        cls.env["school_learning_artifact"].create(
            dict(
                values,
                activity_name="TOUR CO Old Artifact",
                dominant_subconstruct_ids=[(6, 0, tag_old.ids)],
            )
        )
        cls.env["school_learning_artifact"].create(
            dict(
                values,
                activity_name="TOUR CO Clean Artifact",
                dominant_subconstruct_ids=[(6, 0, tag_own.ids)],
            )
        )
        # The old profile is limited to unit B after the artifact was
        # tagged, as it happens on an instance with old data.
        profile_old.write({"operating_unit_ids": [(6, 0, unit_b.ids)]})

    def test_find_character_tag_out_of_profile(self):
        """Run the find tour for ``school_learning_artifact``.

        IK: docs/school_learning_artifact/01-find-character-tag-out-of-profile.md
        """
        self.start_tour(
            "/web",
            "ssi_school_learning_artifact_character_operating_unit_"
            "school_learning_artifact_find_character_tag_out_of_profile",
            login="admin",
        )
