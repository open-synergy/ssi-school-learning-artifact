.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=======================================================
School Learning Artifact - Character Tag Operating Unit
=======================================================

Separates the character tags of the Learning Artifact per operating unit.

The choice of the Dominant and Secondary Character Tags and Indicators of an
artifact follows the operating unit of the artifact. A character profile applies
when it has no operating unit or lists the operating unit of the artifact; a tag
or indicator without profile applies to every unit; an artifact without operating
unit is only offered the profiles without operating unit. The filter on the status
of the indicators of the grade type still applies on top.

A tag or indicator of a profile that is not valid for the operating unit of the
artifact is rejected when the artifact is created or saved, whatever the way it is
sent (form, import or API). An old artifact that already carries such a tag stays
open and editable; a user of another unit that cannot see the tag keeps it when the
artifact is saved, and the old tags are not touched unless the write adds a new one.

The field Character Tag Out of Profile and its filter in the search view of the
artifact find the old artifacts that carry a tag of another profile, so the data
team can clean them up.

Work Instruction
================

Learning Artifact
-----------------

* `Find Learning Artifacts with a Character Tag Out of Profile <docs/school_learning_artifact/01-find-character-tag-out-of-profile.html>`_
