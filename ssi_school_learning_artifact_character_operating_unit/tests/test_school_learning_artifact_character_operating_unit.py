# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolLearningArtifactCharacterOperatingUnit(YamlTransactionCase):
    """Test the character tags of the artifact per operating unit.

    Runs the YAML scenario covering the choice of tags and indicators
    that follows the profiles of the operating unit of the artifact,
    the grade status filter that still applies, the rejection of a tag
    of another profile, and the search of the old artifacts that carry
    such a tag.
    """

    def test_school_learning_artifact_character_operating_unit(self):
        """Run the operating unit character tag scenario.

        :return: None
        """
        self.run_yaml_scenario(
            "test_data_school_learning_artifact_character_operating_unit.yaml"
        )
