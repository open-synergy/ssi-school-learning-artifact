# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

# Fields that decide which character marks an artifact may carry.
_MARK_FIELDS = (
    "dominant_subconstruct_ids",
    "secondary_subconstruct_ids",
    "dominant_indicator_ids",
    "secondary_indicator_ids",
)
_UNIT_FIELDS = ("school_id", "operating_unit_id")


class SchoolLearningArtifact(models.Model):
    _name = "school_learning_artifact"
    _inherit = [
        "school_learning_artifact",
    ]

    # Separates the character tags of the artifact per operating unit.
    character_tag_out_of_profile = fields.Boolean(
        string="Character Tag Out of Profile",
        compute="_compute_character_tag_out_of_profile",
        compute_sudo=True,
        search="_search_character_tag_out_of_profile",
        help=(
            "Checked when the artifact carries a character tag or "
            "indicator of a character profile that is not valid for "
            "the operating unit of the artifact. Use the filter of the "
            "same name to find the old artifacts to clean up."
        ),
    )

    @api.depends("grade_type_id", "grade_id", "school_id", "operating_unit_id")
    def _compute_allowed_subconstruct_ids(self):
        """Recompute the allowed tags when the unit changes."""
        super()._compute_allowed_subconstruct_ids()

    @api.depends("grade_type_id", "grade_id", "school_id", "operating_unit_id")
    def _compute_allowed_indicator_ids(self):
        """Recompute the allowed indicators when the unit changes."""
        super()._compute_allowed_indicator_ids()

    def _get_character_profile_criteria(self, profile_path):
        """Build the domain that narrows a choice to the unit profiles.

        A character profile applies when it has no operating unit or
        lists the operating unit of the artifact. A record without a
        profile applies to every unit. An artifact without operating
        unit only gets the profiles without operating unit.

        :param profile_path: path from the searched model to the
            character profile, for example ``construct_id.profile_id``
        :return: search domain (list of tuples)
        """
        self.ensure_one()
        unit_path = "%s.operating_unit_ids" % profile_path
        result = [
            "|",
            (profile_path, "=", False),
            (unit_path, "=", False),
        ]
        if self.operating_unit_id:
            result = [
                "|",
                (profile_path, "=", False),
                "|",
                (unit_path, "=", False),
                (unit_path, "in", [self.operating_unit_id.id]),
            ]
        return result

    def _get_allowed_subconstruct_criteria(self):
        """Narrow the usable sub-constructs to the unit profiles.

        :return: search domain (list of tuples)
        """
        self.ensure_one()
        result = super()._get_allowed_subconstruct_criteria()
        return expression.AND(
            [result, self._get_character_profile_criteria("construct_id.profile_id")]
        )

    def _get_allowed_indicator_criteria(self):
        """Narrow the usable indicators to the unit profiles.

        The profile of an indicator is read through its construct,
        because the sub-construct of an indicator is optional.

        :return: search domain (list of tuples)
        """
        self.ensure_one()
        result = super()._get_allowed_indicator_criteria()
        return expression.AND(
            [result, self._get_character_profile_criteria("construct_id.profile_id")]
        )

    def _is_character_profile_out_of_unit(self, profile):
        """Tell whether a character profile is not valid for the unit.

        :param profile: a character profile record, possibly empty
        :return: True when the profile lists operating units and the
            operating unit of the artifact is not one of them
        """
        self.ensure_one()
        units = profile.operating_unit_ids
        return bool(units) and self.operating_unit_id not in units

    def _get_out_of_profile_character_marks(self):
        """Find the character marks of a profile outside the unit.

        Dominant and secondary marks are read without access rules,
        so a mark that the current user cannot see is found too.

        :return: tuple of two recordsets, the sub-constructs and the
            indicators that belong to a profile with operating units
            that do not include the operating unit of the artifact
        """
        self.ensure_one()
        record = self.sudo()
        subconstructs = (
            record.dominant_subconstruct_ids | record.secondary_subconstruct_ids
        ).filtered(
            lambda mark: record._is_character_profile_out_of_unit(
                mark.construct_id.profile_id
            )
        )
        indicators = (
            record.dominant_indicator_ids | record.secondary_indicator_ids
        ).filtered(
            lambda mark: record._is_character_profile_out_of_unit(
                mark.construct_id.profile_id
            )
        )
        return subconstructs, indicators

    def _get_out_of_profile_mark_ids(self):
        """Snapshot the ids of the marks outside the unit profiles.

        :return: tuple of two sets of ids, sub-constructs first
        """
        self.ensure_one()
        subconstructs, indicators = self._get_out_of_profile_character_marks()
        return set(subconstructs.ids), set(indicators.ids)

    @api.depends(
        "dominant_subconstruct_ids",
        "secondary_subconstruct_ids",
        "dominant_indicator_ids",
        "secondary_indicator_ids",
        "operating_unit_id",
    )
    def _compute_character_tag_out_of_profile(self):
        """Flag the artifacts that carry a mark of another profile."""
        for record in self:
            subconstructs, indicators = record._get_out_of_profile_character_marks()
            record.character_tag_out_of_profile = bool(subconstructs or indicators)

    def _search_character_tag_out_of_profile(self, operator, value):
        """Search the artifacts that carry a mark of another profile.

        :param operator: ``=`` or ``!=``
        :param value: boolean to compare with
        :return: search domain (list of tuples)
        """
        candidates = (
            self.env["school_learning_artifact"]
            .sudo()
            .search(
                [
                    "|",
                    "|",
                    "|",
                    ("dominant_subconstruct_ids", "!=", False),
                    ("secondary_subconstruct_ids", "!=", False),
                    ("dominant_indicator_ids", "!=", False),
                    ("secondary_indicator_ids", "!=", False),
                ]
            )
        )
        found = candidates.filtered(
            lambda record: any(record._get_out_of_profile_character_marks())
        )
        positive = (operator == "=") == bool(value)
        return [("id", "in" if positive else "not in", found.ids)]

    def _check_character_marks_in_profile(self, before=None):
        """Reject a mark of a profile that is not valid for the unit.

        :param before: optional mapping of record id to the snapshot of
            ``_get_out_of_profile_mark_ids``; only a mark that is not
            in the snapshot is rejected, so an old mark stays
        :raises ValidationError: when a new mark belongs to a profile
            of another operating unit.
        :return: None
        """
        for record in self:
            subconstructs, indicators = record._get_out_of_profile_character_marks()
            old_subconstruct_ids, old_indicator_ids = (before or {}).get(
                record.id, (set(), set())
            )
            new_subconstructs = subconstructs.filtered(
                lambda mark, old=old_subconstruct_ids: mark.id not in old
            )
            new_indicators = indicators.filtered(
                lambda mark, old=old_indicator_ids: mark.id not in old
            )
            if new_subconstructs or new_indicators:
                codes = new_subconstructs.mapped("code") + new_indicators.mapped("code")
                error_message = (
                    _(
                        """
Context: Save learning artifact character tag
Database ID: %s
Problem: Character mark of a profile outside the operating unit: %s
Solution: Select only the marks of the profiles of the unit of the artifact
"""
                    )
                    % (record.id, ", ".join(codes))
                )
                raise ValidationError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create artifacts and reject marks of another profile.

        :param vals_list: list of value dictionaries
        :raises ValidationError: when an artifact carries a mark of a
            profile that is not valid for its operating unit.
        :return: the created recordset
        """
        records = super().create(vals_list)
        records._check_character_marks_in_profile()
        return records

    def write(self, vals):
        """Write artifacts and reject new marks of another profile.

        The marks of another profile that the artifact already carried
        before the write stay, so an old artifact remains editable by a
        user who cannot see them.

        :param vals: values to write
        :raises ValidationError: when the write adds a mark of a
            profile that is not valid for the operating unit.
        :return: True
        """
        before = {}
        if any(name in vals for name in _MARK_FIELDS + _UNIT_FIELDS):
            before = {
                record.id: record._get_out_of_profile_mark_ids() for record in self
            }
            # The sudo read above fills the cache shared by all
            # environments with the unfiltered marks. Many2many write
            # only reads, with the record rules, the ids missing from
            # the cache, so it would delete the marks the user cannot
            # see. Drop them to keep those marks.
            self.invalidate_cache(fnames=list(_MARK_FIELDS), ids=self.ids)
        result = super().write(vals)
        if before:
            self._check_character_marks_in_profile(before)
            # The check reads the marks with sudo; do not leave them
            # in the cache for the later reads of the user.
            self.invalidate_cache(fnames=list(_MARK_FIELDS), ids=self.ids)
        return result
