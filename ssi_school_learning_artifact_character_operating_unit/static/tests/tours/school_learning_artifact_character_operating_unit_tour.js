// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_learning_artifact_character_operating_unit.school_learning_artifact_character_operating_unit_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/school_learning_artifact/01-find-character-tag-out-of-profile.md
        tour.register(
            "ssi_school_learning_artifact_character_operating_unit_school_learning_artifact_" +
                "find_character_tag_out_of_profile",
            {
                test: true,
                url: "/web",
            },
            [
                // Flow 1 -- Open the Learning Artifacts menu.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Learning Artifacts section",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_learning_artifact.menu_school_learning_artifact"]',
                },
                {
                    content: "Open the Learning Artifacts menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_learning_artifact.school_learning_artifact_menu"]',
                },
                {
                    content: "Learning Artifacts list shows both artifacts",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Learning Artifacts)",
                    extra_trigger:
                        ".o_list_view .o_data_row:contains(TOUR CO Clean Artifact)",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 2 -- Open the Filters menu.
                {
                    content: "Open the Filters menu",
                    trigger: ".o_search_options .o_filter_menu button",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                // Flow 3 -- Select the Character Tag Out of Profile filter.
                {
                    content: "Select the Character Tag Out of Profile filter",
                    trigger:
                        ".o_filter_menu .dropdown-item:contains(Character Tag Out of Profile)",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                {
                    // Post-Condition -- only the old artifact is listed.
                    content: "The old artifact is listed",
                    trigger: ".o_list_view .o_data_row:contains(TOUR CO Old Artifact)",
                    extra_trigger:
                        ".o_searchview_facet:contains(Character Tag Out of Profile)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The clean artifact is not listed",
                    trigger:
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR CO Clean Artifact)))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        );
    }
);
